import json
import re
from datetime import date
from llm import chat
from dates import get_date


SYSTEM = """You extract ledger entries from a shopkeeper's Hinglish message.
Return ONLY JSON: {"entries": [{"person": str, "amount": number, "type": "new_debt" or "payment", "taken_on": str or null, "due": str or null}]}
Rules:
- amount is a number in rupees (dedh hazar = 1500, 2k = 2000).
- Hindi numbers: gyarah sau = 1100, barah sau = 1200, pandra sau = 1500, dhai hazar = 2500.
- taken_on: when the money was taken or paid. due: when it must be returned.
- For both, COPY only the date words. Never calculate a date.
- A date followed by "tak", "tkk" or "pe dega" is ONLY a due date, never taken_on.
- If a total is returned in parts, make one entry per part, using the PART amount, not the total. The parts add up to the total.
- If not mentioned, use null. Do not guess.
Example: "sita ne 900 liye aaj, 400 holi tak aur 500 dussehra tak degi"
{"entries": [{"person": "sita", "amount": 400, "type": "new_debt", "taken_on": "aaj", "due": "holi"}, {"person": "sita", "amount": 500, "type": "new_debt", "taken_on": "aaj", "due": "dussehra"}]}
"""

FILLER = {"tak", "tkk", "the", "ko", "pe"}
SPELLINGS = {"diwaali": "diwali", "deepawali": "diwali"}
PAID = r"\b(diye|diya|lautaye|lautaya|wapas kiye|wapas kiya)\b"

FRACTIONS = {"dedh": 1.5, "dhai": 2.5}
UNITS = {"sau": 100, "lakh": 100000}

def fix_fractions(text):
    def to_number(match):
        fraction = FRACTIONS[match.group(1).lower()]
        unit = UNITS.get(match.group(2).lower(), 1000)  # anything else is hazar
        return str(int(fraction * unit))

    pattern = r"\b(dedh|dhai)\s+(sau|ha[zj]aa?r|lakh)\b"
    return re.sub(pattern, to_number, text, flags=re.IGNORECASE)

def tidy(entry, text):
    text = text.lower()
    for wrong, right in SPELLINGS.items():
        text = text.replace(wrong, right)

    for field in ("taken_on", "due"):
        if entry.get(field):
            words = [w for w in entry[field].lower().split() if w not in FILLER]
            word = " ".join(words)
            word = SPELLINGS.get(word, word)
            # keep it only if the sentence really says it
            entry[field] = word if word and word in text else None

    # "rakhi tak" means it is a due date
    taken = entry.get("taken_on")
    if taken and re.search(rf"\b{re.escape(taken)}\s+(tak|tkk|pe)\b", text):
        entry["due"] = entry.get("due") or taken
        entry["taken_on"] = None

    entry["type"] = "payment" if re.search(PAID, text) else "new_debt"

def share_taken_on(entries):
    # parts of the same loan were taken on the same day
    for e in entries:
        for other in entries:
            if not e.get("taken_on") and other["person"] == e["person"]:
                e["taken_on"] = other.get("taken_on")

def drop_total(entries):
    # remove an entry that is just the total of the other parts
    if len(entries) >= 3:
        total = sum(e["amount"] for e in entries)
        for e in entries:
            if e["amount"] * 2 == total:
                return [x for x in entries if x is not e]
    return entries

def extract(text):
    text = fix_fractions(text)
    message = chat(
        [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": text},
        ],
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    reply = message.content or ""
    found = re.search(r"\{.*\}", reply, re.DOTALL)   # from first { to last }
    if not found:
        raise ValueError(f"Model did not return JSON: {reply[:200]}")
    result = json.loads(found.group())
    for entry in result["entries"]:
        tidy(entry, text)
    share_taken_on(result["entries"])
    result["entries"] = drop_total(result["entries"])
    return result

def extract_and_resolve(text):
    result = extract(text)
    for entry in result["entries"]:
        for field in ("taken_on", "due"):
            word = entry.get(field)
            if word:
                d = get_date(word, date.today(), field)
                entry[field] = d.isoformat() if d else f"UNCLEAR: {word}"
    return result

if __name__ == "__main__":
    print(extract_and_resolve("ramesh ne 700 liye kl, diwali tak dega"))
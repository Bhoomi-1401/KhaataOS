import json
from datetime import date
import ollama
from dates import get_date

MODEL = "qwen3:8b"

SYSTEM = """You extract ledger entries from a shopkeeper's Hinglish message.
Return ONLY JSON: {"entries": [{"person": str, "amount": number, "type": "new_debt" or "payment", "taken_on": str or null, "due": str or null}]}
Rules:
- amount is a number in rupees (dedh hazar = 1500, 2k = 2000).
- taken_on: when the money was taken or paid. due: when it must be returned.
- For both, COPY only the date words (aaj, kl, diwali, 15 dec). Never calculate a date.
- If several due dates, return one entry for each.
- If not mentioned, use null. Do not guess.
Example: "sita ne 300 liye aaj, holi tak degi"
{"entries": [{"person": "sita", "amount": 300, "type": "new_debt", "taken_on": "aaj", "due": "holi"}]}
"""

def extract(text):
    reply = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": text},
        ],
        format="json",
        think=False,
    )
    return json.loads(reply["message"]["content"])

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
import json
from datetime import date
import ollama

MODEL = "qwen3:8b"

SYSTEM = """You extract ledger entries from a shopkeeper's Hinglish message.
Today's date is {today}.
Return ONLY JSON in this shape:
{{"entries": [{{"person": str, "amount": number, "type": "new_debt" or "payment", "taken_on": str or null, "due": str or null}}]}}
Rules:
- amount is a plain number in rupees (dedh hazar = 1500, 2k = 2000, das hazaar = 10000).
- If one sentence has several due dates, return one entry for each.
- If a value is not mentioned, use null. Do not guess.
"""

def extract(text):
    reply = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM.format(today=date.today().isoformat())},
            {"role": "user", "content": text},
        ],
        format="json",
        think=False,
    )
    return json.loads(reply["message"]["content"])

if __name__ == "__main__":
    print(extract("kalpana ne 4k liye 15 dec ko"))
from notes import find_notes

SHARMA = 8   # Sharma ji's customer_id

relevant = [
    "Sharma ji ko kab yaad dilana hai?",
    "Sharma ji paise kab dete hain?",
    "Sharma ji usually kab payment karte hain?",
    # add 2 more that his notes CAN answer
]
unrelated = [
    "cricket match ka score kya hai?",
    "aaj mausam kaisa hai?",
    "Sharma ji ka ghar kahan hai?",
    # add 2 more that his notes CANNOT answer
]

for label, questions in [("RELEVANT", relevant), ("UNRELATED", unrelated)]:
    print("\n" + label)
    for q in questions:
        found = find_notes(SHARMA, q, top_k=1)
        print(found[0][0] if found else "no notes", "|", q)
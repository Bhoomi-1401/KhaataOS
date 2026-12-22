from embedder import embed_query, embed_passage

question = "Sharma ji ko kab yaad dilana hai?"
notes = [
    "Sharma ji salary aane ke baad paise dete hain",   # should be highest
    "Meena sirf UPI se payment karti hai",             # different person
    "cricket match ka score kya hai",                  # unrelated
]

q = embed_query(question)
print("size:", len(q))

for text in notes:
    p = embed_passage(text)
    # vectors are normalized, so the dot product is the cosine score
    score = sum(a * b for a, b in zip(q, p))
    print(round(score, 3), text)
from notes import embed, cosine

base = "Sharma ji ko festival se pehle yaad dilana"

others = [
    "Sharma ji ko festival se pehle yaad dilana",    # exact same
    "Sharma ji ko tyohar se pehle yaad dilana",      # same meaning, Hindi word
    "Sharma ji ko festival se pehle reminder dena",  # same meaning, reworded
    "Sharma ji ka phone number badal gaya",          # different note, same person
    "Meena ko Diwali pe yaad dilana",                # different person
]

b = embed(base)
for text in others:
    print(round(cosine(b, embed(text)), 3), "|", text)
import math
import ollama

def embed(text):
    resp = ollama.embed(model="bge-m3", input=text)
    return resp["embeddings"][0]

def similarity(a, b):
    # cosine similarity: 1.0 = same direction/meaning, near 0 = unrelated
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b)

question = "When does Sharma ji usually pay?"
notes = [
    "Sharma ji pays after harvest, give him 15 extra days",
    "Sharma ji fasal ke baad paise deta hai",
    "Meena always pays on the 1st of every month",
    "Cricket match is on Sunday evening",
]

q = embed(question)
print("vector length:", len(q))
for n in notes:
    print(round(similarity(q, embed(n)), 3), "|", n)
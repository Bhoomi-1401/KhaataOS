from functools import lru_cache

@lru_cache(maxsize=1)          # load once, then reuse
def get_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("intfloat/multilingual-e5-small")

def embed_query(text):
    return get_model().encode("query: " + text, normalize_embeddings=True).tolist()

def embed_passage(text):
    return get_model().encode("passage: " + text, normalize_embeddings=True).tolist()
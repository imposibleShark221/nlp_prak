"""
Embedding test module for BAAI/bge-small model
"""
from sentence_transformers import SentenceTransformer


def load_embedding_model(model_name: str = "BAAI/bge-small-en-v1.5"):
    """Load the embedding model"""
    model = SentenceTransformer(model_name)
    return model


def embed_text(model, text: str) -> list:
    """Embed a single text"""
    embedding = model.encode(text, normalize_embeddings=True)
    return embedding.tolist()


def embed_batch(model, texts: list) -> list:
    """Embed multiple texts"""
    embeddings = model.encode(texts, normalize_embeddings=True)
    return embeddings.tolist()

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-small-en-v1.5")

test_texts = [
    "Chicken Adobo with garlic and vinegar",
    "Chocolate cake with flour and eggs",
]

embeddings = model.encode(test_texts, normalize_embeddings=True)

print(f"Model dimension: {embeddings.shape[1]}")
print(f"Sample vector (5 first): {embeddings[0][:5]}")
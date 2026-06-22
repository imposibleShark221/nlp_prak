import os
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()

INDEX_NAME = "cookai-recipes"
MODEL_NAME = "BAAI/bge-small-en-v1.5"

model = SentenceTransformer(MODEL_NAME)
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(INDEX_NAME)

def search_recipes(query: str, top_k: int = 3):
    query_embedding = model.encode([query], normalize_embeddings=True)[0].tolist()

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )

    print(f"\nQuery: '{query}'")
    print("=" * 50)
    for match in results["matches"]:
        print(f"Score : {match['score']:.4f}")
        print(f"Title : {match['metadata']['title']}")
        print(f"Ingredients: {match['metadata']['ingredients'][:5]}")
        print("-" * 30)

if __name__ == "__main__":
    search_recipes("chicken recipe with garlic")
    search_recipes("chocolate dessert cake")
    search_recipes("I have eggs, butter, and flour")
    search_recipes("simple rice dish")
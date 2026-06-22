import os
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()

INDEX_NAME = "cookai-recipes"
MODEL_NAME = "BAAI/bge-small-en-v1.5"

class RecipeRetriever:
    def __init__(self, top_k: int = 3):
        self.top_k = top_k
        self.model = SentenceTransformer(MODEL_NAME)
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        self.index = pc.Index(INDEX_NAME)

    def retrieve(self, query: str) -> list[dict]:
        query_embedding = self.model.encode(
            [query], normalize_embeddings=True
        )[0].tolist()

        results = self.index.query(
            vector=query_embedding,
            top_k=self.top_k,
            include_metadata=True
        )

        return [match["metadata"] for match in results["matches"]]

    def format_context(self, query: str) -> str:
        docs = self.retrieve(query)
        if not docs:
            return "No relevant recipes found."

        context_parts = []
        for i, doc in enumerate(docs, 1):
            context_parts.append(f"Recipe {i}:\n{doc['document']}")

        return "\n\n---\n\n".join(context_parts)
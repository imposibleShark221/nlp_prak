import os
import ast
import pandas as pd
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()

INDEX_NAME = "cookai-recipes"
BATCH_SIZE = 100
MODEL_NAME = "BAAI/bge-small-en-v1.5"
CSV_PATH = "data/processed/clean_recipe_dataset.csv"

def build_document(row):
    ingredients_str = "\n".join(f"- {i}" for i in row["ingredients"])
    directions_str = "\n".join(f"{idx+1}. {step}" for idx, step in enumerate(row["directions"]))
    return (
        f"Recipe Name: {row['title']}\n\n"
        f"Ingredients:\n{ingredients_str}\n\n"
        f"Directions:\n{directions_str}"
    )

def upload_recipes(limit=None):
    df = pd.read_csv(CSV_PATH)

    for col in ["ingredients", "directions", "NER"]:
        if isinstance(df[col].iloc[0], str):
            df[col] = df[col].apply(ast.literal_eval)

    if limit:
        df = df.iloc[:limit]

    df["document"] = df.apply(build_document, axis=1)

    print(f"Total resep yang akan diupload: {len(df)}")

    model = SentenceTransformer(MODEL_NAME)
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(INDEX_NAME)

    for start in tqdm(range(0, len(df), BATCH_SIZE)):
        end = min(start + BATCH_SIZE, len(df))
        batch = df.iloc[start:end]

        texts = batch["document"].tolist()
        embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)

        vectors = []
        for i, (_, row) in enumerate(batch.iterrows()):
            vectors.append({
                "id": str(start + i),
                "values": embeddings[i].tolist(),
                "metadata": {
                    "title": row["title"],
                    "ingredients": row["NER"],
                    "link": row.get("link", ""),
                    "document": row["document"]
                }
            })

        index.upsert(vectors=vectors)

    print(f"\nUpload selesai!")
    print(index.describe_index_stats())

if __name__ == "__main__":
    # Upload 100 dulu untuk testing
    upload_recipes()
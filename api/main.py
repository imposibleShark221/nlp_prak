import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import health, recipe
from dotenv import load_dotenv

load_dotenv()
os.environ["HF_TOKEN"] = os.getenv("HF_TOKEN", "")

# LangSmith setup - harus sebelum import langchain apapun
os.environ["LANGCHAIN_TRACING_V2"] = os.getenv("LANGCHAIN_TRACING_V2", "true")
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGSMITH_API_KEY", "")
os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "cookai")


app = FastAPI(
    title="CookAI",
    description="AI Recipe Assistant powered by RAG",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["Health"])
app.include_router(recipe.router, tags=["Recipe"])

@app.get("/")
def root():
    return {"message": "Welcome to CookAI API"}
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from src.llm.groq_client import get_llm
from src.rag.prompts import get_recipe_prompt
from src.retriever.pinecone_retriever import RecipeRetriever

def get_rag_chain():
    llm = get_llm()
    prompt = get_recipe_prompt()
    retriever = RecipeRetriever(top_k=3)
    output_parser = StrOutputParser()

    chain = (
        {
            "context": lambda x: retriever.format_context(x["question"]),
            "question": RunnablePassthrough() | (lambda x: x["question"]),
        }
        | prompt
        | llm
        | output_parser
    )

    return chain
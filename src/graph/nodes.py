from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from src.llm.groq_client import get_llm
from src.retriever.pinecone_retriever import RecipeRetriever
from src.graph.state import RecipeState
from src.rag.prompts import get_search_prompt, get_recommend_prompt, get_general_prompt

llm = get_llm(temperature=0.5)
retriever = RecipeRetriever(top_k=3)
output_parser = StrOutputParser()

# --- Router Node ---
def router_node(state: RecipeState) -> RecipeState:
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a recipe assistant router.
Classify the user's question into one of these intents:
- search: user is looking for a specific recipe by name or dish type
- recommend: user wants recipe recommendations based on ingredients they have
- general: general question about cooking techniques, ingredients, or food

Respond with ONLY one word: search, recommend, or general.
Do not explain your choice."""),
        ("human", "{question}")
    ])

    chain = prompt | llm | output_parser
    intent = chain.invoke({"question": state["question"]}).strip().lower()

    if intent not in ["search", "recommend", "general"]:
        intent = "general"

    print(f"[Router] Intent detected: {intent}")
    return {**state, "intent": intent}


# --- Search Node ---
def search_node(state: RecipeState) -> RecipeState:
    print("[Search] Searching for recipe...")
    context = retriever.format_context(state["question"])
    chain = get_search_prompt() | llm | output_parser
    answer = chain.invoke({
        "context": context,
        "question": state["question"]
    })
    return {**state, "context": context, "answer": answer}


# --- Recommend Node ---
def recommend_node(state: RecipeState) -> RecipeState:
    print("[Recommend] Finding recommendations...")
    context = retriever.format_context(state["question"])
    chain = get_recommend_prompt() | llm | output_parser
    answer = chain.invoke({
        "context": context,
        "question": state["question"]
    })
    return {**state, "context": context, "answer": answer}


# --- General Node ---
def general_node(state: RecipeState) -> RecipeState:
    print("[General] Answering general question...")
    context = retriever.format_context(state["question"])
    chain = get_general_prompt() | llm | output_parser
    answer = chain.invoke({
        "context": context,
        "question": state["question"]
    })
    return {**state, "context": context, "answer": answer}
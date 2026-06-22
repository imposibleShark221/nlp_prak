from src.rag.chain import get_rag_chain

def test_rag():
    chain = get_rag_chain()

    questions = [
        "How do I make chocolate cake?",
        "What can I cook with chicken and garlic?",
        "I have eggs, butter, and flour. What can I make?",
    ]

    for question in questions:
        print(f"\nQuestion: {question}")
        print("=" * 50)
        response = chain.invoke({"question": question})
        print(response)
        print("-" * 50)

if __name__ == "__main__":
    test_rag()
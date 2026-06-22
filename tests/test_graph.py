from src.graph.graph import build_graph

def test_graph():
    graph = build_graph()

    test_cases = [
        "How do I make spaghetti carbonara?",
        "I have chicken, garlic, and tomatoes. What can I cook?",
        "What is the difference between baking soda and baking powder?",
    ]

    for question in test_cases:
        print(f"\nQuestion: {question}")
        print("=" * 50)

        result = graph.invoke({
            "question": question,
            "intent": "",
            "context": "",
            "answer": ""
        })

        print(f"Intent : {result['intent']}")
        print(f"Answer : {result['answer']}")
        print("-" * 50)

if __name__ == "__main__":
    test_graph()
from src.graph.state import RecipeState
from langgraph.graph import StateGraph, END
from src.graph.nodes import router_node, search_node, recommend_node, general_node
from src.graph.edges import route_by_intent

def build_graph():
    graph = StateGraph(RecipeState)

    # Add nodes
    graph.add_node("router", router_node)
    graph.add_node("search", search_node)
    graph.add_node("recommend", recommend_node)
    graph.add_node("general", general_node)

    # Entry point
    graph.set_entry_point("router")

    # Conditional routing
    graph.add_conditional_edges(
        "router",
        route_by_intent,
        {
            "search": "search",
            "recommend": "recommend",
            "general": "general",
        }
    )

    # All nodes end after answering
    graph.add_edge("search", END)
    graph.add_edge("recommend", END)
    graph.add_edge("general", END)

    return graph.compile()
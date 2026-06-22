from src.graph.state import RecipeState

def route_by_intent(state: RecipeState) -> str:
    intent = state.get("intent", "general")
    return intent
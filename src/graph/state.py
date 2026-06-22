from typing import TypedDict, Literal

class RecipeState(TypedDict):
    question: str
    intent: Literal["search", "recommend", "general"]
    context: str
    answer: str
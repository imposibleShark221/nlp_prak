from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from api.dependencies import get_graph
import json
import time

router = APIRouter()

class RecipeRequest(BaseModel):
    question: str

@router.post("/recipe")
def ask_recipe(request: RecipeRequest, graph=Depends(get_graph)):
    def generate():
        result = graph.invoke({
            "question": request.question,
            "intent": "",
            "context": "",
            "answer": ""
        })

        # Kirim intent dulu
        yield f"data: {json.dumps({'type': 'intent', 'value': result['intent']})}\n\n"

        # Stream jawaban dengan delay
        answer = result["answer"]
        chunk_size = 3
        for i in range(0, len(answer), chunk_size):
            chunk = answer[i:i + chunk_size]
            yield f"data: {json.dumps({'type': 'chunk', 'value': chunk})}\n\n"
            time.sleep(0.03)  # delay 30ms per chunk

        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
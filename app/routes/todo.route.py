from fastapi import APIRouter, HTTPException
from app.models.todo.model import CreateTodo
from fastapi.responses import StreamingResponse
from app.services.vector.service import add_to_vectordb, delete_embedding, update_embedding
import ollama
router = APIRouter(prefix="/todo/v1")

Todos = []

@router.post("/create")
async def create_todo(todo: CreateTodo):
    if not todo.title or not todo.description:
        raise HTTPException(status_code=400, detail="Title and description are required")
    
    new_todo = {
        "id": todo.id,
        "title": todo.title,
        "description": todo.description
    }

    Todos.append(new_todo)
    add_to_vectordb(todo.id, {"title": todo.title, "description": todo.description})

    return {"message": "Todo created successfully",}

@router.get("/get")
async def get_todos():
    return Todos

@router.delete("/{id}")
async def delete_todo(id: int):
    for todo in Todos:
        if todo["id"] == id:
            Todos.remove(todo)
            delete_embedding(id)
            return {"message": "Todo deleted successfully"}
    raise HTTPException(status_code=404, detail="Todo not found")


@router.post("/ask/ai")
async def ask_ai(question: str):
    if not question:
        raise HTTPException(status_code=400, detail="Question is required")
    
    async def generate():
        stream = ollama.chat(
            model="phi3",
            stream=True,
            messages=[{
                "role": "user",
                "content": question
            }]
        )
        
        # if user disconnect stop yielding
        try:
            for chunk in stream:
                yield chunk["message"]["content"]
        except Exception as e:
            print(f"User disconnected: {e}")
            return

    return StreamingResponse(generate(), media_type="text/plain")


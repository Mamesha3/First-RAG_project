from pydantic import BaseModel
from uuid import uuid4


class CreateTodo(BaseModel):
    id: str = str(uuid4())
    title: str
    description: str
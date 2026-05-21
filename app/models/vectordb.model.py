from pydantic import BaseModel


class TodoEmbedding(BaseModel):
    title: str
    description: str
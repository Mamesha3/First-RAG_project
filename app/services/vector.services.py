import chromadb
from sentence_transformers import SentenceTransformer
from app.models.vectordb.model import TodoEmbedding

client = chromadb.PersistentClient(path="./storage/vectoreDB")

model = SentenceTransformer("all-MiniLM-L6-v2")
collection = client.get_or_create_collection(name="todos")

def create_embedding(todos: TodoEmbedding):
    embedding = model.encode(todos.title + " " + todos.description)

    return embedding.tolist()


def add_to_vectordb(todo_id: str, todos: TodoEmbedding):
    embedding = create_embedding(todos)

    collection.add(
        ids=[todo_id],
        documents=[todos.title + " " + todos.description],
        embeddings=[embedding],
        metadatas=[{"type": "todo"}]
    )

def update_embedding(todo_id: str, todos: TodoEmbedding):
    embedding = create_embedding(todos)

    collection.update(
        ids=[todo_id],
        documents=[todos.title + " " + todos.description],
        embeddings=[embedding],
        metadatas=[{"type": "todo"}]
    )
    
def search_similarity(query: str):
    query_embedding = create_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )    

    return results

def delete_embedding(todo_id: str):
    collection.delete(ids=[todo_id])    


def build_context(results):
    context = ""    
    for result in results["documents"][0]:
        context += result + "\n"
    
    return context
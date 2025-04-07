import requests

EMBEDDING_API_URL = "http://127.0.0.1:8080/v1/embeddings"
MODEL = "bge-m3"

def get_embedding(text: str):
    response = requests.post(EMBEDDING_API_URL, json={"model": MODEL, "input": [text]}).json()
    return response["data"][0]["embedding"]

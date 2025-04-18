import chromadb
import chromadb.utils.embedding_functions as embedding_functions

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key="API_KEY_IS_NOT_NEEDED",
    api_base="http://10.176.64.152:11435/v1",
    model_name="bge-m3"
)

def store_embedding(text: str, embeddings: list, metadata: list):
    client = chromadb.HttpClient(host="localhost", port=8002)
    collection = client.get_or_create_collection("essays", embedding_function=openai_ef)

    collection.add(
        documents=[metadata_item["content"] for metadata_item in metadata],
        embeddings=embeddings,
        metadatas=metadata,
        ids=[f"{metadata_item['paragraph_index']}_{metadata_item['segment_index']}" for metadata_item in metadata]
    )

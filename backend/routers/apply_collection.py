from fastapi import APIRouter, HTTPException, Form
import chromadb
from chromadb.utils import embedding_functions
from chroma_client import set_current_collection, get_current_collection

EMBEDDING_URL = "http://10.176.64.152:11435/v1"
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key="API_KEY_IS_NOT_NEEDED",
    api_base=EMBEDDING_URL,
    model_name="bge-m3"
)

router = APIRouter()


@router.post("/apply_collection")
async def apply_collection(name: str = Form(...)):
    try:
        client = chromadb.HttpClient(host="localhost", port=8002)
        collection = client.get_collection(name=name,embedding_function=openai_ef)  # 检查 collection 是否存在
        set_current_collection(name)
        return {"message": f"已设置当前集合为 {name}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"集合设置失败: {str(e)}")


@router.get("/get_current_collection")
async def get_current_collection_info():
    current = get_current_collection()
    if current is None:
        raise HTTPException(status_code=404, detail="No active collection set")

    try:
        client = chromadb.HttpClient(host="localhost", port=8002)
        collection = client.get_collection(name=current,embedding_function=openai_ef)
        return {
            "current_collection": current,
            "metadata": collection.metadata,
            "count": collection.count(),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取集合失败: {str(e)}")

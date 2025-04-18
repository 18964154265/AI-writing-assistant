from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from contextvars import ContextVar
import chromadb
from typing import Optional

router = APIRouter()

# 全局状态管理当前collection
_current_collection: ContextVar[Optional[str]] = ContextVar('_current_collection', default=None)

class ApplyCollectionRequest(BaseModel):
    collection: str

@router.post("/apply_collection")
async def apply_collection(request: ApplyCollectionRequest):
    try:
        client = chromadb.HttpClient(host="localhost", port=8002)

        # 1. 验证collection是否存在
        collections = client.list_collections()
        collection_names = [c.name for c in collections]

        if request.collection not in collection_names:
            raise HTTPException(status_code=404, detail="Collection not found")

        # 2. 获取collection对象并验证
        collection = client.get_collection(request.collection)

        # 3. 设置当前活动collection（全局状态）
        _current_collection.set(request.collection)

        # 4. 返回成功响应（包含collection元数据）
        return {
            "status": "success",
            "message": f"Collection '{request.collection}' activated",
            "collection": request.collection,
            "metadata": collection.metadata,
            "count": collection.count()
        }

    except HTTPException:
        raise  # 直接抛出已有的HTTP异常
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/get_current_collection")
async def get_current_collection():
    current = _current_collection.get()
    if current is None:
        raise HTTPException(
            status_code=404,
            detail="No active collection set"
        )

    try:
        client = chromadb.HttpClient(host="localhost", port=8002)
        collection = client.get_collection(current)
        return {
            "current_collection": current,
            "metadata": collection.metadata,
            "count": collection.count(),
            "last_accessed": collection.last_access_time()
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to verify collection: {str(e)}"
        )
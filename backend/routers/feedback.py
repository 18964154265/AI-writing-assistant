from fastapi import APIRouter, Request, HTTPException
from chroma_client import get_current_collection
from typing import List, Optional
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
import requests
import json
import chromadb
import chromadb.utils.embedding_functions as embedding_functions


router = APIRouter()

# 会话上下文缓存
session_messages = []

# 最大字符数限制（比如 3000 字符）
MAX_CONTEXT_CHARS = 3000

class Message(BaseModel):
    role: str
    content: str

class FeedbackRequest(BaseModel):
    messages: List[Message]

def truncate_messages(messages: List[Message], max_chars: int) -> List[Message]:
    total_chars = 0
    result = []

    for msg in reversed(messages):
        length = len(msg.content)
        if total_chars + length > max_chars:
            break
        result.insert(0, msg)
        total_chars += length

    return result

EMBEDDING_URL = "http://10.176.64.152:11435/v1/embeddings"
MODEL = "bge-m3"

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key="API_KEY_IS_NOT_NEEDED",
    api_base="http://10.176.64.152:11435/v1",
    model_name="bge-m3"
)


@router.post("/feedback/stream")
async def feedback_stream(request: FeedbackRequest):
    try:
        current = get_current_collection()
        if not current:
            raise HTTPException(status_code=400, detail="未设置当前集合")

        client = chromadb.HttpClient(host="localhost", port=8002)
        collection = client.get_collection(name=current,embedding_function=openai_ef)

        # 获取最新一轮用户输入
        user_msg = request.messages[-1].content

        # 查询相关文献段落
        results = collection.query(
            query_texts=[user_msg],
            n_results=3,
        )
        relevant_chunks = results['documents'][0]  # list[str]
        references = "\n".join(relevant_chunks)

        # 拼接提示词
        augmented_user_msg = f"基于以下参考文献回答：\n{references}\n\n{user_msg}"

        # 用于发送给 Qwen 的历史 + 当前提示词
        truncated_messages = truncate_messages(request.messages[:-1], max_chars=4000)
        new_messages = truncated_messages + [{"role": "user", "content": augmented_user_msg}]

        # 发给本地大模型（流式）
        def stream_generator():
            with requests.post("http://127.0.0.1:8001/chat/stream", json={"messages": new_messages}, stream=True) as resp:
                for line in resp.iter_lines():
                    if line:
                        yield line + b"\n"

        return StreamingResponse(stream_generator(), media_type="text/event-stream")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"反馈失败: {str(e)}")
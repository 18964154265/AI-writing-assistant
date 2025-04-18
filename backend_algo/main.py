from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import schemas
import requests
from typing import List, Optional
import chromadb


app = FastAPI()


URL = 'http://10.176.64.152:11434/v1'
MODEL = 'qwen2.5:7b'



import logging

logging.basicConfig(level=logging.INFO)



from pydantic import BaseModel

class Message(BaseModel):
    role: str
    content: str

class Conversation(BaseModel):
    messages: List[Message]
    collection: Optional[str] = None

# 支持选定搜索范围
@app.post("/chat/stream/")
async def chat_stream(conversation: Conversation):
    try:
        # 打印接收到的数据用于调试
        print("Received conversation:", conversation.dict())

        def generator():
            # 获取选中的collection
            collection_name = conversation.collection
            client = chromadb.HttpClient(host="localhost", port=8002)

            # 执行向量检索
            if collection_name:
                try:
                    collection = client.get_collection(name=collection_name)
                    user_input = conversation.messages[-1].content
                    query_result = collection.query(
                        query_texts=[user_input],
                        n_results=5  # 获取前5个相关结果
                    )
                    print("retrieval succeeded")
                    documents = query_result.get('documents', [[]])[0]
                    context = "\n".join(documents)

                    # 添加上下文到对话
                    messages = conversation.messages.copy()
                    messages.append(Message(
                        role="system",
                        content=f"相关文献上下文：{context}"
                    ))
                except Exception as e:
                    print(f"ChromaDB查询失败: {str(e)}")
                    messages = conversation.messages
            else:
                messages = conversation.messages

            # 调用模型服务
            with requests.post(f'{URL}/chat/completions', json={
                'model': MODEL,
                'stream': True,
                'messages': [m.dict() for m in messages],
            }, stream=True, timeout=60) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    line = line.decode('utf-8').strip()
                    if line == '':
                        continue
                    if line.startswith('data: '):
                        line = line[len('data: '):]
                        if line == '[DONE]':
                            yield 'data: [DONE]\n\n'
                            break
                        else:
                            yield f'data: {line}\n\n'
                    else:
                        yield f'data: {line}\n\n'

        return StreamingResponse(generator(), media_type="text/event-stream")

    except Exception as e:
        logging.error(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/", response_model=schemas.ConversationResponse)
async def chat(conversation: schemas.Conversation):
    resp = requests.post(f'{URL}/chat/completions', json={
        'model': MODEL,
        'stream': False,
        'messages': [m.model_dump() for m in conversation.messages],
    }, stream=False, timeout=60)
    return resp.json()

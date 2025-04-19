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

# 支持选定搜索范围
@app.post("/chat/stream/")
async def chat_stream(conversation: Conversation):
    try:
        # 打印接收到的数据用于调试
        print("Received conversation:", conversation.dict())
        def generator():
            with requests.post(f'{URL}/chat/completions', json={
                'model': MODEL,
                'stream': True,
                'messages': [m.dict() for m in conversation.messages],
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

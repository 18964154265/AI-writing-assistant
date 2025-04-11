from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import schemas
import requests


app = FastAPI()


URL = 'http://10.176.64.152:11434/v1'
MODEL = 'qwen2.5:7b'



import logging

logging.basicConfig(level=logging.INFO)

@app.post("/chat/stream/")
async def chat_stream(conversation: schemas.Conversation):
    try:
        def generator():
            with requests.post(f'{URL}/chat/completions', json={
                'model': MODEL,
                'stream': True,
                'messages': [m.model_dump() for m in conversation.messages],
            }, stream=True, timeout=60) as resp:
                logging.info(f"Response Status Code: {resp.status_code}")
                if resp.status_code != 200:
                    logging.error(f"Failed to call model server. Status code: {resp.status_code}")
                    raise ValueError(f"Error from model server: {resp.status_code}")
                for raw_line in resp.iter_lines():
                    line = raw_line.decode('utf-8').strip()
                    logging.debug(f"Raw line: {line}")
                    if line == '':
                        continue
                    if line.startswith('data: '):
                        line = line[len('data: '):]
                        if line == '[DONE]':
                            yield raw_line + b'\n'
                            break
                        else:
                            yield raw_line + b'\n'
                    else:
                        yield raw_line + b'\n'

        return StreamingResponse(generator(), media_type="text/event-stream")

    except Exception as e:
        logging.error(f"Error: {e}")
        return {"detail": str(e)}


@app.post("/chat/", response_model=schemas.ConversationResponse)
async def chat(conversation: schemas.Conversation):
    resp = requests.post(f'{URL}/chat/completions', json={
        'model': MODEL,
        'stream': False,
        'messages': [m.model_dump() for m in conversation.messages],
    }, stream=False, timeout=60)
    return resp.json()

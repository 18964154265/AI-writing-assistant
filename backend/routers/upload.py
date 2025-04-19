from fastapi import UploadFile, File, Form, HTTPException
from chroma_client import get_current_collection
import uuid
import fitz  # PyMuPDF
from typing import List
import traceback
from fastapi import APIRouter
import chromadb
import chromadb.utils.embedding_functions as embedding_functions

router = APIRouter()

EMBEDDING_URL = "http://10.176.64.152:11435/v1/embeddings"
MODEL = "bge-m3"

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key="API_KEY_IS_NOT_NEEDED",
    api_base="http://10.176.64.152:11435/v1",
    model_name="bge-m3"
)

# 提取 PDF 文本
def extract_text_from_pdf(file: UploadFile) -> str:
    try:
        doc = fitz.open(stream=file.file.read(), filetype="pdf")
        text = "\n".join([page.get_text() for page in doc])
        print('提取成功')
        return text.strip()
    except Exception as e:
        raise RuntimeError(f"PDF 提取失败: {e}")

# 简单分段
def split_text(text: str, max_chunk_size: int = 500) -> List[str]:
    segments = []
    current = ""
    for line in text.split("\n"):
        if len(current) + len(line) > max_chunk_size:
            if current:
                segments.append(current.strip())
            current = line
        else:
            current += " " + line
    if current:
        segments.append(current.strip())
    print('分段成功')
    return [seg for seg in segments if seg.strip()]

@router.post("/upload")
async def upload_and_store(
    file: UploadFile = File(...),
):
    try:
        current = get_current_collection()
        if not current:
            raise HTTPException(status_code=400, detail="未设置当前集合")

        client = chromadb.HttpClient(host="localhost", port=8002)
        collection = client.get_collection(name=current,embedding_function=openai_ef)

        text = extract_text_from_pdf(file)
        segments = split_text(text)
        ids = [f"{uuid.uuid4().hex}_{i}" for i in range(len(segments))]

        collection.add(
            ids=ids,
            documents=segments,
            metadatas=[{"source": file.filename}] * len(segments)
        )

        return {
            "message": f"成功嵌入 {len(ids)} 个段落",
            "segments": len(ids)
        }

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
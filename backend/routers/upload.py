import fitz  # PyMuPDF
import requests
from fastapi import APIRouter, UploadFile, File, HTTPException
import traceback
from typing import List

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
        return text.strip()
    except Exception as e:
        raise RuntimeError(f"PDF 提取失败: {e}")

# 文本切分（简单按段落或句子）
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
    return [seg for seg in segments if seg.strip()]  # 去空段

# 向量嵌入请求
def get_embeddings(chunks: List[str]) -> List[List[float]]:
    try:
        response = requests.post(EMBEDDING_URL, json={
            "model": MODEL,
            "input": chunks
        }, timeout=15)
        response.raise_for_status()
        data = response.json().get("data", [])
        return [d["embedding"] for d in data]
    except Exception as e:
        raise RuntimeError(f"嵌入失败: {e}")

# 嵌入写入 Chroma
# 示例：你可以在这里调用你的 Chroma SDK 或自定义接口
def store_to_chroma(embeddings: List[List[float]], metadatas: List[dict]):
    print("[模拟] 写入 Chroma，数量：", len(embeddings))
    client = chromadb.HttpClient(host="localhost", port=8002)
    collection = client.get_or_create_collection("essays", embedding_function=openai_ef)

    collection.add(
        documents=[metadata_item["content"] for metadata_item in metadatas],
        embeddings=embeddings,
        metadatas=metadatas,
        ids=[f"{metadata_item['paragraph_index']}_{metadata_item['segment_index']}" for metadata_item in metadatas]
    )


@router.post("/upload")
async def upload_and_process(file: UploadFile = File(...)):
    try:
        text = extract_text_from_pdf(file)
        print("PDF 文本提取完成，字符数：", len(text))

        chunks = split_text(text)
        print("切分后段落数：", len(chunks))

        embeddings = get_embeddings(chunks)
        print("嵌入获取成功，向量数：", len(embeddings))

        metadatas = [{"content": chunk, "paragraph_index": i // 10, "segment_index": i} for i, chunk in enumerate(chunks)]
        store_to_chroma(embeddings, metadatas)

        return {"message": "上传处理成功", "segments": len(chunks)}

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

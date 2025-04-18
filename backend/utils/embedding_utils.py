import requests
from typing import List,Tuple

EMBEDDING_URL = "http://10.176.64.152:11435/v1/embeddings"
MODEL = "bge-m3"
MAX_TOKENS = 512  # 假设每个段落的最大 token 长度

def embed_text(text: str) -> Tuple[List[List[float]], List[dict]]:
    paragraphs = text.split("\n")
    segments = []
    metadata = []

    for i, para in enumerate(paragraphs):
        para_segments = segment_text(para)
        for j, seg in enumerate(para_segments):
            segments.append(seg)
            metadata.append({
                "paragraph_index": i,
                "segment_index": j,
                "content": seg
            })

    embeddings = get_embeddings(segments)
    return embeddings, metadata



def segment_text(text: str) -> List[str]:
    """
    对过长的段落进行切分，每个段落最多包含 MAX_TOKENS 个 token。
    """
    # 按长度切分（这里简单按字符数切分，实际可以根据具体模型的 token 切分）
    segments = []
    while len(text) > MAX_TOKENS:
        segment = text[:MAX_TOKENS]
        segments.append(segment)
        text = text[MAX_TOKENS:]
    if text:
        segments.append(text)  # 剩余部分
    return segments


def get_embeddings(text_list: List[str]) -> List[List[float]]:
    response = requests.post(EMBEDDING_URL, json={
        "model": MODEL,
        "input": text_list
    })
    response.raise_for_status()
    return [d["embedding"] for d in response.json()["data"]]


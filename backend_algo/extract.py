import os
from typing import List
from PyPDF2 import PdfReader
import re

def split_text(text: str, max_length: int = 3000) -> List[str]:
    """
    将长文本按句子拆分，并确保每段长度不超过 max_length。
    """
    # 按句子分割
    sentences = re.split(r'(?<=[。！？.!?])\s*', text)
    chunks = []
    current_chunk = ''
    for sentence in sentences:
        if len(current_chunk) + len(sentence) <= max_length:
            current_chunk += sentence
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

def extract_pdf(folder_path: str) -> List[List[str]]:
    """
    提取指定文件夹下所有PDF文件的文本内容，按段切分，返回二维数组sentences。
    """
    sentences = []
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)
            try:
                reader = PdfReader(file_path)
                full_text = ''
                for page in reader.pages:
                    full_text += page.extract_text() or ''
                chunks = split_text(full_text)
                sentences.append(chunks)
            except Exception as e:
                print(f"读取文件出错: {filename}, 错误信息: {e}")
                sentences.append([])  # 保证二维数组格式一致
    return sentences

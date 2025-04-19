from typing import List
import uuid
import fitz  # PyMuPDF
from fastapi import UploadFile
import chromadb
import traceback

# 模块级全局变量：用于存储当前选中的 collection 名称（适用于单用户环境）
current_collection_name = None

# 设置当前 collection
def set_current_collection(name: str):
    global current_collection_name
    current_collection_name = name

# 获取当前 collection
def get_current_collection():
    return current_collection_name


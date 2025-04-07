from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from downloader import download_paper
from pdf_processor import extract_text_from_pdf
from embeddings import get_embedding
from database import insert_paper_to_db

router = APIRouter()

class PaperUploadRequest(BaseModel):
    url: str
    title: str

@router.post("/upload_paper/")
async def upload_paper(req: PaperUploadRequest):
    try:
        pdf_path = download_paper(req.url, f"{req.title}.pdf")
        if not pdf_path:
            raise HTTPException(status_code=400, detail="论文下载失败")

        text = extract_text_from_pdf(pdf_path)
        vector = get_embedding(text)
        insert_paper_to_db(req.title, text, vector)

        return {"message": "论文上传成功！"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"内部错误: {str(e)}")

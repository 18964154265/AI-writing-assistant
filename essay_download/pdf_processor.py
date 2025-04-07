import fitz  # PyMuPDF

def extract_text_from_pdf(pdf_path: str):
    doc = fitz.open(pdf_path)
    text = "\n".join([page.get_text() for page in doc])
    return text

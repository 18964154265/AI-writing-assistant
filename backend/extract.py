import fitz
import re

def extract_pdf_sections(pdf_path: str):
    # 打开 PDF 文件
    doc = fitz.open(pdf_path)

    # 拼接所有页面的文本
    full_text = ""
    for page in doc:
        full_text += page.get_text()

    # 正则初步清洗，处理换行与多余空格
    cleaned_text = re.sub(r'\n+', '\n', full_text).strip()

    # 提取标题：通常位于开头一行，短且大写可能性大
    lines = cleaned_text.split("\n")
    title = lines[0].strip()

    # 提取摘要
    abstract = ""
    abstract_match = re.search(r'(Abstract|ABSTRACT)[\s\n]*([\s\S]+?)(\n\s*\d+\.|\n\s*Introduction|\n\s*1\s)', cleaned_text, re.IGNORECASE)
    if abstract_match:
        abstract = abstract_match.group(2).strip()

    # 提取正文小标题：通常是“1. 引言”、“2. 方法”、“3.”等格式
    section_headers = re.findall(r'\n\s*(\d{1,2}\.?(\d{0,2})?\s+[A-Z]?[^\n]{3,100})', cleaned_text)
    content_headers = "\n".join([h[0].strip() for h in section_headers])

    # 提取参考文献：以 References 或 Bibliography 开头，直到文末
    reference = ""
    ref_match = re.search(r'(References|BIBLIOGRAPHY)[\s\n]*([\s\S]+)', cleaned_text, re.IGNORECASE)
    if ref_match:
        reference = ref_match.group(2).strip()

    return title, abstract, content_headers, reference


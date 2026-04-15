from io import BytesIO
from typing import Dict, List

import docx
import fitz
import pdfplumber


COMMON_SKILLS = {
    "python",
    "java",
    "javascript",
    "typescript",
    "react",
    "fastapi",
    "sql",
    "postgresql",
    "aws",
    "docker",
    "kubernetes",
    "machine learning",
    "nlp",
}


def _extract_text_from_pdf(file_bytes: bytes) -> str:
    with pdfplumber.open(BytesIO(file_bytes)) as pdf:
        text = "\n".join([page.extract_text() or "" for page in pdf.pages])
    if text.strip():
        return text
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    return "\n".join(page.get_text() for page in doc)


def _extract_text_from_docx(file_bytes: bytes) -> str:
    doc = docx.Document(BytesIO(file_bytes))
    return "\n".join(p.text for p in doc.paragraphs)


def parse_resume(file_name: str, file_bytes: bytes) -> Dict[str, object]:
    lower = file_name.lower()
    text = ""
    if lower.endswith(".pdf"):
        text = _extract_text_from_pdf(file_bytes)
    elif lower.endswith(".docx"):
        text = _extract_text_from_docx(file_bytes)
    else:
        text = file_bytes.decode("utf-8", errors="ignore")

    text_l = text.lower()
    skills = [s for s in COMMON_SKILLS if s in text_l]

    education = "Bachelor's"
    if "master" in text_l:
        education = "Master's"
    if "phd" in text_l or "doctorate" in text_l:
        education = "PhD"

    exp_years = 0.0
    for token in text_l.replace("+", " ").split():
        if token.replace(".", "", 1).isdigit():
            num = float(token)
            if 0 < num <= 40:
                exp_years = max(exp_years, num)

    return {
        "raw_text": text[:25000],
        "skills": skills,
        "education": education,
        "years_experience": exp_years,
    }

# core/pdf.py
"""PDF에서 글자를 뽑는다. 메모리에서만 처리한다."""
import pdfplumber


class PdfError(Exception):
    """글자를 읽을 수 없는 파일. 원인에는 원문이 섞일 수 있어 담지 않는다."""


def extract_text(file) -> str:
    try:
        with pdfplumber.open(file) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        raise PdfError from None
    if not text.strip():
        raise PdfError
    return text

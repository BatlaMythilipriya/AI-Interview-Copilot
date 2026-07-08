from io import BytesIO

from pypdf import PdfReader


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Read a PDF file and return all page text as one string."""
    pdf_reader = PdfReader(BytesIO(pdf_bytes))

    page_texts = []
    for page in pdf_reader.pages:
        text = page.extract_text() or ""
        cleaned = text.strip()
        if cleaned:
            page_texts.append(cleaned)

    return "\n".join(page_texts)

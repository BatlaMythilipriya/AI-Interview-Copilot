def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    Split resume text into overlapping chunks.

    Why chunk?
    - LLMs have token limits
    - Smaller chunks improve retrieval precision
    - Overlap helps avoid cutting sentences in half
    """
    if not text.strip():
        return []

    chunks: list[str] = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap

    return chunks

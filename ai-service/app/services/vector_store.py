from pathlib import Path

import chromadb

from app.services.embeddings_service import embed_query, embed_texts

CHROMA_PATH = Path(__file__).resolve().parents[2] / "chroma_db"
COLLECTION_NAME = "resume_chunks"

_client = None


def get_chroma_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        CHROMA_PATH.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    return _client


def get_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(name=COLLECTION_NAME)


def store_resume_chunks(session_id: str, chunks: list[str]) -> None:
    """Store resume chunks with embeddings in ChromaDB."""
    if not chunks:
        return

    collection = get_collection()
    embeddings = embed_texts(chunks)

    ids = [f"{session_id}_{index}" for index in range(len(chunks))]
    metadatas = [
        {"session_id": session_id, "chunk_index": index}
        for index in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def retrieve_relevant_chunks(
    session_id: str,
    query_text: str,
    top_k: int = 3,
) -> list[str]:
    """Find the most relevant resume chunks for a given query."""
    collection = get_collection()
    query_embedding = embed_query(query_text)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"session_id": session_id},
    )

    documents = results.get("documents") or [[]]
    return documents[0]

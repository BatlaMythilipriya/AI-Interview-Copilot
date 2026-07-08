from app.services.vector_store import retrieve_relevant_chunks


def retrieve_resume_context(
    session_id: str,
    job_description: str,
    top_k: int = 3,
) -> list[str]:
    """
    RAG retrieval step:
    use the job description as the search query to find
    the most relevant resume chunks for this interview.
    """
    return retrieve_relevant_chunks(
        session_id=session_id,
        query_text=job_description,
        top_k=top_k,
    )

import json

import os

from fastapi import HTTPException
from openai import OpenAI

_client: OpenAI | None = None


def get_openai_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise HTTPException(
                status_code=500,
                detail="OPENAI_API_KEY is not set in the environment.",
            )
        _client = OpenAI(api_key=api_key)
    return _client


def generate_interview_question(
    retrieved_chunks: list[str],
    job_description: str,
) -> str:
    """Generate one interview question using retrieved resume context."""
    context = "\n\n".join(retrieved_chunks)

    prompt = f"""You are a senior software engineer conducting a technical interview.

Generate one interview question based on the resume and job description below.
Do not ask questions unrelated to the retrieved resume context.

Retrieved Resume Context:
{context}

Job Description:
{job_description}

Return only the interview question, nothing else."""

    client = get_openai_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()


def evaluate_interview_answer(
    question: str,
    answer: str,
    retrieved_chunks: list[str] | None = None,
) -> dict:
    """Evaluate a candidate answer and return structured feedback."""
    context_block = ""
    if retrieved_chunks:
        context_block = (
            "\n\nResume Context Used for This Question:\n"
            + "\n".join(retrieved_chunks)
        )

    prompt = f"""You are an expert technical interviewer evaluating a mock interview answer.

Interview Question:
{question}

Candidate Answer:
{answer}
{context_block}

Evaluate the answer fairly. Consider technical accuracy, depth, and communication clarity.

Respond with ONLY valid JSON in this exact format:
{{
  "score": <integer 0-100 overall score>,
  "technicalScore": <integer 0-100>,
  "communicationScore": <integer 0-100>,
  "technicalFeedback": "<detailed technical evaluation>",
  "communicationFeedback": "<evaluation of clarity, structure, and confidence>",
  "improvementSuggestions": ["<actionable suggestion 1>", "<actionable suggestion 2>"],
  "topicsToRevise": ["<topic 1>", "<topic 2>"]
}}"""

    client = get_openai_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"},
    )

    return json.loads(response.choices[0].message.content)

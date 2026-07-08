import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.services.chunker import chunk_text
from app.services.openai_service import generate_interview_question, evaluate_interview_answer
from app.services.pdf_extractor import extract_text_from_pdf
from app.services.rag_service import retrieve_resume_context
from app.services.vector_store import store_resume_chunks

load_dotenv()

app = FastAPI(title="AI Interview Copilot - AI Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateQuestionRequest(BaseModel):
    sessionId: str
    jobDescription: str


class EvaluateAnswerRequest(BaseModel):
    question: str
    answer: str
    retrievedChunks: list[str] = []


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/process-resume")
async def process_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(..., alias="job_description"),
):
    if resume.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF resumes are supported.")

    try:
        contents = await resume.read()
        full_text = extract_text_from_pdf(contents)

        if not full_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from the PDF. Try a text-based resume.",
            )

        session_id = str(uuid.uuid4())
        chunks = chunk_text(full_text)
        store_resume_chunks(session_id, chunks)

        preview = full_text[:800]
        if len(full_text) > 800:
            preview += "..."

        message = (
            "Resume processed and stored in vector database. "
            f"Created {len(chunks)} chunks. "
            f"Job description length: {len(job_description)} characters."
        )

        return {
            "message": message,
            "resumeTextPreview": preview,
            "sessionId": session_id,
            "chunkCount": len(chunks),
        }
    finally:
        await resume.close()


@app.post("/generate-question")
async def generate_question(request: GenerateQuestionRequest):
    if not request.sessionId.strip():
        raise HTTPException(status_code=400, detail="sessionId is required.")

    if not request.jobDescription.strip():
        raise HTTPException(status_code=400, detail="jobDescription is required.")

    retrieved_chunks = retrieve_resume_context(
        session_id=request.sessionId,
        job_description=request.jobDescription,
        top_k=3,
    )

    if not retrieved_chunks:
        raise HTTPException(
            status_code=404,
            detail="No resume chunks found for this session. Upload the resume again.",
        )

    question = generate_interview_question(
        retrieved_chunks=retrieved_chunks,
        job_description=request.jobDescription,
    )

    return {
        "question": question,
        "retrievedChunks": retrieved_chunks,
    }


@app.post("/evaluate-answer")
async def evaluate_answer(request: EvaluateAnswerRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="question is required.")

    if not request.answer.strip():
        raise HTTPException(status_code=400, detail="answer is required.")

    evaluation = evaluate_interview_answer(
        question=request.question,
        answer=request.answer,
        retrieved_chunks=request.retrievedChunks,
    )

    return {
        "score": evaluation.get("score", 0),
        "technicalScore": evaluation.get("technicalScore", 0),
        "communicationScore": evaluation.get("communicationScore", 0),
        "technicalFeedback": evaluation.get("technicalFeedback", ""),
        "communicationFeedback": evaluation.get("communicationFeedback", ""),
        "improvementSuggestions": evaluation.get("improvementSuggestions", []),
        "topicsToRevise": evaluation.get("topicsToRevise", []),
    }

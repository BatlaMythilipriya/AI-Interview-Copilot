import { useState } from "react";
import "./App.css";

function App() {
  const [screen, setScreen] = useState("home");
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [sessionId, setSessionId] = useState("");
  const [status, setStatus] = useState("");
  const [preview, setPreview] = useState("");
  const [chunkCount, setChunkCount] = useState(0);
  const [question, setQuestion] = useState("");
  const [retrievedChunks, setRetrievedChunks] = useState([]);
  const [answer, setAnswer] = useState("");
  const [isEvaluating, setIsEvaluating] = useState(false);
  const [evaluation, setEvaluation] = useState(null);

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];
    setResumeFile(file || null);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setStatus("");
    setPreview("");
    setQuestion("");
    setRetrievedChunks([]);
    setAnswer("");
    setEvaluation(null);

    if (!resumeFile) {
      setStatus("Please upload a resume PDF.");
      return;
    }

    if (!jobDescription.trim()) {
      setStatus("Please paste the job description.");
      return;
    }

    try {
      const formData = new FormData();
      formData.append("resume", resumeFile);
      formData.append("jobDescription", jobDescription);

      setStatus("Uploading resume, chunking text, and storing embeddings...");

      const uploadResponse = await fetch("http://localhost:8080/uploadResume", {
        method: "POST",
        body: formData,
      });

      if (!uploadResponse.ok) {
        const text = await uploadResponse.text();
        throw new Error(text || "Failed to process resume.");
      }

      const uploadData = await uploadResponse.json();
      setSessionId(uploadData.sessionId || "");
      setPreview(uploadData.resumeTextPreview || "");
      setChunkCount(uploadData.chunkCount || 0);
      setStatus("Resume stored. Generating your first interview question...");

      const questionResponse = await fetch("http://localhost:8080/generateQuestions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sessionId: uploadData.sessionId,
          jobDescription,
        }),
      });

      if (!questionResponse.ok) {
        const text = await questionResponse.text();
        throw new Error(text || "Failed to generate question.");
      }

      const questionData = await questionResponse.json();
      setQuestion(questionData.question || "");
      setRetrievedChunks(questionData.retrievedChunks || []);
      setStatus("Answer the question below when you're ready.");
      setScreen("interview");
    } catch (error) {
      setStatus(error.message || "Something went wrong.");
    }
  };

  const handleAnswerSubmit = async (event) => {
    event.preventDefault();

    if (!answer.trim()) {
      setStatus("Please type your answer before submitting.");
      return;
    }

    try {
      setIsEvaluating(true);
      setStatus("Evaluating your answer with AI...");

      const response = await fetch("http://localhost:8080/evaluateAnswer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          answer,
          retrievedChunks,
        }),
      });

      if (!response.ok) {
        const text = await response.text();
        throw new Error(text || "Failed to evaluate answer.");
      }

      const data = await response.json();
      setEvaluation(data);
      setStatus("");
      setScreen("feedback");
    } catch (error) {
      setStatus(error.message || "Something went wrong.");
    } finally {
      setIsEvaluating(false);
    }
  };

  const resetInterview = () => {
    setScreen("home");
    setSessionId("");
    setStatus("");
    setPreview("");
    setChunkCount(0);
    setQuestion("");
    setRetrievedChunks([]);
    setAnswer("");
    setEvaluation(null);
    setIsEvaluating(false);
  };

  if (screen === "feedback" && evaluation) {
    return (
      <div className="page">
        <div className="container">
          <h1>Interview Feedback</h1>
          <p className="subtitle">Your answer has been evaluated by the AI interviewer.</p>

          <div className="card">
            <div className="score-grid">
              <div className="score-card overall">
                <span className="score-label">Overall Score</span>
                <span className="score-value">{evaluation.score}</span>
              </div>
              <div className="score-card">
                <span className="score-label">Technical</span>
                <span className="score-value">{evaluation.technicalScore}</span>
              </div>
              <div className="score-card">
                <span className="score-label">Communication</span>
                <span className="score-value">{evaluation.communicationScore}</span>
              </div>
            </div>

            <div className="feedback-section">
              <h2>Question</h2>
              <p>{question}</p>
            </div>

            <div className="feedback-section">
              <h2>Your Answer</h2>
              <p>{answer}</p>
            </div>

            <div className="feedback-section">
              <h2>Technical Feedback</h2>
              <p>{evaluation.technicalFeedback}</p>
            </div>

            <div className="feedback-section">
              <h2>Communication Feedback</h2>
              <p>{evaluation.communicationFeedback}</p>
            </div>

            <div className="feedback-section">
              <h2>Areas to Improve</h2>
              <ul>
                {(evaluation.improvementSuggestions || []).map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </div>

            <div className="feedback-section final-report">
              <h2>Final Report</h2>
              <p className="rag-note">Summary based on your mock interview performance.</p>
              <div className="report-row">
                <strong>Overall Score:</strong> {evaluation.score} / 100
              </div>
              <div className="report-row">
                <strong>Technical Score:</strong> {evaluation.technicalScore} / 100
              </div>
              <div className="report-row">
                <strong>Communication Score:</strong> {evaluation.communicationScore} / 100
              </div>
              <div className="report-row">
                <strong>Topics to Revise:</strong>
              </div>
              <ul>
                {(evaluation.topicsToRevise || []).map((topic, index) => (
                  <li key={index}>{topic}</li>
                ))}
              </ul>
            </div>

            <button type="button" className="secondary-button" onClick={resetInterview}>
              Start New Interview
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (screen === "interview") {
    return (
      <div className="page">
        <div className="container">
          <h1>Mock Interview</h1>
          <p className="subtitle">
            Session: {sessionId.slice(0, 8)}... | {chunkCount} resume chunks indexed
          </p>

          <div className="card">
            <div className="question-box">
              <span className="label">Question 1</span>
              <p className="question-text">{question}</p>
            </div>

            <form onSubmit={handleAnswerSubmit}>
              <label htmlFor="answer">Your Answer</label>
              <textarea
                id="answer"
                rows={6}
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="Type your answer here..."
                disabled={isEvaluating}
              />
              <button type="submit" disabled={isEvaluating}>
                {isEvaluating ? "Evaluating..." : "Submit Answer"}
              </button>
            </form>

            {status && (
              <div className="status">
                <strong>Status:</strong> {status}
              </div>
            )}

            <div className="preview">
              <h2>Retrieved Resume Context (RAG)</h2>
              <p className="rag-note">
                These are the top resume chunks selected by semantic search — not the full resume.
              </p>
              {retrievedChunks.map((chunk, index) => (
                <div key={index} className="chunk-card">
                  <strong>Chunk {index + 1}</strong>
                  <p>{chunk}</p>
                </div>
              ))}
            </div>

            <button type="button" className="secondary-button" onClick={resetInterview}>
              Start Over
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="container">
        <h1>AI Interview Copilot</h1>
        <p className="subtitle">
          Upload your resume, paste a job description, and let RAG generate a tailored interview question.
        </p>

        <div className="card">
          <form onSubmit={handleSubmit}>
            <label htmlFor="resume">Upload Resume (PDF)</label>
            <input
              id="resume"
              type="file"
              accept="application/pdf"
              onChange={handleFileChange}
            />

            <label htmlFor="jobDescription">Paste Job Description</label>
            <textarea
              id="jobDescription"
              rows={8}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the role responsibilities, required skills, and company details here..."
            />

            <button type="submit">Start Interview</button>
          </form>

          {status && (
            <div className="status">
              <strong>Status:</strong> {status}
            </div>
          )}

          {preview && (
            <div className="preview">
              <h2>Resume Text Preview</h2>
              <p>{preview}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;

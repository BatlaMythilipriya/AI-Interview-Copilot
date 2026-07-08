package com.interview.backend.dto;

public class ResumeProcessResponse {

    private String message;
    private String resumeTextPreview;
    private String sessionId;
    private int chunkCount;

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public String getResumeTextPreview() {
        return resumeTextPreview;
    }

    public void setResumeTextPreview(String resumeTextPreview) {
        this.resumeTextPreview = resumeTextPreview;
    }

    public String getSessionId() {
        return sessionId;
    }

    public void setSessionId(String sessionId) {
        this.sessionId = sessionId;
    }

    public int getChunkCount() {
        return chunkCount;
    }

    public void setChunkCount(int chunkCount) {
        this.chunkCount = chunkCount;
    }
}


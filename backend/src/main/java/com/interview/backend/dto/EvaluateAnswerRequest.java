package com.interview.backend.dto;

import java.util.List;

public class EvaluateAnswerRequest {

    private String question;
    private String answer;
    private List<String> retrievedChunks;

    public String getQuestion() {
        return question;
    }

    public void setQuestion(String question) {
        this.question = question;
    }

    public String getAnswer() {
        return answer;
    }

    public void setAnswer(String answer) {
        this.answer = answer;
    }

    public List<String> getRetrievedChunks() {
        return retrievedChunks;
    }

    public void setRetrievedChunks(List<String> retrievedChunks) {
        this.retrievedChunks = retrievedChunks;
    }
}

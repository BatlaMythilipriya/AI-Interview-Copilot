package com.interview.backend.dto;

import java.util.List;

public class GenerateQuestionResponse {

    private String question;
    private List<String> retrievedChunks;

    public String getQuestion() {
        return question;
    }

    public void setQuestion(String question) {
        this.question = question;
    }

    public List<String> getRetrievedChunks() {
        return retrievedChunks;
    }

    public void setRetrievedChunks(List<String> retrievedChunks) {
        this.retrievedChunks = retrievedChunks;
    }
}

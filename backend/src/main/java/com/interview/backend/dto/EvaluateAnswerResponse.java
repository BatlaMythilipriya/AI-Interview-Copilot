package com.interview.backend.dto;

import java.util.List;

public class EvaluateAnswerResponse {

    private int score;
    private int technicalScore;
    private int communicationScore;
    private String technicalFeedback;
    private String communicationFeedback;
    private List<String> improvementSuggestions;
    private List<String> topicsToRevise;

    public int getScore() {
        return score;
    }

    public void setScore(int score) {
        this.score = score;
    }

    public int getTechnicalScore() {
        return technicalScore;
    }

    public void setTechnicalScore(int technicalScore) {
        this.technicalScore = technicalScore;
    }

    public int getCommunicationScore() {
        return communicationScore;
    }

    public void setCommunicationScore(int communicationScore) {
        this.communicationScore = communicationScore;
    }

    public String getTechnicalFeedback() {
        return technicalFeedback;
    }

    public void setTechnicalFeedback(String technicalFeedback) {
        this.technicalFeedback = technicalFeedback;
    }

    public String getCommunicationFeedback() {
        return communicationFeedback;
    }

    public void setCommunicationFeedback(String communicationFeedback) {
        this.communicationFeedback = communicationFeedback;
    }

    public List<String> getImprovementSuggestions() {
        return improvementSuggestions;
    }

    public void setImprovementSuggestions(List<String> improvementSuggestions) {
        this.improvementSuggestions = improvementSuggestions;
    }

    public List<String> getTopicsToRevise() {
        return topicsToRevise;
    }

    public void setTopicsToRevise(List<String> topicsToRevise) {
        this.topicsToRevise = topicsToRevise;
    }
}

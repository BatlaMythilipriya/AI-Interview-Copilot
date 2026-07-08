package com.interview.backend.controller;

import com.interview.backend.dto.EvaluateAnswerRequest;
import com.interview.backend.dto.EvaluateAnswerResponse;
import com.interview.backend.dto.GenerateQuestionRequest;
import com.interview.backend.dto.GenerateQuestionResponse;
import com.interview.backend.dto.ResumeProcessResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping
@CrossOrigin(origins = "http://localhost:5173")
public class InterviewController {

    private final RestTemplate restTemplate;

    private static final String AI_SERVICE_BASE_URL = "http://localhost:8000";

    @Autowired
    public InterviewController(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    @PostMapping(path = "/uploadResume", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<ResumeProcessResponse> uploadResume(
            @RequestParam("resume") MultipartFile resume,
            @RequestParam("jobDescription") String jobDescription
    ) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("resume", resume.getResource());
            body.add("job_description", jobDescription);

            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

            ResponseEntity<ResumeProcessResponse> response = restTemplate.exchange(
                    AI_SERVICE_BASE_URL + "/process-resume",
                    HttpMethod.POST,
                    requestEntity,
                    ResumeProcessResponse.class
            );

            return ResponseEntity.status(response.getStatusCode()).body(response.getBody());
        } catch (Exception e) {
            ResumeProcessResponse error = new ResumeProcessResponse();
            error.setMessage("Failed to contact AI service: " + e.getMessage());
            error.setResumeTextPreview("");
            return ResponseEntity.status(502).body(error);
        }
    }

    @PostMapping(path = "/generateQuestions", consumes = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<GenerateQuestionResponse> generateQuestions(
            @RequestBody GenerateQuestionRequest request
    ) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<GenerateQuestionRequest> requestEntity = new HttpEntity<>(request, headers);

            ResponseEntity<GenerateQuestionResponse> response = restTemplate.exchange(
                    AI_SERVICE_BASE_URL + "/generate-question",
                    HttpMethod.POST,
                    requestEntity,
                    GenerateQuestionResponse.class
            );

            return ResponseEntity.status(response.getStatusCode()).body(response.getBody());
        } catch (Exception e) {
            GenerateQuestionResponse error = new GenerateQuestionResponse();
            error.setQuestion("Failed to contact AI service: " + e.getMessage());
            error.setRetrievedChunks(java.util.List.of());
            return ResponseEntity.status(502).body(error);
        }
    }

    @PostMapping(path = "/evaluateAnswer", consumes = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<EvaluateAnswerResponse> evaluateAnswer(
            @RequestBody EvaluateAnswerRequest request
    ) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<EvaluateAnswerRequest> requestEntity = new HttpEntity<>(request, headers);

            ResponseEntity<EvaluateAnswerResponse> response = restTemplate.exchange(
                    AI_SERVICE_BASE_URL + "/evaluate-answer",
                    HttpMethod.POST,
                    requestEntity,
                    EvaluateAnswerResponse.class
            );

            return ResponseEntity.status(response.getStatusCode()).body(response.getBody());
        } catch (Exception e) {
            EvaluateAnswerResponse error = new EvaluateAnswerResponse();
            error.setScore(0);
            error.setTechnicalScore(0);
            error.setCommunicationScore(0);
            error.setTechnicalFeedback("Failed to contact AI service: " + e.getMessage());
            error.setCommunicationFeedback("");
            error.setImprovementSuggestions(java.util.List.of());
            error.setTopicsToRevise(java.util.List.of());
            return ResponseEntity.status(502).body(error);
        }
    }
}


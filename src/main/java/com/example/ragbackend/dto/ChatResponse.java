package com.example.ragbackend.dto;

import lombok.Data;

/**
 * Response DTO for chat endpoint
 */
@Data
public class ChatResponse {
    
    /**
     * The generated response content
     */
    private String content;
    
    /**
     * Number of context chunks used
     */
    private int contextChunks;
    
    /**
     * Total tokens used (if available)
     */
    private Integer totalTokens;
    
    /**
     * Processing time in milliseconds
     */
    private long processingTimeMs;
    
    /**
     * Whether the response was generated successfully
     */
    private boolean success;
    
    /**
     * Error message if any
     */
    private String errorMessage;
}
package com.example.ragbackend.dto;

import lombok.Data;

import jakarta.validation.constraints.NotBlank;
import java.util.List;

/**
 * Request DTO for chat endpoint
 */
@Data
public class ChatRequest {
    
    /**
     * The user's prompt/question
     */
    @NotBlank(message = "Prompt cannot be blank")
    private String prompt;
    
    /**
     * Optional conversation history
     */
    private List<ConversationMessage> history;
    
    /**
     * Optional maximum number of context chunks to retrieve
     */
    private Integer topK;
    
    /**
     * Optional similarity threshold override
     */
    private Double similarityThreshold;
    
    /**
     * Conversation message for history
     */
    @Data
    public static class ConversationMessage {
        /**
         * Message role (user/assistant/system)
         */
        private String role;
        
        /**
         * Message content
         */
        private String content;
    }
}
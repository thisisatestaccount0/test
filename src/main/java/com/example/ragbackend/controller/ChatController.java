package com.example.ragbackend.controller;

import com.example.ragbackend.dto.ChatRequest;
import com.example.ragbackend.dto.ChatResponse;
import com.example.ragbackend.service.RagService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.io.IOException;
import java.time.Duration;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeoutException;

/**
 * REST Controller for chat functionality with RAG
 */
@Slf4j
@RestController
@RequestMapping("/api/chat")
@RequiredArgsConstructor
@CrossOrigin(origins = "*")
public class ChatController {
    
    private final RagService ragService;
    private final ExecutorService executorService = Executors.newCachedThreadPool();
    
    /**
     * Standard chat endpoint
     */
    @PostMapping
    public ResponseEntity<ChatResponse> chat(@Valid @RequestBody ChatRequest request) {
        long startTime = System.currentTimeMillis();
        
        try {
            log.info("Received chat request: {}", request.getPrompt().substring(0, Math.min(100, request.getPrompt().length())));
            
            String response = ragService.processChat(request);
            
            ChatResponse chatResponse = new ChatResponse();
            chatResponse.setContent(response);
            chatResponse.setSuccess(true);
            chatResponse.setProcessingTimeMs(System.currentTimeMillis() - startTime);
            
            log.info("Chat request completed successfully in {}ms", chatResponse.getProcessingTimeMs());
            
            return ResponseEntity.ok(chatResponse);
            
        } catch (Exception e) {
            long processingTime = System.currentTimeMillis() - startTime;
            log.error("Chat request failed in {}ms", processingTime, e);
            
            ChatResponse errorResponse = new ChatResponse();
            errorResponse.setSuccess(false);
            errorResponse.setErrorMessage(e.getMessage());
            errorResponse.setProcessingTimeMs(processingTime);
            
            return ResponseEntity.internalServerError().body(errorResponse);
        }
    }
    
    /**
     * Streaming chat endpoint using Server-Sent Events
     */
    @PostMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public SseEmitter chatStream(@Valid @RequestBody ChatRequest request) {
        long startTime = System.currentTimeMillis();
        
        // Set timeout to 30 seconds
        SseEmitter emitter = new SseEmitter(Duration.ofSeconds(30).toMillis());
        
        // Handle completion and timeout
        emitter.onCompletion(() -> {
            log.info("Stream completed for request: {}", request.getPrompt().substring(0, Math.min(50, request.getPrompt().length())));
        });
        
        emitter.onTimeout(() -> {
            log.warn("Stream timeout for request: {}", request.getPrompt().substring(0, Math.min(50, request.getPrompt().length())));
            try {
                emitter.complete();
            } catch (Exception e) {
                log.error("Error completing emitter on timeout", e);
            }
        });
        
        emitter.onError(throwable -> {
            log.error("Stream error for request: {}", request.getPrompt().substring(0, Math.min(50, request.getPrompt().length())), throwable);
        });
        
        // Process request asynchronously
        CompletableFuture.runAsync(() -> {
            try {
                log.info("Starting streaming chat request: {}", request.getPrompt().substring(0, Math.min(100, request.getPrompt().length())));
                
                // Send initial event
                emitter.send(SseEmitter.event()
                        .name("start")
                        .data("Processing your request...")
                        .id(String.valueOf(System.currentTimeMillis())));
                
                // Process the request
                String response = ragService.processChat(request);
                
                // Send the response in chunks for better streaming experience
                String[] words = response.split("\\s+");
                StringBuilder currentChunk = new StringBuilder();
                
                for (int i = 0; i < words.length; i++) {
                    currentChunk.append(words[i]).append(" ");
                    
                    // Send chunk every 10 words or at the end
                    if (currentChunk.length() > 100 || i == words.length - 1) {
                        emitter.send(SseEmitter.event()
                                .name("chunk")
                                .data(currentChunk.toString())
                                .id(String.valueOf(System.currentTimeMillis())));
                        currentChunk = new StringBuilder();
                        
                        // Small delay to simulate streaming
                        Thread.sleep(50);
                    }
                }
                
                // Send completion event
                ChatResponse chatResponse = new ChatResponse();
                chatResponse.setContent(response);
                chatResponse.setSuccess(true);
                chatResponse.setProcessingTimeMs(System.currentTimeMillis() - startTime);
                
                emitter.send(SseEmitter.event()
                        .name("complete")
                        .data(chatResponse)
                        .id(String.valueOf(System.currentTimeMillis())));
                
                emitter.complete();
                
                log.info("Streaming chat request completed successfully in {}ms", chatResponse.getProcessingTimeMs());
                
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                log.warn("Streaming chat request was interrupted", e);
                sendError(emitter, "Request was interrupted");
            } catch (Exception e) {
                log.error("Streaming chat request failed", e);
                sendError(emitter, e.getMessage());
            }
        }, executorService);
        
        return emitter;
    }
    
    /**
     * Health check endpoint
     */
    @GetMapping("/health")
    public ResponseEntity<ChatResponse> health() {
        ChatResponse response = new ChatResponse();
        response.setContent("RAG Chat service is healthy");
        response.setSuccess(true);
        response.setProcessingTimeMs(0);
        
        return ResponseEntity.ok(response);
    }
    
    /**
     * Get vector store statistics
     */
    @GetMapping("/stats")
    public ResponseEntity<RagService.VectorStoreStats> getStats() {
        try {
            RagService.VectorStoreStats stats = ragService.getVectorStoreStats();
            return ResponseEntity.ok(stats);
        } catch (Exception e) {
            log.error("Failed to get vector store stats", e);
            return ResponseEntity.internalServerError().build();
        }
    }
    
    /**
     * Send error event to emitter
     */
    private void sendError(SseEmitter emitter, String errorMessage) {
        try {
            ChatResponse errorResponse = new ChatResponse();
            errorResponse.setSuccess(false);
            errorResponse.setErrorMessage(errorMessage);
            
            emitter.send(SseEmitter.event()
                    .name("error")
                    .data(errorResponse)
                    .id(String.valueOf(System.currentTimeMillis())));
            
            emitter.complete();
            
        } catch (IOException e) {
            log.error("Failed to send error event", e);
            try {
                emitter.completeWithError(e);
            } catch (Exception ex) {
                log.error("Failed to complete emitter with error", ex);
            }
        }
    }
}
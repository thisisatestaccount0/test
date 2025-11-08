package com.example.ragbackend.service;

import com.example.ragbackend.config.RagProperties;
import com.example.ragbackend.dto.ChatRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.client.advisor.MessageChatMemoryAdvisor;
import org.springframework.ai.chat.memory.InMemoryChatMemory;
import org.springframework.ai.document.Document;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.ai.vectorstore.SearchRequest;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.stream.Collectors;

/**
 * Service class that encapsulates RAG functionality including
 * Milvus similarity search and chat completion
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class RagService {
    
    private final VectorStore vectorStore;
    private final RagProperties ragProperties;
    private final ChatClient chatClient;
    
    @Value("${spring.ai.openai.chat.options.model}")
    private String chatModel;
    
    /**
     * System prompt with Chinese instructions for RAG
     */
    private static final String SYSTEM_PROMPT = """
            你是一个专业的Apache Doris数据库助手。请基于提供的上下文信息回答用户的问题。
            
            指导原则：
            1. 仅使用提供的上下文信息回答问题，不要添加外部知识
            2. 如果上下文中没有相关信息，请明确说明
            3. 回答要准确、简洁、有条理
            4. 使用中文回答
            5. 如果问题涉及技术细节，请提供清晰的解释
            6. 引用具体的上下文内容来支持你的回答
            
            上下文信息：
            {context}
            """;
    
    /**
     * Process chat request with RAG
     */
    public String processChat(ChatRequest request) {
        long startTime = System.currentTimeMillis();
        
        try {
            log.debug("Processing chat request: {}", request.getPrompt());
            
            // 1. Retrieve relevant documents from vector store
            List<Document> relevantDocs = retrieveRelevantDocuments(request.getPrompt(), 
                    request.getTopK(), request.getSimilarityThreshold());
            
            log.debug("Retrieved {} relevant documents", relevantDocs.size());
            
            // 2. Build context string
            String context = buildContextString(relevantDocs);
            
            // 3. Build system prompt with context
            String systemPrompt = SYSTEM_PROMPT.replace("{context}", context);
            
            // 4. Generate response using chat client
            String response = chatClient.prompt()
                    .system(systemPrompt)
                    .user(request.getPrompt())
                    .call()
                    .content();
            
            long processingTime = System.currentTimeMillis() - startTime;
            log.info("Chat request processed successfully in {}ms with {} context chunks", 
                    processingTime, relevantDocs.size());
            
            return response;
            
        } catch (Exception e) {
            long processingTime = System.currentTimeMillis() - startTime;
            log.error("Failed to process chat request in {}ms", processingTime, e);
            throw new RuntimeException("Failed to process chat request: " + e.getMessage(), e);
        }
    }
    
    /**
     * Retrieve relevant documents from vector store
     */
    private List<Document> retrieveRelevantDocuments(String query, Integer topK, Double similarityThreshold) {
        try {
            int effectiveTopK = topK != null ? topK : ragProperties.getSearch().getTopK();
            double effectiveThreshold = similarityThreshold != null ? 
                    similarityThreshold : ragProperties.getSearch().getSimilarityThreshold();
            
            SearchRequest searchRequest = SearchRequest.query(query)
                    .withTopK(effectiveTopK)
                    .withSimilarityThreshold(effectiveThreshold);
            
            List<Document> results = vectorStore.similaritySearch(searchRequest);
            
            log.debug("Search query: '{}' returned {} documents above threshold {}", 
                    query, results.size(), effectiveThreshold);
            
            return results;
            
        } catch (Exception e) {
            log.error("Failed to retrieve relevant documents for query: {}", query, e);
            throw new RuntimeException("Document retrieval failed: " + e.getMessage(), e);
        }
    }
    
    /**
     * Build context string from retrieved documents
     */
    private String buildContextString(List<Document> documents) {
        if (documents.isEmpty()) {
            return "没有找到相关的上下文信息。";
        }
        
        return documents.stream()
                .map(doc -> {
                    StringBuilder sb = new StringBuilder();
                    sb.append("文档片段 ").append(doc.getMetadata().get("chunk_index")).append(":\n");
                    sb.append(doc.getContent()).append("\n");
                    sb.append("---\n");
                    return sb.toString();
                })
                .collect(Collectors.joining("\n"));
    }
    
    /**
     * Get statistics about the vector store
     */
    public VectorStoreStats getVectorStoreStats() {
        try {
            // Note: Milvus vector store doesn't provide direct count method
            // This is a placeholder implementation
            return VectorStoreStats.builder()
                    .collectionName(ragProperties.getSearch().toString())
                    .documentCount(-1) // Unknown count
                    .dimension(1024) // From configuration
                    .lastUpdated(LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME))
                    .build();
        } catch (Exception e) {
            log.error("Failed to get vector store stats", e);
            throw new RuntimeException("Failed to get vector store statistics", e);
        }
    }
    
    /**
     * Statistics for the vector store
     */
    @lombok.Data
    @lombok.Builder
    public static class VectorStoreStats {
        private String collectionName;
        private int documentCount;
        private int dimension;
        private String lastUpdated;
    }
}
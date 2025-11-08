package com.example.ragbackend.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * Configuration properties for RAG functionality
 */
@Data
@Component
@ConfigurationProperties(prefix = "rag")
public class RagProperties {
    
    /**
     * Document processing configuration
     */
    private Document document = new Document();
    
    /**
     * Search configuration
     */
    private Search search = new Search();
    
    /**
     * PDF document configuration
     */
    private Pdf pdf = new Pdf();
    
    @Data
    public static class Document {
        /**
         * Size of each chunk in characters
         */
        private int chunkSize = 1000;
        
        /**
         * Overlap between chunks in characters
         */
        private int chunkOverlap = 200;
        
        /**
         * Skip re-ingestion if collection already exists
         */
        private boolean skipReingestion = false;
    }
    
    @Data
    public static class Search {
        /**
         * Number of top results to retrieve
         */
        private int topK = 5;
        
        /**
         * Minimum similarity threshold
         */
        private double similarityThreshold = 0.7;
    }
    
    @Data
    public static class Pdf {
        /**
         * Path to PDF document
         */
        private String path = "classpath:doris-manual-v2.1-chinese.pdf";
        
        /**
         * Whether PDF processing is enabled
         */
        private boolean enabled = true;
    }
}
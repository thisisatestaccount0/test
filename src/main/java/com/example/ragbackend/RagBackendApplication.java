package com.example.ragbackend;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Spring Boot RAG Backend Application
 * 
 * This application provides a REST API for RAG (Retrieval-Augmented Generation) 
 * functionality using Spring AI, Milvus vector database, and 01.ai models.
 */
@SpringBootApplication
public class RagBackendApplication {

    public static void main(String[] args) {
        SpringApplication.run(RagBackendApplication.class, args);
    }
}
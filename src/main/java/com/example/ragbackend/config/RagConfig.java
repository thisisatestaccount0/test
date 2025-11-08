package com.example.ragbackend.config;

import io.milvus.client.MilvusServiceClient;
import io.milvus.param.ConnectParam;
import io.milvus.param.R;
import io.milvus.param.RpcStatus;
import io.milvus.param.collection.*;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.ai.document.Document;
import org.springframework.ai.document.DocumentReader;
import org.springframework.ai.embedding.EmbeddingModel;
import org.springframework.ai.reader.ExtractedTextFormatter;
import org.springframework.ai.reader.pdf.PagePdfDocumentReader;
import org.springframework.ai.reader.pdf.config.PdfDocumentReaderConfig;
import org.springframework.ai.transformer.splitter.TokenTextSplitter;
import org.springframework.ai.vectorstore.MilvusVectorStore;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.Resource;
import org.springframework.core.io.ResourceLoader;

import java.util.List;

/**
 * RAG Configuration class that handles document ingestion at startup
 */
@Slf4j
@Configuration
@RequiredArgsConstructor
public class RagConfig {
    
    private final RagProperties ragProperties;
    private final ResourceLoader resourceLoader;
    
    @Value("${spring.ai.milvus.client.host}")
    private String milvusHost;
    
    @Value("${spring.ai.milvus.client.port}")
    private int milvusPort;
    
    @Value("${spring.ai.milvus.collection.name}")
    private String collectionName;
    
    @Value("${spring.ai.milvus.collection.dimension}")
    private int dimension;
    
    /**
     * Configure Milvus client
     */
    @Bean
    public MilvusServiceClient milvusClient() {
        ConnectParam connectParam = ConnectParam.newBuilder()
                .withHost(milvusHost)
                .withPort(milvusPort)
                .build();
        
        return new MilvusServiceClient(connectParam);
    }
    
    /**
     * Configure Vector Store with Milvus
     */
    @Bean
    public VectorStore vectorStore(MilvusServiceClient milvusClient, EmbeddingModel embeddingModel) {
        return new MilvusVectorStore(milvusClient, embeddingModel, true);
    }
    
    /**
     * Application runner to handle document ingestion at startup
     */
    @Bean
    public ApplicationRunner ragInitializer(VectorStore vectorStore, MilvusServiceClient milvusClient) {
        return args -> {
            try {
                log.info("Starting RAG initialization...");
                
                // Check if collection already exists
                if (collectionExists(milvusClient)) {
                    if (ragProperties.getDocument().isSkipReingestion()) {
                        log.info("Collection '{}' already exists and skip re-ingestion is enabled. Skipping document processing.", 
                                collectionName);
                        return;
                    } else {
                        log.info("Collection '{}' already exists. Proceeding with document processing anyway.", 
                                collectionName);
                    }
                }
                
                // Process PDF document if enabled
                if (ragProperties.getPdf().isEnabled()) {
                    processPdfDocument(vectorStore);
                } else {
                    log.info("PDF processing is disabled in configuration");
                }
                
                log.info("RAG initialization completed successfully");
                
            } catch (Exception e) {
                log.error("Failed to initialize RAG system", e);
                throw new RuntimeException("RAG initialization failed", e);
            }
        };
    }
    
    /**
     * Check if Milvus collection exists
     */
    private boolean collectionExists(MilvusServiceClient milvusClient) {
        try {
            R<Boolean> response = milvusClient.hasCollection(
                    HasCollectionParam.newBuilder()
                            .withCollectionName(collectionName)
                            .build()
            );
            
            if (response.getStatus() != R.Status.Success.getCode()) {
                log.warn("Failed to check if collection exists: {}", response.getMessage());
                return false;
            }
            
            return response.getData();
            
        } catch (Exception e) {
            log.error("Error checking collection existence", e);
            return false;
        }
    }
    
    /**
     * Process PDF document and ingest into vector store
     */
    private void processPdfDocument(VectorStore vectorStore) {
        try {
            log.info("Processing PDF document: {}", ragProperties.getPdf().getPath());
            
            // Load PDF resource
            Resource pdfResource = resourceLoader.getResource(ragProperties.getPdf().getPath());
            
            if (!pdfResource.exists()) {
                log.warn("PDF document not found at: {}", ragProperties.getPdf().getPath());
                return;
            }
            
            // Configure PDF reader
            PdfDocumentReaderConfig config = PdfDocumentReaderConfig.builder()
                    .withPageTopMargin(0)
                    .withPageExtractedTextFormatter(ExtractedTextFormatter.builder()
                            .withNumberOfTopTextLinesToDelete(0)
                            .withNumberOfBottomTextLinesToDelete(0)
                            .build())
                    .withPagesPerDocument(1)
                    .build();
            
            // Read PDF document
            DocumentReader reader = new PagePdfDocumentReader(pdfResource, config);
            List<Document> documents = reader.get();
            
            log.info("Loaded {} pages from PDF", documents.size());
            
            // Split documents into chunks
            TokenTextSplitter splitter = new TokenTextSplitter();
            
            List<Document> chunks = splitter.apply(documents);
            log.info("Split documents into {} chunks", chunks.size());
            
            // Add metadata to chunks
            for (int i = 0; i < chunks.size(); i++) {
                Document chunk = chunks.get(i);
                chunk.getMetadata().put("chunk_index", i);
                chunk.getMetadata().put("source", "doris_manual_v2.1");
                chunk.getMetadata().put("total_chunks", chunks.size());
            }
            
            // Ingest into vector store
            vectorStore.add(chunks);
            log.info("Successfully ingested {} chunks into Milvus collection '{}'", 
                    chunks.size(), collectionName);
            
        } catch (Exception e) {
            log.error("Failed to process PDF document", e);
            throw new RuntimeException("PDF processing failed", e);
        }
    }
}
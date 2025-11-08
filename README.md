# RAG Backend with Spring Boot 3.x

A comprehensive Spring Boot 3.x backend application implementing Retrieval-Augmented Generation (RAG) functionality using Milvus vector database and 01.ai models.

## Features

- **Spring Boot 3.x** with Java 17
- **Milvus Vector Database** for similarity search
- **01.ai Integration** for embeddings and chat completion
- **PDF Document Processing** with automatic chunking
- **Streaming Chat API** with Server-Sent Events
- **Comprehensive Error Handling** and validation
- **Production-ready Configuration** with environment variables

## Tech Stack

- **Java 17+** (tested with Java 17 and 21)
- **Spring Boot 3.2.5**
- **Spring AI 1.0.0-M1**
- **Milvus 2.3.4**
- **Maven**
- **Lombok** (optional)

## Prerequisites

1. **Java 17** or higher
2. **Maven 3.8** or higher
3. **Milvus Server** running on localhost:19530 (default)
4. **01.ai API Key** for model access

## Quick Start

### 1. Environment Configuration

Create a `.env` file or set environment variables:

```bash
# 01.ai Configuration
export OPENAI_API_KEY=your-01ai-api-key
export OPENAI_BASE_URL=https://api.01.ai/v1
export CHAT_MODEL=yi-large
export EMBEDDING_MODEL=yi-large

# Milvus Configuration
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
export MILVUS_COLLECTION=doris_manual

# RAG Configuration
export CHUNK_SIZE=1000
export CHUNK_OVERLAP=200
export TOP_K=5
export SIMILARITY_THRESHOLD=0.7
export SKIP_REINGESTION=false
```

### 2. Setup Milvus

Start Milvus using Docker:

```bash
docker run -d --name milvus-standalone \
  -p 19530:19530 -p 9091:9091 \
  -v $(pwd)/volumes/milvus:/var/lib/milvus \
  milvusdb/milvus:latest
```

### 3. Add Document

Place your Apache Doris v2.1 Chinese manual PDF at:
```
src/main/resources/doris-manual-v2.1-chinese.pdf
```

### 4. Run the Application

```bash
mvn clean install
mvn spring-boot:run
```

The application will start on `http://localhost:8080`

## API Endpoints

### Chat API

#### Standard Chat
```http
POST /api/chat
Content-Type: application/json

{
  "prompt": "请解释Apache Doris的架构",
  "history": [
    {
      "role": "user",
      "content": "你好"
    },
    {
      "role": "assistant", 
      "content": "你好！我是Apache Doris助手，有什么可以帮助您的吗？"
    }
  ],
  "topK": 5,
  "similarityThreshold": 0.7
}
```

#### Streaming Chat
```http
POST /api/chat/stream
Content-Type: application/json
Accept: text/event-stream

{
  "prompt": "如何创建Doris表？"
}
```

### Health Check
```http
GET /api/chat/health
```

### Statistics
```http
GET /api/chat/stats
```

## Configuration

### Application Properties

Key configuration options in `application.yml`:

```yaml
spring:
  ai:
    openai:
      api-key: ${OPENAI_API_KEY}
      base-url: ${OPENAI_BASE_URL:https://api.01.ai/v1}
      chat:
        options:
          model: ${CHAT_MODEL:yi-large}
      embedding:
        options:
          model: ${EMBEDDING_MODEL:yi-large}
    milvus:
      client:
        host: ${MILVUS_HOST:localhost}
        port: ${MILVUS_PORT:19530}
      collection:
        name: ${MILVUS_COLLECTION:doris_manual}

rag:
  document:
    chunk-size: ${CHUNK_SIZE:1000}
    chunk-overlap: ${CHUNK_OVERLAP:200}
    skip-reingestion: ${SKIP_REINGESTION:false}
  search:
    top-k: ${TOP_K:5}
    similarity-threshold: ${SIMILARITY_THRESHOLD:0.7}
```

## Architecture

```
src/main/java/com/example/ragbackend/
├── RagBackendApplication.java     # Main application class
├── config/
│   ├── RagConfig.java            # RAG initialization & document processing
│   ├── ChatConfig.java           # Chat client configuration
│   ├── RagProperties.java        # Configuration properties
│   └── GlobalExceptionHandler.java # Global error handling
├── controller/
│   └── ChatController.java       # REST API endpoints
├── service/
│   └── RagService.java           # Core RAG logic
└── dto/
    ├── ChatRequest.java          # Request DTOs
    └── ChatResponse.java         # Response DTOs
```

## How It Works

1. **Startup**: The application automatically processes the PDF document, splits it into chunks, generates embeddings, and stores them in Milvus.

2. **Chat Request**: When a user sends a question:
   - The question is converted to an embedding
   - Similar chunks are retrieved from Milvus using similarity search
   - The retrieved context is added to a prompt template
   - The prompt is sent to 01.ai for response generation
   - The response is returned to the user

3. **Streaming**: For long responses, the streaming endpoint sends partial responses using Server-Sent Events.

## Development

### Build
```bash
mvn clean compile
```

### Test
```bash
mvn test
```

### Package
```bash
mvn clean package
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | - | 01.ai API key (required) |
| `OPENAI_BASE_URL` | `https://api.01.ai/v1` | 01.ai base URL |
| `CHAT_MODEL` | `yi-large` | Chat completion model |
| `EMBEDDING_MODEL` | `yi-large` | Embedding model |
| `MILVUS_HOST` | `localhost` | Milvus server host |
| `MILVUS_PORT` | `19530` | Milvus server port |
| `MILVUS_COLLECTION` | `doris_manual` | Milvus collection name |
| `CHUNK_SIZE` | `1000` | Document chunk size |
| `CHUNK_OVERLAP` | `200` | Chunk overlap size |
| `TOP_K` | `5` | Number of results to retrieve |
| `SIMILARITY_THRESHOLD` | `0.7` | Minimum similarity score |
| `SKIP_REINGESTION` | `false` | Skip re-processing if collection exists |

## Troubleshooting

### Common Issues

1. **Milvus Connection Failed**
   - Ensure Milvus is running on the specified host and port
   - Check firewall settings
   - Verify network connectivity

2. **PDF Not Found**
   - Ensure the PDF file exists at `src/main/resources/doris-manual-v2.1-chinese.pdf`
   - Check file permissions

3. **01.ai API Errors**
   - Verify API key is correct and active
   - Check rate limits and quota
   - Ensure base URL is accessible

4. **Memory Issues**
   - Increase JVM heap size: `-Xmx2g`
   - Reduce chunk size for large documents
   - Optimize Milvus configuration

### Logs

Enable debug logging:
```bash
mvn spring-boot:run -Dlogging.level.com.example.ragbackend=DEBUG
```

## License

This project is licensed under the MIT License.
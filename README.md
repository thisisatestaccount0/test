# Spring Boot RAG with Milvus & Apache Doris

This project implements a Retrieval-Augmented Generation (RAG) workflow that ingests the **Apache Doris v2.1 Chinese manual** into a Milvus vector database and exposes a Spring Boot backend for question answering. A modern JavaScript frontend consumes the backend API and offers an interactive chat experience.

> **Status:** This repository contains the documentation and setup guide required to bootstrap the full stack (backend, ingestion workers, and frontend). A reference implementation assumes the structure shown below.

```
.
├── backend/
│   ├── pom.xml
│   ├── src/main/java/... (Spring Boot application)
│   └── src/main/resources/
│       ├── application.yml
│       └── documents/doris-manual-zh.pdf
├── data-ingest/
│   └── src/main/java/... (batch ingestion runner)
├── docker-compose.milvus.yml
├── frontend/
│   ├── package.json
│   └── src/
└── README.md
```

While the exact module layout may vary, all instructions below assume the presence of a Spring Boot backend, a separate ingestion module, and a Node.js-based frontend.

---

## Architecture Overview

The high-level workflow is illustrated below:

```
┌─────────────────┐     ┌────────────────────┐     ┌───────────────────┐
│ Apache Doris PDF │     │ Ingestion Pipeline │     │   Milvus Vector   │
│ (v2.1 中文手册) │ ──▶ │  (Spring Boot CLI) │ ──▶ │   Database (DB)   │
└─────────────────┘     └────────────────────┘     └───────────────────┘
                                                        │
                                                        ▼
                                            ┌────────────────────────┐
                                            │ Spring Boot REST API   │
                                            │  - Milvus Retrieval    │
                                            │  - 01.ai Completion    │
                                            └──────────┬─────────────┘
                                                       │
                                                       ▼
                                            ┌────────────────────────┐
                                            │ React/Vite Frontend    │
                                            │  - Chat UI             │
                                            │  - Prompt Customization│
                                            └────────────────────────┘
```

1. **Document ingestion** tokenizes the Doris PDF, embeds chunks via an embedding model, and writes vectors to Milvus.
2. **Query requests** hit the Spring Boot API, which retrieves relevant chunks from Milvus, crafts a prompt template, and calls the 01.ai large language model for generation.
3. **Frontend** allows users to chat, view citations, and adjust model/prompt settings.

---

## Prerequisites

Install the following before proceeding:

| Tool | Version | Notes |
| ---- | ------- | ----- |
| **JDK** | 17 or newer | Required for Spring Boot backend and ingestion CLI |
| **Maven** | 3.8+ | Build and dependency management |
| **Node.js** | 18.x LTS or newer | Required for frontend |
| **pnpm / yarn / npm** | Latest | Choose one package manager (examples below use `pnpm`) |
| **Docker & Docker Compose** | Docker Engine 24+, Compose v2+ | Required to run Milvus locally |
| **Git** | Latest | To clone repository |

Verify installations:

```bash
java -version
mvn -v
node -v
pnpm -v   # or npm -v / yarn -v
docker --version
docker compose version
```

---

## Obtaining the Apache Doris Manual (Chinese)

1. Visit the official Apache Doris documentation site: <https://doris.apache.org/zh-CN/docs/>
2. Download the **Apache Doris v2.1 中文手册** PDF. The file is typically named `Apache_Doris_2.1_Manual_zh.pdf`.
3. Copy or move the PDF into the backend resources directory:

   ```bash
   mkdir -p backend/src/main/resources/documents
   cp /path/to/Apache_Doris_2.1_Manual_zh.pdf backend/src/main/resources/documents/doris-manual-zh.pdf
   ```

The ingestion pipeline expects the file at `backend/src/main/resources/documents/doris-manual-zh.pdf`. Adjust application settings if you prefer a different location.

---

## Environment Configuration

Create a `.env` file (or use your preferred secrets management approach) for both backend and frontend processes. Example environment settings:

```bash
# .env
# 01.ai API Key for text generation
ONEAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# Milvus connection (standalone)
MILVUS_HOST=localhost
MILVUS_PORT=19530
MILVUS_USERNAME= # optional if RBAC disabled
MILVUS_PASSWORD= # optional if RBAC disabled

# Embedding configuration
EMBEDDING_MODEL=BAAI/bge-base-zh-v1.5
EMBEDDING_DIM=768

# Prompt personalization
RAG_SYSTEM_PROMPT="You are a helpful assistant answering questions about Apache Doris."

# Frontend configuration
VITE_API_BASE_URL=http://localhost:8080
```

For Spring Boot, you can either reference these variables in `application.yml` (using `SPRING_APPLICATION_JSON` or environment placeholders) or use the native `.env` support via `spring.dotenv`. Example `application.yml` snippet:

```yaml
milvus:
  host: ${MILVUS_HOST:localhost}
  port: ${MILVUS_PORT:19530}
  username: ${MILVUS_USERNAME:}
  password: ${MILVUS_PASSWORD:}
rag:
  model:
    completionApiKey: ${ONEAI_API_KEY}
    embeddingModel: ${EMBEDDING_MODEL:BAAI/bge-base-zh-v1.5}
```

Ensure these variables are exported or loaded prior to running any backend commands:

```bash
export $(grep -v '^#' .env | xargs)
```

> ⚠️ **Security reminder:** Never commit `.env` files or API keys to version control.

---

## Running Milvus with Docker Compose

A sample `docker-compose.milvus.yml` file is assumed to be present:

```yaml
services:
  milvus:
    image: milvusdb/milvus:v2.4.0
    container_name: milvus-standalone
    restart: unless-stopped
    environment:
      MILVUS_LOG_LEVEL: info
    ports:
      - "19530:19530"   # gRPC
      - "9091:9091"     # metrics
      - "9092:9092"     # http
    volumes:
      - ./milvus-data:/var/lib/milvus
```

Start Milvus:

```bash
docker compose -f docker-compose.milvus.yml up -d
```

Check status:

```bash
docker compose -f docker-compose.milvus.yml ps
docker logs milvus-standalone --tail=100
```

Stop Milvus when finished:

```bash
docker compose -f docker-compose.milvus.yml down
```

---

## Backend Setup & Document Ingestion

From the project root:

```bash
cd backend
mvn clean package
```

### 1. Run the ingestion CLI

Assuming ingestion is packaged as a Spring Boot command-line runner in the `data-ingest` module (or as a dedicated Spring profile), start ingestion after Milvus is up and environment variables are exported:

```bash
cd data-ingest
mvn spring-boot:run -Dspring-boot.run.arguments="--ingest.doris.manual-path=../backend/src/main/resources/documents/doris-manual-zh.pdf"
```

Typical ingestion configuration options:

- `--ingest.chunk-size=1024`: tokens or characters per chunk
- `--ingest.chunk-overlap=128`: overlap between chunks
- `--ingest.collection-name=doris_manual`
- `--ingest.embedding-model=${EMBEDDING_MODEL}`

Watch the logs for confirmation that vectors are successfully written to Milvus.

### 2. Launch the Spring Boot API

After ingestion, run the main backend application:

```bash
cd backend
mvn spring-boot:run
```

By default the API listens on <http://localhost:8080>. Verify health:

```bash
curl http://localhost:8080/actuator/health
curl http://localhost:8080/api/v1/rag/ping
```

---

## Frontend Setup

Install dependencies using your preferred package manager (example with `pnpm`):

```bash
cd frontend
pnpm install
```

### Development server

```bash
pnpm dev
```

The dev server typically runs on <http://localhost:5173>. Ensure `VITE_API_BASE_URL` points to the backend (`http://localhost:8080`).

### Production build

```bash
pnpm build
pnpm preview   # optional: preview production bundle locally
```

Deploy the generated assets (usually located in `frontend/dist`) to your hosting environment of choice.

---

## Verifying Milvus Data

Confirm that the ingestion succeeded and vectors exist:

```bash
# Use milvus_cli or pymilvus (installed separately)
pip install pymilvus
python - <<'PY'
from pymilvus import connections, utility
connections.connect(host="localhost", port="19530")
print("Collections:", utility.list_collections())
collection_name = "doris_manual"
if utility.has_collection(collection_name):
    print(collection_name, "row count:", utility.get_collection_stats(collection_name)["row_count"])
PY
```

If counts are zero, revisit ingestion logs.

---

## Customizing Prompts & Models

- **Prompt Templates:** Locate templates under `backend/src/main/resources/prompts/`. Update the system / user templates to tailor the assistant’s tone or instructions. Restart the backend after changes.
- **Model Selection:** Configure `rag.model.completionModel` and `rag.model.embeddingModel` in `application.yml` or via environment variables. The backend should support switching between 01.ai models (e.g., `moonshot-v1-8k`) and alternative embeddings (e.g., `text-embedding-ada-002`).
- **Frontend Controls:** Many implementations expose a settings panel allowing runtime prompt tweaks. Ensure the frontend respects new environment variables by rebuilding if necessary.

When changing embeddings, re-run ingestion so the vector space matches your chosen model.

---

## Troubleshooting

| Issue | Possible Cause | Resolution |
| ----- | -------------- | ---------- |
| `Milvus server is not healthy` | Docker container not ready | Wait for Milvus to finish initializing (check logs) or increase container memory limits |
| `401 Unauthorized from 01.ai` | Invalid or missing `ONEAI_API_KEY` | Regenerate key, confirm environment variables exported |
| Backend starts but requests fail | Ingestion not run, empty collection | Run ingestion CLI, verify collection exists |
| `ConnectException: Connection refused (Milvus)` | Wrong host/port or container down | Ensure Milvus container is running and `MILVUS_HOST` points to it |
| Frontend cannot reach backend | `VITE_API_BASE_URL` misconfigured or CORS | Update env, confirm Spring Boot CORS configuration |
| Maven build errors | JDK mismatch or missing dependencies | Ensure JDK 17 is selected (`mvn -v`), run `mvn clean package -U` |

### Resetting Milvus Data

To clear and re-import from scratch:

```bash
python - <<'PY'
from pymilvus import connections, utility
def drop(collection):
    if utility.has_collection(collection):
        utility.drop_collection(collection)

connections.connect(host="localhost", port="19530")
drop("doris_manual")
PY
```

Then re-run the ingestion command.

---

## Next Steps

- Integrate CI/CD to automate ingestion and deployment.
- Extend the ingestion pipeline to include other Doris resources (blogs, release notes).
- Add evaluation scripts to benchmark answer quality.

For questions or contributions, open an issue or submit a pull request.

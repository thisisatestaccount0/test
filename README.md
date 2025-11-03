# Multi-Tool MCP Agent Demo

This repository hosts a lightweight conversational agent that demonstrates multi-tool coordination in a Model Context Protocol (MCP) workflow. The agent combines a structured product catalogue with a retrieval-augmented knowledge base and applies deterministic conflict resolution to keep responses trustworthy.

## Quick start

### Requirements

- Python 3.10 or later
- `pip` (Python package manager)

### Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Seed demo data

The repository already ships with seed data under `mcp_agent/data/`. If you need to regenerate the files (for example after manual edits), run:

```bash
python -m scripts.seed_data
```

This will populate `products.json` and `docs.json` with the sample catalogue and knowledge-base entries used throughout the demos and tests.

### Run the automated tests

```bash
pytest
```

The suite validates the core behaviours:

1. The database tool returns canonical price and stock information.
2. Retrieval-augmented generation (RAG) surfaces the expected supporting documents.
3. The agent maintains conversation memory to answer follow-up questions.
4. Conflict resolution prefers database values whenever a discrepancy arises.

### Launch the end-to-end demo

```bash
python -m scripts.demo
```

The script will print MCP step logs alongside the agent’s responses for a multilingual conversation that includes the sample question `"介绍一下 CyberBook X1 Pro，它多少钱？"`.

## Architecture overview

```mermaid
flowchart TD
    User((User)) -->|natural language| Agent
    Agent -->|1. RAG query| KnowledgeBase[(Knowledge base docs)]
    Agent -->|2. Structured lookup| Catalogue[(Product catalogue)]
    Agent -->|3. Conflict resolution| Resolver{{ConflictResolver}}
    KnowledgeBase --> Agent
    Catalogue --> Agent
    Resolver --> Agent
    Agent -->|response with trace| User
```

- **`Agent`** orchestrates the workflow, keeps short-term memory, and emits MCP step traces.
- **`DatabaseTool`** wraps a JSON-backed catalogue that stores authoritative prices, currency codes, and stock counts.
- **`RAGTool`** performs a lightweight keyword match over the knowledge base to provide narrative context such as feature descriptions and safety notes.
- **`ConflictResolver`** is the single source of truth for combining overlapping signals; it defaults to structured data but can fall back to retrieved hints when needed.

## Tooling details

| Component | Purpose | Key behaviours |
|-----------|---------|----------------|
| `DatabaseTool` | Provides canonical product metadata. | Case-insensitive lookups, SKU search helper, raises detailed errors when a product is missing. |
| `RAGTool` | Supplies narrative context from documentation. | Tokenises text, boosts keyword matches, guarantees at least one document for transparency. |
| `ConflictResolver` | Mediates conflicting numeric facts. | Prefers database values, clarifies the evidence source and rationale. |
| `Agent` | Coordinates tools and maintains conversation state. | Tracks last mentioned product, merges results, appends safety reminders, logs every MCP step. |

## MCP flow explanation

The agent emits a deterministic MCP trace for every query:

1. **Input ingestion** – logs the user’s question and stores it in memory.
2. **Entity grounding** – extracts or recalls the target product name.
3. **Knowledge search** – queries the RAG tool for descriptive context.
4. **Structured lookup** – fetches canonical pricing and inventory from the database tool.
5. **Conflict resolution** – calls `ConflictResolver` to pick the final numeric values and records the chosen evidence source.
6. **Response drafting** – assembles the final answer with safety messaging and stores it in memory.

The trace is accessible programmatically via `agent.last_trace` and is printed to stdout in the demo script to illustrate multi-tool coordination.

## Error handling and safety

- **Missing product names** – the agent requests clarification instead of guessing when neither the current turn nor the conversation memory contains a product reference.
- **Unavailable data** – conflict resolution gracefully downgrades to `unknown` with an explanatory rationale when neither data source can provide a numeric value.
- **Safety advisory** – every response concludes with a reminder to consult official channels for verified purchasing pathways and certifications.
- **Deterministic fallbacks** – when data disagrees (for example, a RAG document reporting an outdated price), the database value always wins, reducing the risk of hallucinated quotes.

For troubleshooting, re-run the seeding script to restore baseline data, then verify the MCP trace to confirm that each tool step executes as expected.

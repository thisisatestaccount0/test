"""Seed script to (re)generate the demo catalogue and knowledge-base files."""

from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1] / "mcp_agent" / "data"
PRODUCTS = [
    {
        "name": "CyberBook X1 Pro",
        "sku": "CBX1-PRO",
        "price": 1299.0,
        "currency": "USD",
        "stock": 42,
        "description": "Flagship 14-inch ultrabook with on-device AI acceleration and multi-tool orchestration demos.",
    },
    {
        "name": "NeuroPad Lite",
        "sku": "NPL-8",
        "price": 499.0,
        "currency": "USD",
        "stock": 120,
        "description": "Entry-level productivity tablet with stylus support and offline summarisation tools.",
    },
]

DOCS = [
    {
        "id": "cyberbook-x1-overview",
        "title": "CyberBook X1 Pro Overview",
        "summary": "CyberBook X1 Pro couples a 14-inch mini-LED display with a dedicated neural accelerator for agentic workloads, making it ideal for multilingual customer engagements.",
        "content": "The CyberBook X1 Pro is an aluminium-bodied laptop engineered for AI-intensive operations. It ships with orchestration software supporting tool-calling agents, detachable privacy shield, and biometric safety locks. Launch guidance listed the laptop at $1,399 USD, though channel partners often run promotions. Safety protocols include thermal safeguards and model-guardrails to keep responses on-policy.",
        "keywords": ["cyberbook x1 pro", "cyberbook", "x1 pro"],
        "price_hint": 1399.0,
        "stock_hint": 20,
    },
    {
        "id": "neuro-pad-lite-faq",
        "title": "NeuroPad Lite FAQ",
        "summary": "NeuroPad Lite focuses on handwriting recognition and private summarisation with a bundled stylus and folio cover.",
        "content": "Customers appreciate the NeuroPad Lite for its lightweight form factor and on-device privacy-preserving transcription. It launched at $499 with ample availability and has a 12-hour battery life.",
        "keywords": ["neuropad", "neuro pad", "neuro pad lite"],
        "price_hint": 499.0,
        "stock_hint": 75,
    },
]


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "products.json").write_text(json.dumps(PRODUCTS, indent=2), encoding="utf-8")
    (BASE_DIR / "docs.json").write_text(json.dumps(DOCS, indent=2), encoding="utf-8")
    print(f"Seeded catalogue and knowledge-base files in {BASE_DIR}")


if __name__ == "__main__":
    main()

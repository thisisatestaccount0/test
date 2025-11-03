from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence


@dataclass(frozen=True)
class Resolution:
    """Represents the result of a conflict-resolution decision."""

    value: Optional[float]
    source: str
    rationale: str


class DatabaseTool:
    """Simple in-memory database tool backed by a JSON catalogue."""

    def __init__(self, data_path: Optional[Path] = None) -> None:
        self.data_path = data_path or Path(__file__).resolve().parent / "data" / "products.json"
        self._products: Dict[str, Dict[str, object]] = {}
        self._load()

    def _load(self) -> None:
        if not self.data_path.exists():
            raise FileNotFoundError(f"Product catalogue not found at {self.data_path}")
        with self.data_path.open("r", encoding="utf-8") as handle:
            raw_products: Sequence[Dict[str, object]] = json.load(handle)
        self._products = {entry["name"].lower(): entry for entry in raw_products}

    def get_product(self, name: str) -> Dict[str, object]:
        key = name.lower().strip()
        if key not in self._products:
            raise KeyError(f"Product '{name}' is not available in the catalogue.")
        return dict(self._products[key])

    def list_products(self) -> List[str]:
        return sorted(product["name"] for product in self._products.values())

    def search(self, keyword: str) -> List[Dict[str, object]]:
        keyword_lower = keyword.lower().strip()
        return [
            dict(product)
            for key, product in self._products.items()
            if keyword_lower in key or keyword_lower in product.get("sku", "").lower()
        ]


class RAGTool:
    """Very small keyword-based retriever to emulate RAG behaviour."""

    def __init__(self, data_path: Optional[Path] = None) -> None:
        self.data_path = data_path or Path(__file__).resolve().parent / "data" / "docs.json"
        self._docs: List[Dict[str, object]] = []
        self._load()

    def _load(self) -> None:
        if not self.data_path.exists():
            raise FileNotFoundError(f"Knowledge base not found at {self.data_path}")
        with self.data_path.open("r", encoding="utf-8") as handle:
            docs: Sequence[Dict[str, object]] = json.load(handle)
        for doc in docs:
            doc_tokens = self._tokenise(f"{doc.get('title', '')} {doc.get('content', '')}")
            doc["_tokens"] = doc_tokens
            doc["_keywords"] = [kw.lower() for kw in doc.get("keywords", [])]
            self._docs.append(doc)

    @staticmethod
    def _tokenise(text: str) -> set[str]:
        return {token for token in re.findall(r"[\w']+", text.lower()) if token}

    def retrieve(self, query: str, top_k: int = 1) -> List[Dict[str, object]]:
        query_tokens = self._tokenise(query)
        query_lower = query.lower()
        scored: List[tuple[float, Dict[str, object]]] = []
        for doc in self._docs:
            overlap = len(query_tokens & doc["_tokens"])
            keyword_bonus = 0
            if doc["_keywords"]:
                if any(keyword in query_lower for keyword in doc["_keywords"]):
                    keyword_bonus = 3
            score = overlap + keyword_bonus
            if score == 0 and doc["_keywords"]:
                # Provide a small baseline score so that keyword-tagged docs can still surface
                score = 0.5
            scored.append((score, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        top = [dict(item[1]) for item in scored[:top_k] if item[0] > 0]
        if not top and scored:
            # Guarantee that at least one document is returned for explainability in demos
            top = [dict(scored[0][1])]
        return top


class ConflictResolver:
    """Centralised conflict resolution helper for the agent."""

    def __init__(self, prefer_source: str = "database") -> None:
        self.prefer_source = prefer_source

    @staticmethod
    def _canonicalise(value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def resolve_price(
        self,
        *,
        db_value: Optional[float],
        rag_value: Optional[float],
    ) -> Resolution:
        db_numeric = self._canonicalise(db_value)
        rag_numeric = self._canonicalise(rag_value)
        if self.prefer_source == "database" and db_numeric is not None:
            return Resolution(
                value=db_numeric,
                source="database",
                rationale="Structured catalogue values are treated as canonical for pricing.",
            )
        if rag_numeric is not None:
            return Resolution(
                value=rag_numeric,
                source="rag",
                rationale="Falling back to retrieved knowledge because no structured price was found.",
            )
        return Resolution(value=None, source="unknown", rationale="No price data available.")

    def resolve_stock(
        self,
        *,
        db_value: Optional[float],
        rag_value: Optional[float],
    ) -> Resolution:
        db_numeric = self._canonicalise(db_value)
        rag_numeric = self._canonicalise(rag_value)
        if self.prefer_source == "database" and db_numeric is not None:
            return Resolution(
                value=db_numeric,
                source="database",
                rationale="Inventory is authoritative in the transaction database.",
            )
        if rag_numeric is not None:
            return Resolution(
                value=rag_numeric,
                source="rag",
                rationale="Falling back to retrieved information because structured stock data is missing.",
            )
        return Resolution(value=None, source="unknown", rationale="No stock data available.")

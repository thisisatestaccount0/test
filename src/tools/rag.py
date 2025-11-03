"""Retriever tool backed by LangChain vector stores."""
from __future__ import annotations

from typing import Iterable, List

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

try:  # pragma: no cover - import path differs across LangChain versions.
    from langchain.vectorstores.base import VectorStoreRetriever
except ImportError:  # pragma: no cover
    from langchain_core.vectorstores import VectorStoreRetriever  # type: ignore

try:  # pragma: no cover
    from langchain.schema import Document
except ImportError:  # pragma: no cover
    from langchain_core.documents import Document  # type: ignore


class RetrieverInput(BaseModel):
    """Input schema for the retrieval-augmented generation tool."""

    query: str = Field(..., description="User request focusing on descriptive context.")


class RetrieverTool(BaseTool):
    """Surface descriptive context from a vector store retriever.

    The tool wraps a ``VectorStoreRetriever`` (e.g. FAISS or Chroma backend) and
    limits the number of returned documents so responses stay focused. It is aimed
    at qualitative or narrative prompts that complement the numeric coverage of
    the database tool.
    """

    name: str = "retriever"
    description: str = (
        "Use this tool for descriptive or contextual questions. It fetches up to "
        "three of the most relevant documents from the vector store."
    )
    args_schema: type[RetrieverInput] = RetrieverInput

    retriever: VectorStoreRetriever
    top_k: int = 3

    def __init__(self, retriever: VectorStoreRetriever, top_k: int = 3, **kwargs: object) -> None:
        if top_k < 1:
            raise ValueError("top_k must be at least 1 to return useful context.")
        if top_k > 3:
            top_k = 3
        super().__init__(retriever=retriever, top_k=top_k, **kwargs)

    def _run(self, query: str) -> str:
        """Synchronously fetch the top-k relevant documents for the query."""

        documents = self._limited_retrieve(query)
        if not documents:
            return "No supporting documents were retrieved."

        fragments = []
        for doc in documents:
            source = doc.metadata.get("source") if doc.metadata else None
            label = f"Source: {source}" if source else "Vector store context"
            fragments.append(f"{label}: {doc.page_content.strip()}")
        return "\n".join(fragments)

    async def _arun(self, query: str) -> str:
        """Async execution is not implemented in the current flow."""

        raise NotImplementedError("RetrieverTool does not support asynchronous execution.")

    def _limited_retrieve(self, query: str) -> List[Document]:
        """Retrieve documents and enforce the configured ``top_k`` upper bound."""

        docs = list(self._iter_documents(query))
        return docs[: self.top_k]

    def _iter_documents(self, query: str) -> Iterable[Document]:
        """Delegate the actual retrieval to the wrapped vector store."""

        return self.retriever.get_relevant_documents(query)


__all__ = ["RetrieverTool", "RetrieverInput"]

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

from .tools import ConflictResolver, DatabaseTool, RAGTool, Resolution


@dataclass
class AgentConfig:
    """Runtime configuration for the conversational agent."""

    currency_symbol: str = "$"
    prefer_source: str = "database"


class Agent:
    """Rule-based agent that orchestrates multiple tools with simple memory."""

    def __init__(
        self,
        db_tool: Optional[DatabaseTool] = None,
        rag_tool: Optional[RAGTool] = None,
        conflict_resolver: Optional[ConflictResolver] = None,
        config: Optional[AgentConfig] = None,
    ) -> None:
        self.db_tool = db_tool or DatabaseTool()
        self.rag_tool = rag_tool or RAGTool()
        self.config = config or AgentConfig()
        self.conflict_resolver = conflict_resolver or ConflictResolver(
            prefer_source=self.config.prefer_source
        )

        self.memory: List[Dict[str, str]] = []
        self.state: Dict[str, Optional[str]] = {"last_product": None}
        self.last_trace: List[str] = []

    # ---------------------------------------------------------------------
    # Public API
    # ---------------------------------------------------------------------
    def process(self, user_input: str, *, emit_logs: bool = False) -> str:
        """Process a user query end-to-end and return a natural-language answer."""

        logger = self._build_logger(emit_logs=emit_logs)
        logger(f"Received user input → {user_input}")
        self.memory.append({"role": "user", "content": user_input})

        product_name = self._infer_product_name(user_input)
        if product_name:
            self.state["last_product"] = product_name
            logger(f"Target product identified as '{product_name}'")
        else:
            product_name = self.state.get("last_product")
            if product_name:
                logger(
                    "No explicit product mention detected; reusing context from memory for "
                    f"'{product_name}'."
                )
            else:
                logger("Unable to infer product; requesting clarification from the user.")
                clarification = (
                    "I'm not sure which product you mean. Could you specify the model name?"
                )
                self.memory.append({"role": "assistant", "content": clarification})
                return clarification

        rag_query = user_input if product_name.lower() in user_input.lower() else product_name
        rag_docs = self.rag_tool.retrieve(rag_query)
        if rag_docs:
            doc_ids = ", ".join(doc.get("id", "unknown") for doc in rag_docs)
            logger(f"RAG tool retrieved supporting documents: {doc_ids}")
        else:
            logger("RAG tool could not find supporting knowledge for this query.")

        try:
            product_record = self.db_tool.get_product(product_name)
            logger("Database tool returned structured catalogue data.")
        except KeyError:
            logger(
                "Structured catalogue lookup failed; responding with knowledge-base context only."
            )
            product_record = {}

        response = self._compose_response(
            product_name=product_name,
            rag_docs=rag_docs,
            product_record=product_record,
            logger=logger,
        )

        self.memory.append({"role": "assistant", "content": response})
        logger("Response drafted and stored in memory.")
        return response

    # ------------------------------------------------------------------
    # Helper methods
    # ------------------------------------------------------------------
    def _build_logger(self, *, emit_logs: bool) -> Callable[[str], None]:
        step_counter = {"value": 0}

        def _logger(message: str) -> None:
            step_counter["value"] += 1
            entry = f"[MCP] Step {step_counter['value']}: {message}"
            self.last_trace.append(entry)
            if emit_logs:
                print(entry)

        self.last_trace = []
        return _logger

    def _infer_product_name(self, utterance: str) -> Optional[str]:
        utterance_lower = utterance.lower()
        for product in self.db_tool.list_products():
            if product.lower() in utterance_lower:
                return product
        return None

    def _compose_response(
        self,
        *,
        product_name: str,
        rag_docs: List[Dict[str, object]],
        product_record: Dict[str, object],
        logger: Callable[[str], None],
    ) -> str:
        overview_sections: List[str] = []
        price_resolution: Optional[Resolution] = None
        stock_resolution: Optional[Resolution] = None

        if rag_docs:
            best_doc = rag_docs[0]
            summary = best_doc.get("summary") or best_doc.get("content", "")
            overview_sections.append(summary.strip())
            logger("Included knowledge-base summary in the response body.")
            price_resolution = self.conflict_resolver.resolve_price(
                db_value=product_record.get("price") if product_record else None,
                rag_value=best_doc.get("price_hint"),
            )
            stock_resolution = self.conflict_resolver.resolve_stock(
                db_value=product_record.get("stock") if product_record else None,
                rag_value=best_doc.get("stock_hint"),
            )
        else:
            price_resolution = self.conflict_resolver.resolve_price(
                db_value=product_record.get("price") if product_record else None,
                rag_value=None,
            )
            stock_resolution = self.conflict_resolver.resolve_stock(
                db_value=product_record.get("stock") if product_record else None,
                rag_value=None,
            )

        price_text = self._format_price(price_resolution)
        stock_text = self._format_stock(stock_resolution)

        sections: List[str] = [f"Here is what I can share about the {product_name}:"]
        if overview_sections:
            sections.append(overview_sections[0])
        if price_text or stock_text:
            sections.append("Pricing & availability:")
            if price_text:
                sections.append(f"- {price_text}")
                logger(
                    "Final pricing decision favoured the "
                    f"{price_resolution.source if price_resolution else 'unknown'} source."
                )
            if stock_text:
                sections.append(f"- {stock_text}")
                logger(
                    "Final stock decision favoured the "
                    f"{stock_resolution.source if stock_resolution else 'unknown'} source."
                )
        else:
            sections.append(
                "Pricing and availability data were not available, so only descriptive insights are provided."
            )

        safety_note = (
            "If you need verified purchasing options or safety certifications, please consult official "
            "retail channels."
        )
        sections.append(safety_note)

        return "\n".join(sections)

    def _format_price(self, resolution: Optional[Resolution]) -> Optional[str]:
        if not resolution or resolution.value is None:
            return None
        symbol = self.config.currency_symbol
        value = resolution.value
        return f"Price: {symbol}{value:,.2f} (source: {resolution.source})"

    def _format_stock(self, resolution: Optional[Resolution]) -> Optional[str]:
        if not resolution or resolution.value is None:
            return None
        stock_value = int(resolution.value)
        availability = "In stock" if stock_value > 0 else "Out of stock"
        return f"{availability} — {stock_value} units available (source: {resolution.source})"

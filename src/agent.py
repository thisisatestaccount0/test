"""Agent orchestration module implementing the MCP decision flow."""
from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence

from langchain.memory import ConversationBufferMemory

try:  # pragma: no cover - compatibility shim for LangChain versions.
    from langchain.schema import BaseMessage
except ImportError:  # pragma: no cover
    from langchain_core.messages import BaseMessage  # type: ignore

from .prompts import SYSTEM_PROMPT
from .tools import DatabaseQueryTool, RetrieverTool

logger = logging.getLogger(__name__)


@dataclass
class IntentResult:
    """Represents the intent classification for a user query."""

    label: str
    confidence: float
    rationale: str


@dataclass
class PlanStep:
    """Single actionable step that the agent intends to perform."""

    action: str
    target: str
    rationale: str


@dataclass
class ToolResult:
    """Structured capture of an individual tool invocation outcome."""

    name: str
    success: bool
    content: Optional[str] = None
    error: Optional[str] = None

    @property
    def has_content(self) -> bool:
        """True when the tool call produced non-empty output."""

        return self.success and bool(self.content)


class AgentFlow:
    """Encapsulates the MCP decision workflow with LangChain primitives.

    The class coordinates four distinct phases for each query:

    1. **Intent analysis** — determine whether the user seeks numeric facts,
       descriptive context, or is referencing prior conversation turns.
    2. **Plan formulation** — translate the intent into explicit steps while
       respecting the "database over RAG" policy.
    3. **Tool execution** — run the selected tools (in parallel when both are
       required) and collect their outputs with fault tolerance.
    4. **Response synthesis** — merge memory and tool insights into a coherent
       answer, promoting database findings when conflicts appear.

    Conversation state is persisted using ``ConversationBufferMemory`` from
    LangChain, ensuring pronoun references can be resolved across turns.
    """

    def __init__(
        self,
        *,
        db_tool: Optional[DatabaseQueryTool] = None,
        rag_tool: Optional[RetrieverTool] = None,
        system_prompt: str = SYSTEM_PROMPT,
    ) -> None:
        self.db_tool = db_tool
        self.rag_tool = rag_tool
        self.system_prompt = system_prompt
        self._memory_lock = threading.Lock()
        self._memories: Dict[str, ConversationBufferMemory] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def run(self, query: str, session_id: str) -> str:
        """Process the incoming query through the MCP pipeline."""

        if not query:
            raise ValueError("Query must be a non-empty string.")
        if not session_id:
            raise ValueError("session_id must be provided to track memory.")

        memory = self._get_or_create_memory(session_id)

        logger.debug("Received query", extra={"session_id": session_id, "query": query})
        resolved_query = self._resolve_query_context(query, memory)
        intent = self._analyse_intent(resolved_query, memory)
        plan = self._build_plan(intent)
        tool_results = self._execute_plan(plan, resolved_query)
        response = self._synthesise_response(
            original_query=query,
            resolved_query=resolved_query,
            intent=intent,
            plan=plan,
            tool_results=tool_results,
            memory=memory,
        )

        memory.save_context({"input": query}, {"output": response})
        return response

    # ------------------------------------------------------------------
    # Memory management
    # ------------------------------------------------------------------
    def _get_or_create_memory(self, session_id: str) -> ConversationBufferMemory:
        """Return the memory buffer associated with the session."""

        with self._memory_lock:
            if session_id not in self._memories:
                logger.debug("Initialising new conversation memory", extra={"session_id": session_id})
                self._memories[session_id] = ConversationBufferMemory(
                    memory_key="history",
                    return_messages=True,
                    input_key="input",
                    output_key="output",
                )
            return self._memories[session_id]

    # ------------------------------------------------------------------
    # Intent analysis
    # ------------------------------------------------------------------
    def _analyse_intent(self, query: str, memory: ConversationBufferMemory) -> IntentResult:
        """Infer the dominant intent (database, retrieval, or memory)."""

        lower = query.lower()
        has_numeric_tokens = any(char.isdigit() for char in lower)
        db_keywords = {"average", "total", "count", "revenue", "number", "statistics"}
        is_db_query = has_numeric_tokens or any(word in lower for word in db_keywords)

        rag_keywords = {"describe", "explain", "context", "background", "detail"}
        is_rag_query = any(word in lower for word in rag_keywords)

        pronouns = {" it ", " they ", " them ", " their ", " this ", " that "}
        memory_available = self._memory_has_content(memory)
        references_memory = memory_available and any(pronoun in f" {lower} " for pronoun in pronouns)

        if references_memory:
            label = "memory"
            confidence = 0.85
            rationale = "Pronoun reference detected and prior conversation exists."
        elif is_db_query and is_rag_query:
            label = "hybrid"
            confidence = 0.8
            rationale = "Query mixes numeric keywords with descriptive language."
        elif is_db_query:
            label = "database"
            confidence = 0.75
            rationale = "Structured or numeric vocabulary present in the query."
        elif is_rag_query:
            label = "retrieval"
            confidence = 0.65
            rationale = "Descriptive language suggests unstructured context retrieval."
        else:
            label = "retrieval" if memory_available else "database"
            confidence = 0.4
            rationale = "No strong signals; defaulting based on available context."

        logger.debug(
            "Intent classification",
            extra={
                "intent": label,
                "confidence": confidence,
                "rationale": rationale,
            },
        )
        return IntentResult(label=label, confidence=confidence, rationale=rationale)

    def _memory_has_content(self, memory: ConversationBufferMemory) -> bool:
        """Return True when the memory already stores previous turns."""

        history = memory.load_memory_variables({}).get(memory.memory_key, [])
        return bool(history)

    # ------------------------------------------------------------------
    # Planning
    # ------------------------------------------------------------------
    def _build_plan(self, intent: IntentResult) -> List[PlanStep]:
        """Generate the series of steps required to answer the query."""

        plan: List[PlanStep] = []
        if intent.label == "memory":
            plan.append(
                PlanStep(
                    action="Consult conversation memory",
                    target="memory",
                    rationale="Pronoun reference identified; reuse stored facts.",
                )
            )
        elif intent.label == "database":
            plan.append(
                PlanStep(
                    action="Execute database query",
                    target="database",
                    rationale="Numeric or structured information requested.",
                )
            )
        elif intent.label == "retrieval":
            plan.append(
                PlanStep(
                    action="Retrieve descriptive context",
                    target="retrieval",
                    rationale="Qualitative explanation detected in request.",
                )
            )
        elif intent.label == "hybrid":
            plan.append(
                PlanStep(
                    action="Execute database query",
                    target="database",
                    rationale="Structured facts should be sourced first as per policy.",
                )
            )
            plan.append(
                PlanStep(
                    action="Retrieve descriptive context",
                    target="retrieval",
                    rationale="Complement numeric facts with narrative information.",
                )
            )

        plan.append(
            PlanStep(
                action="Synthesise response",
                target="response",
                rationale="Combine findings and apply conflict resolution rules.",
            )
        )
        logger.debug(
            "Generated plan",
            extra={
                "plan": [f"{step.target}:{step.action}" for step in plan],
            },
        )
        return plan

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------
    def _execute_plan(self, plan: Sequence[PlanStep], query: str) -> List[ToolResult]:
        """Execute plan steps that require tool usage and capture outcomes."""

        needs_db = any(step.target == "database" for step in plan)
        needs_rag = any(step.target == "retrieval" for step in plan)

        results: List[ToolResult] = []
        if not (needs_db or needs_rag):
            return results

        prepared_db_query = self._prepare_tool_query(query, target="database") if needs_db else None
        prepared_rag_query = self._prepare_tool_query(query, target="retrieval") if needs_rag else None

        from concurrent.futures import ThreadPoolExecutor, as_completed

        futures = {}
        with ThreadPoolExecutor(max_workers=2) as executor:
            if needs_db and prepared_db_query is not None:
                futures[executor.submit(self._call_database_tool, prepared_db_query)] = "database"
            if needs_rag and prepared_rag_query is not None:
                futures[executor.submit(self._call_retriever_tool, prepared_rag_query)] = "retriever"

            for future in as_completed(futures):
                name = futures[future]
                try:
                    result = future.result()
                except Exception as exc:  # noqa: BLE001
                    logger.exception("Tool execution failed", extra={"tool": name}, exc_info=exc)
                    result = ToolResult(name=name, success=False, error=str(exc))
                results.append(result)

        priority = {"database": 0, "retriever": 1}
        results.sort(key=lambda item: priority.get(item.name, 99))
        return results

    def _call_database_tool(
        self,
        query: str,
        parameters: Optional[Dict[str, float | int]] = None,
    ) -> ToolResult:
        """Invoke the database tool with defensive error handling."""

        if not self.db_tool:
            logger.warning("Database tool requested but not configured")
            return ToolResult(name="database", success=False, error="Database tool unavailable.")

        materialised_params = parameters or {}
        try:
            try:
                content = self.db_tool.run(query=query, parameters=materialised_params)
            except TypeError:
                content = self.db_tool.run(query)  # type: ignore[call-arg]
            logger.debug("Database tool success")
            return ToolResult(name="database", success=True, content=content)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Database tool failed", exc_info=exc)
            return ToolResult(name="database", success=False, error=str(exc))

    def _call_retriever_tool(self, query: str) -> ToolResult:
        """Invoke the RAG tool with defensive error handling."""

        if not self.rag_tool:
            logger.warning("Retriever tool requested but not configured")
            return ToolResult(name="retriever", success=False, error="Retriever tool unavailable.")

        try:
            try:
                content = self.rag_tool.run(query=query)
            except TypeError:
                content = self.rag_tool.run(query)  # type: ignore[call-arg]
            logger.debug("Retriever tool success")
            return ToolResult(name="retriever", success=True, content=content)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Retriever tool failed", exc_info=exc)
            return ToolResult(name="retriever", success=False, error=str(exc))

    def _prepare_tool_query(self, query: str, *, target: str) -> str:
        """Normalise the query payload for a specific tool invocation."""

        base = query.strip()
        context = ""
        if "\nContext:\n" in base:
            base, _, context = base.partition("\nContext:\n")
        if target == "database":
            if context.strip():
                return f"{base.strip()} (Context: {context.strip()})"
            return base.strip()
        if target == "retrieval":
            if context.strip():
                return f"{base.strip()}\nContext:\n{context.strip()}"
            return base.strip()
        return base

    # ------------------------------------------------------------------
    # Response synthesis
    # ------------------------------------------------------------------
    def _synthesise_response(
        self,
        *,
        original_query: str,
        resolved_query: str,
        intent: IntentResult,
        plan: Sequence[PlanStep],
        tool_results: Sequence[ToolResult],
        memory: ConversationBufferMemory,
    ) -> str:
        """Combine memory and tool outputs with policy-aware prioritisation."""

        db_result = self._select_result(tool_results, "database")
        rag_result = self._select_result(tool_results, "retriever")

        response_parts: List[str] = []
        response_parts.append(f"Question: {original_query}")
        if resolved_query != original_query:
            response_parts.append("Applied conversation context to resolve the request.")
        response_parts.append(f"Intent: {intent.label} ({intent.confidence:.0%} confidence).")

        if db_result and db_result.has_content:
            response_parts.append(f"According to the database: {db_result.content}")
        elif db_result and db_result.error:
            response_parts.append(f"Database lookup failed: {db_result.error}")

        if rag_result and rag_result.has_content:
            if db_result and db_result.has_content:
                response_parts.append(f"Additional context from retrieval (secondary to database): {rag_result.content}")
            else:
                response_parts.append(f"Context from retrieval: {rag_result.content}")
        elif rag_result and rag_result.error:
            response_parts.append(f"Retriever issue: {rag_result.error}")

        if db_result and db_result.has_content and rag_result and rag_result.has_content:
            response_parts.append("Conflicts resolved using database findings when discrepancies appear.")

        primary_prefixes = ("According", "Context", "Additional context")
        primary_content = any(part.startswith(primary_prefixes) for part in response_parts)
        memory_snippet = ""
        if intent.label == "memory" or not primary_content:
            memory_snippet = self._summarise_memory(memory)
            if memory_snippet:
                response_parts.append(f"From conversation memory: {memory_snippet}")

        if not any(result.has_content for result in tool_results if result) and not memory_snippet:
            response_parts.append("No definitive data was available; please clarify the request if possible.")

        response = "\n".join(response_parts)
        logger.debug("Synthesised response", extra={"response": response})
        return response

    def _select_result(self, results: Sequence[ToolResult], name: str) -> Optional[ToolResult]:
        """Return the first result matching the given name."""

        for result in results:
            if result.name == name:
                return result
        return None

    def _summarise_memory(self, memory: ConversationBufferMemory) -> str:
        """Produce a concise summary from the most recent memory entries."""

        history = memory.load_memory_variables({}).get(memory.memory_key, [])
        if not history:
            return ""

        last_messages = list(self._iter_last_messages(history, limit=4))
        return " | ".join(message.content for message in last_messages)

    def _resolve_query_context(self, query: str, memory: ConversationBufferMemory) -> str:
        """Attach prior conversation context when pronouns are present."""

        lower = query.lower()
        pronouns = {" it ", " they ", " them ", " their ", " this ", " that "}
        if any(pronoun in f" {lower} " for pronoun in pronouns):
            history = memory.load_memory_variables({}).get(memory.memory_key, [])
            if history:
                context = "\n".join(message.content for message in self._iter_last_messages(history, limit=3))
                resolved = f"{query}\nContext:\n{context}"
                logger.debug("Resolved pronoun reference", extra={"resolved_query": resolved})
                return resolved
        return query

    def _iter_last_messages(self, history: Iterable[BaseMessage], limit: int) -> Iterable[BaseMessage]:
        """Yield the most recent ``limit`` messages from the conversation."""

        collected: List[BaseMessage] = []
        for message in history:
            collected.append(message)
            if len(collected) > limit:
                collected.pop(0)
        return tuple(collected)


# ----------------------------------------------------------------------
# Module-level convenience helpers
# ----------------------------------------------------------------------
_default_agent = AgentFlow()


def configure_agent(*, db_tool: Optional[DatabaseQueryTool] = None, rag_tool: Optional[RetrieverTool] = None) -> None:
    """Configure the module-level agent singleton with the provided tools."""

    global _default_agent
    _default_agent = AgentFlow(db_tool=db_tool, rag_tool=rag_tool)


def run_agent(query: str, session_id: str) -> str:
    """Entry point used by external callers to process a user query."""

    if _default_agent is None:
        raise RuntimeError("Agent has not been configured. Call configure_agent first.")
    return _default_agent.run(query, session_id)


__all__ = ["AgentFlow", "configure_agent", "run_agent"]

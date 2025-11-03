"""Database tool backed by LangChain's SQLDatabase toolkit."""
from __future__ import annotations

import re
from typing import Dict, Mapping

from langchain.sql_database import SQLDatabase
from langchain.tools import BaseTool
from pydantic import BaseModel, Field, root_validator


class DatabaseQueryInput(BaseModel):
    """Schema describing the expected input payload for the database tool."""

    query: str = Field(
        ...,
        description=(
            "Read-only SQL SELECT statement. Named parameters should use :name syntax "
            "so they can be replaced safely."
        ),
    )
    parameters: Dict[str, float | int] = Field(
        default_factory=dict,
        description=(
            "Mapping of numeric values referenced by the query via :name placeholders."
        ),
    )

    @root_validator(pre=True)
    def _normalise_parameters(cls, values: Mapping[str, object]) -> Mapping[str, object]:
        """Ensure parameters always resolve to a mapping even when None is supplied."""

        params = values.get("parameters")
        if params is None:
            values["parameters"] = {}
        return values


class DatabaseQueryTool(BaseTool):
    """Execute read-only parameterised queries against a SQL database.

    The tool enforces the "database-first" policy by limiting statements to SELECT
    queries and only exposing numeric parameter replacements, preventing accidental
    destructive actions or injection of free-form text.
    """

    name: str = "database_query"
    description: str = (
        "Use this tool to answer structured or numeric questions. Provide a SELECT "
        "statement with optional :named parameters and supply numeric values via "
        "the parameters field."
    )
    args_schema: type[DatabaseQueryInput] = DatabaseQueryInput

    database: SQLDatabase

    def __init__(self, database: SQLDatabase, **kwargs: object) -> None:
        super().__init__(database=database, **kwargs)

    def _run(self, query: str, parameters: Mapping[str, float | int]) -> str:
        """Synchronously execute the safe query against the configured database."""

        rendered = self._render_query(query, parameters)
        return self.database.run(rendered)

    async def _arun(self, query: str, parameters: Mapping[str, float | int]) -> str:
        """Async execution is not supported for the current use case."""

        raise NotImplementedError("DatabaseQueryTool does not support asynchronous execution.")

    @staticmethod
    def _render_query(query: str, parameters: Mapping[str, float | int]) -> str:
        """Replace :named parameters with validated numeric values.

        The method performs strict checks to ensure only SELECT statements are
        allowed and that all placeholders are satisfied by numeric inputs. This
        keeps the interaction read-only and resilient to injection attempts.
        """

        if not query:
            raise ValueError("Query must be provided for database execution.")

        stripped = query.strip()
        if not stripped.lower().startswith("select"):
            raise ValueError("Only read-only SELECT statements are permitted.")

        rendered = stripped
        for key, value in parameters.items():
            if not isinstance(value, (int, float)):
                raise TypeError(
                    f"Parameter '{key}' must be numeric to satisfy the read-only policy."
                )
            placeholder = f":{key}"
            if placeholder not in rendered:
                raise ValueError(
                    f"Placeholder '{placeholder}' not found in query while preparing parameters."
                )
            rendered = rendered.replace(placeholder, str(value))

        leftover = re.search(r":[A-Za-z_][A-Za-z0-9_]*", rendered)
        if leftover:
            raise ValueError(
                "One or more SQL parameters were not provided. Ensure every :name placeholder has a value."
            )

        return rendered


__all__ = ["DatabaseQueryTool", "DatabaseQueryInput"]

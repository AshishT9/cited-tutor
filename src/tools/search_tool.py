"""The one function Gemini may call. It records what was retrieved, for the checker."""

import logging
from collections.abc import Callable
from typing import Any

from google.adk.tools.tool_context import ToolContext

from src.retrieval.bm25_index import Bm25Index

logger = logging.getLogger(__name__)
RETRIEVED_KEY = "retrieved_passages"


def build_search_tool(index: Bm25Index) -> Callable[..., dict[str, Any]]:
    def search_notes(query: str, tool_context: ToolContext) -> dict[str, Any]:
        """Search the course notes.

        Args:
            query: Key words from the question.
        """
        hits = [passage for passage, _ in index.search(query)]
        seen = tool_context.state.get(RETRIEVED_KEY, [])
        tool_context.state[RETRIEVED_KEY] = sorted({*seen, *(p.id for p in hits)})
        logger.info("Notes searched", extra={"hits": [p.id for p in hits]})
        return {"passages": [{"id": p.id, "title": p.title, "text": p.text} for p in hits]}

    return search_notes

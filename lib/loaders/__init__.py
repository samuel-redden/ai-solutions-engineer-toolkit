"""Data connectors and loaders.

Every loader returns the same thing: a list of `Document` objects. That
uniformity is the point — a chunker, an embedder, or a RAG pipeline downstream
never needs to know whether the bytes came from a PDF, a SharePoint site, or a
Slack export. Solve the parsing pain once, here.

`Document.metadata` carries the source-specific context (page number, URL,
author, last-modified) that you'll want later for citations and filtering.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Document:
    """A unit of loaded content. The common currency across all loaders."""

    content: str
    source: str  # path, URL, or identifier the content came from
    metadata: dict[str, Any] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.content)


# Concrete loaders are imported lazily — each pulls a heavy optional dep.
__all__ = ["Document"]

"""Vector stores — one interface, five backends.

Clients arrive with a vector DB already chosen (or mandated). Rather than
rewrite the RAG pipeline each time, every store implements `VectorStore`, so
the pipeline code is identical whether the backend is Pinecone or pgvector.

Backends and when each tends to win:
  - `chroma`   — local, zero-infra. Demos, POCs, tests. The default here.
  - `pgvector` — the client already runs Postgres and wants one fewer system.
  - `pinecone` — managed, scales without ops, fastest path to production SaaS.
  - `qdrant`   — strong filtered search; self-hostable for data-residency.
  - `weaviate` — built-in hybrid search and modules.

This file defines the interface and ships the Chroma implementation so the
library runs with no external service. The other four follow the same shape;
add them per engagement.
"""

from __future__ import annotations

import abc
import os
from dataclasses import dataclass, field
from typing import Any


@dataclass
class VectorRecord:
    """A stored item: an id, its embedding, the text, and metadata."""

    id: str
    embedding: list[float]
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SearchResult:
    """One hit from a query, with a similarity score (higher = closer)."""

    id: str
    text: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)


class VectorStore(abc.ABC):
    """Common interface. RAG pipelines depend on this, never on a concrete DB."""

    @abc.abstractmethod
    def upsert(self, records: list[VectorRecord]) -> None: ...

    @abc.abstractmethod
    def query(self, embedding: list[float], *, top_k: int = 5,
              filter: dict[str, Any] | None = None) -> list[SearchResult]: ...

    @abc.abstractmethod
    def delete(self, ids: list[str]) -> None: ...


class ChromaStore(VectorStore):
    """Local, persistent Chroma store. Zero infrastructure — good for POCs."""

    def __init__(self, collection: str = "default", persist_dir: str | None = None):
        import chromadb

        persist_dir = persist_dir or os.getenv("CHROMA_PERSIST_DIR", "./.chroma")
        self._client = chromadb.PersistentClient(path=persist_dir)
        self._col = self._client.get_or_create_collection(collection)

    def upsert(self, records: list[VectorRecord]) -> None:
        if not records:
            return
        self._col.upsert(
            ids=[r.id for r in records],
            embeddings=[r.embedding for r in records],
            documents=[r.text for r in records],
            metadatas=[r.metadata or {"_": ""} for r in records],
        )

    def query(self, embedding, *, top_k=5, filter=None) -> list[SearchResult]:
        res = self._col.query(
            query_embeddings=[embedding], n_results=top_k, where=filter or None
        )
        results: list[SearchResult] = []
        ids = res["ids"][0]
        for i, _id in enumerate(ids):
            # Chroma returns L2 distance; convert to a similarity (higher=better).
            distance = res["distances"][0][i]
            results.append(SearchResult(
                id=_id,
                text=res["documents"][0][i],
                score=1.0 / (1.0 + distance),
                metadata=res["metadatas"][0][i] or {},
            ))
        return results

    def delete(self, ids: list[str]) -> None:
        if ids:
            self._col.delete(ids=ids)


def get_store(backend: str = "chroma", **kwargs) -> VectorStore:
    """Factory. Only `chroma` ships here; register others as you implement them."""
    backend = backend.lower()
    if backend == "chroma":
        return ChromaStore(**kwargs)
    raise NotImplementedError(
        f"Store {backend!r} not implemented in this scaffold. "
        "Implement it against the VectorStore interface — see the README."
    )

"""Embedders — text -> vector.

One interface, swappable backends. The backend choice is an engagement
decision driven by the same forces as the provider choice: procurement,
data-residency, and cost.

  - `openai`     — `text-embedding-3-*`. Strong default, cheap, hosted.
  - `bedrock`    — Titan / Cohere embeddings on AWS. For AWS-locked clients.
  - `local`      — `sentence-transformers`, runs on the client's own hardware.
                   The answer when data cannot leave the building at all.

Whatever you pick, embed *queries and documents with the same model*. Mixing
models silently destroys retrieval quality — the vectors aren't comparable.
"""

from __future__ import annotations

import os
from typing import Protocol


class Embedder(Protocol):
    """Structural interface every embedder satisfies."""

    dimensions: int

    def embed(self, texts: list[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class OpenAIEmbedder:
    """OpenAI embeddings. Also works against OpenAI-compatible endpoints."""

    def __init__(self, model: str = "text-embedding-3-small", api_key: str | None = None):
        from openai import OpenAI

        self.model = model
        self.dimensions = 1536 if "small" in model else 3072
        self._client = OpenAI(api_key=api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        # The API accepts batches; one call per batch keeps it fast and cheap.
        resp = self._client.embeddings.create(model=self.model, input=texts)
        return [d.embedding for d in resp.data]

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text])[0]


class LocalEmbedder:
    """On-device embeddings via sentence-transformers. No data leaves the host."""

    def __init__(self, model: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer

        self._model = SentenceTransformer(model)
        self.dimensions = self._model.get_sentence_embedding_dimension()

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self._model.encode(texts, convert_to_numpy=True).tolist()

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text])[0]


def get_embedder(provider: str | None = None, **kwargs) -> Embedder:
    """Factory — defaults to EMBEDDING_PROVIDER / EMBEDDING_MODEL from .env."""
    provider = (provider or os.getenv("EMBEDDING_PROVIDER", "openai")).lower()
    model = kwargs.pop("model", None) or os.getenv("EMBEDDING_MODEL")

    if provider == "openai":
        return OpenAIEmbedder(model=model or "text-embedding-3-small", **kwargs)
    if provider == "local":
        return LocalEmbedder(model=model or "all-MiniLM-L6-v2")
    raise ValueError(f"Unknown embedding provider {provider!r} (expected: openai, local)")

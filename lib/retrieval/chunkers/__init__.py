"""Chunking strategies.

Chunking is the most under-rated lever in RAG. Chunk too large and retrieval
returns paragraphs of irrelevance that dilute the prompt; too small and you
sever the context a passage needs to make sense. There is no universal best —
it depends on the documents and the queries — so this module offers three
strategies behind one `Chunk` return type.

  - `chunk_by_tokens`     — fixed token windows with overlap. Predictable cost,
                            ignores structure. Fine for uniform prose.
  - `chunk_by_sentences`  — groups whole sentences up to a budget. Never splits
                            mid-sentence. Good default for articles and reports.
  - `chunk_recursive`     — splits on a hierarchy of separators (paragraphs ->
                            lines -> sentences -> words). Respects document
                            structure best; the right default for mixed corpora.

Overlap exists so a fact spanning a chunk boundary still lands intact in at
least one chunk. ~10–20% of chunk size is the usual range.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from lib.utils.token_counting import estimate_tokens


@dataclass
class Chunk:
    """A retrievable slice of a document."""

    text: str
    index: int  # position within the source document
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def token_estimate(self) -> int:
        return estimate_tokens(self.text)


def chunk_by_tokens(text: str, *, chunk_tokens: int = 512, overlap_tokens: int = 64,
                    metadata: dict[str, Any] | None = None) -> list[Chunk]:
    """Fixed-size token windows. Uses word count as a cheap token proxy."""
    words = text.split()
    if not words:
        return []
    # ~1.3 words per token for English — convert the budget into words.
    step = max(1, int((chunk_tokens - overlap_tokens) * 1.3))
    window = max(step, int(chunk_tokens * 1.3))

    chunks: list[Chunk] = []
    for i, start in enumerate(range(0, len(words), step)):
        piece = " ".join(words[start : start + window])
        if piece:
            chunks.append(Chunk(text=piece, index=i, metadata=dict(metadata or {})))
        if start + window >= len(words):
            break
    return chunks


def chunk_by_sentences(text: str, *, max_tokens: int = 512,
                       metadata: dict[str, Any] | None = None) -> list[Chunk]:
    """Group whole sentences up to `max_tokens`. Never splits a sentence."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks: list[Chunk] = []
    buffer: list[str] = []
    budget = 0

    for sentence in sentences:
        cost = estimate_tokens(sentence)
        if buffer and budget + cost > max_tokens:
            chunks.append(Chunk(" ".join(buffer), len(chunks), dict(metadata or {})))
            buffer, budget = [], 0
        buffer.append(sentence)
        budget += cost
    if buffer:
        chunks.append(Chunk(" ".join(buffer), len(chunks), dict(metadata or {})))
    return chunks


def chunk_recursive(text: str, *, max_tokens: int = 512, overlap_tokens: int = 64,
                    metadata: dict[str, Any] | None = None) -> list[Chunk]:
    """Recursively split on a separator hierarchy, preserving structure.

    Tries the coarsest separator first (blank lines = paragraphs) and only
    descends to finer ones for pieces still over budget. This keeps related
    content together far better than blind token windows.
    """
    separators = ["\n\n", "\n", ". ", " "]

    def _split(segment: str, sep_idx: int) -> list[str]:
        if estimate_tokens(segment) <= max_tokens:
            return [segment]
        if sep_idx >= len(separators):
            return [segment]  # un-splittable; emit oversized rather than drop
        pieces = segment.split(separators[sep_idx])
        out: list[str] = []
        for piece in pieces:
            out.extend(_split(piece, sep_idx + 1))
        return out

    raw = [s for s in _split(text.strip(), 0) if s.strip()]

    # Greedily merge adjacent fragments back up toward the budget, with overlap.
    chunks: list[Chunk] = []
    buffer: list[str] = []
    budget = 0
    for piece in raw:
        cost = estimate_tokens(piece)
        if buffer and budget + cost > max_tokens:
            chunks.append(Chunk(" ".join(buffer), len(chunks), dict(metadata or {})))
            # carry the tail of this chunk forward as overlap
            tail, tail_cost = [], 0
            for prev in reversed(buffer):
                tail_cost += estimate_tokens(prev)
                tail.insert(0, prev)
                if tail_cost >= overlap_tokens:
                    break
            buffer, budget = tail, tail_cost
        buffer.append(piece)
        budget += cost
    if buffer:
        chunks.append(Chunk(" ".join(buffer), len(chunks), dict(metadata or {})))
    return chunks

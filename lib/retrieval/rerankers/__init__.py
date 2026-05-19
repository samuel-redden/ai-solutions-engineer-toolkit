"""Rerankers — second-stage relevance scoring.

Vector search is fast but approximate: it finds *embedding-similar* passages,
which is not the same as *relevant* ones. A reranker fixes this. Retrieve a
wide net (top-30) cheaply with the vector store, then have a cross-encoder
score each candidate against the query directly and keep the best top-5.

Why it works: the embedder sees the query and the document separately; a
cross-encoder sees them *together* and can judge actual relevance. The cost is
latency, so reranking only the shortlist — not the whole corpus — is the trick.

Backends: a hosted reranker (Cohere Rerank, Voyage) or a local cross-encoder
(`sentence-transformers`). This ships the local one so the library has no
hard SaaS dependency.
"""

from __future__ import annotations

from dataclasses import dataclass

from lib.retrieval.stores import SearchResult


@dataclass
class RerankedResult:
    """A search result re-scored by the reranker, keeping the original score."""

    result: SearchResult
    rerank_score: float


class CrossEncoderReranker:
    """Local cross-encoder reranker. No data leaves the host."""

    def __init__(self, model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        from sentence_transformers import CrossEncoder

        self._model = CrossEncoder(model)

    def rerank(self, query: str, results: list[SearchResult], *,
               top_k: int = 5) -> list[RerankedResult]:
        """Re-score `results` against `query`; return the best `top_k`."""
        if not results:
            return []
        pairs = [(query, r.text) for r in results]
        scores = self._model.predict(pairs)
        ranked = sorted(
            (RerankedResult(r, float(s)) for r, s in zip(results, scores, strict=False)),
            key=lambda x: x.rerank_score,
            reverse=True,
        )
        return ranked[:top_k]

"""Hybrid search RAG — dense vectors + sparse keyword, fused.

Dense (embedding) retrieval understands *meaning* but misses *exact tokens*:
product codes, error numbers, person names, rare acronyms. Sparse (BM25/keyword)
retrieval is the mirror image — great on exact tokens, blind to paraphrase.

Hybrid search runs both and fuses the rankings. The fusion here is Reciprocal
Rank Fusion (RRF): each result scores `sum(1 / (k + rank))` across the lists it
appears in. RRF needs no score normalization between the two systems — it only
looks at rank position — which is why it is the robust default.

Runnable standalone: `python patterns/rag/hybrid-search/main.py`.
"""

from __future__ import annotations

import math
import re
from collections import Counter

from dotenv import load_dotenv

from lib.providers import Message, Role, get_provider
from lib.retrieval.embedders import get_embedder
from lib.retrieval.stores import VectorRecord, get_store

load_dotenv()

CORPUS = {
    "err-4711": "Error E-4711 indicates a TLS handshake failure caused by an "
                "expired intermediate certificate. Rotate the cert chain.",
    "err-general": "Connection errors are often transient. Retry with backoff "
                   "before escalating to on-call.",
    "rotate": "Certificate rotation should be automated via cert-manager so "
              "intermediate certificates never reach expiry in production.",
}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9-]+", text.lower())


class BM25:
    """Minimal BM25 keyword index — the sparse half of hybrid search."""

    def __init__(self, docs: dict[str, str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = {d: tokenize(t) for d, t in docs.items()}
        self.avg_len = sum(len(t) for t in self.docs.values()) / len(self.docs)
        self.df: Counter = Counter()
        for tokens in self.docs.values():
            self.df.update(set(tokens))
        self.n = len(self.docs)

    def search(self, query: str, top_k: int = 5) -> list[str]:
        q = tokenize(query)
        scored: list[tuple[str, float]] = []
        for doc_id, tokens in self.docs.items():
            tf = Counter(tokens)
            score = 0.0
            for term in q:
                if term not in tf:
                    continue
                idf = math.log(1 + (self.n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                denom = tf[term] + self.k1 * (1 - self.b + self.b * len(tokens) / self.avg_len)
                score += idf * (tf[term] * (self.k1 + 1)) / denom
            if score > 0:
                scored.append((doc_id, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [d for d, _ in scored[:top_k]]


def reciprocal_rank_fusion(rankings: list[list[str]], *, k: int = 60) -> list[str]:
    """Fuse multiple ranked id-lists into one. The core of hybrid search."""
    scores: Counter = Counter()
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking):
            scores[doc_id] += 1.0 / (k + rank)
    return [doc_id for doc_id, _ in scores.most_common()]


def main() -> None:
    embedder = get_embedder()
    store = get_store("chroma", collection="hybrid-demo")
    store.upsert([
        VectorRecord(id=d, embedding=embedder.embed_query(t), text=t)
        for d, t in CORPUS.items()
    ])
    bm25 = BM25(CORPUS)
    llm = get_provider()

    # This query has both an exact token ("E-4711") and a concept ("fix").
    query = "how do I fix error E-4711"

    dense = [r.id for r in store.query(embedder.embed_query(query), top_k=3)]
    sparse = bm25.search(query, top_k=3)
    fused = reciprocal_rank_fusion([dense, sparse])

    print(f"Dense ranking:  {dense}")
    print(f"Sparse ranking: {sparse}")
    print(f"Fused ranking:  {fused}\n")

    context = "\n".join(f"[{d}] {CORPUS[d]}" for d in fused[:2])
    resp = llm.complete(
        [Message(Role.USER, f"Context:\n{context}\n\nQuestion: {query}")],
        system="Answer from context only. Cite source ids.",
        temperature=0.0,
    )
    print(f"Answer: {resp.text}")


if __name__ == "__main__":
    main()

"""Retrieval: chunking, embedding, vector storage, reranking.

Retrieval is where most RAG systems live or die. A great model on top of bad
retrieval is a confident wrong answer; a modest model on top of good retrieval
is useful. So this package gets the same uniform-interface treatment as
`lib.providers` — swap Pinecone for pgvector without touching pipeline code.

Pipeline shape:

    Document(s) -> chunk -> embed -> store.upsert
    query -> embed -> store.query -> (optional) rerank -> context
"""

from .chunkers import chunk_by_sentences, chunk_by_tokens, chunk_recursive

__all__ = ["chunk_recursive", "chunk_by_tokens", "chunk_by_sentences"]

# Template — new RAG project

Starting point for a retrieval-augmented generation engagement.

## What to copy in

| Need              | Source |
|-------------------|--------|
| The RAG loop      | `patterns/rag/basic-rag/` → harden toward `hybrid-search/` |
| Data ingestion    | `lib/loaders/` for the client's sources |
| Chunking          | `lib/retrieval/chunkers/` |
| Embeddings        | `lib/retrieval/embedders/` |
| Vector store      | `lib/retrieval/stores/` — pick the client's DB |
| Reranking         | `lib/retrieval/rerankers/` |
| Serving           | `demos/fastapi-service/` as the API skeleton |
| Guardrails        | `lib/guardrails/` |

## Build order

1. **Ingest** a real sample of the client's documents. Real data, not synthetic.
2. **Build the eval set first** (`evals/datasets/`) — the scoreboard before the
   tuning.
3. **Get `basic-rag` working** end to end against the real corpus.
4. **Measure**, then add hybrid search and reranking — each justified by an
   eval gain.
5. **Add citations** — every claim traceable to a source chunk.
6. **Harden** per `docs/playbooks/production.md`.

## Decisions to make early

- Which vector store? (Client preference / procurement usually decides.)
- Chunking strategy — depends on the document types; try `chunk_recursive` first.
- Embedding model — and whether data may leave the client's environment.

See `docs/architecture/reference-rag-architecture.md` for the target shape.

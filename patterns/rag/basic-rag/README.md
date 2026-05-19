# Basic RAG

The minimum viable retrieval-augmented generation loop.

## What it does

```
ingest:  documents -> chunk -> embed -> vector store
query:   question  -> embed -> retrieve top-k -> prompt with context -> answer
```

## Run it

```bash
python patterns/rag/basic-rag/main.py
```

Needs only an embedding key and a model key in `.env`. The corpus is in-script
and the vector store is local Chroma, so there's nothing else to set up.

## When to reach for this

- A first POC, to show grounded answers within a day.
- A baseline. Measure it with `evals/`, then justify every added component by
  the accuracy it buys.

## When NOT to

This pattern intentionally omits everything that makes RAG production-grade:

| Missing            | Symptom it causes                          | Pattern that fixes it |
|--------------------|--------------------------------------------|-----------------------|
| Reranking          | Embedding-similar but irrelevant chunks    | `hybrid-search/`      |
| Keyword/hybrid     | Misses exact terms, IDs, acronyms          | `hybrid-search/`      |
| Query decomposition| Fails on multi-part questions              | `multi-hop/`          |
| Citations & spans  | Can't point to *where* in a document       | extend `build_context`|

## Known failure modes

- **Lost in the middle** — with many chunks, the model under-weights ones in
  the middle of the context. Keep `top_k` small or rerank.
- **Chunk-boundary facts** — a fact split across two chunks may not retrieve.
  Mitigated by overlap in `chunk_recursive`, not eliminated.
- **No-answer honesty** — depends entirely on the system prompt. The third
  demo question exercises this; verify it in your eval set.

# RAG patterns

Retrieval-augmented generation: ground the model in data retrieved at query
time. Three implementations, in order of sophistication.

| Pattern          | Adds                                  | Reach for it when |
|------------------|---------------------------------------|-------------------|
| `basic-rag/`     | chunk → embed → retrieve → answer      | First POC, baseline. |
| `hybrid-search/` | BM25 keyword + dense, fused with RRF   | Queries with exact tokens (IDs, codes, names). |
| `multi-hop/`     | query decomposition + per-hop retrieval| Questions needing facts from multiple documents. |

Each `main.py` runs standalone against a tiny in-script corpus and a local
Chroma store — only model/embedding keys in `.env` are required.

## The one thing to remember

**Retrieval quality dominates RAG accuracy.** A frontier model on bad retrieval
produces confident wrong answers. Spend your effort on chunking, hybrid search,
and reranking before you spend it on prompt wording or a bigger model.

## Production checklist

Before any RAG system ships:

- [ ] Hybrid search (`hybrid-search/`) — pure vector search misses exact terms.
- [ ] Reranking (`lib/retrieval/rerankers/`) — retrieve wide, rerank to narrow.
- [ ] Citations — every claim traceable to a source chunk.
- [ ] Graceful "not in the documents" — measured in the eval set.
- [ ] Retrieved content treated as untrusted — see `lib/guardrails/prompt_injection`.
- [ ] An eval set in `evals/datasets/` with retrieval *and* answer scoring.

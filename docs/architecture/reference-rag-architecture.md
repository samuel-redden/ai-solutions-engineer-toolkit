# Reference architecture — production RAG system

The default architecture to start a RAG engagement from. Adapt per client;
the shape holds across most of them.

## Diagram

```mermaid
flowchart LR
    U[User] -->|authenticated request| API[API service]
    API --> GR[Guardrails<br/>injection / PII]
    GR --> RET[Retriever]
    RET --> VS[(Vector store)]
    RET --> RR[Reranker]
    RR --> LLM[Model provider<br/>via abstraction layer]
    LLM --> OUT[Output validation]
    OUT --> API
    API -->|response| U

    subgraph Ingestion (offline)
        SRC[Sources<br/>PDF / SharePoint / Confluence / S3] --> LD[Loaders]
        LD --> CH[Chunker]
        CH --> EM[Embedder]
        EM --> VS
    end

    API -.traces / cost / audit.-> OBS[(Observability)]
```

## Components and where they live in this repo

| Component       | Implementation |
|-----------------|----------------|
| API service     | `demos/fastapi-service/` |
| Guardrails      | `lib/guardrails/` |
| Loaders         | `lib/loaders/` |
| Chunker         | `lib/retrieval/chunkers/` |
| Embedder        | `lib/retrieval/embedders/` |
| Vector store    | `lib/retrieval/stores/` |
| Reranker        | `lib/retrieval/rerankers/` |
| Model provider  | `lib/providers/` |
| Output validation | `lib/guardrails/output_validation` |
| Observability   | `lib/observability/` |

## Key decisions baked in

- **Ingestion is offline and separate from serving.** Embedding a corpus is a
  batch job (the `worker` image); it must not sit in the request path.
- **The provider is behind the abstraction layer.** Swapping Anthropic ↔
  Bedrock ↔ Vertex is a config change.
- **Guardrails wrap the model on both sides** — screen input, validate output.
- **Every request emits a trace, a cost record, and an audit event.**

## Diagram conventions

Architecture diagrams in this repo are authored in Mermaid (renders in
Markdown, diffs in git, no binary files) or draw.io for richer client-facing
versions. Keep a Mermaid source even when delivering a polished draw.io export.

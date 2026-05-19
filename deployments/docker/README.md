# Docker deployments

Reference container images and a local stack.

## Images

| Image         | Entry point                  | Purpose |
|---------------|------------------------------|---------|
| `api-service` | FastAPI RAG service          | The synchronous request path. |
| `worker`      | document pipeline / batch jobs | Async processing, ingestion, evals. |

Both are multi-stage (deps built separately from the runtime layer) and run as
a **non-root user** — a baseline you want in place before a client security
review, not after.

## Local stack

```bash
docker compose -f deployments/docker/docker-compose.yml up
```

Brings up the API, a worker, Qdrant (vector store), and Postgres+pgvector — a
complete local RAG environment. Secrets are read from the repo-root `.env`;
nothing sensitive is baked into an image.

## Build a single image

```bash
docker build -f deployments/docker/api-service/Dockerfile -t ai-api:dev .
```

(Build context is the repo root so the image can copy `lib/`.)

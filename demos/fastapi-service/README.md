# FastAPI service demo

A production-shaped RAG endpoint — the form a client's feature actually ships
in, not just a demo.

## Run

```bash
pip install -e ".[demos]"
uvicorn demos.fastapi-service.main:app --reload
# interactive docs at http://localhost:8000/docs
```

```bash
curl -X POST http://localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question": "What is retrieval-augmented generation?"}'
```

## What it demonstrates beyond a demo

| Concern         | How |
|-----------------|-----|
| Typed contracts | Pydantic request/response models. |
| Input safety    | Prompt-injection screen + PII redaction before the model. |
| Cost visibility | `CostTracker` — every response reports its USD cost. |
| Tracing         | `trace()` span around the request. |
| Ops             | `/health` probe for load balancers and k8s. |

## Deploying

This pairs directly with `deployments/docker/api-service/` (containerize it)
and `deployments/kubernetes/` (run it). The `/health` endpoint is already
wired for k8s liveness/readiness probes.

## To make it real

- Add a retrieval step (`lib/retrieval/`) before the model call.
- Add authentication — an API key or JWT dependency on `/query`.
- Move `CostTracker` state to a shared store so it survives multiple workers.

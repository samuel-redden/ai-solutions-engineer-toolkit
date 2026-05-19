"""FastAPI service demo — a production-shaped RAG endpoint.

Where the Streamlit and Gradio demos are for *showing*, this is for *handing
over*: the shape a client's RAG feature actually ships in. It demonstrates the
non-negotiables a demo skips:

  - typed request/response models (Pydantic)
  - a guardrail check on input before the model ever sees it
  - per-request cost tracking and tracing
  - a health endpoint for load balancers and k8s probes

Run:  uvicorn demos.fastapi-service.main:app --reload
Docs: http://localhost:8000/docs
"""

from __future__ import annotations

import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from lib.guardrails import is_likely_injection, redact_pii
from lib.observability import CostTracker, get_logger
from lib.observability.tracing import trace
from lib.providers import Message, Role, get_provider

load_dotenv()
log = get_logger("fastapi-service")
app = FastAPI(title="AI Solutions — RAG service", version="0.1.0")


class QueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(default_factory=lambda: uuid.uuid4().hex)


class QueryResponse(BaseModel):
    answer: str
    session_id: str
    cost_usd: float
    tokens: int


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe. Keep it dependency-free so it stays fast and honest."""
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest) -> QueryResponse:
    """Answer a question. Demonstrates the full guarded request path."""
    # 1. Guardrail: reject likely prompt injection before spending a token.
    if is_likely_injection(req.question):
        log.warning("rejected likely injection", extra={"session": req.session_id})
        raise HTTPException(status_code=400, detail="Input failed safety screening.")

    # 2. Redact PII from the input so it never reaches the provider or logs.
    safe_question, pii = redact_pii(req.question)
    if pii:
        log.info("redacted PII from input", extra={"count": len(pii)})

    tracker = CostTracker(session_id=req.session_id)
    llm = get_provider()

    # 3. Answer, traced end to end. (Wire real retrieval in for a client.)
    with trace("query", session=req.session_id):
        resp = llm.complete(
            [Message(Role.USER, safe_question)],
            system="You are a helpful assistant. Be concise and accurate.",
            temperature=0.0,
            max_tokens=600,
        )
    record = tracker.record(resp.usage, resp.model, resp.provider, label="api-query")

    return QueryResponse(
        answer=resp.text,
        session_id=req.session_id,
        cost_usd=record.cost_usd,
        tokens=resp.usage.total_tokens,
    )

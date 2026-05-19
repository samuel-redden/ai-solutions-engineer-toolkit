"""AWS Lambda handler — RAG query as a serverless function.

Serverless suits spiky, low-baseline AI workloads: you pay per invocation, not
for idle capacity. The trade-offs to design around:

  - **Cold starts.** First call after idle loads the runtime + deps. Keep the
    package lean; for latency-sensitive paths use provisioned concurrency.
  - **Timeout.** A model call can take 10-30s+. Set the Lambda timeout above
    the model's worst case (and the API Gateway 29s limit if fronted by one).
  - **No local state.** `CostTracker`'s file log won't persist — point it at
    CloudWatch or a DB instead.

Deploy via SAM, the Serverless Framework, or container image (reuse
`deployments/docker/api-service/Dockerfile` as a base). Secrets come from AWS
Secrets Manager or encrypted env vars — never plaintext.
"""

from __future__ import annotations

import json
from typing import Any

from lib.guardrails import is_likely_injection
from lib.providers import Message, Role, get_provider


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """API Gateway proxy integration handler."""
    try:
        body = json.loads(event.get("body") or "{}")
        question = (body.get("question") or "").strip()
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body."})

    if not question:
        return _response(400, {"error": "Missing 'question'."})
    if is_likely_injection(question):
        return _response(400, {"error": "Input failed safety screening."})

    llm = get_provider()
    resp = llm.complete(
        [Message(Role.USER, question)],
        system="You are a helpful, concise assistant.",
        temperature=0.0,
        max_tokens=600,
    )
    return _response(200, {"answer": resp.text, "tokens": resp.usage.total_tokens})


def _response(status: int, body: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }

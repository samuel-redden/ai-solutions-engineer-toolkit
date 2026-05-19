"""Token and cost tracking.

"What will this cost at scale?" is asked in essentially every engagement. The
honest answer requires real per-request data, not a back-of-envelope guess —
so this module both *estimates* (before you build) and *records* (once you have).

Pricing lives in `PRICING` below as USD per **million** tokens. It dates fast;
treat it as a starting point and confirm against the provider's current page
before quoting a client a number. The `cached_input` column matters: prompt
caching can cut input cost by ~90% on repeated prefixes, which materially
changes the scale answer for RAG and agent workloads.

Records are appended as JSON lines to `COST_LOG_PATH` so they survive process
restarts and can be analysed later (see `scripts/estimate-costs.py`).
"""

from __future__ import annotations

import json
import os
import threading
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from lib.providers.base import Usage

# USD per 1,000,000 tokens. (input, cached_input, output). Verify before quoting.
PRICING: dict[str, tuple[float, float, float]] = {
    # Anthropic
    "claude-opus-4-7":                    (15.00, 1.50, 75.00),
    "claude-sonnet-4-6":                  (3.00,  0.30, 15.00),
    "claude-haiku-4-5":                   (0.80,  0.08,  4.00),
    # OpenAI
    "gpt-4o":                             (2.50,  1.25, 10.00),
    "gpt-4o-mini":                        (0.15,  0.075, 0.60),
    # Google
    "gemini-2.0-flash":                   (0.10,  0.025, 0.40),
    # Open-source (self-hosted) — compute cost is infra, not per-token.
    "_default":                           (0.0,   0.0,   0.0),
}


def _rate(model: str) -> tuple[float, float, float]:
    """Best-effort price lookup; prefix-matches model families before defaulting."""
    if model in PRICING:
        return PRICING[model]
    for known, rate in PRICING.items():
        if known != "_default" and model.startswith(known):
            return rate
    return PRICING["_default"]


def estimate_cost(usage: Usage, model: str) -> float:
    """USD cost of one request. Cached input is billed at the cheaper rate."""
    in_rate, cached_rate, out_rate = _rate(model)
    fresh_input = max(0, usage.input_tokens - usage.cached_input_tokens)
    return (
        fresh_input / 1e6 * in_rate
        + usage.cached_input_tokens / 1e6 * cached_rate
        + usage.output_tokens / 1e6 * out_rate
    )


@dataclass
class CostRecord:
    """One billable request, flushed to the cost log."""

    timestamp: float
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cached_input_tokens: int
    cost_usd: float
    session_id: str = ""
    user_id: str = ""
    label: str = ""  # free-form: which pattern / endpoint produced this


@dataclass
class CostTracker:
    """Accumulates cost per session and per user, and persists each request.

    Usage:
        tracker = CostTracker(session_id="demo", user_id="alice")
        resp = llm.complete(...)
        tracker.record(resp.usage, resp.model, resp.provider, label="rag-query")
        print(tracker.session_total_usd)
    """

    session_id: str = ""
    user_id: str = ""
    log_path: str = field(default_factory=lambda: os.getenv("COST_LOG_PATH", "./logs/costs.jsonl"))
    alert_threshold_usd: float = field(
        default_factory=lambda: float(os.getenv("COST_ALERT_USD_PER_SESSION", "5.0"))
    )

    session_total_usd: float = 0.0
    request_count: int = 0
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def record(self, usage: Usage, model: str, provider: str, *, label: str = "") -> CostRecord:
        """Cost a request, update running totals, append to the log."""
        cost = estimate_cost(usage, model)
        record = CostRecord(
            timestamp=time.time(),
            provider=provider,
            model=model,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cached_input_tokens=usage.cached_input_tokens,
            cost_usd=round(cost, 6),
            session_id=self.session_id,
            user_id=self.user_id,
            label=label,
        )
        with self._lock:
            self.session_total_usd += cost
            self.request_count += 1
            self._persist(record)
            if self.session_total_usd >= self.alert_threshold_usd:
                # Hook a real alert (PagerDuty, Slack) here in production.
                print(f"[cost] session {self.session_id!r} crossed "
                      f"${self.alert_threshold_usd:.2f} (now ${self.session_total_usd:.4f})")
        return record

    def _persist(self, record: CostRecord) -> None:
        path = Path(self.log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(asdict(record)) + "\n")

    def summary(self) -> dict[str, float | int]:
        """Session-level rollup — drop straight into a client cost report."""
        avg = self.session_total_usd / self.request_count if self.request_count else 0.0
        return {
            "requests": self.request_count,
            "total_usd": round(self.session_total_usd, 4),
            "avg_usd_per_request": round(avg, 6),
        }

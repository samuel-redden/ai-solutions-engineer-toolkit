"""Tracing — capture what actually happened on a request.

A trace is a tree of spans: the request is the root, each LLM call / retrieval
/ tool invocation is a child. When a production agent misbehaves, the trace is
how you find out *why* without re-running anything.

This module is backend-agnostic. `TRACING_BACKEND` in `.env` selects where
spans go:
  - `none`     — spans are collected in memory only (good for tests/demos)
  - `langfuse` — emit to Langfuse
  - `langsmith`— emit to LangSmith
  - `arize`    — emit to Arize Phoenix

The local in-memory tracer is always available so patterns and demos don't
require a SaaS account to run. Wire a real backend by implementing the two
`_emit_*` hooks; the public API (`trace`, `Tracer`, `Span`) stays the same.
"""

from __future__ import annotations

import contextlib
import os
import time
import uuid
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Span:
    """One unit of work inside a trace."""

    name: str
    span_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    parent_id: str | None = None
    start: float = field(default_factory=time.time)
    end: float | None = None
    attributes: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    @property
    def duration_ms(self) -> float | None:
        return None if self.end is None else round((self.end - self.start) * 1000, 2)


class Tracer:
    """Collects spans for one trace and emits them to the configured backend."""

    def __init__(self, trace_id: str | None = None, backend: str | None = None):
        self.trace_id = trace_id or uuid.uuid4().hex
        self.backend = backend or os.getenv("TRACING_BACKEND", "none")
        self.spans: list[Span] = []
        self._stack: list[Span] = []

    @contextlib.contextmanager
    def span(self, name: str, **attributes: Any) -> Iterator[Span]:
        """Open a span; nesting is automatic via the context stack."""
        span = Span(
            name=name,
            parent_id=self._stack[-1].span_id if self._stack else None,
            attributes=attributes,
        )
        self.spans.append(span)
        self._stack.append(span)
        try:
            yield span
        except Exception as exc:  # record, then re-raise — tracing never swallows
            span.error = repr(exc)
            raise
        finally:
            span.end = time.time()
            self._stack.pop()
            self._emit(span)

    def _emit(self, span: Span) -> None:
        """Send a finished span to the backend. Extend per backend here."""
        if self.backend == "none":
            return
        # Real integrations: translate `span` into the backend's span object.
        # Kept as a no-op stub so the abstraction is honest about what's wired.

    def tree(self) -> list[Span]:
        """All spans for this trace, for inspection in tests and demos."""
        return self.spans


@contextlib.contextmanager
def trace(name: str, **attributes: Any) -> Iterator[Tracer]:
    """Start a fresh trace. Use as the outermost wrapper of a request.

        with trace("rag-query", user="alice") as tr:
            with tr.span("retrieve", k=5):
                ...
            with tr.span("generate", model="claude-opus-4-7"):
                ...
    """
    tracer = Tracer()
    with tracer.span(name, **attributes):
        yield tracer

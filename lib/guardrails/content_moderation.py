"""Content moderation hooks.

A thin, swappable seam for "is this text allowed?" Engagements differ wildly
on what backs it:

  - OpenAI's free moderation endpoint (good default, low latency).
  - AWS Comprehend / Azure Content Safety (when the client is already on that
    cloud and wants one vendor).
  - An LLM-as-judge call against a client-specific policy.
  - A keyword/regex denylist (last resort, brittle, but auditable).

`moderate()` returns a structured verdict so callers branch on `.flagged`
without caring which backend produced it. The shipped implementation is the
regex denylist — deliberately minimal so the library has zero hard dependency
on a moderation vendor. Wire a real backend per engagement.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Minimal placeholder denylist. Replace with a real backend in production —
# a static list neither generalizes nor survives an audit on its own.
_DENY = re.compile(
    r"\b(explicit-violence-term|self-harm-term|csam-term)\b", re.I
)


@dataclass
class ModerationResult:
    flagged: bool
    categories: list[str] = field(default_factory=list)
    backend: str = "regex-denylist"
    score: float = 0.0


def moderate(text: str) -> ModerationResult:
    """Return a moderation verdict for `text`.

    Swap the body for an API call (OpenAI moderation, Azure Content Safety,
    LLM-as-judge) per engagement — keep the `ModerationResult` return type so
    callers don't change.
    """
    hits = sorted({m.group(0).lower() for m in _DENY.finditer(text)})
    return ModerationResult(
        flagged=bool(hits),
        categories=hits,
        score=1.0 if hits else 0.0,
    )

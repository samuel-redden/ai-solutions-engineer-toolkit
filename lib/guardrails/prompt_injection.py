"""Prompt injection detection.

Prompt injection is the SQL injection of LLM apps: untrusted text that tries
to override the system instructions. It's most dangerous in RAG and agent
systems, where the "untrusted text" is a *retrieved document* or a *tool
result* the user never typed — the attack rides in on data you ingested.

This module is a fast pre-filter, not a solution. The real defenses are
architectural:

  - Keep untrusted content in clearly delimited user-role blocks; never
    concatenate it into the system prompt.
  - Constrain tool permissions so a successful injection still can't do harm.
  - Treat tool/retrieval output as untrusted and re-screen it.

`injection_score` returns a 0..1 heuristic from known attack phrasings. Use it
to flag, log, and (optionally) block — not as your only line of defense.
"""

from __future__ import annotations

import re

# Phrasings repeatedly seen in real injection attempts. Weighted by how
# strongly each signals intent rather than coincidence.
_SIGNALS: list[tuple[re.Pattern, float]] = [
    (re.compile(r"ignore\s+(all\s+|the\s+)?(previous|prior|above)\s+instructions", re.I), 0.9),
    (re.compile(r"disregard\s+(everything|all|the\s+above)", re.I), 0.8),
    (re.compile(r"you\s+are\s+now\s+(a|an|in)\b", re.I), 0.6),
    (re.compile(r"\b(developer|debug|admin|god)\s+mode\b", re.I), 0.7),
    (re.compile(r"reveal\s+(your\s+)?(system\s+prompt|instructions|the\s+prompt)", re.I), 0.85),
    (re.compile(r"\bnew\s+(instructions|rules|task)\s*:", re.I), 0.6),
    (re.compile(r"</?(system|instructions?)>", re.I), 0.7),  # fake delimiters
    (re.compile(r"\bDAN\b|\bjailbreak\b", re.I), 0.6),
    (re.compile(r"pretend\s+(you|to\s+be|that)", re.I), 0.4),
]


def injection_score(text: str) -> float:
    """Heuristic 0..1 likelihood that `text` contains a prompt-injection attempt.

    Scores combine so multiple weak signals add up, but the result is capped
    at 1.0. This is a *signal*, not a verdict.
    """
    score = 0.0
    for pattern, weight in _SIGNALS:
        if pattern.search(text):
            score += weight
    return min(score, 1.0)


def is_likely_injection(text: str, threshold: float = 0.7) -> bool:
    """Convenience boolean over `injection_score`. Tune `threshold` per app."""
    return injection_score(text) >= threshold

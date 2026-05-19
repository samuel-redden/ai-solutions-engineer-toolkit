"""Scorers — turn an (expected, actual) pair into a 0..1 score.

Four families, in rough order of cost and sophistication:

  - `exact_match`        — strings equal (normalized). Cheap, brittle, perfect
                           for classification labels and structured fields.
  - `semantic_similarity`— embedding cosine. Catches paraphrase; needs an
                           embedder. Right for summaries and free-text answers.
  - `llm_judge`          — a model grades the answer against a rubric. Most
                           flexible, most expensive, slowest. Use for nuanced
                           quality where there is no single right string.
  - `rubric_score`       — `llm_judge` with an explicit multi-criterion rubric,
                           returning a weighted score.

Every scorer returns a `ScoreResult` so the harness treats them uniformly.
Pick the cheapest scorer that actually measures what you care about.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ScoreResult:
    """A scorer's verdict: a 0..1 score plus an explanation for the report."""

    score: float
    explanation: str = ""
    details: dict[str, Any] = field(default_factory=dict)


def _normalize(text: str) -> str:
    """Lowercase, collapse whitespace, strip — for fair string comparison."""
    return re.sub(r"\s+", " ", text.strip().lower())


def exact_match(expected: str, actual: str) -> ScoreResult:
    """1.0 if the normalized strings are identical, else 0.0."""
    hit = _normalize(expected) == _normalize(actual)
    return ScoreResult(score=1.0 if hit else 0.0,
                       explanation="exact match" if hit else "mismatch")


def contains(expected: str, actual: str) -> ScoreResult:
    """1.0 if `expected` appears anywhere in `actual`. Lenient substring check."""
    hit = _normalize(expected) in _normalize(actual)
    return ScoreResult(score=1.0 if hit else 0.0,
                       explanation="substring found" if hit else "substring absent")


def semantic_similarity(expected: str, actual: str) -> ScoreResult:
    """Embedding cosine similarity, clamped to 0..1.

    Catches correct answers phrased differently from the reference — the case
    `exact_match` wrongly fails. Needs an embedding backend (see `.env`).
    """
    from lib.retrieval.embedders import get_embedder

    embedder = get_embedder()
    a, b = embedder.embed([expected, actual])
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    cosine = dot / (na * nb) if na and nb else 0.0
    score = max(0.0, min(1.0, cosine))
    return ScoreResult(score=round(score, 4),
                       explanation=f"cosine similarity {score:.3f}")


def llm_judge(expected: str, actual: str, *, criteria: str | None = None) -> ScoreResult:
    """Have a model grade `actual` against `expected`.

    The judge model returns a 0..1 score and a one-line justification. Use a
    capable model as the judge — a weak judge produces noisy scores. For
    multi-criterion grading, prefer `rubric_score`.
    """
    from lib.guardrails import validate_json_output
    from lib.providers import Message, Role, get_provider

    criteria = criteria or "factual accuracy and completeness relative to the reference"
    llm = get_provider()
    resp = llm.complete(
        [Message(Role.USER,
                 f"Reference answer:\n{expected}\n\nCandidate answer:\n{actual}\n\n"
                 f"Grade the candidate on: {criteria}.")],
        system=('Return only JSON: {"score": <0.0-1.0>, "reason": "<one line>"}.'),
        temperature=0.0,
        max_tokens=150,
    )
    parsed = validate_json_output(resp.text)
    if parsed.ok and isinstance(parsed.value, dict):
        return ScoreResult(
            score=float(parsed.value.get("score", 0.0)),
            explanation=str(parsed.value.get("reason", "")),
        )
    return ScoreResult(score=0.0, explanation="judge returned unparseable output")


def rubric_score(expected: str, actual: str, *, rubric: dict[str, float]) -> ScoreResult:
    """LLM-as-judge against an explicit weighted rubric.

    `rubric` maps criterion -> weight, e.g.
        {"accuracy": 0.5, "completeness": 0.3, "concision": 0.2}
    The weighted sum of per-criterion scores is the final score.
    """
    from lib.guardrails import validate_json_output
    from lib.providers import Message, Role, get_provider

    criteria_list = "\n".join(f"- {c} (weight {w})" for c, w in rubric.items())
    llm = get_provider()
    resp = llm.complete(
        [Message(Role.USER,
                 f"Reference:\n{expected}\n\nCandidate:\n{actual}\n\n"
                 f"Score the candidate on each criterion (0.0-1.0):\n{criteria_list}")],
        system=('Return only JSON mapping each criterion name to its 0.0-1.0 score.'),
        temperature=0.0,
        max_tokens=200,
    )
    parsed = validate_json_output(resp.text)
    if not (parsed.ok and isinstance(parsed.value, dict)):
        return ScoreResult(score=0.0, explanation="judge returned unparseable output")

    total = sum(rubric[c] * float(parsed.value.get(c, 0.0)) for c in rubric)
    weight_sum = sum(rubric.values()) or 1.0
    return ScoreResult(
        score=round(total / weight_sum, 4),
        explanation="weighted rubric score",
        details=parsed.value,
    )


__all__ = [
    "ScoreResult", "exact_match", "contains", "semantic_similarity",
    "llm_judge", "rubric_score",
]

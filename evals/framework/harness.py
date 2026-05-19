"""The eval harness — load cases, run them, score, aggregate, persist.

Design goals:
  - Industry-agnostic. A case is just input + expected; nothing domain-specific.
  - Provider-agnostic. The thing under test is a callable `(input) -> output`,
    so it works for a raw prompt, a RAG pipeline, or an agent equally.
  - Comparable over time. Every run is written to `evals/reports/` with the
    model, prompt version, and timestamp, so model upgrades and prompt edits
    can be compared with real numbers instead of vibes.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from evals.scorers import ScoreResult

# The system under test: takes a case input, returns model output.
TargetFn = Callable[[str], str]
# A scorer: compares expected vs actual.
Scorer = Callable[[str, str], ScoreResult]


@dataclass
class EvalCase:
    """One test case."""

    id: str
    input: str
    expected: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class EvalResult:
    """The outcome of running one case through one target."""

    case_id: str
    actual: str
    scores: dict[str, float]
    passed: bool
    latency_ms: float
    error: str | None = None


@dataclass
class EvalSuite:
    """A named collection of cases plus the scorers to grade them with."""

    name: str
    cases: list[EvalCase]
    scorers: dict[str, Scorer]
    pass_threshold: float = 0.7  # mean score a case must reach to "pass"

    @classmethod
    def from_jsonl(cls, name: str, path: str | Path, scorers: dict[str, Scorer],
                   **kwargs) -> EvalSuite:
        """Load cases from a JSONL dataset (one case object per line)."""
        cases = []
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                obj = json.loads(line)
                cases.append(EvalCase(
                    id=obj["id"], input=obj["input"], expected=obj["expected"],
                    metadata=obj.get("metadata", {}),
                ))
        return cls(name=name, cases=cases, scorers=scorers, **kwargs)


def run_suite(suite: EvalSuite, target: TargetFn, *,
              report_dir: str = "evals/reports") -> dict[str, Any]:
    """Run every case, score it, aggregate, and persist the report.

    Returns the aggregate summary dict; the full per-case report is also
    written to `report_dir` as timestamped JSON for historical comparison.
    """
    results: list[EvalResult] = []

    for case in suite.cases:
        start = time.perf_counter()
        try:
            actual = target(case.input)
            error = None
        except Exception as exc:  # a crash is a failed case, not a crashed run
            actual, error = "", repr(exc)
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        scores = {
            name: scorer(case.expected, actual).score
            for name, scorer in suite.scorers.items()
        } if not error else {name: 0.0 for name in suite.scorers}

        mean = sum(scores.values()) / len(scores) if scores else 0.0
        results.append(EvalResult(
            case_id=case.id, actual=actual, scores=scores,
            passed=(error is None and mean >= suite.pass_threshold),
            latency_ms=latency_ms, error=error,
        ))

    summary = _aggregate(suite, results)
    _persist(suite, results, summary, report_dir)
    return summary


def _aggregate(suite: EvalSuite, results: list[EvalResult]) -> dict[str, Any]:
    """Roll per-case results up into a suite-level summary."""
    n = len(results) or 1
    passed = sum(r.passed for r in results)
    per_scorer = {
        name: round(sum(r.scores.get(name, 0.0) for r in results) / n, 4)
        for name in suite.scorers
    }
    return {
        "suite": suite.name,
        "cases": len(results),
        "passed": passed,
        "pass_rate": round(passed / n, 4),
        "mean_scores": per_scorer,
        "mean_latency_ms": round(sum(r.latency_ms for r in results) / n, 2),
        "errors": sum(1 for r in results if r.error),
    }


def _persist(suite: EvalSuite, results: list[EvalResult],
             summary: dict[str, Any], report_dir: str) -> None:
    """Write a timestamped report so runs can be compared over time."""
    out = Path(report_dir)
    out.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%S")
    path = out / f"{suite.name}-{stamp}.json"
    path.write_text(json.dumps({
        "summary": summary,
        "results": [asdict(r) for r in results],
    }, indent=2), encoding="utf-8")
    print(f"Report written to {path}")

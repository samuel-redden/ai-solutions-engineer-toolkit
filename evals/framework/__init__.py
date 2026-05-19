"""Reusable eval harness.

Core types:
    EvalCase   — one input + expected output
    EvalResult — one case's actual output + scores
    EvalSuite  — a named set of cases, run end to end

A scorer is any callable `(expected: str, actual: str) -> ScoreResult`.
See `evals.scorers` for the built-in ones.
"""

from .harness import EvalCase, EvalResult, EvalSuite, run_suite

__all__ = ["EvalCase", "EvalResult", "EvalSuite", "run_suite"]

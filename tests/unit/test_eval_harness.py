"""Unit tests for the eval harness — runs with a fake target, no network."""

from __future__ import annotations

from evals.framework import EvalCase, EvalSuite, run_suite
from evals.scorers import exact_match


def test_run_suite_scores_and_aggregates(tmp_path):
    suite = EvalSuite(
        name="unit",
        cases=[
            EvalCase(id="c1", input="echo:hello", expected="hello"),
            EvalCase(id="c2", input="echo:world", expected="world"),
            EvalCase(id="c3", input="echo:wrong", expected="right"),
        ],
        scorers={"exact": exact_match},
        pass_threshold=1.0,
    )

    # Target just echoes the part after "echo:".
    def target(text: str) -> str:
        return text.split("echo:", 1)[1]

    summary = run_suite(suite, target, report_dir=str(tmp_path))

    assert summary["cases"] == 3
    assert summary["passed"] == 2          # c1, c2 match; c3 does not
    assert summary["pass_rate"] == round(2 / 3, 4)
    # A report file was written for historical comparison.
    assert list(tmp_path.glob("unit-*.json"))


def test_target_exception_is_a_failed_case_not_a_crash(tmp_path):
    suite = EvalSuite(
        name="unit-err",
        cases=[EvalCase(id="boom", input="x", expected="y")],
        scorers={"exact": exact_match},
    )

    def target(_: str) -> str:
        raise RuntimeError("provider down")

    summary = run_suite(suite, target, report_dir=str(tmp_path))
    assert summary["errors"] == 1
    assert summary["passed"] == 0

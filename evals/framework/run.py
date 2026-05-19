"""Eval suite runner — the CLI entry point.

    python -m evals.framework.run --suite default

Wired into the Makefile as `make eval`. This file is where suites are
registered: each suite pairs a dataset with the scorers that grade it and the
target callable being tested.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from evals.framework.harness import EvalSuite, run_suite
from evals.scorers import contains, exact_match

load_dotenv()

DATASETS = Path(__file__).resolve().parents[1] / "datasets"


def _classification_target(text: str) -> str:
    """The system under test for the default suite: the classification pattern."""
    # Imported here so `--list` works without provider credentials.
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "patterns" / "classification"))
    from main import classify  # type: ignore

    return classify(text)


def build_default_suite() -> tuple[EvalSuite, object]:
    """The 'default' suite: support-intent classification accuracy."""
    suite = EvalSuite.from_jsonl(
        name="default",
        path=DATASETS / "support-intent.jsonl",
        scorers={"exact_match": exact_match, "contains": contains},
        pass_threshold=1.0,  # a label is right or wrong — no partial credit
    )
    return suite, _classification_target


SUITES = {"default": build_default_suite}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an eval suite.")
    parser.add_argument("--suite", default="default", help="suite name")
    parser.add_argument("--list", action="store_true", help="list available suites")
    args = parser.parse_args()

    if args.list:
        print("Available suites:", ", ".join(SUITES))
        return

    if args.suite not in SUITES:
        raise SystemExit(f"Unknown suite {args.suite!r}. Available: {', '.join(SUITES)}")

    suite, target = SUITES[args.suite]()
    summary = run_suite(suite, target)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

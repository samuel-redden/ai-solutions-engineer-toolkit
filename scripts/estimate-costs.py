"""Estimate or report on token cost.

Two modes — answer "what will this cost at scale?" before *and* after building.

  forecast  — given token sizes and a request volume, project the spend.
  report    — summarize an existing cost log (the JSONL CostTracker writes).

Examples:
    python scripts/estimate-costs.py forecast \\
        --model claude-opus-4-7 --input-tokens 4000 --output-tokens 800 \\
        --requests 100000 --cached-fraction 0.7
    python scripts/estimate-costs.py report --log logs/costs.jsonl
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from lib.observability.cost_tracking import estimate_cost
from lib.providers.base import Usage


def forecast(args: argparse.Namespace) -> None:
    """Project spend for a hypothetical workload."""
    cached = int(args.input_tokens * args.cached_fraction)
    usage = Usage(
        input_tokens=args.input_tokens,
        output_tokens=args.output_tokens,
        cached_input_tokens=cached,
    )
    per_request = estimate_cost(usage, args.model)
    total = per_request * args.requests

    print(f"Model:             {args.model}")
    print(f"Input tokens:      {args.input_tokens:,} ({args.cached_fraction:.0%} cached)")
    print(f"Output tokens:     {args.output_tokens:,}")
    print(f"Cost per request:  ${per_request:.6f}")
    print(f"Requests:          {args.requests:,}")
    print(f"Projected total:   ${total:,.2f}")
    if args.requests:
        print(f"Cost per 1k:       ${per_request * 1000:.4f}")


def report(args: argparse.Namespace) -> None:
    """Summarize an existing cost log written by CostTracker."""
    path = Path(args.log)
    if not path.exists():
        raise SystemExit(f"Cost log not found: {path}")

    total = 0.0
    by_label: dict[str, float] = defaultdict(float)
    by_model: dict[str, float] = defaultdict(float)
    count = 0

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        cost = rec.get("cost_usd", 0.0)
        total += cost
        count += 1
        by_label[rec.get("label", "(none)")] += cost
        by_model[rec.get("model", "(unknown)")] += cost

    print(f"Records:     {count:,}")
    print(f"Total spend: ${total:,.4f}")
    print(f"Avg/request: ${(total / count if count else 0):.6f}\n")
    print("By model:")
    for model, cost in sorted(by_model.items(), key=lambda x: -x[1]):
        print(f"  {model:40s} ${cost:,.4f}")
    print("By label:")
    for label, cost in sorted(by_label.items(), key=lambda x: -x[1]):
        print(f"  {label:40s} ${cost:,.4f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Estimate or report AI token cost.")
    sub = parser.add_subparsers(dest="mode", required=True)

    f = sub.add_parser("forecast", help="project spend for a hypothetical workload")
    f.add_argument("--model", required=True)
    f.add_argument("--input-tokens", type=int, required=True)
    f.add_argument("--output-tokens", type=int, required=True)
    f.add_argument("--requests", type=int, default=1)
    f.add_argument("--cached-fraction", type=float, default=0.0,
                   help="fraction of input tokens served from prompt cache (0..1)")
    f.set_defaults(func=forecast)

    r = sub.add_parser("report", help="summarize an existing cost log")
    r.add_argument("--log", default="logs/costs.jsonl")
    r.set_defaults(func=report)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

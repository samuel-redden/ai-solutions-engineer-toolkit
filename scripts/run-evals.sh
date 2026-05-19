#!/usr/bin/env bash
# Run an eval suite and print the summary.
# Usage: bash scripts/run-evals.sh [suite-name]
#
# Thin wrapper over the eval framework — convenient for CI and cron.
set -euo pipefail

SUITE="${1:-default}"

echo "==> Running eval suite: $SUITE"
python -m evals.framework.run --suite "$SUITE"

echo
echo "==> Latest reports"
ls -t evals/reports/*.json 2>/dev/null | head -3 || echo "    (no reports found)"

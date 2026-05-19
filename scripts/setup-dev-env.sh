#!/usr/bin/env bash
# Set up a local development environment for this repo.
# Usage: bash scripts/setup-dev-env.sh
set -euo pipefail

echo "==> Checking Python version"
python_version=$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
if [[ "$(printf '%s\n' "3.11" "$python_version" | sort -V | head -1)" != "3.11" ]]; then
  echo "ERROR: Python 3.11+ required, found $python_version" >&2
  exit 1
fi

echo "==> Creating virtual environment (.venv)"
python -m venv .venv

# shellcheck disable=SC1091
if [[ -f .venv/bin/activate ]]; then
  source .venv/bin/activate          # Linux / macOS
else
  source .venv/Scripts/activate      # Windows (git-bash)
fi

echo "==> Installing the package with dev tools"
pip install --upgrade pip
pip install -e ".[dev]"

echo "==> Preparing .env"
if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "    Created .env from .env.example — fill in your keys."
else
  echo "    .env already exists — left untouched."
fi

echo
echo "Done. Activate the environment with:"
echo "  source .venv/bin/activate     (or .venv/Scripts/activate on Windows)"
echo "Then run 'make test' to verify."

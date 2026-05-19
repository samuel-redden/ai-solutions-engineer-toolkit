"""Shared pytest fixtures and path setup.

Putting the repo root on `sys.path` here lets tests `import lib...` without an
editable install — handy in a bare CI checkout.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    """Absolute path to tests/fixtures/."""
    return FIXTURES


@pytest.fixture
def sample_text(fixtures_dir: Path) -> str:
    """The contents of the sample fixture document."""
    return (fixtures_dir / "sample.txt").read_text(encoding="utf-8")

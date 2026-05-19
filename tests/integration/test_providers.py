"""Integration tests for the provider abstraction layer.

These hit live provider APIs — they cost money and need real keys in `.env`.
They are marked `integration` and excluded from the default `make test` run.

    make test-int          # run these
    pytest -m integration  # equivalently

Each test skips cleanly if the relevant key is absent, so a partial `.env`
doesn't produce false failures.
"""

from __future__ import annotations

import os

import pytest
from dotenv import load_dotenv

from lib.providers import Message, Role, get_provider

load_dotenv()

pytestmark = pytest.mark.integration


@pytest.mark.skipif(not os.getenv("ANTHROPIC_API_KEY"), reason="no Anthropic key")
def test_anthropic_completion():
    llm = get_provider("anthropic")
    resp = llm.complete(
        [Message(Role.USER, "Reply with exactly the word: pong")],
        max_tokens=10,
        temperature=0.0,
    )
    assert "pong" in resp.text.lower()
    assert resp.usage.total_tokens > 0
    assert resp.provider == "anthropic"


@pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="no OpenAI key")
def test_openai_completion():
    llm = get_provider("openai")
    resp = llm.complete(
        [Message(Role.USER, "Reply with exactly the word: pong")],
        max_tokens=10,
        temperature=0.0,
    )
    assert "pong" in resp.text.lower()
    assert resp.usage.total_tokens > 0


@pytest.mark.skipif(not os.getenv("ANTHROPIC_API_KEY"), reason="no Anthropic key")
def test_streaming_yields_text_then_usage():
    llm = get_provider("anthropic")
    chunks = list(llm.stream(
        [Message(Role.USER, "Count to three.")], max_tokens=30, temperature=0.0
    ))
    assert any(c.text_delta for c in chunks)
    assert any(c.usage for c in chunks)

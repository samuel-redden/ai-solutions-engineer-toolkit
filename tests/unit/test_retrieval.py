"""Unit tests for lib.retrieval chunkers — no network, pure logic."""

from __future__ import annotations

from lib.retrieval.chunkers import chunk_by_sentences, chunk_by_tokens, chunk_recursive

LONG = ("Sentence one is here. Sentence two follows it. " * 40).strip()


class TestChunkByTokens:
    def test_produces_chunks(self):
        chunks = chunk_by_tokens(LONG, chunk_tokens=64, overlap_tokens=8)
        assert len(chunks) > 1
        assert all(c.text for c in chunks)

    def test_indexes_are_sequential(self):
        chunks = chunk_by_tokens(LONG, chunk_tokens=64)
        assert [c.index for c in chunks] == list(range(len(chunks)))

    def test_empty_input_yields_nothing(self):
        assert chunk_by_tokens("") == []


class TestChunkBySentences:
    def test_never_splits_mid_sentence(self):
        chunks = chunk_by_sentences(LONG, max_tokens=40)
        # Every chunk should end with terminal punctuation.
        assert all(c.text.rstrip()[-1] in ".!?" for c in chunks)

    def test_respects_token_budget_roughly(self):
        chunks = chunk_by_sentences(LONG, max_tokens=40)
        assert len(chunks) > 1


class TestChunkRecursive:
    def test_produces_multiple_chunks(self):
        chunks = chunk_recursive(LONG, max_tokens=64, overlap_tokens=8)
        assert len(chunks) > 1

    def test_carries_metadata(self):
        chunks = chunk_recursive(LONG, max_tokens=64, metadata={"doc_id": "x"})
        assert all(c.metadata.get("doc_id") == "x" for c in chunks)

    def test_short_text_is_one_chunk(self):
        chunks = chunk_recursive("Just a short sentence.", max_tokens=512)
        assert len(chunks) == 1

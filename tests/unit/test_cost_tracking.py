"""Unit tests for lib.observability.cost_tracking — no network."""

from __future__ import annotations

from lib.observability.cost_tracking import CostTracker, estimate_cost
from lib.providers.base import Usage


class TestEstimateCost:
    def test_priced_model_input_cost(self):
        # 1M input tokens of claude-opus-4-7 at $15/M.
        cost = estimate_cost(Usage(input_tokens=1_000_000), "claude-opus-4-7")
        assert abs(cost - 15.0) < 1e-6

    def test_cached_tokens_billed_cheaper(self):
        full = estimate_cost(Usage(input_tokens=1_000_000), "claude-opus-4-7")
        cached = estimate_cost(
            Usage(input_tokens=1_000_000, cached_input_tokens=1_000_000),
            "claude-opus-4-7",
        )
        assert cached < full

    def test_unknown_model_falls_back_to_zero(self):
        assert estimate_cost(Usage(input_tokens=1000), "some-local-model") == 0.0

    def test_family_prefix_match(self):
        # An unlisted variant should match its family by prefix.
        cost = estimate_cost(Usage(input_tokens=1_000_000), "gpt-4o-mini-2026")
        assert cost > 0


class TestCostTracker:
    def test_records_accumulate(self, tmp_path):
        tracker = CostTracker(session_id="t", log_path=str(tmp_path / "costs.jsonl"))
        tracker.record(Usage(input_tokens=1000, output_tokens=500), "claude-opus-4-7", "anthropic")
        tracker.record(Usage(input_tokens=2000, output_tokens=100), "claude-opus-4-7", "anthropic")

        assert tracker.request_count == 2
        assert tracker.session_total_usd > 0
        summary = tracker.summary()
        assert summary["requests"] == 2

    def test_persists_to_log(self, tmp_path):
        log = tmp_path / "costs.jsonl"
        tracker = CostTracker(session_id="t", log_path=str(log))
        tracker.record(Usage(input_tokens=100), "gpt-4o", "openai", label="unit-test")
        assert log.exists()
        assert "unit-test" in log.read_text(encoding="utf-8")

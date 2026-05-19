"""Unit tests for the eval scorers that need no network."""

from __future__ import annotations

from evals.scorers import contains, exact_match


class TestExactMatch:
    def test_identical_strings_score_one(self):
        assert exact_match("billing", "billing").score == 1.0

    def test_normalization_ignores_case_and_whitespace(self):
        assert exact_match("Billing", "  billing ").score == 1.0

    def test_different_strings_score_zero(self):
        assert exact_match("billing", "technical").score == 0.0


class TestContains:
    def test_substring_present(self):
        assert contains("paris", "The capital is Paris.").score == 1.0

    def test_substring_absent(self):
        assert contains("london", "The capital is Paris.").score == 0.0

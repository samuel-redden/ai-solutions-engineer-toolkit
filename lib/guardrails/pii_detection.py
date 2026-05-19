"""PII detection and redaction.

Two failure modes a client cares about:
  1. PII in a prompt -> sent to a third-party model -> a data-residency or
     contractual breach.
  2. PII in a model's *output* -> leaked into logs, traces, or a UI.

Redact at both boundaries. This module ships a fast regex-based detector that
catches the high-frequency identifiers (email, phone, SSN, credit card, IP).
It is deliberately conservative — good recall on structured identifiers, but
*not* a substitute for a trained NER model when names, addresses, and free-text
PHI are in scope. For regulated workloads (HIPAA, GDPR DSARs), swap in
Microsoft Presidio or a cloud DLP API behind this same interface.

The credit-card check applies a Luhn test to cut false positives from any
16-digit number.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Each pattern is intentionally tight. Order matters only for display.
_PATTERNS: dict[str, re.Pattern] = {
    "EMAIL":       re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "SSN":         re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "PHONE":       re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
    "CREDIT_CARD": re.compile(r"\b(?:\d[ -]?){13,16}\b"),
    "IP_ADDRESS":  re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
}


@dataclass
class PiiMatch:
    kind: str
    value: str
    start: int
    end: int


def _luhn_ok(digits: str) -> bool:
    """Luhn checksum — filters non-card 16-digit numbers."""
    nums = [int(c) for c in digits if c.isdigit()]
    if not 13 <= len(nums) <= 16:
        return False
    total, parity = 0, len(nums) % 2
    for i, n in enumerate(nums):
        if i % 2 == parity:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def detect_pii(text: str) -> list[PiiMatch]:
    """Return every PII match found in `text`."""
    matches: list[PiiMatch] = []
    for kind, pattern in _PATTERNS.items():
        for m in pattern.finditer(text):
            if kind == "CREDIT_CARD" and not _luhn_ok(m.group()):
                continue  # 16 digits but not a valid card — skip
            matches.append(PiiMatch(kind, m.group(), m.start(), m.end()))
    return matches


def redact_pii(text: str, *, placeholder: str = "[{kind}_REDACTED]") -> tuple[str, list[PiiMatch]]:
    """Return (`redacted_text`, `matches`).

    Redacts right-to-left so earlier offsets stay valid as we splice.
    """
    matches = sorted(detect_pii(text), key=lambda m: m.start, reverse=True)
    redacted = text
    for m in matches:
        redacted = redacted[: m.start] + placeholder.format(kind=m.kind) + redacted[m.end :]
    return redacted, matches

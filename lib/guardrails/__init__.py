"""Guardrails: input validation, output filtering, and safety checks.

Industry-agnostic, but increasingly non-negotiable for any serious deployment.
The pipeline most engagements need:

    user input  -> detect prompt injection -> redact PII -> [model] ->
    validate output schema -> moderate content -> response

Each check is independent and composable. `Guardrails` below wires the common
arrangement; use the individual functions directly when you need a subset.
"""

from .content_moderation import moderate
from .output_validation import validate_json_output, validate_schema
from .pii_detection import detect_pii, redact_pii
from .prompt_injection import injection_score, is_likely_injection

__all__ = [
    "moderate",
    "validate_json_output",
    "validate_schema",
    "detect_pii",
    "redact_pii",
    "injection_score",
    "is_likely_injection",
]

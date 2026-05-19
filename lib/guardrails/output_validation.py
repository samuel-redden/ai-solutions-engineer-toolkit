"""Output validation.

Models return *text*. When you asked for structured data, "text that looks
like JSON" is not the same as "valid data" — it may be wrapped in a markdown
fence, prefixed with prose, truncated, or schema-divergent. This module turns
a model's string output into something a downstream system can trust, or fails
loudly with a reason you can feed back into a retry.

`validate_json_output` handles the parsing-from-messy-text problem.
`validate_schema` handles the does-it-match-what-I-asked-for problem (via a
Pydantic model). Together they're the back half of the extraction pattern.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, TypeVar

try:  # Pydantic is a core dep, but keep the import defensive.
    from pydantic import ValidationError
    _HAS_PYDANTIC = True
except ImportError:  # pragma: no cover
    _HAS_PYDANTIC = False

T = TypeVar("T")

# Matches a ```json ... ``` fenced block; models love to add these unprompted.
_FENCE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


@dataclass
class ValidationResult:
    ok: bool
    value: Any = None
    error: str | None = None


def validate_json_output(text: str) -> ValidationResult:
    """Extract and parse JSON from a possibly-messy model response.

    Tries, in order: raw parse, fenced-block parse, first-balanced-object
    parse. Returns the parsed value or a human-readable error suitable for a
    corrective retry prompt.
    """
    candidates: list[str] = [text.strip()]
    fence = _FENCE.search(text)
    if fence:
        candidates.append(fence.group(1).strip())
    brace = _first_json_object(text)
    if brace:
        candidates.append(brace)

    for candidate in candidates:
        try:
            return ValidationResult(ok=True, value=json.loads(candidate))
        except json.JSONDecodeError:
            continue
    return ValidationResult(ok=False, error="No valid JSON found in model output.")


def _first_json_object(text: str) -> str | None:
    """Return the first balanced {...} substring, if any."""
    start = text.find("{")
    if start == -1:
        return None
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return None


def validate_schema(text: str, model: type[T]) -> ValidationResult:
    """Parse model output and validate it against a Pydantic model.

    On failure, `.error` contains the field-level validation messages — feed
    that straight back to the model as a corrective instruction.
    """
    if not _HAS_PYDANTIC:  # pragma: no cover
        return ValidationResult(ok=False, error="pydantic not installed")

    parsed = validate_json_output(text)
    if not parsed.ok:
        return parsed
    try:
        return ValidationResult(ok=True, value=model.model_validate(parsed.value))  # type: ignore[attr-defined]
    except ValidationError as exc:
        return ValidationResult(ok=False, error=str(exc))

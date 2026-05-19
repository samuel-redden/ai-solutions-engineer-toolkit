"""Token counting and estimation.

Two functions, two purposes:

  - `count_tokens`  — accurate, uses `tiktoken`. Use before a request when you
    need to be sure you're under a context limit, or for precise cost math.
  - `estimate_tokens` — fast heuristic, no tokenizer load. Use in hot loops,
    logging, or rough budgeting where being off by a few percent is fine.

A note on accuracy across providers: `tiktoken` is OpenAI's tokenizer. Claude
and Gemini tokenize differently, so `count_tokens` is exact only for OpenAI
models. For Claude, the SDK exposes a `count_tokens` endpoint — prefer it when
exactness matters. For everything else, the heuristic is close enough.
"""

from __future__ import annotations

import functools

# Empirically ~4 characters per token for English prose. Code and non-Latin
# scripts run denser; treat this as a budgeting estimate, not a guarantee.
_CHARS_PER_TOKEN = 4.0


@functools.lru_cache(maxsize=8)
def _encoding(model: str):
    """Cache tiktoken encodings — loading one is not free."""
    import tiktoken

    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        # Unknown model (e.g. a Claude or local model name) — fall back to the
        # current general-purpose encoding rather than raising.
        return tiktoken.get_encoding("o200k_base")


def count_tokens(text: str, model: str = "gpt-4o") -> int:
    """Exact token count via tiktoken. Exact for OpenAI models only."""
    return len(_encoding(model).encode(text))


def estimate_tokens(text: str) -> int:
    """Fast, tokenizer-free estimate. Good to within ~10–15% for English."""
    return max(1, round(len(text) / _CHARS_PER_TOKEN))


def fits_in_context(text: str, context_window: int, *, reserve_for_output: int = 1024,
                    model: str = "gpt-4o") -> bool:
    """True if `text` leaves room for `reserve_for_output` tokens of response."""
    return count_tokens(text, model) + reserve_for_output <= context_window

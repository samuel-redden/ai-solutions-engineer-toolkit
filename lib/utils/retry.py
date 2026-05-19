"""Retry helper for flaky provider calls.

Provider APIs fail transiently: 429 rate limits, 500s, connection resets,
overloaded-model errors. None of these mean "give up" — they mean "wait and
try again." This wraps `tenacity` with sane defaults so every call site
doesn't reinvent backoff.

Defaults: exponential backoff with jitter, 5 attempts, capped at 30s between
tries. Jitter matters — without it, a fleet of workers that all got rate
limited will retry in lockstep and get rate limited again.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)

T = TypeVar("T")

# Exceptions worth retrying. ConnectionError and TimeoutError cover most
# transport faults; provider SDKs raise their own rate-limit types, which
# callers can add via the `extra_exceptions` argument below.
_RETRYABLE: tuple[type[Exception], ...] = (ConnectionError, TimeoutError)


def with_retry(
    *,
    max_attempts: int = 5,
    max_wait: float = 30.0,
    extra_exceptions: tuple[type[Exception], ...] = (),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator: retry a function on transient failures with jittered backoff.

    Example:
        from anthropic import RateLimitError

        @with_retry(extra_exceptions=(RateLimitError,))
        def call_model(...): ...
    """
    return retry(
        retry=retry_if_exception_type(_RETRYABLE + extra_exceptions),
        wait=wait_random_exponential(multiplier=1, max=max_wait),
        stop=stop_after_attempt(max_attempts),
        reraise=True,  # surface the real exception, not tenacity's RetryError
    )

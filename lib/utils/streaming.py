"""Helpers for working with streaming responses.

The provider abstraction's `stream()` yields `StreamChunk`s. Often you want
to *show* the stream (typing effect in a UI) but also *keep* the full result
(to log it, score it, or feed it to the next step). `collect_stream` does both.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator

from lib.providers.base import CompletionResponse, StreamChunk, ToolCall, Usage


def collect_stream(
    chunks: Iterator[StreamChunk],
    *,
    on_text: Callable[[str], None] | None = None,
    model: str = "",
    provider: str = "",
) -> CompletionResponse:
    """Drain a stream into a full `CompletionResponse`.

    `on_text` is called with each text delta as it arrives — wire it to a UI
    for a live typing effect, or leave it `None` to just accumulate.

    Returns the assembled response so the caller can log usage, score the
    output, or chain it — exactly as if `complete()` had been called.
    """
    text_parts: list[str] = []
    tool_calls: list[ToolCall] = []
    usage = Usage()
    stop_reason: str | None = None

    for chunk in chunks:
        if chunk.text_delta:
            text_parts.append(chunk.text_delta)
            if on_text:
                on_text(chunk.text_delta)
        if chunk.tool_call:
            tool_calls.append(chunk.tool_call)
        if chunk.usage:
            usage = chunk.usage
        if chunk.stop_reason:
            stop_reason = chunk.stop_reason

    return CompletionResponse(
        text="".join(text_parts),
        model=model,
        provider=provider,
        usage=usage,
        tool_calls=tool_calls,
        stop_reason=stop_reason,
    )

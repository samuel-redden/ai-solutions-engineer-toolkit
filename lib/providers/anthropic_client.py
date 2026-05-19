"""Anthropic provider implementation.

Wraps the official `anthropic` SDK behind `BaseProvider`. The non-trivial part
is translation: Anthropic's Messages API differs from the OpenAI-style shape
in a few ways the abstraction has to absorb.

  - The system prompt is a top-level argument, not a message.
  - Tool calls and tool results are *content blocks* inside user/assistant
    messages, not separate `tool`-role messages.
  - Prompt caching is opt-in via `cache_control` markers; we expose it through
    `extra={"cache_system": True}` rather than polluting the base interface.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from .base import (
    BaseProvider,
    CompletionResponse,
    Message,
    Role,
    StreamChunk,
    ToolCall,
    ToolDefinition,
    Usage,
)


class AnthropicClient(BaseProvider):
    name = "anthropic"

    def __init__(self, default_model: str = "claude-opus-4-7",
                 api_key: str | None = None, **kw: Any):
        super().__init__(default_model, **kw)
        # Imported lazily so the package installs without every provider SDK.
        from anthropic import Anthropic

        self._client = Anthropic(api_key=api_key)

    # -- translation: our Message list -> Anthropic message blocks -----------
    def _to_anthropic_messages(self, messages: list[Message]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for m in messages:
            if m.role is Role.TOOL:
                # Tool results ride inside a user message as a content block.
                out.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": m.tool_call_id,
                        "content": m.content,
                    }],
                })
            elif m.tool_calls:
                blocks: list[dict[str, Any]] = []
                if m.content:
                    blocks.append({"type": "text", "text": m.content})
                for tc in m.tool_calls:
                    blocks.append({
                        "type": "tool_use",
                        "id": tc.id,
                        "name": tc.name,
                        "input": tc.arguments,
                    })
                out.append({"role": "assistant", "content": blocks})
            else:
                out.append({"role": m.role.value, "content": m.content})
        return out

    @staticmethod
    def _to_anthropic_tools(tools: list[ToolDefinition] | None) -> list[dict[str, Any]] | None:
        if not tools:
            return None
        return [
            {"name": t.name, "description": t.description, "input_schema": t.parameters}
            for t in tools
        ]

    def _build_kwargs(self, messages, system, model, tools, temperature, max_tokens, extra):
        extra = extra or {}
        system_arg: Any = system
        # Prompt caching: mark the system block so repeated calls hit the cache.
        if system and extra.get("cache_system"):
            system_arg = [{
                "type": "text", "text": system,
                "cache_control": {"type": "ephemeral"},
            }]
        kwargs: dict[str, Any] = {
            "model": model or self.default_model,
            "messages": self._to_anthropic_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if system_arg:
            kwargs["system"] = system_arg
        anthropic_tools = self._to_anthropic_tools(tools)
        if anthropic_tools:
            kwargs["tools"] = anthropic_tools
        return kwargs

    def complete(self, messages, *, system=None, model=None, tools=None,
                 temperature=0.7, max_tokens=1024, extra=None) -> CompletionResponse:
        kwargs = self._build_kwargs(messages, system, model, tools, temperature, max_tokens, extra)
        resp = self._client.messages.create(**kwargs)

        text_parts: list[str] = []
        tool_calls: list[ToolCall] = []
        for block in resp.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append(ToolCall(id=block.id, name=block.name, arguments=block.input))

        return CompletionResponse(
            text="".join(text_parts),
            model=resp.model,
            provider=self.name,
            usage=Usage(
                input_tokens=resp.usage.input_tokens,
                output_tokens=resp.usage.output_tokens,
                cached_input_tokens=getattr(resp.usage, "cache_read_input_tokens", 0) or 0,
            ),
            tool_calls=tool_calls,
            stop_reason=resp.stop_reason,
            raw=resp,
        )

    def stream(self, messages, *, system=None, model=None, tools=None,
               temperature=0.7, max_tokens=1024, extra=None) -> Iterator[StreamChunk]:
        kwargs = self._build_kwargs(messages, system, model, tools, temperature, max_tokens, extra)
        with self._client.messages.stream(**kwargs) as stream:
            for text in stream.text_stream:
                yield StreamChunk(text_delta=text)
            final = stream.get_final_message()
            yield StreamChunk(
                usage=Usage(
                    input_tokens=final.usage.input_tokens,
                    output_tokens=final.usage.output_tokens,
                ),
                stop_reason=final.stop_reason,
            )

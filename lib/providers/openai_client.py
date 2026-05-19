"""OpenAI provider implementation.

Wraps the official `openai` SDK behind `BaseProvider`. The OpenAI Chat
Completions shape is close to our abstraction, so translation is light:

  - The system prompt becomes a `system`-role message prepended to the list.
  - Tool calls live on the assistant message's `tool_calls` field; tool
    results are separate `tool`-role messages keyed by `tool_call_id`.

This same class also backs OpenAI-compatible servers (Ollama, vLLM, LM Studio,
Together, Groq, ...) — see `OpenSourceClient`, which just passes a custom
`base_url`. That is why "swap to an open-source model" is usually a one-line
config change.
"""

from __future__ import annotations

import json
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


class OpenAIClient(BaseProvider):
    name = "openai"

    def __init__(self, default_model: str = "gpt-4o", api_key: str | None = None,
                 base_url: str | None = None, **kw: Any):
        super().__init__(default_model, **kw)
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key, base_url=base_url)

    def _to_openai_messages(self, messages: list[Message], system: str | None):
        out: list[dict[str, Any]] = []
        if system:
            out.append({"role": "system", "content": system})
        for m in messages:
            if m.role is Role.TOOL:
                out.append({
                    "role": "tool",
                    "tool_call_id": m.tool_call_id,
                    "content": m.content,
                })
            elif m.tool_calls:
                out.append({
                    "role": "assistant",
                    "content": m.content or None,
                    "tool_calls": [{
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.name, "arguments": json.dumps(tc.arguments)},
                    } for tc in m.tool_calls],
                })
            else:
                out.append({"role": m.role.value, "content": m.content})
        return out

    @staticmethod
    def _to_openai_tools(tools: list[ToolDefinition] | None):
        if not tools:
            return None
        return [{
            "type": "function",
            "function": {"name": t.name, "description": t.description, "parameters": t.parameters},
        } for t in tools]

    def complete(self, messages, *, system=None, model=None, tools=None,
                 temperature=0.7, max_tokens=1024, extra=None) -> CompletionResponse:
        kwargs: dict[str, Any] = {
            "model": model or self.default_model,
            "messages": self._to_openai_messages(messages, system),
            "temperature": temperature,
            "max_tokens": max_tokens,
            **(extra or {}),
        }
        openai_tools = self._to_openai_tools(tools)
        if openai_tools:
            kwargs["tools"] = openai_tools
        resp = self._client.chat.completions.create(**kwargs)
        choice = resp.choices[0]

        tool_calls: list[ToolCall] = []
        for tc in choice.message.tool_calls or []:
            tool_calls.append(ToolCall(
                id=tc.id,
                name=tc.function.name,
                arguments=json.loads(tc.function.arguments or "{}"),
            ))

        return CompletionResponse(
            text=choice.message.content or "",
            model=resp.model,
            provider=self.name,
            usage=Usage(
                input_tokens=resp.usage.prompt_tokens,
                output_tokens=resp.usage.completion_tokens,
                cached_input_tokens=getattr(
                    getattr(resp.usage, "prompt_tokens_details", None), "cached_tokens", 0) or 0,
            ),
            tool_calls=tool_calls,
            stop_reason=choice.finish_reason,
            raw=resp,
        )

    def stream(self, messages, *, system=None, model=None, tools=None,
               temperature=0.7, max_tokens=1024, extra=None) -> Iterator[StreamChunk]:
        kwargs: dict[str, Any] = {
            "model": model or self.default_model,
            "messages": self._to_openai_messages(messages, system),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
            **(extra or {}),
        }
        openai_tools = self._to_openai_tools(tools)
        if openai_tools:
            kwargs["tools"] = openai_tools
        for event in self._client.chat.completions.create(**kwargs):
            if event.usage:
                yield StreamChunk(usage=Usage(
                    input_tokens=event.usage.prompt_tokens,
                    output_tokens=event.usage.completion_tokens,
                ))
            if not event.choices:
                continue
            delta = event.choices[0].delta
            if delta and delta.content:
                yield StreamChunk(text_delta=delta.content)
            if event.choices[0].finish_reason:
                yield StreamChunk(stop_reason=event.choices[0].finish_reason)


class OpenSourceClient(OpenAIClient):
    """Open-source / self-hosted models behind an OpenAI-compatible endpoint.

    Works with Ollama, vLLM, LM Studio, Together, Groq, Fireworks, and anything
    else that speaks the OpenAI Chat Completions API. Point `base_url` at the
    server; most local servers ignore the API key entirely.
    """

    name = "opensource"

    def __init__(self, default_model: str, base_url: str, api_key: str = "not-needed", **kw: Any):
        super().__init__(default_model=default_model, api_key=api_key, base_url=base_url, **kw)

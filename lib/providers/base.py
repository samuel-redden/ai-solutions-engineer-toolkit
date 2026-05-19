"""Provider abstraction layer — the common interface.

Application code should import *only* from this module (and the `get_provider`
factory in `__init__.py`). It should never `import anthropic` or `import openai`
directly. That single rule is what lets an engagement swap Anthropic for
Bedrock for an open-source model without touching application logic — which
matters because clients have both preferences and procurement constraints.

The interface is deliberately small. It models the lowest common denominator
of modern chat-completion APIs:

    - a list of role/content messages
    - an optional system prompt
    - optional tool definitions + tool-call results
    - sampling params (temperature, max_tokens)
    - streaming or non-streaming

Provider-specific features that genuinely have no equivalent elsewhere
(e.g. Anthropic prompt caching, OpenAI logprobs) are passed through the
`extra` dict and documented per-provider. Reach for `extra` sparingly — every
use of it is a small crack in the abstraction.
"""

from __future__ import annotations

import abc
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Role(StrEnum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass
class Message:
    """One turn in a conversation.

    `tool_calls` is populated on assistant messages that request tool use.
    `tool_call_id` is set on tool-result messages so the model can match the
    result back to the call.
    """

    role: Role
    content: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    tool_call_id: str | None = None
    name: str | None = None  # tool name, for tool-result messages


@dataclass
class ToolCall:
    """A model's request to invoke a tool."""

    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class ToolDefinition:
    """A tool the model is allowed to call.

    `parameters` is a JSON Schema object describing the arguments. Keeping it
    as raw JSON Schema (rather than a per-provider type) means the same
    definition works across every provider.
    """

    name: str
    description: str
    parameters: dict[str, Any]


@dataclass
class Usage:
    """Token accounting for a single request. Feeds `lib.observability.cost_tracking`."""

    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0  # prompt-cache hits, where the provider reports them

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass
class CompletionResponse:
    """A normalized non-streaming response.

    `raw` keeps the untouched provider response for debugging and for the
    rare case where you need a field the abstraction doesn't surface.
    """

    text: str
    model: str
    provider: str
    usage: Usage
    tool_calls: list[ToolCall] = field(default_factory=list)
    stop_reason: str | None = None
    raw: Any = None

    @property
    def requested_tools(self) -> bool:
        return len(self.tool_calls) > 0


@dataclass
class StreamChunk:
    """One delta in a streaming response.

    Exactly one of `text_delta` / `tool_call` is meaningful per chunk; the
    final chunk carries `usage` and `stop_reason`.
    """

    text_delta: str = ""
    tool_call: ToolCall | None = None
    usage: Usage | None = None
    stop_reason: str | None = None


class BaseProvider(abc.ABC):
    """Every concrete provider implements this.

    Concrete classes: AnthropicClient, OpenAIClient, BedrockClient,
    VertexClient, and OpenSourceClient (OpenAI-compatible local servers).
    """

    #: short, stable identifier used in logs, cost records, and the factory
    name: str = "base"

    def __init__(self, default_model: str, **kwargs: Any) -> None:
        self.default_model = default_model
        self._config = kwargs

    @abc.abstractmethod
    def complete(
        self,
        messages: list[Message],
        *,
        system: str | None = None,
        model: str | None = None,
        tools: list[ToolDefinition] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        extra: dict[str, Any] | None = None,
    ) -> CompletionResponse:
        """Run a single non-streaming completion."""

    @abc.abstractmethod
    def stream(
        self,
        messages: list[Message],
        *,
        system: str | None = None,
        model: str | None = None,
        tools: list[ToolDefinition] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        extra: dict[str, Any] | None = None,
    ) -> Iterator[StreamChunk]:
        """Run a single streaming completion, yielding `StreamChunk`s."""

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<{type(self).__name__} model={self.default_model!r}>"

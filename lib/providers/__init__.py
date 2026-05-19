"""Provider abstraction layer — public surface.

Application code does:

    from lib.providers import get_provider, Message, Role

    llm = get_provider()                       # uses DEFAULT_PROVIDER from .env
    resp = llm.complete([Message(Role.USER, "hello")])
    print(resp.text)

Swapping providers is a config change, not a code change. `get_provider("bedrock")`
or setting `DEFAULT_PROVIDER=bedrock` is the whole migration.
"""

from __future__ import annotations

import os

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

__all__ = [
    "get_provider",
    "BaseProvider",
    "CompletionResponse",
    "Message",
    "Role",
    "StreamChunk",
    "ToolCall",
    "ToolDefinition",
    "Usage",
]


def get_provider(name: str | None = None, **overrides) -> BaseProvider:
    """Return a configured provider.

    `name` defaults to the `DEFAULT_PROVIDER` env var. Provider SDKs are
    imported lazily inside each client, so installing only `anthropic` and
    asking for the Anthropic provider works without the others present.

    Supported names: anthropic, openai, bedrock, vertex, opensource.
    """
    name = (name or os.getenv("DEFAULT_PROVIDER", "anthropic")).lower()
    model = overrides.pop("model", None) or os.getenv("DEFAULT_MODEL")

    if name == "anthropic":
        from .anthropic_client import AnthropicClient
        return AnthropicClient(default_model=model or "claude-opus-4-7", **overrides)

    if name == "openai":
        from .openai_client import OpenAIClient
        return OpenAIClient(default_model=model or "gpt-4o", **overrides)

    if name == "bedrock":
        from .bedrock_client import BedrockClient
        return BedrockClient(
            default_model=model or os.getenv("BEDROCK_MODEL_ID")
            or "anthropic.claude-3-5-sonnet-20241022-v2:0",
            region=os.getenv("AWS_REGION", "us-east-1"),
            **overrides,
        )

    if name == "vertex":
        from .vertex_client import VertexClient
        return VertexClient(
            default_model=model or "gemini-2.0-flash",
            project=os.getenv("GOOGLE_CLOUD_PROJECT"),
            location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
            **overrides,
        )

    if name == "opensource":
        from .openai_client import OpenSourceClient
        return OpenSourceClient(
            default_model=model or "llama3.1",
            base_url=os.getenv("OPENSOURCE_BASE_URL", "http://localhost:11434/v1"),
            api_key=os.getenv("OPENSOURCE_API_KEY", "not-needed"),
            **overrides,
        )

    raise ValueError(
        f"Unknown provider {name!r}. "
        "Expected one of: anthropic, openai, bedrock, vertex, opensource."
    )

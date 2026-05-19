"""Google Vertex AI provider implementation.

The GCP counterpart to `BedrockClient`. When a client is a Google Cloud shop,
Vertex is the path of least procurement resistance — and Vertex also hosts
Anthropic Claude models, so "use Claude, but on our GCP account" is a common
and easily-satisfied request.

Two model families show up here:
  - Gemini, via the `google-genai` Vertex surface.
  - Claude on Vertex, via the Anthropic Vertex SDK (`AnthropicVertex`).

This implementation targets Gemini; for Claude-on-Vertex, instantiate
`AnthropicClient` with the `AnthropicVertex` transport (see the provider
README). Auth uses Application Default Credentials — set
`GOOGLE_APPLICATION_CREDENTIALS` or run on a GCP identity.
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
    Usage,
)


class VertexClient(BaseProvider):
    name = "vertex"

    def __init__(self, default_model: str = "gemini-2.0-flash", project: str | None = None,
                 location: str = "us-central1", **kw: Any):
        super().__init__(default_model, **kw)
        from google import genai

        self._genai = genai
        self._client = genai.Client(vertexai=True, project=project, location=location)

    def _to_contents(self, messages: list[Message]) -> list[dict[str, Any]]:
        # Gemini uses "model" for the assistant role and "parts" for content.
        contents: list[dict[str, Any]] = []
        for m in messages:
            role = "model" if m.role is Role.ASSISTANT else "user"
            contents.append({"role": role, "parts": [{"text": m.content}]})
        return contents

    def complete(self, messages, *, system=None, model=None, tools=None,
                 temperature=0.7, max_tokens=1024, extra=None) -> CompletionResponse:
        config: dict[str, Any] = {"temperature": temperature, "max_output_tokens": max_tokens}
        if system:
            config["system_instruction"] = system

        resp = self._client.models.generate_content(
            model=model or self.default_model,
            contents=self._to_contents(messages),
            config=config,
        )
        meta = resp.usage_metadata
        return CompletionResponse(
            text=resp.text or "",
            model=model or self.default_model,
            provider=self.name,
            usage=Usage(
                input_tokens=getattr(meta, "prompt_token_count", 0) or 0,
                output_tokens=getattr(meta, "candidates_token_count", 0) or 0,
                cached_input_tokens=getattr(meta, "cached_content_token_count", 0) or 0,
            ),
            stop_reason=str(resp.candidates[0].finish_reason) if resp.candidates else None,
            raw=resp,
        )

    def stream(self, messages, *, system=None, model=None, tools=None,
               temperature=0.7, max_tokens=1024, extra=None) -> Iterator[StreamChunk]:
        config: dict[str, Any] = {"temperature": temperature, "max_output_tokens": max_tokens}
        if system:
            config["system_instruction"] = system
        for event in self._client.models.generate_content_stream(
            model=model or self.default_model,
            contents=self._to_contents(messages),
            config=config,
        ):
            if event.text:
                yield StreamChunk(text_delta=event.text)

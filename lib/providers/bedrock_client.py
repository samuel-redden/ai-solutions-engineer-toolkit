"""AWS Bedrock provider implementation.

Bedrock is frequently mandatory in enterprise engagements: procurement has
already signed off on AWS, data residency is handled, and billing is
consolidated. Having this ready means "the client requires Bedrock" costs
zero engineering time.

We use the Bedrock **Converse API**, which gives a single message shape
across the model families on Bedrock (Anthropic, Llama, Mistral, ...). That
makes the translation here close to the Anthropic one — system as a top-level
field, tool use as content blocks.

Auth follows the standard boto3 credential chain: IAM role first, then
environment variables. Prefer a role; static keys in `.env` are a last resort.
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


class BedrockClient(BaseProvider):
    name = "bedrock"

    def __init__(self, default_model: str = "anthropic.claude-3-5-sonnet-20241022-v2:0",
                 region: str = "us-east-1", **kw: Any):
        super().__init__(default_model, **kw)
        import boto3

        self._client = boto3.client("bedrock-runtime", region_name=region)

    def _to_converse_messages(self, messages: list[Message]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for m in messages:
            if m.role is Role.TOOL:
                out.append({"role": "user", "content": [{
                    "toolResult": {
                        "toolUseId": m.tool_call_id,
                        "content": [{"text": m.content}],
                    }
                }]})
            elif m.tool_calls:
                blocks: list[dict[str, Any]] = []
                if m.content:
                    blocks.append({"text": m.content})
                for tc in m.tool_calls:
                    blocks.append({"toolUse": {
                        "toolUseId": tc.id, "name": tc.name, "input": tc.arguments,
                    }})
                out.append({"role": "assistant", "content": blocks})
            else:
                out.append({"role": m.role.value, "content": [{"text": m.content}]})
        return out

    @staticmethod
    def _to_converse_tools(tools: list[ToolDefinition] | None):
        if not tools:
            return None
        return {"tools": [{
            "toolSpec": {
                "name": t.name,
                "description": t.description,
                "inputSchema": {"json": t.parameters},
            }
        } for t in tools]}

    def _kwargs(self, messages, system, model, tools, temperature, max_tokens):
        kwargs: dict[str, Any] = {
            "modelId": model or self.default_model,
            "messages": self._to_converse_messages(messages),
            "inferenceConfig": {"temperature": temperature, "maxTokens": max_tokens},
        }
        if system:
            kwargs["system"] = [{"text": system}]
        tool_config = self._to_converse_tools(tools)
        if tool_config:
            kwargs["toolConfig"] = tool_config
        return kwargs

    def complete(self, messages, *, system=None, model=None, tools=None,
                 temperature=0.7, max_tokens=1024, extra=None) -> CompletionResponse:
        resp = self._client.converse(
            **self._kwargs(messages, system, model, tools, temperature, max_tokens)
        )
        text_parts: list[str] = []
        tool_calls: list[ToolCall] = []
        for block in resp["output"]["message"]["content"]:
            if "text" in block:
                text_parts.append(block["text"])
            elif "toolUse" in block:
                tu = block["toolUse"]
                tool_calls.append(ToolCall(id=tu["toolUseId"], name=tu["name"],
                                           arguments=tu["input"]))
        usage = resp["usage"]
        return CompletionResponse(
            text="".join(text_parts),
            model=model or self.default_model,
            provider=self.name,
            usage=Usage(input_tokens=usage["inputTokens"], output_tokens=usage["outputTokens"]),
            tool_calls=tool_calls,
            stop_reason=resp.get("stopReason"),
            raw=resp,
        )

    def stream(self, messages, *, system=None, model=None, tools=None,
               temperature=0.7, max_tokens=1024, extra=None) -> Iterator[StreamChunk]:
        resp = self._client.converse_stream(
            **self._kwargs(messages, system, model, tools, temperature, max_tokens)
        )
        for event in resp["stream"]:
            if "contentBlockDelta" in event:
                delta = event["contentBlockDelta"]["delta"]
                if "text" in delta:
                    yield StreamChunk(text_delta=delta["text"])
            elif "messageStop" in event:
                yield StreamChunk(stop_reason=event["messageStop"].get("stopReason"))
            elif "metadata" in event:
                u = event["metadata"].get("usage", {})
                yield StreamChunk(usage=Usage(
                    input_tokens=u.get("inputTokens", 0),
                    output_tokens=u.get("outputTokens", 0),
                ))

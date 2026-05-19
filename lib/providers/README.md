# Provider abstraction layer

A thin wrapper that lets you swap between Anthropic, OpenAI, open-source
models, Bedrock, and Vertex **without rewriting application logic**.

## Why this exists

Clients have preferences and procurement constraints. One client has an
enterprise AWS agreement and wants Bedrock; the next is a Google shop and wants
Vertex; a third wants everything self-hosted for data-residency reasons. If
application code imports a vendor SDK directly, every one of those is a
rewrite. With this layer, it's a config change.

## The rule

**Application code imports only from `lib.providers`.** Never `import anthropic`
or `import openai` in a pattern, a demo, or client code. If you need a feature
the abstraction doesn't expose, extend the abstraction — don't bypass it.

## Usage

```python
from lib.providers import get_provider, Message, Role

llm = get_provider()                        # DEFAULT_PROVIDER from .env
resp = llm.complete(
    [Message(Role.USER, "Summarize the SOC 2 trust principles.")],
    system="You are a precise security analyst.",
    max_tokens=500,
)
print(resp.text, resp.usage.total_tokens)
```

Streaming:

```python
for chunk in llm.stream([Message(Role.USER, "Explain RAG.")]):
    print(chunk.text_delta, end="", flush=True)
```

Switching provider — pick one:

```python
llm = get_provider("bedrock")               # explicit
# or set DEFAULT_PROVIDER=bedrock in .env    # implicit, zero code change
```

## Supported providers

| Name         | Backed by                    | Notes |
|--------------|------------------------------|-------|
| `anthropic`  | `anthropic` SDK              | Prompt caching via `extra={"cache_system": True}`. |
| `openai`     | `openai` SDK                 | Also backs any OpenAI-compatible endpoint. |
| `bedrock`    | `boto3` Converse API         | IAM-role auth preferred. Enterprise AWS default. |
| `vertex`     | `google-genai` (Vertex)      | Gemini. For Claude-on-Vertex see below. |
| `opensource` | `openai` SDK + custom base   | Ollama, vLLM, LM Studio, Together, Groq, ... |

## Claude on Vertex / Claude on Bedrock

Claude is available on both Bedrock and Vertex. For Bedrock, use the `bedrock`
provider with an `anthropic.*` model ID. For Vertex, the cleanest path is the
Anthropic Vertex SDK — instantiate `AnthropicClient` with an `AnthropicVertex`
transport. This keeps Claude's prompt-caching and tool-use translation while
satisfying a GCP procurement constraint.

## Extending

The interface lives in `base.py` and is deliberately small. To add a provider:

1. Subclass `BaseProvider`, implement `complete` and `stream`.
2. Translate to/from the provider's native message shape in private helpers.
3. Register it in `get_provider()`.
4. Add a translation note here and an integration test in `tests/integration/`.

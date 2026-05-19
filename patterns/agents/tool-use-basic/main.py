"""Basic tool use — a single round-trip of function calling.

The smallest complete agentic interaction:

    1. Define tools (name, description, JSON-Schema args).
    2. Send the user message + tool definitions to the model.
    3. The model replies with a tool call instead of text.
    4. We execute the tool locally and send the result back.
    5. The model replies with a final natural-language answer.

This is the building block every agent pattern is made of. `react-loop/`
generalizes it to many turns; `multi-agent/` composes several of these.

Runnable standalone: `python patterns/agents/tool-use-basic/main.py`.
"""

from __future__ import annotations

from dotenv import load_dotenv

from lib.providers import Message, Role, ToolDefinition, get_provider

load_dotenv()

# --- Tool definitions: what the model is allowed to call --------------------
TOOLS = [
    ToolDefinition(
        name="get_weather",
        description="Get the current weather for a city.",
        parameters={
            "type": "object",
            "properties": {"city": {"type": "string", "description": "City name"}},
            "required": ["city"],
        },
    ),
    ToolDefinition(
        name="convert_currency",
        description="Convert an amount from one currency to another.",
        parameters={
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "from_currency": {"type": "string"},
                "to_currency": {"type": "string"},
            },
            "required": ["amount", "from_currency", "to_currency"],
        },
    ),
]


# --- Tool implementations: stubs here; real APIs in an engagement -----------
def get_weather(city: str) -> str:
    fake = {"london": "12°C, light rain", "tokyo": "21°C, clear"}
    return fake.get(city.lower(), f"No data for {city}")


def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    rates = {("USD", "EUR"): 0.92, ("EUR", "USD"): 1.09}
    rate = rates.get((from_currency.upper(), to_currency.upper()))
    if rate is None:
        return f"No rate for {from_currency}->{to_currency}"
    return f"{amount} {from_currency} = {round(amount * rate, 2)} {to_currency}"


TOOL_IMPLS = {"get_weather": get_weather, "convert_currency": convert_currency}


def run(question: str) -> str:
    """One question -> (optional tool call) -> final answer."""
    llm = get_provider()
    messages = [Message(Role.USER, question)]

    # Step 1: model decides whether to call a tool.
    resp = llm.complete(messages, tools=TOOLS, temperature=0.0)

    if not resp.requested_tools:
        return resp.text  # model answered directly, no tool needed

    # Step 2: record the model's tool-call turn, then execute each call.
    messages.append(Message(Role.ASSISTANT, resp.text, tool_calls=resp.tool_calls))
    for call in resp.tool_calls:
        impl = TOOL_IMPLS[call.name]
        result = impl(**call.arguments)
        print(f"  -> called {call.name}({call.arguments}) = {result!r}")
        messages.append(Message(Role.TOOL, result, tool_call_id=call.id, name=call.name))

    # Step 3: model produces the final answer from the tool results.
    final = llm.complete(messages, tools=TOOLS, temperature=0.0)
    return final.text


def main() -> None:
    for question in [
        "What's the weather in Tokyo?",
        "How much is 100 USD in EUR?",
        "Who wrote Hamlet?",  # needs no tool — model should just answer
    ]:
        print(f"Q: {question}")
        print(f"A: {run(question)}\n")


if __name__ == "__main__":
    main()

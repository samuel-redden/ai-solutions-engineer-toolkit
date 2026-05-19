"""Structured extraction — unstructured text -> typed, validated data.

The job: pull a known set of fields out of free text and get back something a
downstream system can trust. "The model returned JSON-ish text" is not the
finish line — schema-valid, typed data is.

The pattern, three parts:
  1. A Pydantic schema defines exactly what you want and the types.
  2. The schema is rendered into the prompt so the model knows the target.
  3. The output is parsed *and* validated against the schema; on failure the
     validation errors are fed back for one corrective retry.

That retry loop is what makes extraction production-grade — models occasionally
miss a field or get a type wrong, and a single targeted retry recovers most of
those cases without human intervention.

Runnable standalone: `python patterns/extraction/main.py`.
"""

from __future__ import annotations

import json

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from lib.guardrails import validate_schema
from lib.providers import Message, Role, get_provider

load_dotenv()


# --- The target schema. This is the contract. ------------------------------
class LineItem(BaseModel):
    description: str
    quantity: int = Field(ge=1)
    unit_price: float = Field(ge=0)


class Invoice(BaseModel):
    invoice_number: str
    vendor: str
    invoice_date: str = Field(description="ISO 8601 date, YYYY-MM-DD")
    line_items: list[LineItem]
    total: float = Field(ge=0)


SAMPLE = """
INVOICE  #INV-2026-0042
From: Northwind Cloud Services
Date: March 3, 2026

  2x  Managed Postgres (monthly)   @ $120.00
  1x  Egress overage               @ $34.50

Amount due: $274.50
"""


def extract(text: str, schema: type[BaseModel], *, max_retries: int = 1):
    """Extract `schema` from `text`, retrying once with validation feedback."""
    llm = get_provider()
    schema_json = json.dumps(schema.model_json_schema(), indent=2)

    system = (
        "Extract the requested fields from the document. Respond with a single "
        "JSON object matching this JSON Schema exactly — no prose, no markdown "
        f"fence:\n\n{schema_json}"
    )
    messages = [Message(Role.USER, f"Document:\n{text}")]

    for attempt in range(max_retries + 1):
        resp = llm.complete(messages, system=system, temperature=0.0, max_tokens=800)
        result = validate_schema(resp.text, schema)
        if result.ok:
            return result.value

        print(f"  attempt {attempt + 1} failed validation: {result.error[:120]}...")
        if attempt < max_retries:
            # Corrective retry: hand the model its own output and the errors.
            messages.append(Message(Role.ASSISTANT, resp.text))
            messages.append(Message(
                Role.USER,
                f"That did not validate. Errors:\n{result.error}\n"
                "Return corrected JSON only.",
            ))
    raise ValueError("Extraction failed after retries.")


def main() -> None:
    print("Extracting structured invoice data...\n")
    invoice = extract(SAMPLE, Invoice)
    print(invoice.model_dump_json(indent=2))
    # The result is a typed object — downstream code gets autocomplete and safety.
    assert isinstance(invoice, Invoice)
    print(f"\nLine items: {len(invoice.line_items)}, total: ${invoice.total}")


if __name__ == "__main__":
    main()

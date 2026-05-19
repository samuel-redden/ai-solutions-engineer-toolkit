# Azure Functions deployment

The serverless option for Azure-committed clients. Use the **Python v2
programming model** (decorator-based) and the Flex Consumption plan for
scale-to-zero with reduced cold starts.

## Outline

`function_app.py`:

```python
import azure.functions as func
from lib.providers import get_provider, Message, Role

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

@app.route(route="query", methods=["POST"])
def query(req: func.HttpRequest) -> func.HttpResponse:
    question = req.get_json().get("question", "")
    resp = get_provider().complete([Message(Role.USER, question)])
    return func.HttpResponse(resp.text)
```

## Notes

- **Secrets** — Key Vault, referenced from Application Settings. Never plaintext
  app settings for API keys.
- **Identity** — prefer a managed identity for Azure resource access (and for
  Azure OpenAI) over static keys.
- **Timeout** — raise `functionTimeout` in `host.json`; the Consumption plan
  default is short relative to model latency.
- **Azure OpenAI** — if the client uses Azure OpenAI, point the `openai`
  provider at the Azure endpoint via `base_url`; the abstraction absorbs it.

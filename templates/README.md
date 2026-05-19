# Templates

Project starter templates. A template is the fast path from "we should build
X" to "X is running" — a pre-arranged skeleton that lifts the right patterns
and libs into place.

| Template                  | Starts |
|----------------------------|--------|
| `new-rag-project/`         | A retrieval-augmented generation project. |
| `new-agent-project/`       | An agentic / tool-use project. |
| `new-extraction-pipeline/` | A structured-extraction pipeline. |
| `new-client-engagement/`   | A full client engagement scaffold. |

## Using a template

The client-engagement template has a script:

```bash
bash scripts/bootstrap-client-project.sh "Acme Corp"
```

For the others, copy the directory and follow its README.

## Template vs. pattern

- A **pattern** (`patterns/`) is a runnable reference *implementation* — you
  read it and lift ideas.
- A **template** (here) is a project *skeleton* — you copy it and start
  building inside it.

Templates reference patterns and `lib/`; they do not duplicate them.

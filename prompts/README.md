# Prompt library

A versioned, curated collection of prompts organized by task type. This is a
compounding asset — every prompt that survives contact with a real engagement
gets refined and added, and over time it becomes a genuine competitive edge.

## Layout

```
prompts/
├── extraction/        prompts that pull structured data from text
├── summarization/     prompts that condense
├── classification/    prompts that label and route
├── reasoning/         prompts for analysis, planning, multi-step thinking
├── code-generation/   prompts that produce or modify code
└── system-prompts/    reusable system-prompt components, mixed and matched
```

## File format

One prompt per Markdown file. Every file carries this frontmatter:

```markdown
---
id: extraction/contract-key-terms
version: 3
task_type: extraction
tested_against:
  - { model: claude-opus-4-7, result: "0.94 field-F1 on 50-contract set" }
  - { model: gpt-4o,          result: "0.89 field-F1; weaker on dates" }
status: production        # draft | production | deprecated
---

## Rationale
Why the prompt is shaped this way. The design decisions, not a restatement.

## Failure modes
What breaks it — observed in practice, not hypothesized.

## Prompt
The actual prompt text, in a fenced block. Use {placeholders} for variables.

## Changelog
- v3: added explicit null instruction for missing fields
- v2: ...
```

## Conventions

- **Versioning** — bump `version` on any change to the prompt body. Never
  edit a `production` prompt in place without a version bump; downstream evals
  pin to versions.
- **Rationale is mandatory.** A prompt with no explained rationale is a guess,
  not an asset.
- **Failure modes are mandatory.** A prompt with no failure-mode notes hasn't
  been used enough to belong here.
- **`tested_against` is mandatory before `status: production`.** Cite the eval
  set and the number. "Works well" is not a result.

## Testing approach

Every production prompt has a matching dataset in `evals/datasets/` and is run
through `evals/` on model upgrades. The workflow when a new model ships: run
the full prompt library against it, record results in `tested_against`, and
flag any regressions before recommending the model to a client.

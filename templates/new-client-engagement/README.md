# {{CLIENT}} — AI engagement

> Scaffolded from `templates/new-client-engagement/`. This is a **client
> repository**: it is private to the engagement and is never committed back to
> `ai-solutions-engineering`. Reusable, client-agnostic work is extracted
> *deliberately*, after the engagement.

## Engagement status

- **Phase:** Discovery | POC | Production
- **Started:** <YYYY-MM-DD>
- **Success metric:** <agreed in discovery — fill in>

## Layout

```
src/        engagement code — built by lifting from the patterns library
data/       client data — gitignored, never committed
docs/       discovery memo, deliverables, decisions for this engagement
evals/      golden datasets and results specific to this engagement
.env        client-scoped credentials (gitignored)
```

## Getting started

```bash
cp .env.example .env        # fill in client-scoped credentials
```

Then follow the playbooks in the main `ai-solutions-engineering` repo:
`docs/playbooks/discovery.md` → `poc.md` → `production.md`.

## Working method

- Lift patterns from `ai-solutions-engineering/patterns/` rather than writing
  from scratch.
- Use the `lib/` abstractions — provider, retrieval, guardrails, observability.
- Build the eval set early; measure every change.

## Security note

This repo holds client data and client credentials. Treat it accordingly:
no secrets in code, `.env` and `data/` gitignored, audit logging on for any
deployed component. See `ai-solutions-engineering/security/`.

## Extraction checklist (at engagement close)

For each non-trivial thing built here, ask: *would I do this the same way next
time?* If yes — generalize it, strip the `{{CLIENT}}`-specific parts, and open
a PR against `ai-solutions-engineering`.

- [ ] Reusable patterns identified
- [ ] Reusable lib utilities identified
- [ ] Playbook refinements noted
- [ ] PR(s) opened against the main repo

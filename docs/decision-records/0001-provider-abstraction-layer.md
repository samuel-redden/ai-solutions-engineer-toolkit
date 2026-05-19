# ADR-0001: A provider abstraction layer between app code and vendor SDKs

- **Status:** accepted
- **Date:** 2026-05-18
- **Deciders:** Samuel Redden

## Context

Engagements land on different model providers for reasons that have nothing to
do with engineering: one client has an enterprise AWS agreement and mandates
Bedrock, the next is a Google shop and wants Vertex, a third needs everything
self-hosted for data residency. If application code imports a vendor SDK
directly, each of those is a partial rewrite — and the rewrite recurs on every
engagement.

## Decision

All application code goes through a thin abstraction layer (`lib/providers/`).
It exposes one interface — `complete`, `stream`, a normalized message/response
shape — and a `get_provider()` factory driven by config. Vendor SDKs are
imported lazily inside each concrete provider and never elsewhere.

## Consequences

- **Easier:** swapping providers is a config change; the cross-engagement
  abstraction is reused; provider SDKs are an optional, lazily-imported dep.
- **Harder:** a genuinely provider-specific feature must be either modelled
  into the interface or passed through the `extra` escape hatch — a small,
  deliberate tax. Translation code per provider must be maintained.
- **Rules out:** reaching for a vendor SDK's newest feature the day it ships
  without first deciding how it fits the abstraction.

## Alternatives considered

- **Use one provider's SDK directly.** Rejected — guarantees a rewrite on the
  first engagement that mandates a different provider.
- **Adopt a heavy framework (LangChain et al.).** Rejected — more surface area
  and abstraction than needed, and still leaks provider specifics. A thin
  purpose-built layer is easier to reason about and to defend in a review.

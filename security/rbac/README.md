# Role-based access control

RBAC for an AI system has to cover three planes that a traditional app does
not separate so sharply:

1. **Who can use which models.** A frontier model costs 50x a small one;
   GPT-class and Claude-class access may differ by procurement. Not every user
   gets every model.
2. **Who can reach which data.** This is the subtle one — see below.
3. **Who can do which actions.** For agents: which tools each role's agent may
   invoke.

## The hard part: retrieval respects permissions

A RAG system's biggest access-control failure mode: documents are indexed with
their permissions stripped, so the chatbot answers every user from the *whole*
corpus — including the restricted HR space, the board deck, the salary sheet.

The fix is to carry source permissions into the index and filter at query
time:

- Loaders preserve the source ACL in `Document.metadata` (the
  `confluence_loader` keeps `space`, the `sharepoint_loader` keeps
  `site`/`library` for exactly this).
- Each chunk is stored with an access tag (group, label, classification).
- Retrieval passes a metadata `filter` derived from the *caller's* identity, so
  a user can only ever retrieve chunks they are entitled to see.

`lib/retrieval/stores` already exposes a `filter` argument on `query()` —
this is what it is for.

## Role model (starting point)

| Role        | Models            | Data scope          | Agent tools |
|-------------|-------------------|---------------------|-------------|
| `viewer`    | small/fast only   | public corpus       | read-only   |
| `analyst`   | standard models   | + team corpus       | read + search |
| `engineer`  | all models        | + restricted corpus | + write tools |
| `admin`     | all               | all                 | all + config |

Adapt per client; the structure — model × data × action — is the reusable part.

## Implementation notes

- Enforce at the **API boundary** (the FastAPI service), not in the model
  prompt. "The system prompt says don't reveal X" is not access control.
- Tie roles to the client's existing IdP (Entra ID, Okta) — don't build a new
  user store.
- The retrieval `filter` is enforced server-side from the authenticated
  identity; it must never be a client-supplied parameter.

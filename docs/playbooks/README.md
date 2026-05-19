# Engagement playbooks

The repeatable process for running an engagement. Three phases, in order.

| Phase                         | Goal | When it's done |
|-------------------------------|------|----------------|
| [Discovery](./discovery.md)   | Understand the problem; scope a POC | A discovery memo + go/no-go. |
| [POC](./poc.md)               | Prove or disprove the idea, fast    | An eval result + cost projection + recommendation. |
| [Production](./production.md) | Make it operable, safe, handover-ready | The hardening checklist complete + handover done. |

## The thread running through all three

Every phase produces a **written deliverable** and every phase is **measured**.
Discovery sets the success metric; POC tests against it; production gates
deploys on it. An engagement that can't point to a number at each phase is
running on vibes.

## After production: extract

The phase that makes the next engagement faster. After handover, walk the work
and ask of each piece: *would I do this the same way next time?* If yes,
generalize it (strip client specifics) and add it to this repo — a pattern, a
lib utility, a playbook refinement. That discipline is the entire premise of
this repo.

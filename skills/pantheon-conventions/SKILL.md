---
name: pantheon-conventions
description: "Pantheon Intelligence's house rules: ADR format and numbering, product naming, the self-hosted rule, Australian English, short CLAUDE.md files. Use when writing docs, ADRs, CLAUDE.md, names or user-facing text in a Pantheon repo."
---

# Pantheon conventions

## ADRs

- One decision per file in `docs/adr/`, named `NNNN-slug.md`, numbered sequentially: scan for the highest number and add one. The title is `# ADR-NNNN: <title>`.
- Format: **Status**, **Date**, then **Context**, **Decision**, **Consequences**. The template is `ADR-FORMAT.md` in `pantheon:domain-modeling`.
- Never edit an accepted decision. A change of mind is a new ADR; the old one stays, marked `Superseded by ADR-NNNN`.
- Offer an ADR only for a decision that is hard to reverse, surprising without context, and the result of a real trade-off.

## Naming

- **One Greek figure per product domain.** In use: **Aegis** (AI defender), **Eris** (controlled attack harness), **Hestia** (model host), **Helios** (digital twin), **Daedalus** (decoy generator) and its **Labyrinth** (decoy environment), **Hephaestus** (the software factory). AIRA is the one existing non-Greek name.
- Before using a new name, check it isn't taken, then record it in the repo's `GLOSSARY.md` (and an ADR if it names a product).
- Use `GLOSSARY.md` terms exactly. "Campaign" always names its product: "Eris campaign", "Aegis defence campaign".

## Self-hosted by default

No feature sends customer data anywhere the customer hasn't configured and acknowledged. That includes model calls, telemetry, crash reports, update checks and "phone-home" decoys. A spec that needs an outbound flow names the destination, the data, and the customer's acknowledgement step, and `pantheon:threat-model` covers it.

## Writing

- **Australian English** in docs and user-facing text: authorise, organisation, defence, behaviour, licence (noun).
- Plain, short sentences. Name the product, the term and the file rather than "it".
- Status labels stay truthful: never call something shipped, live or tested when it isn't.

## CLAUDE.md files

Short and made of pointers: what this is, current state, what to read first, hard rules. Under about 150 lines; detail lives in `docs/`. Follow `pantheon:writing-for-agents`.

## Repo shape

```
CLAUDE.md     GLOSSARY.md     GUARDED.md
docs/         PRDs, architecture, threat-model.md, roadmap, open questions
docs/adr/     numbered decisions
docs/agents/  issue tracker, labels, models, range access (written by pantheon:setup-repo)
```

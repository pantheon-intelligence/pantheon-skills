# CLAUDE.md — pantheon-skills

Context for Claude Code sessions working in this repo.

## What this is

The skills pack for **Hephaestus**, the software factory that builds Pantheon Intelligence's **Aegis** (AI defender) and **Eris** (controlled attack harness). It vendors a curated, pinned subset of two MIT-licensed skill repos and adds Pantheon's own security skills.

## Read first

- `docs/handoff.md`: where things stand and what to do next. Start here.
- `E:\personal\ai\pantheon-intelligence\docs\software-factory.md`: the agreed factory design and its decisions table.
- `E:\personal\ai\aegis-eris\docs\products\eris\prd.md` and `E:\personal\ai\aegis-eris\docs\products\aegis\prd.md` (plus `hostile-castle.md` beside it): the products the factory builds.

## Rules

- **Pinned, never auto-updated.** Every vendored skill records its source repo, path and commit in `UPSTREAM.md`. Upstream changes arrive only through a reviewed change, at most monthly.
- **Attribution.** Keep each source's MIT licence text in `licenses/`, and note "Adapted from …" at the foot of any modified skill.
- **Claude Code native.** Vendored pstack skills are rewritten to Claude Code names (`Agent`, `AskUserQuestion`, `model` plus `effort`). No runtime translation tables, no Cursor-only features.
- **No third-party hooks.** Any hook in this pack is written here, and is a guarded path.
- **Guarded paths are never landed by an agent:** this pack's hooks, `guarded-paths`, and the factory's workflows. Propose; TJ merges.
- **Small skills.** Follow `writing-for-agents`: short descriptions, pointers to detail, no sprawl.
- Australian English in docs.

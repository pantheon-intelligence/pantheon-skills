# Handoff: building pantheon-skills

- **Date:** 2026-12-11
- **From:** the chat session that assessed mattpocock/skills and pstack, and agreed the factory design.
- **Goal of this repo's first session:** complete first steps 1 and 2 of the factory doc. Vendor the "take" set at pinned commits, adapt it, and write the four new skills.

## Agreed so far

See the decisions table in `E:\personal\ai\pantheon-intelligence\docs\software-factory.md`. In short:

- Build our own factory (Hephaestus) rather than adopt either repo as it is.
- One pinned pack: Matt's design and planning spine, pstack's verification discipline and `interrogate`, plus new Pantheon skills.
- Guarded paths: agents propose, TJ merges, always with run-proven adversarial review.
- One shared test range for Aegis and Eris; work is proven on the range.
- Two product repos. Eris first.

## Sources (pinned)

| Source | Repo | Commit assessed |
| --- | --- | --- |
| Matt Pocock's skills | `https://github.com/mattpocock/skills` | `de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e` (2026-12-10) |
| pstack (upstream, Claude Code copy under `harness/pstack/claude-code/`) | `https://github.com/cursor/plugins` | `c46fb7f12286838ac34e896892e060db61a0b102` (2026-12-10); last pstack change `aa9d1df` |

Clone both into a scratch folder outside this repo, check out these commits, and copy from there. Record each copied file in `UPSTREAM.md`.

## What to vendor

**From mattpocock/skills** (`skills/engineering/` and `skills/productivity/`), as they are unless noted:

- `grilling`, `grill-with-docs`, `domain-modeling`, `to-spec`, `to-tickets`, `implement-spec`, `code-review`, `diagnosing-bugs`, `writing-for-agents`, `handoff`, `improve-codebase-architecture`, `retro`
- `setup-matt-pocock-skills`: needed because the others read the tracker config it writes. Rename to `setup-repo`, and default to the local-markdown tracker while the product repos are docs-only.
- `tdd`: **adapt**. Test seams are agreed in the ticket at `to-tickets` time, so the loop never stops to ask during an unattended run. Keep the interactive confirmation only when the ticket names no seams.

**From pstack** (upstream `harness/pstack/claude-code/skills/`):

- `interrogate`: **adapt**. Rewrite to Claude Code names. The panel is Fable, Opus and Sonnet (single vendor, a known limitation). Keep the rule that only run-proven findings survive. It depends on parts of `arena` (worktrees, fan-out, verify): inline the parts it needs rather than vendoring all of `arena`.
- Ten principles, as they are apart from Cursor names: `prove-it-works`, `fix-root-causes`, `boundary-discipline`, `type-system-discipline`, `make-operations-idempotent`, `model-the-domain`, `laziness-protocol`, `separate-before-serializing-shared-state`, `sequence-verifiable-units`, `test-behavior-not-implementation`. Consider one `principles` skill with a short index and one file per principle, so a session loads only what it applies.
- From `poteto-mode/playbooks/`: **adapt** `bug-fix.md` (reproduce first), `autonomous-run.md` (exit predicate) and the independent-verifier rule from `shipping.md` into standalone skills. Drop the router and its mandatory `arena`.

**Leave out:** `poteto-mode`, `arena` as a standalone skill, style skills (`no-comments`, `no-prose`, `bro`, `unslop`), Cursor-only features, `ask-matt`, `triage`, `wayfinder`, `teach`, Matt's `misc/`.

## New skills to write

1. **`threat-model`**: run during `to-spec`. Produces `docs/threat-model.md` sections per spec: assets, trust boundaries, actors (customer, insider, external attacker, the attacker's own AI), abuse cases, and the control that stops each. For Eris, abuse of the tool itself; for Aegis, attempts to steer the sentinel (prompt injection through telemetry, decoy fingerprinting).
2. **`guarded-paths`**: reads `GUARDED.md` in the product repo. Any diff touching a listed path must have an `interrogate` report with zero open findings, is opened as a draft, and is never merged by an agent. Includes the CI check's spec and the CODEOWNERS lines to generate.
3. **`range`**: how to reset the test range, run an Eris campaign against it, and collect the evidence that proves a ticket. Starts as a stub until the range exists (identity tenant first).
4. **`pantheon-conventions`**: ADR format and numbering, one Greek figure per product domain, self-hosted by default (no feature sends customer data out), Australian English, short `CLAUDE.md` files of pointers.

## Repo layout (proposed)

```
CLAUDE.md
UPSTREAM.md            source, path and commit for every vendored file
licenses/              MIT texts for both sources
skills/<name>/SKILL.md one folder per skill
docs/handoff.md        this file
.claude-plugin/        plugin manifest, so product repos can install a pinned version
```

## Open question for this session

How product repos consume the pack: as a Claude Code plugin pinned to a tag of this repo, or symlinked into `~/.claude/skills`. Recommendation: plugin pinned to a tag, so each product repo states exactly which version of the factory built it.

## Done when

- Every "take" and "adapt" skill is in `skills/`, with a row in `UPSTREAM.md`.
- The four new skills exist (`range` may be a stub).
- No skill refers to a Cursor name, a Cursor-only feature, or a skill this pack doesn't ship.
- The pack installs into a scratch repo, and `/grill-with-docs` and `/to-tickets` run there.

## Status (2026-12-15)

Steps 1 and 2 are complete. Every "Done when" item is met:

- All "take" and "adapt" skills are in `skills/`, with a row in `UPSTREAM.md`. The four new skills are there; `range` is a stub.
- `python scripts/check-pack.py` passes: 25 skills and 50 files, no Cursor names, and no references to skills this pack doesn't ship.
- **Open question decided:** product repos consume the pack as a plugin. `.claude-plugin/plugin.json` names the plugin `pantheon` (version 0.1.0), and `.claude-plugin/marketplace.json` names the marketplace `pantheon-skills`, which are the names the `update` skill expects. `claude plugin validate .` passes. Its only warnings are about the plugin directory listing (no icon) and `CLAUDE.md` at the root, which is meant for this repo, not for installers.
- The pack installed into a scratch git repo with `--scope local`. `/pantheon:grill-with-docs` asked its first question. `/pantheon:to-tickets` wrote three local-markdown tickets with seams and guarded paths, and flagged that the seams were proposed, not agreed.

## Next

1. `git init` this repo, commit, push it to its git host, and tag `v0.1.0`. Product repos install that tag (see `README.md`).
2. Install the pack in the Eris repo and run `/pantheon:setup-repo` there.
3. Flesh out `range` once the identity tenant exists.

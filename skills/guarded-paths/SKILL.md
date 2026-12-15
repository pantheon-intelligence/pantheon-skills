---
name: guarded-paths
description: "The gate for safety-critical code: any diff touching a path in GUARDED.md needs a current interrogate report with zero open findings, opens as a draft, and is never merged by an agent. Use before opening or landing any PR, and when a ticket or plan touches a guarded area."
---

# Guarded paths

`GUARDED.md` at the repo root lists the code an agent may change only behind this gate: Eris's scope enforcement and technique library, Aegis's policy engine and autonomy policy, the kill switch, the audit log, secrets, the factory's own workflows, and more. A bug there is an incident at a customer.

## Does the change touch a guarded path?

Read `GUARDED.md`. Each entry is a named area, optionally followed by path globs in backticks (`- Kill switch: \`crates/campaign/src/kill_switch/**\``). Names come first; globs are added as code lands.

- A changed file matches a glob → guarded.
- The change alters what a named area does, wherever the file lives → guarded. Judge by behaviour, not filename.
- Unsure → guarded.

## The gate

A diff touching a guarded path:

1. **Opens as a draft PR**, labelled `guarded`, naming each guarded area it touches in the PR body.
2. **Has a current `interrogate` report with zero open findings.** Run `pantheon:interrogate` on the final diff. "Current" means the report's patch-id matches the PR's diff now; any new commit or rebase that changes the patch needs a new report. A finding is fixed by a fresh implementer, then interrogated again.
3. **Has a current PASS from `pantheon:verify-before-landing`.**
4. **Stays a draft.** Post the report and the verdict on the PR, then hand it to a human. The human marks it ready and merges. An agent never marks it ready, approves it, merges it, enables auto-merge on it, or dismisses a review on it.

## Never

- Edit `GUARDED.md`, `CODEOWNERS`, branch protection, CI workflows, or the pantheon skills pack, except as a draft PR proposed to a human.
- Split a guarded change so a part slips under the gate, or move guarded behaviour to an unguarded path.
- Weaken a test, a policy or a limit to make an `interrogate` finding go away.

## Enforcement in the repo

The gate is enforced outside the agent too: CODEOWNERS and branch protection require a human review on every guarded glob, and a CI check fails any PR touching one without a current zero-finding report. [enforcement.md](./enforcement.md) gives the CI check's spec and how to generate the CODEOWNERS lines. Both files are themselves guarded: propose them as a draft PR.

The pack's own hooks hold the line inside Claude Code: an edit to a guarded file asks a human (and is refused in a headless run), and agent merges, approvals, `gh pr ready` on a guarded PR, and a guarded PR opened without `--draft --label guarded` are denied. They are a backstop, not the gate: a shell command that writes a file directly isn't checked, so CI and CODEOWNERS still decide.

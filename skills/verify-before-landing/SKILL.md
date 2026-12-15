---
name: verify-before-landing
description: "Before a PR lands, an agent that did not write the code runs it as a user would and posts PASS, PASS+NOTES or FAIL, pinned to the patch it checked. Use before merging any PR."
---

# Verify before landing

Only a verdict from an agent that did not write the code counts: an author checks what it meant to build. Green CI and an approving review are not verdicts, because neither runs the change as a user would.

## 1. Verify

Spawn one verifier per PR: an `Agent` with `subagent_type: "general-purpose"`, `isolation: "worktree"`, and the `Review` row of `docs/agents/models.md`. It never wrote any of the PR's code. Give it the PR, the ticket and this brief:

> Check out the PR's head SHA. Run the change the way a user would, base against head: the CLI, the service, or a campaign on the test range (`pantheon:range`) when the ticket's acceptance criteria need one. Check each acceptance criterion with a run. "Inconclusive" is a FAIL. Report PASS, PASS+NOTES or FAIL, the head SHA, the `git patch-id --stable` of the PR's diff, and the commands and output behind each criterion.

Post the verdict on the PR as a comment.

## 2. Check the verdict still describes the code

A verdict covers a patch, not a branch. Before trusting a verdict, compare its patch-id with the PR's current diff. If they differ, the verdict is stale: verify again.

## 3. Land

- **A PR touching a guarded path** is never merged by an agent. It stays a draft: post the verdict and hand it to a human, who marks it ready and merges (`pantheon:guarded-paths`).
- **Any other PR:** a human merges it until the repo's `docs/agents/` says agents may. When they may, merge only with a current PASS or PASS+NOTES, then read the PR back (`gh pr view <pr> --json state,mergedAt`) to confirm it merged; a queued or auto-merge request is not a merge.

**Reply:** each PR's verdict, who produced it, the patch-id it covers, and what landed or was handed to a human.

---

Adapted from the independent-verifier rule in the Shipping playbook (`poteto-mode/playbooks/shipping.md`) of pstack in [cursor/plugins](https://github.com/cursor/plugins/tree/c46fb7f12286838ac34e896892e060db61a0b102/harness/pstack/claude-code/skills/poteto-mode/playbooks) (MIT). Changes: only the verifier and patch-id rules kept; stacked-PR landing, Origin, Graphite, cloud agents and control skills removed; the verifier runs as a Claude Code worktree agent; guarded paths are never merged by an agent.

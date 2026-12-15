---
name: interrogate
description: "Adversarial review: a panel of agents tries to break a change or design, and only findings proven by a run survive. Required on any diff touching a guarded path."
disable-model-invocation: true
---

# Interrogate

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## 1. Frame

- **Scope:** what the user names. Otherwise the branch diff from its merge base with the base branch, through the working tree.
- **Intent:** restate in your own words what the change is for and what problem it solves, from the user's message, the commits, the ticket and the PR description. Ask the user when the intent is unclear. Every finding is judged against this restatement.
- **Head:** record `git rev-parse HEAD` and `git diff <merge-base> | git patch-id --stable`. The report covers this patch and nothing else.
- **Uncommitted changes:** if the scope has any, save them as a patch (`git add -N . && git diff HEAD > <tmp>/scope.patch`) for each adversary to apply.

## 2. Fan out

Read the `Interrogate panel` row of `docs/agents/models.md` (default: `fable`, `opus`, `sonnet`, effort `high`). Spawn one adversary per model, all in one message, each an `Agent` with `subagent_type: "general-purpose"`, `isolation: "worktree"`, and the row's `model` and `effort`. Each works in its own worktree, so repros never collide. If a model is refused, drop that seat, keep at least two, and say so in the report.

Give each adversary the scope, the intent, the head SHA, the patch path if any, and this brief:

> Check out the head SHA in your worktree and apply the patch if one is given. Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behaviour. For a design or plan, run a prototype or probe the current tree. Keep repros in your own worktree. Never run anything against a real tenant, a customer system or any network target other than the local machine and the test range. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

## 3. Verify

Rerun each finding's command yourself, in the adversary's worktree. Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause. Adversaries find different failures, so the verdict keeps every verified finding, not one adversary's list.

## 4. Report

Write the report to the PR as a comment if there is one, and to `.scratch/interrogate/<branch>-<short-sha>.md` either way. Start it with the line `<!-- interrogate-report -->`, then:

- `Head: <sha>`
- `Patch-id: <patch-id>`
- `Open findings: <count>` (`pantheon:guarded-paths` needs `0`, on a patch-id that matches the PR's diff now)
- **Panel:** the models that ran, and any dropped seat.
- **Intent:** the restatement.
- **Findings:** for each verified finding, the command, its output, how it breaks the intent, and the adversaries that found it. Say "no verified findings" when none survive.
- **Dropped:** for each adversary, the count of dropped findings and why.

Then remove the adversaries' worktrees.

## Known limitation

The panel is three models from one vendor. They share blind spots a multi-vendor panel would not.

---

Adapted from `interrogate`, with parts of `arena` and `in-your-own-words` inlined, from pstack in [cursor/plugins](https://github.com/cursor/plugins/tree/c46fb7f12286838ac34e896892e060db61a0b102/harness/pstack/claude-code/skills) (MIT). Changes: Claude Code names; panel read from `docs/agents/models.md`; worktree, fan-out and verify steps inlined; range-only rule for repros; report pinned to a patch-id for `guarded-paths`.

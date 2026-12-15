---
name: autonomous-run
description: "Drive a task to a checkable exit predicate without stopping, within a budget, logging every iteration. For work that touches no guarded path."
disable-model-invocation: true
---

# Autonomous run

You own the exit condition. Define done, then drive to it.

## Before the first iteration

1. **State the exit predicate** as something a command can check: tests green, repro fixed, all N tickets closed, range campaign contained.
2. **State the budget:** a maximum number of iterations or a time limit. The factory caps every loop; running out is reported as a failure, never as done.
3. **Check the fence.** Read `GUARDED.md`. If the work needs to change a guarded path, this skill does not apply: hand the work back and follow `pantheon:guarded-paths`.
4. **Open the run log** at `.scratch/runs/<run-slug>.md`: the predicate, the budget, and an empty table with one row per iteration (what changed, whether the predicate moved, kept or discarded).

## Each iteration

- Make the smallest change the evidence justifies, verify it against the predicate, commit it if the predicate moved, and discard it if it didn't. Changes that "might help" are reverted, not left in.
- Verify each unit before the next rather than batching checks at the end (`sequence-verifiable-units` in `pantheon:principles`).
- Add the iteration's row to the run log.
- To wake on an event (CI, a merge), use a background task or Monitor. In an interactive session with nothing to watch, Claude Code's built-in `/loop` is the heartbeat. In a factory job, the job's schedule is.

## Stop when

- **The predicate is met.** Done.
- **A plateau:** don't stop; change approach. A plateau is not done.
- **The budget runs out.** Stop and report it as not done.
- **The work reaches a guarded path,** `GUARDED.md`, the factory's workflows, or the pantheon skills pack. Never edit them in a run. Stop and hand back.
- **An irreversible action** (deleting data, force-pushing a shared branch, deploying, messaging a customer), **a product or preference call** no experiment can settle, or **a real dead end.** Record it in the run log and stop that line of work.

Never relax the predicate to declare victory.

## Mid-run discoveries

A related bug or broken tool inside the run's scope is yours: fix it in its own commit. Anything outside the scope gets a ticket in the tracker, not a fix.

**Reply:** the exit predicate, the budget and what was spent, iterations run, what landed, what was discarded, and the final state of the predicate.

---

Adapted from the Autonomous run playbook (`poteto-mode/playbooks/autonomous-run.md`) of pstack in [cursor/plugins](https://github.com/cursor/plugins/tree/c46fb7f12286838ac34e896892e060db61a0b102/harness/pstack/claude-code/skills/poteto-mode/playbooks) (MIT). Changes: standalone skill; Claude Code names; a budget added, so running out ends the run as a failure; guarded paths, the factory and the skills pack fenced off; out-of-scope fixes become tickets; `show-me-your-work` replaced by a run log.

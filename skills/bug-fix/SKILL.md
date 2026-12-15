---
name: bug-fix
description: "Fix a bug with evidence: reproduce it on the real surface first, find the root cause, land the failing repro before the fix, and prove it on the same surface. Use when fixing a reported bug, not just diagnosing one."
---

# Bug fix

You own this fix. Every shipped line traces to runtime evidence. A change that "might help" is a hypothesis, not a fix, and it does not ship. When evidence refutes a hypothesis, revert what it motivated. The smallest change the evidence justifies ships, nothing more.

1. **Reproduce it yourself, on the surface where it was reported.** For Eris or Aegis behaviour that is the test range (`pantheon:range`); otherwise the CLI, service or test harness the report names. Ask the user to reproduce only with a stated, specific reason you cannot reach the surface, and only after driving it as far as it goes. If it won't reproduce directly, synthesise the trigger, tighten conditions, or instrument until it fires.
2. **Find the cause.** Call the Skill tool with `pantheon:diagnosing-bugs` and follow its loop. Don't guess. Confirm the surviving *mechanism* with runtime evidence before planning the fix. Read `fix-root-causes` in `pantheon:principles`.
3. **Plan the fix.** If it crosses a module boundary, check the shape against `pantheon:codebase-design` first. If it touches a path in `GUARDED.md`, follow `pantheon:guarded-paths`.
4. **Verify on the same surface.** The original repro now passes. "Inconclusive" or the wrong surface is not a pass: say so. Unit tests show branch behaviour, not bug absence.
5. **Land the failing repro before the fix.** Commit the failing test or repro first, then the fix on top (`sequence-verifiable-units` in `pantheon:principles`). Use `pantheon:tdd` when the bug has a cheap test at an agreed seam. Skip the test when it would be expensive, integration-heavy or unclear, and say why.

**Reply:** what was broken, the root cause, the fix, and how you verified it. Paste the failing-then-passing repro output verbatim, with secrets redacted.

---

Adapted from the Bug fix playbook (`poteto-mode/playbooks/bug-fix.md`) of pstack in [cursor/plugins](https://github.com/cursor/plugins/tree/c46fb7f12286838ac34e896892e060db61a0b102/harness/pstack/claude-code/skills/poteto-mode/playbooks) (MIT). Changes: standalone skill; diagnosis delegated to `diagnosing-bugs`; Cursor names, `/loop`, `why`, `architect`, control skills and the PR playbook removed; range and guarded paths added.

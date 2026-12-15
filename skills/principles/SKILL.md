---
name: principles
description: "Ten engineering principles (prove it works, fix root causes, boundaries, types, idempotency, domain modelling, laziness, shared state, verifiable units, behaviour tests). Use when building, debugging, reviewing or planning work, to load the one or two that apply."
---

# Principles

Read only the principles the task applies, not all ten. Each file is short and stands alone.

- [boundary-discipline](principles/boundary-discipline.md): Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions.
- [fix-root-causes](principles/fix-root-causes.md): Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- [laziness-protocol](principles/laziness-protocol.md): Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias toward deletion and the smallest change that solves the problem.
- [make-operations-idempotent](principles/make-operations-idempotent.md): Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. Converge to the same end state regardless of partial prior runs.
- [model-the-domain](principles/model-the-domain.md): Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files.
- [prove-it-works](principles/prove-it-works.md): Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'
- [separate-before-serializing-shared-state](principles/separate-before-serializing-shared-state.md): Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate the sharing first; serialize structurally only when one shared writer is a real invariant.
- [sequence-verifiable-units](principles/sequence-verifiable-units.md): Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units that each end in a verifiable state, check each before the next, and order delivery so the sequence proves itself to a reviewer.
- [test-behavior-not-implementation](principles/test-behavior-not-implementation.md): Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the test fails when that behavior breaks and keeps passing when only the internals change.
- [type-system-discipline](principles/type-system-discipline.md): Apply when designing types, reviewing a function signature, or writing code in any statically-typed language. Make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants, derive from authoritative schemas.

---

Adapted from the `principle-*` skills of pstack in [cursor/plugins](https://github.com/cursor/plugins/tree/c46fb7f12286838ac34e896892e060db61a0b102/harness/pstack/claude-code/skills) (MIT). Changes: ten principles gathered under one index; front matter, the Cursor adapter line and a pointer to `typescript-best-practices` removed. The principle text is unchanged.

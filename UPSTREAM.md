# Upstream

Every vendored file, where it came from, and what we did to it. Upstream changes arrive only through a reviewed change, at most monthly (see `CLAUDE.md`).

## Sources

| Key | Repo | Commit | Licence |
| --- | --- | --- | --- |
| matt | `https://github.com/mattpocock/skills` | `de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e` (2026-12-10) | [MIT](licenses/mattpocock-skills.LICENSE) |
| pstack | `https://github.com/cursor/plugins` | `c46fb7f12286838ac34e896892e060db61a0b102` (2026-12-10); last pstack change `aa9d1df` | [MIT](licenses/pstack.LICENSE) |

pstack files come from the Claude Code copy under `harness/pstack/claude-code/`.

## Status

- **as-is**: byte-identical to upstream.
- **rename-only**: only skill names changed (`/setup-matt-pocock-skills` → `/setup-repo`, internal calls → `pantheon:<name>`).
- **adapt**: rewritten; the skill ends with an "Adapted from …" note.
- **source-for-inlining**: kept only while its parts are folded into another skill, then removed.

`Blob` is the upstream git blob hash (first 12 characters). To check drift: `git hash-object <file>` and compare, or `git -C <clone> diff <commit> <new-commit> -- <path>`.

## Files

| Source | Upstream path | Here | Blob | Status |
| --- | --- | --- | --- | --- |
| matt | `skills/productivity/grilling/SKILL.md` | `skills/grilling/SKILL.md` | `bfbc297f16d8` | as-is |
| matt | `skills/engineering/grill-with-docs/SKILL.md` | `skills/grill-with-docs/SKILL.md` | `62b9efb6f991` | rename-only |
| matt | `skills/engineering/domain-modeling/ADR-FORMAT.md` | `skills/domain-modeling/ADR-FORMAT.md` | `274ca5e7f62a` | adapt |
| matt | `skills/engineering/domain-modeling/GLOSSARY-FORMAT.md` | `skills/domain-modeling/GLOSSARY-FORMAT.md` | `09f5f79d9f62` | as-is |
| matt | `skills/engineering/domain-modeling/SKILL.md` | `skills/domain-modeling/SKILL.md` | `310b16e0b714` | adapt |
| matt | `skills/engineering/diagnosing-bugs/SKILL.md` | `skills/diagnosing-bugs/SKILL.md` | `d039541ddd1c` | as-is |
| matt | `skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh` | `skills/diagnosing-bugs/scripts/hitl-loop.template.sh` | `243198464a84` | as-is |
| matt | `skills/productivity/writing-for-agents/SKILL-MECHANICS.md` | `skills/writing-for-agents/SKILL-MECHANICS.md` | `9cdbdb22aadc` | as-is |
| matt | `skills/productivity/writing-for-agents/SKILL.md` | `skills/writing-for-agents/SKILL.md` | `a37608daf6e8` | as-is |
| matt | `skills/productivity/handoff/SKILL.md` | `skills/handoff/SKILL.md` | `d71825f2bcfb` | as-is |
| matt | `skills/engineering/improve-codebase-architecture/HTML-REPORT.md` | `skills/improve-codebase-architecture/HTML-REPORT.md` | `e39e8255b879` | rename-only |
| matt | `skills/engineering/improve-codebase-architecture/SKILL.md` | `skills/improve-codebase-architecture/SKILL.md` | `db3607813c0e` | rename-only |
| matt | `skills/engineering/retro/SKILL.md` | `skills/retro/SKILL.md` | `9b22ff709f52` | rename-only |
| matt | `skills/engineering/codebase-design/DEEPENING.md` | `skills/codebase-design/DEEPENING.md` | `cd94075cfd75` | as-is |
| matt | `skills/engineering/codebase-design/DESIGN-IT-TWICE.md` | `skills/codebase-design/DESIGN-IT-TWICE.md` | `aebdc9f8c05b` | as-is |
| matt | `skills/engineering/codebase-design/SKILL.md` | `skills/codebase-design/SKILL.md` | `3f63c8146dd2` | as-is |
| matt | `skills/engineering/implement-spec/SKILL.md` | `skills/implement-spec/SKILL.md` | `df8aaa393c2e` | rename-only |
| matt | `skills/engineering/code-review/SKILL.md` | `skills/code-review/SKILL.md` | `6a5906e2d159` | rename-only |
| matt | `skills/engineering/to-spec/SKILL.md` | `skills/to-spec/SKILL.md` | `3f52599ae2a4` | adapt |
| matt | `skills/engineering/to-tickets/SKILL.md` | `skills/to-tickets/SKILL.md` | `a31c1a46a74f` | adapt |
| matt | `skills/engineering/tdd/SKILL.md` | `skills/tdd/SKILL.md` | `01eadaa34e7c` | adapt |
| matt | `skills/engineering/tdd/mocking.md` | `skills/tdd/mocking.md` | `71cbfee674d9` | as-is |
| matt | `skills/engineering/tdd/tests.md` | `skills/tdd/tests.md` | `7ab86479f925` | as-is |
| matt | `skills/engineering/setup-matt-pocock-skills/SKILL.md` | `skills/setup-repo/SKILL.md` | `200b2da1d7b7` | adapt |
| matt | `skills/engineering/setup-matt-pocock-skills/domain.md` | `skills/setup-repo/domain.md` | `4032de016c1e` | adapt |
| matt | `skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md` | `skills/setup-repo/issue-tracker-github.md` | `b23302054118` | adapt |
| matt | `skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md` | - | `1aeb5d04fadd` | dropped (GitLab tracker not supported) |
| matt | `skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md` | `skills/setup-repo/issue-tracker-local.md` | `0209a19af92c` | adapt |
| matt | `skills/engineering/setup-matt-pocock-skills/triage-labels.md` | `skills/setup-repo/labels.md` | `527646424485` | adapt |
| pstack | `harness/pstack/claude-code/skills/interrogate/SKILL.md` | `skills/interrogate/SKILL.md` | `3e70013b0a23` | adapt |
| pstack | `harness/pstack/claude-code/skills/arena/SKILL.md` | - | `17d19f7e5296` | inlined into `skills/interrogate/SKILL.md` |
| pstack | `harness/pstack/claude-code/skills/in-your-own-words/SKILL.md` | - | `4b2a476a9017` | inlined into `skills/interrogate/SKILL.md` |
| pstack | `harness/pstack/claude-code/skills/poteto-mode/playbooks/bug-fix.md` | `skills/bug-fix/SKILL.md` | `0e9e734ed6e9` | adapt |
| pstack | `harness/pstack/claude-code/skills/poteto-mode/playbooks/autonomous-run.md` | `skills/autonomous-run/SKILL.md` | `853f9ecad253` | adapt |
| pstack | `harness/pstack/claude-code/skills/poteto-mode/playbooks/shipping.md` | `skills/verify-before-landing/SKILL.md` | `8f7e7b9ffbfc` | adapt |
| pstack | `harness/pstack/claude-code/skills/principle-prove-it-works/SKILL.md` | `skills/principles/principles/prove-it-works.md` | `1c293b3c3ad0` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-fix-root-causes/SKILL.md` | `skills/principles/principles/fix-root-causes.md` | `b5e41168eb59` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-boundary-discipline/SKILL.md` | `skills/principles/principles/boundary-discipline.md` | `95b2209ce7d1` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-type-system-discipline/SKILL.md` | `skills/principles/principles/type-system-discipline.md` | `0a04cf83e849` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-make-operations-idempotent/SKILL.md` | `skills/principles/principles/make-operations-idempotent.md` | `7c61fe4b203b` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-model-the-domain/SKILL.md` | `skills/principles/principles/model-the-domain.md` | `88ba012f47bd` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-laziness-protocol/SKILL.md` | `skills/principles/principles/laziness-protocol.md` | `016c3c7c8dff` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-separate-before-serializing-shared-state/SKILL.md` | `skills/principles/principles/separate-before-serializing-shared-state.md` | `6a4c3b876b69` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-sequence-verifiable-units/SKILL.md` | `skills/principles/principles/sequence-verifiable-units.md` | `3998185a29f2` | adapt (front matter and Cursor lines removed) |
| pstack | `harness/pstack/claude-code/skills/principle-test-behavior-not-implementation/SKILL.md` | `skills/principles/principles/test-behavior-not-implementation.md` | `094b9427aa64` | adapt (front matter and Cursor lines removed) |

## Pantheon's own files

Written here, not vendored.

- `skills/guarded-paths/SKILL.md`
- `skills/guarded-paths/enforcement.md`
- `skills/pantheon-conventions/SKILL.md`
- `skills/principles/SKILL.md`
- `skills/range/SKILL.md`
- `skills/setup-repo/models.md`
- `skills/threat-model/SKILL.md`
- `skills/update/SKILL.md`

## Left out on purpose

- matt: every `agents/openai.yaml` (Codex metadata, not Claude Code).
- matt: `ask-matt`, `triage`, `wayfinder`, `teach`, `implement`, `pr`, `prototype`, `research`, `wizard`, `grill-me`, `to-questionnaire`, `wait-what`, `misc/`, `in-progress/`, `deprecated/`.
- pstack: `poteto-mode` (router and its other playbooks), `arena` as a standalone skill, the style skills (`no-comments`, `no-prose`, `bro`, `unslop`), all other principles and helpers, `agents/`, `docs/`, hooks and scripts.

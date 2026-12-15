---
name: setup-repo
description: "Configure a product repo for the pantheon skills: issue tracker, label vocabulary, domain doc layout and model routing. Run once before first use of the other skills."
disable-model-invocation: true
---

# Setup repo

Scaffold the per-repo configuration the other skills read:

- **Issue tracker**: where specs and tickets live (local markdown by default while the repo is docs-only; GitHub once it has code).
- **Labels**: the strings for the five ticket roles. `to-spec` and `to-tickets` apply `ready-for-agent`, and the factory's implementer picks up tickets by it.
- **Domain docs**: where `GLOSSARY.md` and ADRs live, and the rules for reading them.
- **Model routing**: which model and effort each role uses, read by `interrogate`, `implement-spec`, `code-review` and `verify-before-landing`.

This is a prompt-driven skill, not a script. Explore, present what you found, confirm with the user, then write.

## 1. Explore

Read whatever exists; don't assume:

- `git remote -v`: is there a GitHub remote?
- `CLAUDE.md` (or `AGENTS.md` if there is no `CLAUDE.md`): is there already an `## Agent skills` section?
- `GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`, and any `src/*/docs/adr/` or `crates/*/docs/adr/`.
- `GUARDED.md` at the root. If it is missing, say so: `pantheon:guarded-paths` needs it before any code lands.
- `docs/agents/`: does this skill's earlier output already exist?
- `.scratch/`: a sign the local-markdown tracker is already in use.
- [Bounded contexts](https://martinfowler.com/bliki/BoundedContext.html), in the DDD sense. Almost every repo has one.

## 2. Present findings and ask

Summarise what's present and missing, then take the sections in order: one section, one answer. Lead each with the recommended answer so the user can accept it in a word. Skip a section exploration already settled.

**A. Issue tracker.** Recommend **local markdown** (files under `.scratch/<feature>/`) while the repo has no code, and **GitHub** (`gh` CLI) once it does. For anything else, ask for one paragraph describing the workflow and record it as prose. A GitHub tracker needs a remote: done when `gh repo view` prints the project from inside this directory; if it can't, stop and say what's missing.

**B. Labels.** Write the defaults without asking: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. Ask only if the tracker already uses other names.

**C. Domain docs.** Default to **single-context** (one `GLOSSARY.md` plus `docs/adr/` at the root) and write it without asking. Offer **multi-context** (a root `GLOSSARY-MAP.md` pointing at per-context glossaries) only when exploration found several bounded contexts.

**D. Model routing.** Write the defaults in [models.md](./models.md) without asking, unless the user wants to change a role.

**E. Pack and hooks.** The pack's hooks (session context, the guarded-edit check and the PR gate) run wherever the plugin is enabled; nothing is copied into the repo. Recommend enabling it at **project** scope, pinned to a tag, so teammates and factory runs get the same version: `claude plugin marketplace add <pack-git-url>#<tag> --scope project`, then `claude plugin install pantheon@pantheon-skills --scope project`. Both write `.claude/settings.json`, which is guarded, so the user approves the write. The hooks need `python3` on the PATH: check `python3 --version` and say so if it fails.

## 3. Confirm and edit

Show the user a draft of the `## Agent skills` block and of each `docs/agents/*.md` file. Let them edit before writing.

## 4. Write

Edit `CLAUDE.md` if it exists, else `AGENTS.md`. If neither exists, ask which to create. Never create one when the other exists. Update an existing `## Agent skills` block in place; don't touch the surrounding sections.

```markdown
## Agent skills

- **Issue tracker:** [one line]. See `docs/agents/issue-tracker.md`.
- **Labels:** [one line]. See `docs/agents/labels.md`.
- **Domain docs:** [single-context or multi-context]. See `docs/agents/domain.md`.
- **Models:** see `docs/agents/models.md`.
- **Guarded paths:** see `GUARDED.md` and `pantheon:guarded-paths`.
- **Hooks:** the pantheon plugin, pinned in `.claude/settings.json`, asks before guarded edits and blocks agent merges.
```

Then write the docs from the seed templates in this folder:

- [issue-tracker-local.md](./issue-tracker-local.md) or [issue-tracker-github.md](./issue-tracker-github.md) → `docs/agents/issue-tracker.md`
- [labels.md](./labels.md) → `docs/agents/labels.md`
- [domain.md](./domain.md) → `docs/agents/domain.md`
- [models.md](./models.md) → `docs/agents/models.md`

On GitHub, create each label the tracker lacks with `gh label create`.

## 5. Done

Tell the user setup is complete. They can edit `docs/agents/*.md` directly; rerun this skill only to switch trackers or start again.

---

Adapted from `setup-matt-pocock-skills` in [mattpocock/skills](https://github.com/mattpocock/skills/tree/de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e/skills/engineering/setup-matt-pocock-skills) (MIT). Changes: renamed; local markdown is the default tracker; GitLab, `triage`, `wayfinder` and `pr` support removed; labels always written; model routing, guarded paths and plugin hooks added.

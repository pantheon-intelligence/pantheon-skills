# pantheon-skills

The skills pack for Hephaestus, the software factory that builds Pantheon Intelligence's Aegis and Eris. It vendors a pinned subset of `mattpocock/skills` and pstack (see `UPSTREAM.md`) and adds Pantheon's own security skills: `threat-model`, `guarded-paths`, `range` and `pantheon-conventions`.

## Install in a product repo

The pack is a Claude Code plugin named `pantheon`, in a marketplace named `pantheon-skills`. Pin it to a tag, so the product repo records which version of the factory built it.

```
claude plugin marketplace add <git-url-of-this-repo>#<tag> --scope project
claude plugin install pantheon@pantheon-skills --scope project
```

Then run `/pantheon:setup-repo` once in the product repo. Skills are called as `/pantheon:<name>`, for example `/pantheon:grill-with-docs` and `/pantheon:to-tickets`.

## Hooks

The plugin ships three hooks in `hooks/hooks.json`. They're on wherever the plugin is enabled, so a repo gets exactly the hooks of the tag it pinned. They need `python3` on the PATH (on Windows, check it isn't the Microsoft Store stub).

| Event | What it does |
| --- | --- |
| SessionStart | Tells the agent the pack is active, what `GUARDED.md` guards, and whether `/pantheon:setup-repo` has run. |
| PreToolUse: Edit, Write | An edit to a file matching `GUARDED.md`, or to `GUARDED.md`, `CODEOWNERS`, `.github/`, `.claude/settings*.json` or the installed pack, asks a human. In a headless `claude -p` run, that's a refusal. |
| PreToolUse: Bash, PowerShell | Denies `gh pr merge`, approvals, merging through `gh api`, and removing the `guarded` label. Denies `gh pr ready` on a guarded PR, and `gh pr create` for a guarded diff without `--draft --label guarded`. |

These hooks are a backstop, not the gate. A shell command that writes a file directly isn't checked, so CODEOWNERS, branch protection and the CI check in `skills/guarded-paths/enforcement.md` still decide. Hooks are guarded paths in this repo (see `GUARDED.md`).

## Working on the pack

- `python scripts/check-pack.py` checks the pack against its rules (no Cursor names, every reference resolves, `UPSTREAM.md` accounts for every file).
- `claude plugin validate .` checks the manifest.
- `python -m unittest discover -s tests` tests the hooks.
- To try uncommitted changes, run `claude --plugin-dir <this-repo>` in a scratch repo. An installed copy reads only committed files.
- Bump `version` in `.claude-plugin/plugin.json` and tag the commit for each release.

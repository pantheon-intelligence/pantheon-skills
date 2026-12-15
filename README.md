# pantheon-skills

The skills pack for Hephaestus, the software factory that builds Pantheon Intelligence's Aegis and Eris. It vendors a pinned subset of `mattpocock/skills` and pstack (see `UPSTREAM.md`) and adds Pantheon's own security skills: `threat-model`, `guarded-paths`, `range` and `pantheon-conventions`.

## Install in a product repo

The pack is a Claude Code plugin named `pantheon`, in a marketplace named `pantheon-skills`. Pin it to a tag, so the product repo records which version of the factory built it.

```
claude plugin marketplace add <git-url-of-this-repo>#<tag>
claude plugin install pantheon@pantheon-skills --scope project
```

Then run `/pantheon:setup-repo` once in the product repo. Skills are called as `/pantheon:<name>`, for example `/pantheon:grill-with-docs` and `/pantheon:to-tickets`.

## Working on the pack

- `python scripts/check-pack.py` checks the pack against its rules (no Cursor names, every reference resolves, `UPSTREAM.md` accounts for every file).
- `claude plugin validate .` checks the manifest.
- Bump `version` in `.claude-plugin/plugin.json` and tag the commit for each release.

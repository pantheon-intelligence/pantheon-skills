---
name: update
description: "Pull the latest pantheon skills pack from its git source and update the installed plugin. Run only when the user asks."
disable-model-invocation: true
---

# Update the pack

Pulls this pack's latest version from its own git repo. It never pulls from the upstream repos the pack vendors: those change only through a reviewed change to this repo (see `UPSTREAM.md`).

1. Record the current version: `claude plugin list --json`, and note the `pantheon` entry's version and commit.
2. Refresh the marketplace from git: `claude plugin marketplace update pantheon-skills`.
3. Update the plugin: `claude plugin update pantheon@pantheon-skills`.
4. Read `claude plugin list --json` again and report the old and new version and commit. If they're the same, say the pack was already up to date.
5. If they differ, show the commit log between them from the marketplace's git source, so the user sees what changed.
6. Tell the user to restart Claude Code to load the new version.

If step 2 fails because the marketplace has no git remote (a local folder), say so: there is nothing to pull until the pack is on a git host.

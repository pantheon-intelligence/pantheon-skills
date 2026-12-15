# Enforcing guarded paths in the repo

Both pieces below are guarded paths. Write them as a draft PR for a human to review and merge.

## Reading GUARDED.md

Every backticked glob on a bullet line of `GUARDED.md` is a guarded glob (gitignore-style, relative to the repo root). Named entries without a glob are enforced by the agent and human review only, so add globs as code lands. `GUARDED.md` itself, `.github/**` and `CODEOWNERS` are always guarded.

## CODEOWNERS

Generate `.github/CODEOWNERS` from the guarded globs. Ask the user for the owner's GitHub handle; never guess it.

```
# Generated from GUARDED.md by pantheon:guarded-paths. Edit GUARDED.md, then regenerate.
/GUARDED.md                 @<owner>
/.github/                   @<owner>
<each guarded glob>         @<owner>
```

Branch protection on the default branch: require pull requests, require review from code owners, require the `guarded-paths` check, dismiss stale approvals on new commits, and don't allow bypass.

## CI check: `guarded-paths`

Runs on every pull request (opened, synchronised, reopened, edited, and on new PR comments).

**Inputs:** the PR's base and head, `GUARDED.md` from the **base** branch (so a PR can't loosen its own gate), and the PR's comments.

**Steps:**

1. List the files changed between the merge base and head.
2. Match them against the guarded globs. No match → **pass**, with the note "no guarded paths".
3. Compute the PR diff's patch-id: `git diff <merge-base> <head> | git patch-id --stable`.
4. Find the newest PR comment that starts with `<!-- interrogate-report -->`, written by an account allowed to post reports (the factory's bot or a code owner).
5. **Pass** only when that comment has a `Patch-id:` line equal to step 3's value and an `Open findings: 0` line. Otherwise **fail**, saying which: no report, stale patch-id, or open findings.
6. Also fail if the PR touches a guarded glob and was opened by the factory without the `guarded` label.

**Outputs:** the matched files, the patch-id, and which report was used, in the check summary.

The check never merges, approves or labels anything; it only passes or fails.

#!/usr/bin/env python3
"""Pantheon pack hooks. Standard library only.

Usage: pantheon_hook.py session-start | guarded-edit | pr-gate
Reads the hook's JSON from stdin and prints a hook decision as JSON.

- session-start: short context on the pack, GUARDED.md and setup state.
- guarded-edit:  an edit to a guarded file asks a human first. In a headless
                 run (claude -p) "ask" is a deny, so factory runs never edit one.
- pr-gate:       agents never merge, approve or remove the guarded label; a PR
                 touching a guarded path opens as a draft labelled `guarded`,
                 and only a human marks it ready.

The rules come from skills/guarded-paths and skills/verify-before-landing.
"""
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK_ROOT = HERE.parent
GATE = "Follow pantheon:guarded-paths: a draft PR labelled `guarded`, a current interrogate report with zero open findings, and a human merges."

# Guarded in every repo, whatever GUARDED.md says (see guarded-paths/enforcement.md).
# Claude settings are here because they can switch hooks off.
ALWAYS = [
    ("GUARDED.md", "/GUARDED.md"),
    ("CODEOWNERS", "CODEOWNERS"),
    ("CI and GitHub config", "/.github/**"),
    ("Claude settings (can disable these hooks)", "/.claude/settings.json"),
    ("Claude settings (can disable these hooks)", "/.claude/settings.local.json"),
]


# ---------- shared ----------

def emit(obj):
    print(json.dumps(obj))
    sys.exit(0)


def pre_tool(decision, reason):
    emit({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }})


def repo_root(start):
    p = Path(start).resolve()
    for d in [p, *p.parents]:
        if (d / ".git").exists():
            return d
    return p


def glob_regex(glob):
    """Gitignore-style glob to a regex over repo-relative posix paths.

    A pattern with no slash matches at any depth; a leading slash or an inner
    slash anchors it to the root. A match on a directory covers its contents.
    Case-insensitive on purpose: a near-miss should guard, not slip through.
    """
    g = glob.strip()
    anchored = g.startswith("/") or "/" in g.rstrip("/")
    g = g.strip("/")
    out, i = "", 0
    while i < len(g):
        if g.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif g.startswith("**", i):
            out, i = out + ".*", i + 2
        elif g[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif g[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(g[i]), i + 1
    return re.compile(("" if anchored else "(?:.*/)?") + out + "(?:/.*)?", re.IGNORECASE)


def read_guarded(root):
    """(area, glob) pairs from GUARDED.md, or None if the file is missing.

    Every backticked text on a bullet line is a glob; the area is the text
    before the first colon or backtick.
    """
    path = root / "GUARDED.md"
    if not path.is_file():
        return None
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*[-*+]\s+(.*)", line)
        if not m:
            continue
        body = m.group(1)
        area = re.split(r"[:`]", body)[0].strip(" *_") or "guarded area"
        for glob in re.findall(r"`([^`]+)`", body):
            if glob.strip():
                entries.append((area, glob.strip()))
    return entries


def all_guards(root):
    return ALWAYS + (read_guarded(root) or [])


def match(rel, guards):
    """Areas whose glob matches a repo-relative posix path."""
    return sorted({area for area, glob in guards if glob_regex(glob).fullmatch(rel)})


def relative(path, root):
    """Repo-relative posix path, or None if outside the repo."""
    try:
        rel = os.path.relpath(path, root)
    except ValueError:  # another drive on Windows
        return None
    if rel == ".." or rel.startswith(".." + os.sep):
        return None
    return Path(rel).as_posix()


def inside(path, folder):
    try:
        return relative(path, folder) is not None
    except OSError:
        return False


# ---------- session-start ----------

def session_start(payload):
    root = repo_root(payload.get("cwd") or os.getcwd())
    try:
        version = json.loads((PACK_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        version = "unknown"
    lines = [
        f"Pantheon skills pack {version} is active. House rules: pantheon:pantheon-conventions.",
        "Its hooks ask a human before any edit to a guarded file, and deny agent merges, approvals and non-draft PRs that touch guarded paths.",
    ]
    guarded = read_guarded(root)
    if guarded is None:
        lines.append("This repo has no GUARDED.md, which pantheon:guarded-paths needs before any code lands. "
                     "Until it exists, only GUARDED.md, CODEOWNERS, .github/ and .claude settings are guarded.")
    else:
        areas = len({a for a, _ in guarded})
        lines.append(f"GUARDED.md lists {len(guarded)} guarded globs in {areas} areas. "
                     "Read it before planning work; a change to a guarded area follows pantheon:guarded-paths.")
    if not (root / "docs" / "agents").is_dir():
        lines.append("docs/agents/ is missing, so the pack isn't configured for this repo. Suggest the user runs /pantheon:setup-repo.")
    try:
        enabled = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8")).get("enabledPlugins", {})
        shared = any(k.startswith("pantheon@") and v for k, v in enabled.items())
    except (OSError, ValueError, AttributeError):
        shared = False
    if not shared:
        lines.append("The pack isn't enabled in .claude/settings.json, so teammates and factory runs won't get these hooks. /pantheon:setup-repo fixes that.")
    emit({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n".join(lines)}})


# ---------- guarded-edit ----------

def guarded_edit(payload):
    tool_input = payload.get("tool_input") or {}
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not target:
        sys.exit(0)
    cwd = payload.get("cwd") or os.getcwd()
    path = os.path.abspath(os.path.join(cwd, target))
    root = repo_root(cwd)

    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT") or str(PACK_ROOT)
    if inside(path, plugin_root):
        pre_tool("ask", f"{target} is part of the installed pantheon skills pack. The pack changes only by a reviewed PR to its own repo, never in place.")

    rel = relative(path, root)
    if rel is None:
        sys.exit(0)
    areas = match(rel, all_guards(root))
    if areas:
        pre_tool("ask", f"{rel} is guarded ({'; '.join(areas)}). A human must approve this edit. {GATE}")
    sys.exit(0)


# ---------- pr-gate ----------

def gh_calls(command):
    """Argument lists of each `gh` invocation in a shell command."""
    for seg in re.split(r"&&|\|\||[;|\n&]", command):
        try:
            words = shlex.split(seg)
        except ValueError:
            words = seg.split()
        for i, w in enumerate(words):
            if re.fullmatch(r"(?:.*[/\\])?gh(?:\.exe)?", w, re.IGNORECASE):
                yield words[i + 1:]
                break


def opt_values(args, long, short=None):
    vals = []
    for i, a in enumerate(args):
        if a == long or (short and a == short):
            if i + 1 < len(args):
                vals.append(args[i + 1])
        elif a.startswith(long + "="):
            vals.append(a[len(long) + 1:])
        elif short and a.startswith(short) and len(a) > 2 and not a.startswith("--"):
            vals.append(a[2:])
    return vals


def positional(args, flags_with_values):
    skip = False
    for a in args:
        if skip:
            skip = False
            continue
        if a in flags_with_values:
            skip = True
            continue
        if not a.startswith("-"):
            return a
    return None


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=20)
    return r.stdout.strip() if r.returncode == 0 else None


def local_pr_files(root, args):
    """Files a `gh pr create` would propose, from local git; None if unknown."""
    head = (opt_values(args, "--head", "-H") or ["HEAD"])[-1]
    base = (opt_values(args, "--base", "-B") or [None])[-1]
    if base is None:
        ref = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
        candidates = [ref] if ref else ["origin/main", "origin/master", "main", "master"]
    else:
        candidates = [f"origin/{base}", base]
    heads = [head] if head == "HEAD" else [head, f"origin/{head}"]
    for h in heads:
        for b in candidates:
            mb = git(root, "merge-base", b, h)
            if mb:
                out = git(root, "diff", "--name-only", mb, h)
                if out is not None:
                    return [l for l in out.splitlines() if l]
    return None


def gh_exe():
    gh = os.environ.get("PANTHEON_GH", "gh")
    return [sys.executable, gh] if gh.endswith(".py") else [gh]


def remote_pr(root, selector):
    """(labels, files) of a PR via gh, or None if gh can't say."""
    cmd = gh_exe() + ["pr", "view"] + ([selector] if selector else []) + ["--json", "labels,files"]
    try:
        r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=25)
        data = json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None
    if not data:
        return None
    return ([l.get("name", "") for l in data.get("labels") or []],
            [f.get("path", "") for f in data.get("files") or []])


def pr_gate(payload):
    command = (payload.get("tool_input") or {}).get("command") or ""
    if not re.search(r"\bgh\b", command):
        sys.exit(0)
    root = repo_root(payload.get("cwd") or os.getcwd())
    guards = all_guards(root)

    for args in gh_calls(command):
        sub = args[:2]
        if sub == ["pr", "merge"]:
            pre_tool("deny", "Agents don't merge PRs: a human merges (pantheon:verify-before-landing). "
                             "Post the verifier's verdict on the PR and hand it over.")
        if sub == ["pr", "review"] and ("--approve" in args or "-a" in args):
            pre_tool("deny", "Agents don't approve PRs. Post review findings or a verifier verdict as a comment instead.")
        if sub == ["pr", "edit"] and any(v.strip() == "guarded" for v in
                                         ",".join(opt_values(args, "--remove-label")).split(",")):
            pre_tool("deny", "Only a human removes the `guarded` label. " + GATE)
        if args[:1] == ["api"] and re.search(
                r"pulls/\d+/(merge|reviews)\b|mergePullRequest|enablePullRequestAutoMerge|markPullRequestReadyForReview|addPullRequestReview",
                " ".join(args)):
            pre_tool("deny", "Agents don't merge, approve or mark PRs ready through the API either. A human does.")
        if sub == ["pr", "ready"] and "--undo" not in args:
            pr = remote_pr(root, positional(args[2:], {"-R", "--repo"}))
            if pr is None:
                pre_tool("deny", "Couldn't confirm this PR touches no guarded path (gh pr view failed), so it stays a draft. A human can mark it ready.")
            labels, files = pr
            hits = sorted({a for f in files for a in match(f, guards)})
            if "guarded" in labels or hits:
                pre_tool("deny", f"This PR touches guarded paths ({'; '.join(hits) or 'labelled guarded'}). It stays a draft; only a human marks it ready. {GATE}")
        if sub == ["pr", "create"]:
            files = local_pr_files(root, args)
            if files is None:
                pre_tool("deny", "Couldn't work out this PR's files from local git (no merge base with the base branch). "
                                 "Fetch the base branch, or pass --base, and try again.")
            hits = sorted({a for f in files for a in match(f, guards)})
            if hits:
                labels = {v.strip() for v in ",".join(opt_values(args, "--label", "-l")).split(",")}
                draft = "--draft" in args or "-d" in args
                if not draft or "guarded" not in labels:
                    pre_tool("deny", f"This PR touches guarded paths ({'; '.join(hits)}). Open it with --draft and --label guarded, "
                                     f"and name each guarded area in the body. {GATE}")
    sys.exit(0)


# ---------- main ----------

HANDLERS = {"session-start": session_start, "guarded-edit": guarded_edit, "pr-gate": pr_gate}

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in HANDLERS:
        sys.exit(f"usage: pantheon_hook.py {' | '.join(HANDLERS)}")
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        payload = {}
    try:
        HANDLERS[mode](payload)
    except SystemExit:
        raise
    except Exception as e:  # fail closed on the gates, open on context
        if mode == "guarded-edit":
            pre_tool("ask", f"pantheon guarded-edit hook failed ({type(e).__name__}: {e}); a human must approve this edit.")
        if mode == "pr-gate":
            pre_tool("ask", f"pantheon pr-gate hook failed ({type(e).__name__}: {e}); a human must approve this command.")
        sys.exit(0)

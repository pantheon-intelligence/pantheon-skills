#!/usr/bin/env python3
"""Check the pantheon skills pack against its own rules.

Run from anywhere: python scripts/check-pack.py
Exits non-zero and lists every failure. Checks:
  1. No Cursor names or Cursor-only features in any skill.
  2. Every skill reference resolves to a skill this pack ships, and
     internal Skill-tool calls use the pantheon: prefix.
  3. Every SKILL.md has front matter whose name matches its folder.
  4. UPSTREAM.md accounts for every file, as-is files match their
     upstream blob, and every changed vendored skill says "Adapted from".
  5. hooks/hooks.json parses and every script it runs exists.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
failures = []


def fail(msg):
    failures.append(msg)


def text_files():
    return [p for p in SKILLS.rglob("*") if p.is_file()]


def body_lines(path):
    """Lines of a file, minus the 'Adapted from' attribution footer, which names upstream repos."""
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("Adapted from "):
            continue
        yield n, line


def rel(p):
    return p.relative_to(ROOT).as_posix()


shipped = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}

# 1. Cursor names and Cursor-only features.
CURSOR = re.compile(
    r"\bcursor\b|generalPurpose|\bAskQuestion\b|\.mdc\b|\bTask tool\b|readonly:|"
    r"\bBugbot\b|cloud agent|poteto|pstack-models|\borigin pr\b|control-(ui|cli)|"
    r"\bclaude-(opus|fable|sonnet|haiku)-\d|gemini-",
    re.IGNORECASE,
)
for f in text_files():
    for n, line in body_lines(f):
        m = CURSOR.search(line)
        if m:
            fail(f"{rel(f)}:{n}: Cursor name '{m.group(0)}'")

# 2. Skill references.
DROPPED = {
    "triage", "wayfinder", "ask-matt", "teach", "implement", "pr", "prototype",
    "research", "wizard", "grill-me", "to-questionnaire", "wait-what", "arena",
    "poteto-mode", "in-your-own-words", "show-me-your-work", "why", "architect",
    "setup-matt-pocock-skills", "setup-pstack", "typescript-best-practices",
    "no-comments", "no-prose", "bro", "unslop",
}
BUILTINS = {"loop"}  # Claude Code built-ins a skill may name
PREFIXED = re.compile(r"pantheon:([a-z][a-z0-9-]*)")
for f in text_files():
    for n, line in body_lines(f):
        for name in PREFIXED.findall(line):
            if name not in shipped:
                fail(f"{rel(f)}:{n}: 'pantheon:{name}' is not a skill in this pack")
        if "Skill tool" in line:
            for target in re.findall(r'(?:"|`)([a-z][a-z0-9:-]*)(?:"|`)', line):
                if target in shipped:
                    fail(f"{rel(f)}:{n}: Skill-tool call to '{target}' needs the pantheon: prefix")
        for name in re.findall(r"\*\*([a-z][a-z-]+)\*\*(?: principle)? skill", line):
            if name in shipped or name in DROPPED:
                fail(f"{rel(f)}:{n}: pstack-style reference to '{name}' skill")
        for name in set(re.findall(r"`/?([a-z][a-z0-9-]*)`", line) + re.findall(r"(?<![\w:./])/([a-z][a-z0-9-]+)\b", line)):
            if name in DROPPED:
                fail(f"{rel(f)}:{n}: refers to '{name}', which this pack doesn't ship")
        for name in re.findall(r"`/([a-z][a-z0-9-]*)`", line):
            if name in shipped:
                fail(f"{rel(f)}:{n}: '/{name}' should be '/pantheon:{name}'")
            elif name not in BUILTINS and name not in DROPPED:
                pass  # paths such as `/tmp` are fine

# 3. Front matter.
for skill in sorted(SKILLS.glob("*/SKILL.md")):
    text = skill.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail(f"{rel(skill)}: no front matter")
        continue
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)", fm, re.M)
    if not name or name.group(1) != skill.parent.name:
        fail(f"{rel(skill)}: front matter name should be '{skill.parent.name}'")
    if not re.search(r"^description:\s*\S", fm, re.M):
        fail(f"{rel(skill)}: no description")

# 4. UPSTREAM.md.
upstream = (ROOT / "UPSTREAM.md").read_text(encoding="utf-8")
listed = set()
changed_skills = set()
for row in re.finditer(r"^\| (matt|pstack) \| `[^`]+` \| (`([^`]+)`|-) \| `([0-9a-f]+)` \| ([^|]+) \|$", upstream, re.M):
    here, blob, status = row.group(3), row.group(4), row.group(5).strip()
    if not here:
        continue
    listed.add(here)
    path = ROOT / here
    if not path.exists():
        fail(f"UPSTREAM.md: '{here}' does not exist")
        continue
    actual = subprocess.run(["git", "hash-object", str(path)], capture_output=True, text=True).stdout.strip()
    if status == "as-is" and not actual.startswith(blob):
        fail(f"UPSTREAM.md: '{here}' is marked as-is but differs from upstream blob {blob}")
    if status != "as-is" and actual.startswith(blob):
        fail(f"UPSTREAM.md: '{here}' is marked '{status}' but is identical to upstream")
    if status != "as-is":
        changed_skills.add(Path(here).parts[1])
own = set(re.findall(r"^- `(skills/[^`]+)`$", upstream.split("## Pantheon's own files")[-1].split("\n## ")[0], re.M))
for f in text_files():
    r = rel(f)
    if r not in listed and r not in own:
        fail(f"UPSTREAM.md: '{r}' is not listed (vendored row or Pantheon's own files)")
for name in sorted(changed_skills):
    skill = SKILLS / name / "SKILL.md"
    if skill.exists() and "Adapted from " not in skill.read_text(encoding="utf-8"):
        fail(f"{rel(skill)}: changed from upstream but has no 'Adapted from' note")

# 5. Hooks.
import json
hooks_file = ROOT / "hooks" / "hooks.json"
if hooks_file.exists():
    try:
        hooks = json.loads(hooks_file.read_text(encoding="utf-8"))["hooks"]
        for event, groups in hooks.items():
            for group in groups:
                for h in group["hooks"]:
                    for arg in [h.get("command", "")] + h.get("args", []):
                        if "${CLAUDE_PLUGIN_ROOT}/" in arg:
                            target = ROOT / arg.split("${CLAUDE_PLUGIN_ROOT}/", 1)[1].split()[0].strip('"')
                            if not target.exists():
                                fail(f"hooks/hooks.json: {event} runs '{rel(target)}', which does not exist")
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        fail(f"hooks/hooks.json: unreadable ({type(e).__name__}: {e})")

if failures:
    print(f"FAIL: {len(failures)} problem(s)")
    for msg in failures:
        print(f"  {msg}")
    sys.exit(1)
print(f"PASS: {len(shipped)} skills, {len(text_files())} files checked")

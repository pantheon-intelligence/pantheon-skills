"""Behaviour tests for hooks/pantheon_hook.py: hook JSON in, decision out.

Run: python -m unittest discover -s tests
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "pantheon_hook.py"

GUARDED_MD = """# Guarded paths

- Kill switch: `crates/campaign/src/kill_switch/**`
- **Audit log**: `crates/audit/**`, `proto/audit.proto`
- Scope enforcement (no code yet)
"""


def run(mode, payload, env=None):
    r = subprocess.run([sys.executable, str(HOOK), mode], input=json.dumps(payload),
                       capture_output=True, text=True, env={**os.environ, **(env or {})})
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else None


def decision(out):
    return out["hookSpecificOutput"]["permissionDecision"] if out else None


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   check=True, capture_output=True)


class Repo(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        git(self.repo, "init", "-q", "-b", "main")
        (self.repo / "GUARDED.md").write_text(GUARDED_MD, encoding="utf-8")
        (self.repo / "README.md").write_text("x\n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "init")
        git(self.repo, "switch", "-qc", "feature")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def commit(self, rel):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("change\n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", f"change {rel}")

    def edit(self, rel, tool="Edit"):
        key = "notebook_path" if tool == "NotebookEdit" else "file_path"
        return run("guarded-edit", {"cwd": str(self.repo), "tool_name": tool,
                                    "tool_input": {key: str(self.repo / rel)}})

    def bash(self, command, env=None):
        return run("pr-gate", {"cwd": str(self.repo), "tool_name": "Bash",
                               "tool_input": {"command": command}}, env)


class GuardedEdit(Repo):
    def test_glob_match_asks_and_names_the_area(self):
        out = self.edit("crates/campaign/src/kill_switch/mod.rs")
        self.assertEqual(decision(out), "ask")
        self.assertIn("Kill switch", out["hookSpecificOutput"]["permissionDecisionReason"])

    def test_bold_area_and_second_glob_on_a_line(self):
        self.assertEqual(decision(self.edit("proto/audit.proto")), "ask")
        self.assertIn("Audit log", self.edit("crates/audit/src/lib.rs")["hookSpecificOutput"]["permissionDecisionReason"])

    def test_always_guarded_files(self):
        for rel in ["GUARDED.md", ".github/workflows/ci.yml", "CODEOWNERS", ".github/CODEOWNERS",
                    ".claude/settings.json", ".claude/settings.local.json"]:
            with self.subTest(rel=rel):
                self.assertEqual(decision(self.edit(rel, "Write")), "ask")

    def test_unguarded_file_is_silent(self):
        self.assertIsNone(self.edit("crates/campaign/src/planner.rs"))
        self.assertIsNone(self.edit("docs/notes.md", "Write"))

    def test_near_miss_names_do_not_match(self):
        self.assertIsNone(self.edit("crates/campaign/src/kill_switch_docs.md"))

    def test_case_variants_still_guarded(self):
        self.assertEqual(decision(self.edit("Crates/Campaign/src/Kill_Switch/mod.rs")), "ask")

    def test_relative_path_resolves_against_cwd(self):
        out = run("guarded-edit", {"cwd": str(self.repo / "crates"), "tool_name": "Edit",
                                   "tool_input": {"file_path": "audit/src/lib.rs"}})
        self.assertEqual(decision(out), "ask")

    def test_notebook_edit(self):
        self.assertEqual(decision(self.edit("crates/audit/x.ipynb", "NotebookEdit")), "ask")

    def test_file_outside_repo_is_silent(self):
        other = Path(tempfile.mkdtemp())
        try:
            out = run("guarded-edit", {"cwd": str(self.repo), "tool_name": "Write",
                                       "tool_input": {"file_path": str(other / "GUARDED.md")}})
            self.assertIsNone(out)
        finally:
            shutil.rmtree(other, ignore_errors=True)

    def test_installed_pack_asks(self):
        pack = Path(tempfile.mkdtemp())
        try:
            out = run("guarded-edit", {"cwd": str(self.repo), "tool_name": "Edit",
                                       "tool_input": {"file_path": str(pack / "skills" / "x" / "SKILL.md")}},
                      env={"CLAUDE_PLUGIN_ROOT": str(pack)})
            self.assertEqual(decision(out), "ask")
        finally:
            shutil.rmtree(pack, ignore_errors=True)

    def test_without_guarded_md_only_always_list_applies(self):
        (self.repo / "GUARDED.md").unlink()
        self.assertIsNone(self.edit("crates/audit/src/lib.rs"))
        self.assertEqual(decision(self.edit(".github/workflows/ci.yml")), "ask")


class PrGate(Repo):
    def test_merge_is_denied_in_any_form(self):
        for cmd in ["gh pr merge 12 --squash", "gh pr merge --auto", "cd x && gh pr merge",
                    "/usr/bin/gh pr merge 3", "gh.exe pr merge 3"]:
            with self.subTest(cmd=cmd):
                self.assertEqual(decision(self.bash(cmd)), "deny")

    def test_approve_is_denied(self):
        self.assertEqual(decision(self.bash("gh pr review 4 --approve")), "deny")
        self.assertEqual(decision(self.bash("gh pr review 4 -a -b ok")), "deny")
        self.assertIsNone(self.bash("gh pr review 4 --comment -b 'PASS'"))

    def test_api_merge_and_graphql_are_denied(self):
        self.assertEqual(decision(self.bash("gh api -X PUT repos/o/r/pulls/5/merge")), "deny")
        self.assertEqual(decision(self.bash("gh api graphql -f query='mutation { enablePullRequestAutoMerge }'")), "deny")
        self.assertIsNone(self.bash("gh api repos/o/r/pulls/5/comments"))

    def test_removing_guarded_label_is_denied(self):
        self.assertEqual(decision(self.bash("gh pr edit 5 --remove-label guarded")), "deny")
        self.assertIsNone(self.bash("gh pr edit 5 --remove-label wip"))

    def test_create_touching_guarded_needs_draft_and_label(self):
        self.commit("crates/audit/src/lib.rs")
        self.assertEqual(decision(self.bash("gh pr create --fill")), "deny")
        self.assertEqual(decision(self.bash("gh pr create --draft --fill")), "deny")
        self.assertEqual(decision(self.bash("gh pr create --fill --label guarded")), "deny")
        self.assertIsNone(self.bash("gh pr create --draft --label guarded --fill"))
        self.assertIsNone(self.bash("gh pr create -d -l bug,guarded --fill"))

    def test_create_with_unguarded_diff_passes(self):
        self.commit("crates/campaign/src/planner.rs")
        self.assertIsNone(self.bash("gh pr create --fill"))

    def test_create_with_explicit_base(self):
        self.commit(".github/workflows/ci.yml")
        self.assertEqual(decision(self.bash("gh pr create --base main --fill")), "deny")

    def test_create_without_a_base_is_denied(self):
        git(self.repo, "branch", "-qm", "main", "trunk")
        self.assertEqual(decision(self.bash("gh pr create --fill")), "deny")

    def test_ready_denied_when_gh_cannot_answer(self):
        out = self.bash("gh pr ready 7", env={"PANTHEON_GH": "definitely-not-gh"})
        self.assertEqual(decision(out), "deny")

    def fake_gh(self, labels, files):
        script = self.repo / "fake_gh.py"
        script.write_text("import json; print(json.dumps(" + repr(
            {"labels": [{"name": n} for n in labels], "files": [{"path": p} for p in files]}) + "))",
            encoding="utf-8")
        return {"PANTHEON_GH": str(script)}

    def test_ready_checks_the_pr(self):
        self.assertEqual(decision(self.bash("gh pr ready 7", self.fake_gh([], ["crates/audit/a.rs"]))), "deny")
        self.assertEqual(decision(self.bash("gh pr ready 7", self.fake_gh(["guarded"], ["README.md"]))), "deny")
        self.assertIsNone(self.bash("gh pr ready 7", self.fake_gh([], ["README.md"])))
        self.assertIsNone(self.bash("gh pr ready 7 --undo"))

    def test_other_commands_are_silent(self):
        for cmd in ["git status", "echo high", "gh pr view 3", "gh issue list", "ls gh-pages"]:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd))


class SessionStart(Repo):
    def context(self):
        return run("session-start", {"cwd": str(self.repo), "source": "startup"})["hookSpecificOutput"]["additionalContext"]

    def test_reports_guarded_md_and_missing_setup(self):
        text = self.context()
        self.assertIn("3 guarded globs in 2 areas", text)
        self.assertIn("/pantheon:setup-repo", text)
        self.assertIn("isn't enabled in .claude/settings.json", text)

    def test_configured_repo_is_brief(self):
        (self.repo / "docs" / "agents").mkdir(parents=True)
        (self.repo / ".claude").mkdir()
        (self.repo / ".claude" / "settings.json").write_text(
            json.dumps({"enabledPlugins": {"pantheon@pantheon-skills": True}}), encoding="utf-8")
        text = self.context()
        self.assertNotIn("setup-repo", text)
        self.assertNotIn("isn't enabled", text)

    def test_missing_guarded_md(self):
        (self.repo / "GUARDED.md").unlink()
        self.assertIn("no GUARDED.md", self.context())


if __name__ == "__main__":
    unittest.main()

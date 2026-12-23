import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
import credit  # noqa: E402

AI = "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
HUMAN = "Co-authored-by: Claudette Copeland <c@example.org>"


class Clean(unittest.TestCase):
    def test_removes_ai_lines_only(self):
        msg = f"Fix login\n\nWhy it broke.\n\n\U0001F916 Generated with [Claude Code](https://claude.com/claude-code)\n\n{AI}\n{HUMAN}\n"
        self.assertEqual(credit.clean(msg), f"Fix login\n\nWhy it broke.\n\n{HUMAN}\n")

    def test_leaves_ordinary_text_alone(self):
        for msg in ("Add Claude provider\n\nGenerated files are ignored.\n", "Use codex queue\n", f"x\n\n{HUMAN}\n", "Generated with love\n"):
            self.assertEqual(credit.clean(msg), msg)

    def test_other_tools(self):
        for who in ("Codex <codex@openai.com>", "Copilot <1+Copilot@users.noreply.github.com>", "Cursor Agent <cursoragent@cursor.com>", "X <x@anthropic.com>"):
            self.assertEqual(credit.clean(f"a\n\nCo-authored-by: {who}\n"), "a\n")


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "repo"
        self.dir.mkdir()
        self.git("init", "-q", "-b", "main")
        for k, v in (("user.name", "Me"), ("user.email", "me@example.org"), ("commit.gpgsign", "false")):
            self.git("config", k, v)

    def git(self, *a):
        return credit.git(self.dir, *a)

    def commit(self, name, msg):
        (self.dir / name).write_text(name, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)

    def run_main(self, *a):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(out):
            code = credit.main([*a, "--repo", str(self.dir)])
        return code, out.getvalue()

    def test_from_the_start(self):
        self.assertEqual(self.run_main("off")[0], 0)
        self.commit("a", f"First\n\n{AI}")
        self.assertNotIn("Claude", self.git("log", "--format=%B"))
        s = json.loads((self.dir / ".claude/settings.local.json").read_text(encoding="utf-8"))
        self.assertEqual(s["attribution"], {"commit": "", "pr": ""})
        self.run_main("on")
        self.assertFalse(credit.is_off(self.dir))

    def test_at_the_end(self):
        self.commit("a", "Mine")
        first = self.git("rev-parse", "HEAD")
        self.commit("b", f"Second\n\n{AI}\n{HUMAN}")
        self.commit("c", "Third")
        before = self.git("log", "--format=%an %aI %T")
        code, out = self.run_main("strip")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.git("log", "--format=%an %aI %T"), before)
        self.assertNotIn("Opus", self.git("log", "--format=%B"))
        self.assertIn("Claudette", self.git("log", "--format=%B"))
        self.assertEqual(self.git("rev-parse", "HEAD~2"), first, "earlier commits must not change")
        self.assertIn("backup/before-credit-strip", self.git("branch"))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_twice_in_one_second(self):
        real, credit.time.strftime = credit.time.strftime, lambda *a: "20260101-000000"
        self.addCleanup(setattr, credit.time, "strftime", real)
        for name in "abc":
            self.commit(name, f"{name}\n\n{AI}")
            code, out = self.run_main("strip")
            self.assertEqual(code, 0, out)
        self.assertNotIn("Opus", self.git("log", "--format=%B"))
        self.assertEqual(self.git("branch").count("backup/"), 3)

    def test_first_commit_can_be_cleaned(self):
        self.commit("a", f"Root\n\n{AI}")
        self.assertEqual(self.run_main("strip")[0], 0)
        self.assertEqual(self.git("log", "--format=%B").strip(), "Root")

    def test_pushed_commits_are_left_unless_asked(self):
        self.commit("a", f"Online\n\n{AI}")
        remote = self.dir.parent / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
        self.git("remote", "add", "origin", str(remote))
        self.git("push", "-q", "-u", "origin", "main")
        self.commit("b", f"Local\n\n{AI}")
        self.run_main("strip")
        self.assertEqual(self.git("log", "--format=%B").count("Opus"), 1)
        self.assertIn("1 already pushed", self.run_main("status")[1])
        self.run_main("strip", "--pushed")
        self.assertNotIn("Opus", self.git("log", "--format=%B"))
        self.assertIn("Opus", self.git("log", "--format=%B", "origin/main"), "never pushes by itself")

    def test_refuses_with_unsaved_changes_or_a_foreign_hook(self):
        self.commit("a", f"One\n\n{AI}")
        (self.dir / "a").write_text("changed", encoding="utf-8")
        self.assertEqual(self.run_main("strip")[0], 1)
        h = credit.hook_file(self.dir)
        h.parent.mkdir(exist_ok=True)
        h.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        self.assertEqual(self.run_main("off")[0], 1)
        self.assertIn("exit 0", h.read_text(encoding="utf-8"))
        self.assertFalse((self.dir / ".claude").exists())


if __name__ == "__main__":
    unittest.main()

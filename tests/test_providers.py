"""Exercise generic provider transfers with tiny local CLI stand-ins."""
import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bridge"))
import providers as p  # noqa: E402


class Providers(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        subprocess.run(["git", "init", "-q", str(self.cwd)], check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "test"],
                       cwd=self.cwd, check=True)
        self.states = []

    def launch(self, first, scripts, stop=lambda: False):
        def command(provider, review):
            self.assertTrue(review)
            return [sys.executable, "-c", "import sys; prompt=sys.stdin.buffer.read(); " + scripts[provider]]

        with patch.object(p, "_command", side_effect=command), redirect_stdout(io.StringIO()), \
                redirect_stderr(io.StringIO()):
            return p.run(self.cwd, first, "sample task", True,
                         lambda *args: self.states.append(args), stop)

    def test_codex_to_claude_keeps_review_and_task(self):
        result = self.launch("codex", {
            "codex": """print('{"type":"turn.failed","error":{"code":"usage_limit_reached"}}'); sys.exit(1)""",
            "claude": """assert b'Continue interrupted work' in prompt and b'sample task' in prompt and b'Review only' in prompt; print('{"type":"result","subtype":"success"}')""",
        })
        self.assertEqual(result, "completed")
        self.assertEqual(self.states, [("codex", "running"), ("codex", "quota"),
                                       ("claude", "running"), ("claude", "completed")])

    def test_both_exhausted(self):
        result = self.launch("claude", {
            "claude": """print('{"type":"result","is_error":true,"result":"You have hit your limit"}')""",
            "codex": """print('{"type":"error","message":"context_length_exceeded"}'); sys.exit(1)""",
        })
        self.assertEqual(result, "quota")
        self.assertEqual(len(self.states), 4)

    def test_generic_failure_and_budget_do_not_retry(self):
        for script in [
            """print('{"type":"result","is_error":true,"result":"offline"}'); sys.exit(1)""",
            """print('{"type":"result","is_error":true,"subtype":"error_max_budget_usd","result":"usage_limit_reached"}')""",
            """print('usage_limit_reached'); sys.exit(1)""",
        ]:
            self.assertEqual(self.launch("claude", {"claude": script}), "failed")

    def test_recovered_failure_and_normal_answer_do_not_retry(self):
        script = """print('{"type":"error","message":"quota_exceeded"}'); print('{"type":"turn.completed"}')"""
        self.assertEqual(self.launch("codex", {"codex": script}), "completed")
        script = """print('{"type":"result","subtype":"success","result":"quota_exceeded"}')"""
        self.assertEqual(self.launch("claude", {"claude": script}), "completed")

    def test_branch_change_blocks_transfer(self):
        script = """import subprocess; subprocess.run(['git','checkout','-qb','changed'], check=True); print('{"type":"error","message":"quota_exceeded"}'); sys.exit(1)"""
        self.assertEqual(self.launch("codex", {"codex": script}), "failed")

    def test_cancel_during_run(self):
        marker = self.cwd / "ready"
        script = "import pathlib,time; pathlib.Path('ready').touch(); time.sleep(5)"
        result = self.launch("codex", {"codex": script}, marker.exists)
        self.assertEqual(result, "stopped")
        self.assertEqual(self.states, [("codex", "running"), ("codex", "stopped")])

    def test_review_permissions(self):
        with patch.object(p.shutil, "which", side_effect=lambda name: name):
            self.assertIn("read-only", p._command("codex", True))
            self.assertIn("Read,Glob,Grep", p._command("claude", True))
            self.assertIn("workspace-write", p._command("codex", False))
            self.assertIn("Read,Glob,Grep,Edit,Write,Bash", p._command("claude", False))

    def test_missing_runtime_is_not_success(self):
        data = (b'{"type":"item.completed","item":{"type":"command_execution","status":"failed",'
                b'"aggregated_output":"app runtime provisioning service is unavailable"}}\n'
                b'{"type":"turn.completed"}')
        self.assertEqual(p._parse("codex",data,0),"failed")

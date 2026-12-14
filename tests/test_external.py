import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bridge"))
import external as ex
import runtime as rt


class ExternalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        for args in [
            ["init", "-q", "-b", "main"],
            [
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=test@example.org",
                "commit",
                "-qm",
                "init",
                "--allow-empty",
            ],
        ]:
            subprocess.run(["git", *args], cwd=root, check=True)
        runtime = root / ".runtime"
        self.enterContext(
            patch.multiple(
                rt,
                RUNTIME=runtime,
                WORKERS=runtime / "workers",
                CONTROL=runtime / "control.jsonl",
            )
        )
        self.enterContext(
            patch.object(
                os, "environ", {**os.environ, "STUDIO_RELAY": "", "SHERPA_RELAY": ""}
            )
        )
        self.fake = self.enterContext(
            patch.object(ex.providers, "run", return_value="completed")
        )
        self.data = root / ".git" / "agent-studio"

    def call(self, *args):
        return ex.main([*args, "--repo", str(self.root)])

    def test_pair_reviews_actual_finisher_and_keeps_review_on_resume(self):
        def transfer(root, provider, task, review, report, cancel):
            if review:
                return "failed"
            report(provider, "quota")
            report("claude", "running")
            return "completed"

        self.fake.side_effect = transfer
        self.assertEqual(self.call("pair", "one change"), 1)
        self.assertEqual(self.fake.call_count, 2)
        self.assertEqual(self.fake.call_args.args[1], "codex")
        self.assertTrue(self.fake.call_args.args[3])
        self.fake.side_effect = None
        self.assertEqual(self.call("resume", "--provider", "claude"), 0)
        self.assertTrue(self.fake.call_args.args[3])
        self.assertEqual(self.fake.call_count, 3)

    def test_lock_branch_and_fifo(self):
        self.call("add", "first")
        self.call("add", "second")
        with ex.writer(self.data / "writer.lock"), self.assertRaises(RuntimeError):
            self.call("next")
        subprocess.run(["git", "switch", "-qc", "test"], cwd=self.root, check=True)
        with self.assertRaises(RuntimeError):
            self.call("next")
        self.fake.assert_not_called()
        self.call("skip")
        subprocess.run(["git", "switch", "-q", "main"], cwd=self.root, check=True)
        self.call("next")
        self.assertEqual(self.fake.call_args.args[2], "second")

    def test_redirect_restarts_with_replacement_scope(self):
        def control(root, provider, task, review, report, cancel):
            if self.fake.call_count == 1:
                wid = rt.workers()[0]["id"]
                rt.order(wid, "redirect", "replacement")
                rt.order(wid, "resume")
                self.assertTrue(cancel())
                return "stopped"
            self.assertIn("replacement", task)
            self.assertTrue(review)
            return "completed"

        self.fake.side_effect = control
        self.assertEqual(self.call("run", "first", "--review"), 0)
        self.assertEqual(self.fake.call_count, 2)

    def test_pause_then_stop_without_relaunch(self):
        def control(root, provider, task, review, report, cancel):
            rt.order("all", "pause")
            self.assertTrue(cancel())
            rt.order("all", "stop")
            return "stopped"

        self.fake.side_effect = control
        self.assertEqual(self.call("run", "first"), 1)
        self.assertEqual(rt.workers()[0]["state"], "stopped")
        self.assertEqual(self.fake.call_count, 1)

    def test_node_transport_reports_both_attempts(self):
        scripts = self.root / "scripts"
        scripts.mkdir()
        (scripts / "relay.mjs").write_text(
            """import {appendFileSync} from 'node:fs';
for (const [provider,status] of [['claude','running'],['claude','quota'],['codex','running'],['codex','completed']])
appendFileSync(process.env.STUDIO_RELAY_EVENTS,JSON.stringify({provider,status})+'\\n');
""",
            encoding="utf8",
        )
        self.assertEqual(
            self.call("run", "first", "--provider", "claude", "--sherpa-relay"), 0
        )
        self.assertEqual(
            {(w["type"], w["relay_state"]) for w in rt.workers()},
            {("claude", "quota"), ("codex", "completed")},
        )
        self.fake.assert_not_called()

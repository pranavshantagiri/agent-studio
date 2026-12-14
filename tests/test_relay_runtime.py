"""CDESK relay protocol tests using a private runtime and no provider processes."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bridge"))
import runtime as rt
from relay_runtime import Worker


class RelayWorkerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        runtime = patch.multiple(rt, RUNTIME=base, WORKERS=base / "workers",
                                 PENDING=base / "pending", CONTROL=base / "control.jsonl")
        runtime.start()
        self.addCleanup(runtime.stop)

    def test_switch_preserves_history_and_job(self):
        first = Worker("sherpa", "Audit", "claude", "test")
        first.update("quota", "usage exhausted")
        second = Worker("sherpa", "Audit", "codex", "test")
        self.assertNotEqual(first.id, second.id)
        self.assertEqual([w["id"] for w in rt.workers(False)], [second.id])
        second.update("completed", "verified")
        self.assertEqual(rt.workers(False), [])
        self.assertEqual({w["job_id"] for w in rt.workers()}, {"test"})
        self.assertEqual(rt.get_worker(first.id)["state"], "stopped")
        self.assertEqual(rt.get_worker(first.id)["relay_state"], "quota")
        self.assertEqual(rt.get_worker(second.id)["state"], "done")
        self.assertIn("verified", rt.get_worker(second.id)["result"])

    def test_controls_match_once_and_redirect_ack(self):
        w = Worker("sherpa", "Check", "codex", "one")
        rt.order("type:claude", "stop")
        rt.order("project:elsewhere", "stop")
        rt.order("all", "pause")
        rt.order("type:codex", "resume")
        rt.order("project:sherpa", "redirect", "Verify", by="cdesk")
        rt.order(w.id, "stop")
        self.assertEqual(w.orders(), [("pause", ""), ("resume", ""), ("redirect", "Verify"), ("stop", "")])
        self.assertEqual(w.orders(), [])
        self.assertTrue(rt.inbox())
        w.ack_redirects()
        self.assertFalse(rt.inbox())
        self.assertEqual(w.orders(), [])

    def test_standing_pause_without_historical_commands(self):
        with patch.object(rt, "now", return_value=100):
            rt.order("all", "stop")
            rt.order("project:sherpa", "redirect", "old")
            rt.order("all", "pause", "budget")
        w = Worker("sherpa", "Check", "claude", "one")
        self.assertEqual(w.orders(), [("pause", "budget")])
        w.update("paused")
        self.assertEqual(w.orders(), [])
        rt.order(w.id, "resume")
        self.assertEqual(w.orders(), [("resume", "")])
        w.update("running")
        w.update("failed")
        self.assertEqual([e["event"] for e in rt.activity(w.id)], ["start", "paused", "resumed", "stopped"])
        self.assertEqual(rt.workers(False), [])

    def test_resumed_pause_and_ack_are_not_replayed(self):
        with patch.object(rt, "now", return_value=100):
            rt.order("all", "pause")
            rt.order("all", "resume")
        w = Worker("sherpa", "Check", "codex", "one")
        seq = rt.order(w.id, "redirect", "old")["seq"]
        rt.order(w.id, "ack", seq)
        self.assertEqual(w.orders(), [])
        w.update("stopped")
        self.assertEqual(rt.get_worker(w.id)["state"], "stopped")

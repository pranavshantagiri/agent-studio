"""Tests for worker tracking and control (bridge/hook.py, bridge/runtime.py).

The hook runs as a real subprocess fed the JSON shapes Claude Code documents for
SubagentStart / PreToolUse / SubagentStop, against a temporary runtime folder.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
import runtime as rt  # noqa: E402
import studio_bridge as sb  # noqa: E402

HOOK = str(ROOT / "bridge" / "hook.py")
PROJ = str(ROOT / "projects" / "space-game")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.saved = (rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL)
        rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL = (
            base, base / "workers", base / "pending", base / "control.jsonl")
        self.env = {k: v for k, v in os.environ.items() if k not in ("STUDIO_DEPT", "STUDIO_PROJECT")}
        self.env["STUDIO_RUNTIME"] = str(base)

    def tearDown(self):
        rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL = self.saved
        self.tmp.cleanup()

    def hook(self, event, env=None, **fields):
        data = {"session_id": "s1", "transcript_path": "t", "cwd": str(ROOT), "hook_event_name": event, **fields}
        result = subprocess.run([sys.executable, HOOK], input=json.dumps(data).encode(),
                                capture_output=True, timeout=30, env=dict(self.env, **(env or {})))
        return result.returncode, result.stderr.decode("utf-8", "replace")

    def launch(self, agent_id="a1", agent_type="builder", description="Build the jump mechanic", env=None):
        self.hook("PreToolUse", env=env, tool_name="Agent", tool_use_id="u0",
                  tool_input={"subagent_type": agent_type, "description": description,
                              "prompt": f"Work in {PROJ}. Implement jumping."})
        self.hook("SubagentStart", env=env, agent_id=agent_id, agent_type=agent_type)

    def edit(self, agent_id="a1", agent_type="builder", env=None, path="src/jump.js"):
        return self.hook("PreToolUse", env=env, agent_id=agent_id, agent_type=agent_type,
                         tool_name="Edit", tool_use_id="u1",
                         tool_input={"file_path": f"{PROJ}/{path}", "old_string": "a", "new_string": "b"})


class Tracking(Base):
    def test_launch_is_matched_to_subagent_and_actions_recorded(self):
        self.launch()
        code, _ = self.edit()
        self.assertEqual(code, 0)
        w = rt.get_worker("a1")
        self.assertEqual(w["task"], "Build the jump mechanic")
        self.assertIn("Implement jumping", w["prompt"])
        self.assertEqual((w["type"], w["kind"], w["parent"], w["project"]),
                         ("builder", "subagent", "director", "space-game"))
        self.assertEqual(w["calls"], 1)
        self.assertIn("Edit", w["last_action"])
        self.assertEqual(rt.get_worker("director")["last_action"].split()[0], "Agent")
        self.hook("SubagentStop", agent_id="a1", agent_type="builder", stop_hook_active=False,
                  agent_transcript_path="x", last_assistant_message="STATUS: done")
        w = rt.get_worker("a1")
        self.assertEqual((w["state"], w["result"]), ("done", "STATUS: done"))
        self.assertEqual([e["event"] for e in rt.activity("a1")], ["start", "tool", "done"])

    def test_parallel_launches_of_same_type_get_their_own_tasks(self):
        for n in (1, 2):
            self.hook("PreToolUse", tool_name="Agent", tool_input={"subagent_type": "builder",
                      "description": f"task {n}", "prompt": "p"})
        self.hook("SubagentStart", agent_id="b1", agent_type="builder")
        self.hook("SubagentStart", agent_id="b2", agent_type="builder")
        self.assertEqual({rt.get_worker("b1")["task"], rt.get_worker("b2")["task"]}, {"task 1", "task 2"})

    def test_department_and_its_subagents(self):
        env = {"STUDIO_DEPT": "gameplay", "STUDIO_PROJECT": "space-game"}
        self.hook("PreToolUse", env=env, tool_name="Bash", tool_input={"command": "npm test"})
        lead = rt.get_worker("dept-gameplay")
        self.assertEqual((lead["kind"], lead["dept"], lead["project"]), ("department", "gameplay", "space-game"))
        self.launch("g1", env=env)
        self.assertEqual(rt.get_worker("g1")["parent"], "dept-gameplay")

    def test_bad_input_never_blocks(self):
        result = subprocess.run([sys.executable, HOOK], input=b"not json", capture_output=True,
                                timeout=30, env=self.env)
        self.assertEqual(result.returncode, 0)


class Control(Base):
    def test_redirect_holds_until_director_delivers_and_acks(self):
        self.launch()
        rt.order("a1", "redirect", "Use double-jump instead")
        for _ in range(2):  # every call is held, not just the first
            code, err = self.edit()
            self.assertEqual(code, 2)
            self.assertIn("STUDIO CONTROL: HOLD", err)
            self.assertNotIn("double-jump", err)  # instructions never travel through the tool result
        self.assertEqual(rt.get_worker("a1")["state"], "redirected")
        self.assertEqual(self.hook("PreToolUse", agent_id="a1", agent_type="builder",
                                   tool_name="SubagentHandback", tool_input={})[0], 0)  # can still report
        self.hook("SubagentStop", agent_id="a1", agent_type="builder", last_assistant_message="awaiting")
        self.assertEqual(rt.get_worker("a1")["state"], "redirected")
        inbox = sb.worker_inbox()
        self.assertIn("Use double-jump instead", inbox)
        self.assertIn("SendMessage(to='a1'", inbox)
        # A pending launch of the same type must not be stolen when a1 is resumed.
        self.hook("PreToolUse", tool_name="Agent", tool_input={"subagent_type": "builder",
                  "description": "other task", "prompt": "p"})
        self.hook("SubagentStart", agent_id="a1", agent_type="builder")
        self.assertEqual(rt.get_worker("a1")["task"], "Build the jump mechanic")
        self.assertIn("released a1 (1 redirect", sb.worker_ack("a1"))
        self.assertEqual(self.edit()[0], 0)
        self.assertEqual(rt.get_worker("a1")["state"], "running")
        self.assertEqual(sb.worker_inbox(), "No redirects waiting.")

    def test_department_redirect_is_delivered_by_typing(self):
        env = {"STUDIO_DEPT": "art", "STUDIO_PROJECT": "space-game"}
        self.hook("PreToolUse", env=env, tool_name="Bash", tool_input={"command": "ls"})
        rt.order("dept:art", "redirect", "Make it darker")
        self.assertEqual(self.hook("PreToolUse", env=env, tool_name="Bash", tool_input={"command": "ls"})[0], 2)
        self.assertIn("department_send(host=", sb.worker_inbox())

    def test_stop_by_type_blocks_and_ends_as_stopped(self):
        self.launch()
        rt.order("type:builder", "stop")
        code, err = self.edit()
        self.assertEqual(code, 2)
        self.assertIn("STUDIO CONTROL: STOP", err)
        self.assertEqual(rt.get_worker("a1")["state"], "stopping")
        self.hook("SubagentStop", agent_id="a1", agent_type="builder", last_assistant_message="STATUS: stopped")
        self.assertEqual(rt.get_worker("a1")["state"], "stopped")

    def test_stop_does_not_hit_workers_started_later(self):
        rt.order("all", "stop")
        time.sleep(0.05)
        self.launch("late")
        self.assertEqual(self.edit("late")[0], 0)

    def test_pause_holds_until_resume(self):
        self.launch()
        rt.order("dept:none", "pause")  # not matching: no effect
        self.assertEqual(self.edit()[0], 0)
        rt.order("all", "pause")
        result = {}
        thread = threading.Thread(target=lambda: result.update(code=self.edit()[0]))
        started = time.time()
        thread.start()
        time.sleep(2.5)
        self.assertTrue(thread.is_alive(), "paused call should be held")
        self.assertEqual(rt.get_worker("a1")["state"], "paused")
        rt.order("all", "resume")
        thread.join(15)
        self.assertEqual(result.get("code"), 0)
        self.assertGreater(time.time() - started, 2.5)
        self.assertEqual(rt.get_worker("a1")["state"], "running")

    def test_budget_pause_never_freezes_the_director(self):
        self.launch()
        rt.order("all", "pause", by="budget")
        director = self.hook("PreToolUse", tool_name="Read", tool_use_id="d1", tool_input={"file_path": "x"})
        self.assertEqual(director[0], 0, "the Director must keep working under a budget pause")
        worker, _ = rt.standing(rt.get_worker("a1"))
        self.assertEqual(worker, "pause", "subagents are still held by the budget")
        rt.order("director", "pause")  # a direct order from the user still applies
        self.assertEqual(rt.standing(rt.get_worker("director") or {"id": "director"})[0], "pause")

    def test_pause_reason_names_the_budget_not_the_user(self):
        self.launch()
        w = rt.get_worker("a1")
        rt.order("all", "pause", message="budget run limit $25.00 reached", by="budget")
        self.assertIn("budget guard", rt.pause_reason(w))
        self.assertIn("$25.00", rt.pause_reason(w))
        rt.order("all", "pause")
        self.assertIn("by the user", rt.pause_reason(w))

    def test_shell_receipts(self):
        self.launch()
        self.hook("PostToolUse", agent_id="a1", agent_type="builder", tool_name="Bash", tool_use_id="r1",
                  tool_input={"command": "npm test"}, tool_response={"stdout": "12 passing", "stderr": "",
                                                                     "interrupted": False})
        self.hook("PostToolUseFailure", agent_id="a1", agent_type="builder", tool_name="Bash", tool_use_id="r2",
                  tool_input={"command": "npm run lint"}, error="Exit code 2\n3 problems")
        self.hook("PostToolUse", agent_id="a1", agent_type="builder", tool_name="Read", tool_use_id="r3",
                  tool_input={"file_path": "x"}, tool_response={})
        receipts = rt.get_worker("a1")["receipts"]
        self.assertEqual([(r["cmd"], r["exit"]) for r in receipts], [("npm test", 0), ("npm run lint", 2)])
        self.assertEqual(receipts[1]["out"], "3 problems")
        events = [e for e in rt.activity("a1") if e.get("event") == "result"]
        self.assertEqual(len(events), 2)

    def test_order_validation(self):
        with self.assertRaises(ValueError):
            rt.order("a1", "explode")
        with self.assertRaises(ValueError):
            rt.order("a1", "redirect", "  ")
        with self.assertRaises(ValueError):
            rt.order("rm -rf", "stop")

    def test_bridge_tools(self):
        self.launch()
        self.edit()
        self.assertIn("Build the jump mechanic", sb.workers_list())
        self.assertIn("tool", sb.worker_activity("a1"))
        self.assertIn("a1", sb.worker_control("project:space-game", "pause"))
        with self.assertRaises(sb.BridgeError):
            sb.worker_control("a1", "redirect")

    def test_department_env_is_clean(self):
        os.environ["CLAUDE_CODE_FAKE_TEST"] = "1"
        os.environ["ANTHROPIC_BASE_URL"] = os.environ.get("ANTHROPIC_BASE_URL", "http://x")
        try:
            env = sb.department_env("art", "space-game")
        finally:
            del os.environ["CLAUDE_CODE_FAKE_TEST"]
        self.assertNotIn("CLAUDE_CODE_FAKE_TEST", env)
        self.assertNotIn("ANTHROPIC_BASE_URL", env)
        self.assertEqual((env["STUDIO_DEPT"], env["STUDIO_PROJECT"]), ("art", "space-game"))
        self.assertIn("PATH", {k.upper() for k in env})


if __name__ == "__main__":
    unittest.main()

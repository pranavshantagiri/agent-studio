"""Tests for studio-bridge. Run: python -m unittest discover -s tests -v

The CDESK tests start real cdeskd hosts running cmd.exe (never Claude) and stop them.
They are skipped when cdeskd is not built.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
import studio_bridge as sb  # noqa: E402

SLUG = "zz-bridge-selftest"
CMD = str(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "cmd.exe")


def make_project():
    path = sb.PROJECTS / SLUG
    (path / ".studio").mkdir(parents=True, exist_ok=True)
    sb.write_json(path / ".studio" / "state.json",
                  {"slug": SLUG, "status": "building", "phase": "P2", "done_tasks": ["T1"], "failed_tasks": ["T3"]})
    sb.write_json(path / ".studio" / "plan.json", {"phases": [{"id": "P1", "name": "Foundation", "gate": "runs",
        "subphases": [{"id": "P1.1", "tasks": [
            {"id": "T1", "agent": "builder", "title": "Scaffold"},
            {"id": "T2", "agent": "designer", "department": "art", "title": "Palette"},
            {"id": "T3", "agent": "builder", "title": "Broken thing"}]}]}]})
    return path


class Protocol(unittest.TestCase):
    def test_initialize_list_and_call(self):
        msgs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "studio_projects", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "studio_board", "arguments": {"slug": "../etc"}}},
            {"jsonrpc": "2.0", "id": 5, "method": "nope"},
        ]
        data = "".join(json.dumps(m) + "\n" for m in msgs).encode()
        out = subprocess.run([sys.executable, str(ROOT / "bridge" / "studio_bridge.py")], input=data,
                             capture_output=True, timeout=20, check=True).stdout
        replies = {r["id"]: r for r in map(json.loads, out.decode().splitlines())}
        self.assertEqual(set(replies), {1, 2, 3, 4, 5})  # no reply to the notification
        self.assertEqual(replies[1]["result"]["serverInfo"]["name"], "studio-bridge")
        names = {t["name"] for t in replies[2]["result"]["tools"]}
        self.assertIn("department_spawn", names)
        self.assertFalse(replies[3]["result"]["isError"])
        self.assertTrue(replies[4]["result"]["isError"])  # path traversal rejected
        self.assertEqual(replies[5]["error"]["code"], -32601)


class Studio(unittest.TestCase):
    def setUp(self):
        self.path = make_project()

    def tearDown(self):
        shutil.rmtree(self.path, ignore_errors=True)

    def test_board_and_projects(self):
        board = sb.studio_board(SLUG)
        self.assertIn("✓ T1", board)
        self.assertIn("· T2 [P1.1 · art]", board)
        self.assertIn("✗ T3", board)
        self.assertIn(f"{SLUG}: building · phase P2 · 1/3 tasks · 1 failed", sb.studio_projects())

    def test_channel(self):
        sb.channel_post(SLUG, "gameplay", "need a jump sound", "audio")
        sb.channel_post(SLUG, "art", "palette done")
        out = sb.channel_read(SLUG)
        self.assertIn("gameplay → audio: need a jump sound", out)
        self.assertTrue(out.endswith("next=2"))
        self.assertNotIn("jump sound", sb.channel_read(SLUG, for_="qa"))
        self.assertIn("No new messages", sb.channel_read(SLUG, since=2))

    def test_bad_input(self):
        with self.assertRaises(sb.BridgeError):
            sb.project_dir("Bad Slug")
        with self.assertRaises(sb.BridgeError):
            sb.host_id("12; del")


@unittest.skipUnless(Path(sb.config()["cdeskd"]).exists(), "cdeskd not built")
class Cdesk(unittest.TestCase):
    def setUp(self):
        self.hosts = []

    def tearDown(self):
        for host in self.hosts:
            try:
                sb.department_stop(host)
            except sb.BridgeError:
                pass

    def start(self, *args):
        host = sb.cdeskd("start", CMD, *args, cwd=ROOT).decode().strip()
        self.hosts.append(host)
        return host

    def wait_for(self, host, needle, seconds=10):
        deadline = time.time() + seconds
        while time.time() < deadline:
            text = sb.department_peek(host, 30)
            if needle in text:
                return text
            time.sleep(0.3)
        self.fail(f"{needle!r} not on screen:\n{text}")

    def test_send_peek_list_stop(self):
        host = self.start("/d", "/q")
        self.assertIn(f"#{host} running", sb.cdesk_hosts())
        sb.department_send(host, "echo bridge-%COMPUTERNAME:~0,0%ok")
        self.wait_for(host, "bridge-ok")
        sb.department_stop(host)
        self.hosts.remove(host)
        self.assertNotIn(f"#{host} running", sb.cdesk_hosts())

    def test_recognises_claude_menus(self):
        for screen in ["New MCP server found in this project: x\n  Use this MCP server\n  enter to confirm · esc to reject",
                       "Do you trust the files in this folder?",
                       "Bash command\n  rm -rf build\nDo you want to proceed?\n❯ 1. Yes\n  2. No",
                       "  1. Yes\n  2. Yes, and don't ask again\n  3. No, and tell Claude"]:
            self.assertTrue(sb.APPROVAL.search(screen), screen)
        self.assertFalse(sb.APPROVAL.search("> build the jump mechanic\n● Writing src/game/jump.js"))

    def test_refuses_to_answer_permission_prompts(self):
        host = self.start("/d", "/q", "/k", "echo Do you want to proceed?")
        self.wait_for(host, "Do you want to proceed?")
        self.assertIn("Waiting for the user's approval", sb.department_peek(host))
        with self.assertRaises(sb.BridgeError) as ctx:
            sb.department_send(host, "1")
        self.assertIn("never answers", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()

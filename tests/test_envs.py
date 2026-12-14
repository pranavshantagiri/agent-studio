import json
import os
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
import envs  # noqa: E402
import doctor  # noqa: E402

EXPECTED = {"core", "web-app", "game-web", "game-roblox", "game-unity", "3d-blender", "research-docs"}


class EnvSchema(unittest.TestCase):
    def test_all_present_and_unique(self):
        names = envs.list_envs()
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(EXPECTED <= set(names))

    def test_schema(self):
        for n in envs.list_envs():
            d = envs.load(n)
            self.assertEqual(d["name"], n)
            for k in ("title", "description", "notes"):
                self.assertIsInstance(d[k], str, (n, k))
            self.assertIsInstance(d["mcpServers"], dict)
            for sname, s in d["mcpServers"].items():
                if s.get("type") == "http":
                    self.assertTrue(s["url"].startswith("http"), (n, sname))
                else:
                    self.assertIsInstance(s["command"], str)
                    self.assertIsInstance(s.get("args", []), list)
            for q in d["requires"]:
                self.assertIn(q["check"], ("command", "path", "port"))
                for k in ("what", "value", "why", "install_hint"):
                    self.assertIn(k, q)
            for p in d["plugins"]:
                for k in ("name", "why", "install_hint"):
                    self.assertIn(k, p)
            self.assertIsInstance(d["recommended_departments"], list)
            if d["mcpServers"]:
                self.assertIn("http", d["notes"], n)  # source URL recorded

    def test_core_has_no_extras(self):
        self.assertEqual(envs.load("core")["mcpServers"], {})


class Materialize(unittest.TestCase):
    def test_materialize_all(self):
        with tempfile.TemporaryDirectory() as td:
            for n in envs.list_envs():
                out = envs.materialize(n, Path(td) / n / "mcp.json")
                cfg = json.loads(out.read_text(encoding="utf-8"))
                sb = cfg["mcpServers"]["studio-bridge"]
                self.assertEqual(sb["command"], sys.executable)
                self.assertTrue(os.path.isabs(sb["args"][0]))
                self.assertTrue(sb["args"][0].endswith("studio_bridge.py"))
                for s in cfg["mcpServers"].values():
                    self.assertNotIn("disabled", s)

    def test_disabled_excluded(self):
        self.assertNotIn("unityMCP", envs.mcp_config("game-unity")["mcpServers"])
        self.assertIn("playwright", envs.mcp_config("web-app")["mcpServers"])

    def test_unknown(self):
        with self.assertRaises(KeyError):
            envs.load("nope")


class Checks(unittest.TestCase):
    def test_missing_command(self):
        r = envs.check_requirement({"what": "x", "check": "command", "value": "definitely-not-a-cmd-xyz", "install_hint": "h"})
        self.assertFalse(r["ok"])
        self.assertEqual(r["install_hint"], "h")

    def test_path(self):
        self.assertTrue(envs.check_requirement({"check": "path", "value": str(ROOT)})["ok"])
        self.assertFalse(envs.check_requirement({"check": "path", "value": str(ROOT / "zzz")})["ok"])

    def test_port(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.listen(1)
        port = s.getsockname()[1]
        try:
            self.assertTrue(envs.check_requirement({"check": "port", "value": str(port)})["ok"])
        finally:
            s.close()
        self.assertFalse(envs.check_requirement({"check": "port", "value": str(port)})["ok"])

    def test_check_env(self):
        for n in envs.list_envs():
            for r in envs.check(n):
                self.assertEqual(set(r), {"what", "ok", "detail", "install_hint"})


class Doctor(unittest.TestCase):
    def test_structured_and_no_prompt(self):
        calls = []

        def fake(cmd, timeout=8):
            calls.append(cmd)
            return 0, '{"loggedIn": true, "authMethod": "oauth"}' if "auth" in cmd and "claude" in str(cmd[0]) else "v1.0"

        with mock.patch.object(doctor, "run", fake):
            res = doctor.run_checks("web-app")
        for x in res:
            self.assertIn(x["status"], ("ok", "fail", "warn"))
            self.assertTrue({"name", "detail", "fix"} <= set(x))
        for c in calls:
            self.assertNotIn("-p", c)
            self.assertNotIn("--print", c)

    def test_missing_claude(self):
        with mock.patch.object(doctor.shutil, "which", return_value=None):
            res = doctor.check_claude()
        self.assertEqual(res[0]["status"], "fail")

    def test_api_key_hidden(self):
        # Clearing and restoring os.environ drops empty Git config values on Windows.
        with mock.patch.object(os, "environ", {**os.environ, "ANTHROPIC_API_KEY": "sk-secret"}):
            r = doctor.check_api_key()
        self.assertEqual(r["status"], "warn")
        self.assertNotIn("sk-secret", json.dumps(r))

    def test_unknown_env(self):
        self.assertEqual(doctor.check_env("nope")[0]["status"], "fail")


if __name__ == "__main__":
    unittest.main()

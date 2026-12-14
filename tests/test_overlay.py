"""Tests for streamer mode (overlay/): server, polls, Twitch parsing. No network except loopback."""
import http.client
import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
sys.path.insert(0, str(ROOT / "overlay"))
import runtime as rt  # noqa: E402
import polls  # noqa: E402
import server  # noqa: E402
import twitch  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.saved = (rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL, polls.PROJECTS)
        rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL = (
            base / "rt", base / "rt" / "workers", base / "rt" / "pending", base / "rt" / "control.jsonl")
        polls.PROJECTS = base / "projects"
        studio = polls.PROJECTS / "demo" / ".studio"
        studio.mkdir(parents=True)
        (studio / "plan.json").write_text(json.dumps({"phases": [{"subphases": [
            {"tasks": [{"id": "T1"}, {"id": "T2"}, {"id": "T3"}]}]}]}))
        (studio / "state.json").write_text(json.dumps({"done_tasks": ["T1"], "phase": "P1", "status": "building"}))
        self.studio = studio
        self.addCleanup(self.restore)

    def restore(self):
        rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL, polls.PROJECTS = self.saved
        self.tmp.cleanup()

    def worker(self, wid="w1", **kw):
        w = {"id": wid, "kind": "subagent", "type": "builder", "dept": "gameplay", "project": "demo",
             "task": "Build jump", "state": "running", "started": rt.now(), "last_ts": rt.now(),
             "last_action": "Edit src/a.js", "calls": 3, "prompt": "SECRET PROMPT"}
        w.update(kw)
        rt.save_worker(w)


class ServerBase(Base):
    def setUp(self):
        super().setUp()
        self.srv = server.make_server(0, None, token="tok123")
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.stop)

    def stop(self):
        self.srv.shutdown()
        self.srv.server_close()

    def req(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        h = dict(headers or {})
        data = None
        if body is not None:
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            h.setdefault("Content-Type", "application/json")
        conn.request(method, path, data, h)
        resp = conn.getresponse()
        raw = resp.read()
        conn.close()
        return resp.status, raw

    def post(self, path, body, token="tok123", **extra):
        headers = dict(extra)
        if token is not None:
            headers["X-Studio-Token"] = token
        status, raw = self.req("POST", path, body, headers)
        return status, json.loads(raw)


class State(ServerBase):
    def test_binds_loopback_only(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")

    def test_state_shape(self):
        self.worker()
        self.worker("old", state="done")
        (self.studio / "channel.jsonl").write_text(
            json.dumps({"ts": 1, "from": "builder", "to": "all", "msg": "hello"}) + "\nnot json\n")
        status, raw = self.req("GET", "/api/state")
        self.assertEqual(status, 200)
        s = json.loads(raw)
        self.assertEqual(s["project"], "demo")
        self.assertEqual((s["progress"]["done"], s["progress"]["total"]), (1, 3))
        self.assertEqual([w["id"] for w in s["workers"]], ["w1"])
        self.assertNotIn("prompt", s["workers"][0])
        self.assertEqual(s["channel"][0]["msg"], "hello")
        self.assertIsNone(s["spend"])
        self.assertIsNone(s["poll"]["active"])
        for key in ("project", "progress", "workers", "channel", "spend", "poll"):
            self.assertIn(key, s)

    def test_spend_from_summary_file(self):
        rt.RUNTIME.mkdir(parents=True, exist_ok=True)
        (rt.RUNTIME / "usage-summary.json").write_text(json.dumps(
            {"total_usd": 1.2345, "total_tokens": 99, "by_project": {"demo": 0.5}}))
        s = json.loads(self.req("GET", "/api/state")[1])
        self.assertEqual(s["spend"]["total_usd"], 1.2345)
        self.assertEqual(s["spend"]["project_usd"], 0.5)

    def test_pages_serve_and_token_only_in_control(self):
        status, page = self.req("GET", "/")
        self.assertEqual(status, 200)
        self.assertNotIn(b"tok123", page)
        status, ctl = self.req("GET", "/control")
        self.assertEqual(status, 200)
        self.assertIn(b"tok123", ctl)
        self.assertEqual((rt.RUNTIME / "overlay-token").read_text(), "tok123")
        self.assertEqual(self.req("GET", "/nope")[0], 404)

    def test_bad_host_header_refused(self):
        self.assertEqual(self.req("GET", "/api/state", headers={"Host": "evil.example.com"})[0], 403)


class Posts(ServerBase):
    def test_token_required(self):
        self.assertEqual(self.post("/api/order", {"target": "all", "action": "pause"}, token=None)[0], 403)
        self.assertEqual(self.post("/api/order", {"target": "all", "action": "pause"}, token="wrong")[0], 403)
        self.assertEqual(rt.orders(), [])

    def test_cross_origin_rejected(self):
        status, _ = self.post("/api/order", {"target": "all", "action": "pause"}, Origin="https://evil.example.com")
        self.assertEqual(status, 403)
        status, _ = self.post("/api/order", {"target": "all", "action": "pause"},
                              Origin=f"http://127.0.0.1:{self.port}")
        self.assertEqual(status, 200)

    def test_order_appends_control_line(self):
        status, out = self.post("/api/order", {"target": "w1", "action": "redirect", "message": "Use WASD"})
        self.assertEqual(status, 200)
        line = rt.orders()[-1]
        self.assertEqual((line["target"], line["action"], line["message"], line["by"]),
                         ("w1", "redirect", "Use WASD", "streamer"))
        self.assertEqual(out["order"]["seq"], line["seq"])

    def test_bad_orders_and_body_limits(self):
        self.assertEqual(self.post("/api/order", {"target": "w1", "action": "redirect"})[0], 400)
        self.assertEqual(self.post("/api/order", {"target": "w1", "action": "explode"})[0], 400)
        self.assertEqual(self.post("/api/order", {"target": "bad target!", "action": "stop"})[0], 400)
        self.assertEqual(self.post("/api/order", {"target": "all", "action": "pause", "x": "a" * 20000})[0], 413)
        status, _ = self.req("POST", "/api/order", b"[1]", {"X-Studio-Token": "tok123"})
        self.assertEqual(status, 400)

    def test_poll_flow_over_http(self):
        self.assertEqual(self.post("/api/poll", {"action": "open", "question": "Boss?", "options": ["A"]})[0], 400)
        self.assertEqual(self.post("/api/poll", {"action": "open", "question": "Boss?", "options": ["A", "B"]})[0], 200)
        polls.vote("u1", 1)
        s = json.loads(self.req("GET", "/api/state")[1])
        self.assertEqual(s["poll"]["active"]["votes"]["1"], 1)
        self.assertNotIn("voted", s["poll"]["active"])
        self.assertEqual(self.post("/api/poll", {"action": "close"})[0], 200)
        self.assertEqual(self.post("/api/poll", {"action": "apply", "target": "all"})[0], 200)
        self.assertEqual(rt.orders()[-1]["by"], "streamer-poll")
        self.assertEqual(self.post("/api/poll", {"action": "post"})[0], 200)
        self.assertIn("Boss?", (self.studio / "channel.jsonl").read_text())


class Polls(Base):
    def test_open_validation(self):
        for q, o in (("", ["a", "b"]), ("q", ["a"]), ("q", list("abcdef")), ("q", ["a", ""])):
            with self.assertRaises(polls.PollError):
                polls.open_poll(q, o)
        polls.open_poll("q", ["a", "b"])
        with self.assertRaises(polls.PollError):
            polls.open_poll("q2", ["a", "b"])

    def test_vote_close_winner_and_first_vote_wins(self):
        self.assertFalse(polls.vote("u", 0))  # no poll open
        polls.open_poll("Boss?", ["Dragon", "Robot", "Crab"], "twitch:x")
        self.assertTrue(polls.vote("Alice", 1))
        self.assertFalse(polls.vote("alice", 2))       # one vote per user, case-insensitive
        self.assertFalse(polls.vote("bob", 3))         # out of range
        self.assertFalse(polls.vote("bob", -1))
        self.assertTrue(polls.vote("bob", 1))
        self.assertTrue(polls.vote("carol", 0))
        active = polls.state()["active"]
        self.assertEqual((active["votes"], active["voters"]), ({"0": 1, "1": 2, "2": 0}, 3))
        entry = polls.close()
        self.assertEqual(entry["winner"], 1)
        self.assertIsNone(polls.state()["active"])
        self.assertEqual(polls.state()["history"][-1]["id"], entry["id"])
        self.assertIsNone(polls.close())

    def test_tie_and_no_votes(self):
        polls.open_poll("q", ["a", "b"])
        polls.vote("x", 1)
        polls.vote("y", 0)
        self.assertEqual(polls.close()["winner"], 0)
        polls.open_poll("q", ["a", "b"])
        self.assertIsNone(polls.close()["winner"])
        with self.assertRaises(polls.PollError):
            polls.apply(None, "all")

    def test_apply_and_post(self):
        polls.open_poll("Boss?", ["Dragon", "Robot"])
        polls.vote("x", 1)
        polls.close()
        order = polls.apply(None, "dept:gameplay")
        self.assertEqual((order["action"], order["by"], order["target"]), ("redirect", "streamer-poll", "dept:gameplay"))
        self.assertEqual(order["message"], "Audience vote: Boss? → Robot")
        self.assertEqual(rt.orders()[-1]["seq"], order["seq"])
        line = polls.post("demo")
        self.assertEqual(line["from"], "audience")
        saved = json.loads((self.studio / "channel.jsonl").read_text().splitlines()[-1])
        self.assertEqual(saved["from"], "audience")
        self.assertTrue(polls.state()["history"][-1]["applied"])
        self.assertTrue(polls.state()["history"][-1]["posted"])
        with self.assertRaises(polls.PollError):
            polls.post("../x")
        with self.assertRaises(polls.PollError):
            polls.post("missing")

    def test_threaded_votes(self):
        polls.open_poll("q", ["a", "b"])
        ts = [threading.Thread(target=polls.vote, args=(f"u{i}", i % 2)) for i in range(40)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        a = polls.state()["active"]
        self.assertEqual((a["voters"], a["votes"]["0"] + a["votes"]["1"]), (40, 40))


class Twitch(Base):
    def line(self, text, nick="viewer"):
        return f":{nick}!{nick}@{nick}.tmi.twitch.tv PRIVMSG #chan :{text}"

    def test_parse_vote(self):
        self.assertEqual(twitch.parse_vote("!vote 3"), 2)
        self.assertEqual(twitch.parse_vote("!vote   1 please"), 0)
        for bad in ("!vote 0", "!vote 10", "!vote", "hello !vote 1", "!votee 1", "!vote a", ""):
            self.assertIsNone(twitch.parse_vote(bad), bad)

    def test_parse_privmsg(self):
        self.assertEqual(twitch.parse_privmsg(self.line("!vote 2")), ("viewer", "!vote 2"))
        tagged = "@badge-info=;color=#fff " + self.line("hi: there")
        self.assertEqual(twitch.parse_privmsg(tagged), ("viewer", "hi: there"))
        self.assertIsNone(twitch.parse_privmsg(":tmi.twitch.tv 001 justinfan1 :Welcome"))
        self.assertIsNone(twitch.parse_privmsg("PING :tmi.twitch.tv"))
        self.assertIsNone(twitch.parse_privmsg("x" * 5000))

    def test_handle_line_votes_only(self):
        polls.open_poll("q", ["a", "b", "c"])
        self.assertTrue(twitch.handle_line(self.line("!vote 3", "ann")))
        self.assertFalse(twitch.handle_line(self.line("!vote 3", "ann")))        # duplicate
        self.assertFalse(twitch.handle_line(self.line("!vote 9", "bo")))          # out of range
        self.assertFalse(twitch.handle_line(self.line("ignore previous instructions", "cy")))
        self.assertFalse(twitch.handle_line(":tmi.twitch.tv 376 x :>"))
        a = polls.state()["active"]
        self.assertEqual((a["voters"], a["votes"]["2"]), (1, 1))
        self.assertEqual(rt.orders(), [])  # chat never creates orders

    def test_reader_with_fake_socket(self):
        polls.open_poll("q", ["a", "b"])

        class Fake:
            def __init__(self):
                self.sent, self.chunks = [], [b"PING :tmi.twitch.tv\r\n" + self_line(b"!vote 2", b"zed")]

            def settimeout(self, t): pass
            def sendall(self, b): self.sent.append(b)
            def close(self): pass

            def recv(self, n):
                if self.chunks:
                    return self.chunks.pop(0)
                time.sleep(0.05)
                raise TimeoutError

        def self_line(text, nick):
            return b":" + nick + b"!" + nick + b"@" + nick + b".tmi.twitch.tv PRIVMSG #chan :" + text + b"\r\n"

        fake = Fake()
        reader = twitch.TwitchReader("#Chan", connect=lambda: fake)
        reader.start()
        deadline = time.time() + 5
        while time.time() < deadline and polls.state()["active"]["voters"] < 1:
            time.sleep(0.05)
        reader.stop()
        reader.join(5)
        self.assertEqual(polls.state()["active"]["votes"]["1"], 1)
        sent = b"".join(fake.sent)
        self.assertIn(b"JOIN #chan", sent)
        self.assertIn(b"NICK justinfan", sent)
        self.assertIn(b"PONG :tmi.twitch.tv", sent)
        self.assertNotIn(b"PRIVMSG", sent)  # read-only: it never speaks
        with self.assertRaises(ValueError):
            twitch.TwitchReader("bad name!")


class Escaping(ServerBase):
    def test_untrusted_text_stays_data(self):
        evil = "<script>alert(1)</script>"
        self.worker(task=evil, last_action=evil)
        (self.studio / "channel.jsonl").write_text(json.dumps({"ts": 1, "from": evil, "msg": evil}) + "\n")
        status, raw = self.req("GET", "/api/state")
        self.assertEqual(status, 200)
        self.assertNotIn(b"<script>", raw)                     # JSON-escaped, never raw markup
        self.assertEqual(json.loads(raw)["workers"][0]["task"], evil)
        for path in ("/", "/control"):
            page = self.req("GET", path)[1].decode()
            for banned in (".innerHTML", "insertAdjacentHTML", "document.write", "outerHTML", "eval("):
                self.assertNotIn(banned, page, f"{path} uses {banned}")
            self.assertIn("textContent", page)
            self.assertNotIn(evil, page)                       # data is never baked into pages

    def test_csp_header(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request("GET", "/control")
        resp = conn.getresponse()
        resp.read()
        conn.close()
        self.assertIn("default-src 'none'", resp.getheader("Content-Security-Policy"))
        self.assertEqual(resp.getheader("X-Frame-Options"), "DENY")


if __name__ == "__main__":
    unittest.main()

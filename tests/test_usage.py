"""Tests for cost tracking and budgets (bridge/usage.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
import runtime as rt  # noqa: E402
import usage  # noqa: E402

CFG = {"budgets": {"run_usd": 100, "project_usd": 50, "department_usd": 10, "worker_usd": 1,
                   "warn_at": 0.8, "on_limit": "pause"},
       "prices": {"m1": {"input": 1.0, "output": 10.0, "cache_write_5m": 2.0, "cache_write_1h": 4.0,
                         "cache_read": 0.1, "fast_multiplier": 2.0},
                  "default": {"input": 4.0, "output": 20.0, "cache_write_5m": 5.0, "cache_write_1h": 8.0,
                              "cache_read": 0.2}}}


def line(mid, model="m1", inp=0, out=0, read=0, w5=None, w1=None, total_cc=None, speed=None, typ="assistant"):
    u = {"input_tokens": inp, "output_tokens": out, "cache_read_input_tokens": read}
    if w5 is not None or w1 is not None:
        u["cache_creation"] = {"ephemeral_5m_input_tokens": w5 or 0, "ephemeral_1h_input_tokens": w1 or 0}
    if total_cc is not None:
        u["cache_creation_input_tokens"] = total_cc
    if speed:
        u["speed"] = speed
    return json.dumps({"type": typ, "message": {"id": mid, "model": model, "usage": u}}) + "\n"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.saved = (rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL)
        rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL = (
            base / "rt", base / "rt" / "workers", base / "rt" / "pending", base / "rt" / "control.jsonl")
        self.dir = base

    def tearDown(self):
        rt.RUNTIME, rt.WORKERS, rt.PENDING, rt.CONTROL = self.saved
        self.tmp.cleanup()

    def tfile(self, text="", name="t.jsonl"):
        p = self.dir / name
        p.write_text(text, encoding="utf-8")
        return p

    def worker(self, wid, project="p1", dept="d1", **kw):
        w = {"id": wid, "project": project, "dept": dept, "kind": "subagent", "started": rt.now(),
             "last_ts": rt.now(), "state": "running", **kw}
        rt.save_worker(w)
        return w


class ScanTests(Base):
    def test_dedupe_cache_split_unknown_fast(self):
        text = (line("a", inp=1_000_000, out=100_000) + line("a", inp=1_000_000, out=100_000)
                + line("b", w5=1_000_000, w1=1_000_000, read=1_000_000)
                + line("c", total_cc=1_000_000)
                + line("d", inp=1_000_000, speed="fast")
                + line("e", model="mystery", inp=1_000_000)
                + line("x", typ="user"))
        d = usage.scan("w1", self.tfile(text), CFG)
        m = d["models"]["m1"]
        self.assertEqual(m["messages"], 4)
        self.assertEqual((m["input"], m["output"]), (2_000_000, 100_000))
        self.assertEqual((m["cache_write_5m"], m["cache_write_1h"], m["cache_read"]), (2_000_000, 1_000_000, 1_000_000))
        # a: 1+1=2  b: 2+4+0.1=6.1  c: 2  d: 1*2=2  -> 12.1
        self.assertAlmostEqual(m["usd"], 12.1, places=4)
        self.assertAlmostEqual(d["models"]["mystery"]["usd"], 4.0, places=4)
        self.assertAlmostEqual(d["usd"], 16.1, places=4)
        self.assertEqual(d["seen_ids"], 5)

    def test_incremental_and_partial_line(self):
        p = self.tfile(line("a", inp=1000))
        d = usage.scan("w1", p)
        off = d["offset"]
        self.assertEqual(off, p.stat().st_size)
        partial = line("b", inp=1000)[:-1]
        with p.open("a") as fh:
            fh.write(partial)
        d = usage.scan("w1", p, CFG)
        self.assertEqual(d["offset"], off)
        self.assertEqual(d["models"]["m1"]["messages"], 1)
        with p.open("a") as fh:
            fh.write("\n" + line("a", inp=1000) + line("c", inp=1000))
        d = usage.scan("w1", p, CFG)
        self.assertEqual(d["models"]["m1"]["messages"], 3)  # a once, b completed, c
        self.assertEqual(d["offset"], p.stat().st_size)
        again = usage.scan("w1", p, CFG)
        self.assertEqual(again["models"]["m1"]["input"], 3000)

    def test_only_new_bytes_read(self):
        p = self.tfile(line("a", inp=5))
        usage.scan("w1", p, CFG)
        # corrupt already-counted bytes (same length): an incremental scan must not notice
        raw = p.read_bytes()
        p.write_bytes(raw.replace(b'"input_tokens": 5', b'"input_tokens": 9'))
        with p.open("a") as fh:
            fh.write(line("b", inp=1))
        d = usage.scan("w1", p, CFG)
        self.assertEqual(d["models"]["m1"]["input"], 6)

    def test_transcript_for(self):
        main = self.tfile("", "sess1.jsonl")
        self.assertEqual(usage.transcript_for({"transcript_path": str(main)}), main)
        self.assertIsNone(usage.transcript_for({"transcript_path": str(self.dir / "nope.jsonl")}))
        sub = self.dir / "sess1" / "subagents"
        sub.mkdir(parents=True)
        (sub / "agent-abc.jsonl").write_text("")
        got = usage.transcript_for({"transcript_path": str(main), "session_id": "sess1", "agent_id": "abc"})
        self.assertEqual(got, sub / "agent-abc.jsonl")
        self.assertIsNone(usage.transcript_for({"transcript_path": str(main), "agent_id": "zzz"}))


class SummaryBudgetTests(Base):
    def test_summarize_and_budgets(self):
        w1, w2 = self.worker("w1", "p1", "d1"), self.worker("w2", "p2", "d1")
        self.worker("old", "p9", "d9", last_ts=rt.now() - 48 * 3600)
        usage.scan("w1", self.tfile(line("a", inp=1_000_000)), CFG)          # $1.00
        usage.scan("w2", self.tfile(line("b", inp=500_000), "t2.jsonl"), CFG)  # $0.50
        usage.scan("old", self.tfile(line("c", inp=1_000_000), "t3.jsonl"), CFG)
        s = usage.summarize()
        self.assertAlmostEqual(s["total_usd"], 1.5, places=4)
        self.assertEqual(set(s["by_project"]), {"p1", "p2"})
        self.assertAlmostEqual(s["by_dept"]["d1"], 1.5, places=4)
        self.assertEqual(s["by_worker"], {"w1": 1.0, "w2": 0.5})
        self.assertEqual(rt._read(rt.RUNTIME / "usage-summary.json")["total_usd"], s["total_usd"])

        ev = usage.check_budgets(w2, s, CFG)  # w2 at 0.50 of 1 -> nothing
        self.assertEqual(ev, [])
        ev = usage.check_budgets(w1, s, CFG)  # w1 at limit 1 -> limit
        self.assertEqual([(e["scope"], e["level"], e["target"]) for e in ev], [("worker", "limit", "w1")])
        self.assertEqual(usage.check_budgets(w1, s, CFG), [])  # fires once

    def test_warn_then_limit_once_each_and_raise(self):
        w = self.worker("w1")
        s = {"by_worker": {"w1": 0.85}, "by_dept": {}, "by_project": {}, "total_usd": 0.85}
        ev = usage.check_budgets(w, s, CFG)
        self.assertEqual([e["level"] for e in ev], ["warn"])
        self.assertEqual(usage.check_budgets(w, s, CFG), [])
        s["by_worker"]["w1"] = 1.2
        self.assertEqual([e["level"] for e in usage.check_budgets(w, s, CFG)], ["limit"])
        self.assertEqual(usage.check_budgets(w, s, CFG), [])
        cfg2 = json.loads(json.dumps(CFG))
        cfg2["budgets"]["worker_usd"] = 1.1
        self.assertEqual([e["level"] for e in usage.check_budgets(w, s, cfg2)], ["limit"])

    def test_limit_works_again_after_spend_drops(self):
        w = self.worker("w1")
        s = {"by_worker": {"w1": 1.2}, "by_dept": {}, "by_project": {}, "total_usd": 1.2}
        level = lambda usd: [e["level"] for e in (s["by_worker"].update(w1=usd), usage.check_budgets(w, s, CFG))[1]]
        self.assertEqual(level(1.2), ["limit"])
        self.assertEqual(level(1.3), [])
        self.assertEqual(level(0.5), [])  # yesterday's spend has aged out
        self.assertEqual(level(1.1), ["limit"])
        self.assertEqual(level(0.9), [])  # already warned on the way up
        self.assertEqual(level(1.1), ["limit"])

    def test_enforce_writes_pause_order(self):
        events = [{"scope": "department", "target": "dept:d1", "usd": 11, "limit": 10, "level": "limit"},
                  {"scope": "worker", "target": "w1", "usd": 0.9, "limit": 1, "level": "warn"}]
        usage.enforce(events, CFG)
        orders = rt.orders()
        self.assertEqual(len(orders), 1)
        self.assertEqual((orders[0]["target"], orders[0]["action"], orders[0]["by"]), ("dept:d1", "pause", "budget"))
        lines = (rt.RUNTIME / "budget.jsonl").read_text().splitlines()
        self.assertEqual(len(lines), 2)
        cfg = {"budgets": {**CFG["budgets"], "on_limit": "warn"}}
        usage.enforce(events, cfg)
        self.assertEqual(len(rt.orders()), 1)

    def test_track_never_raises_and_throttles(self):
        w = self.worker("w1")
        self.assertEqual(usage.track({}, w), [])
        self.assertEqual(usage.track({"transcript_path": 5}, None), [])
        p = self.tfile(line("a", inp=100))
        usage.track({"transcript_path": str(p)}, w)
        with p.open("a") as fh:
            fh.write(line("b", inp=100))
        usage.track({"transcript_path": str(p)}, w)  # throttled
        self.assertEqual(rt._read(usage.usage_file("w1"))["models"]["m1"]["messages"], 1)
        usage.track({"transcript_path": str(p)}, w, force=True)
        self.assertEqual(rt._read(usage.usage_file("w1"))["models"]["m1"]["messages"], 2)

    def test_format_usd(self):
        self.assertEqual(usage.format_usd(0.081), "$0.08")
        self.assertEqual(usage.format_usd(12.4), "$12.40")


if __name__ == "__main__":
    unittest.main()

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
import envs  # noqa: E402
import playbooks as ws  # noqa: E402

SLOP = ROOT / "playbooks" / "website" / "checks" / "slop.py"
spec = importlib.util.spec_from_file_location("slop", SLOP)
slop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(slop)

KINDS = {"website", "web-app", "game-web", "game-roblox", "game-unity", "3d-blender", "zoom-deck", "tool"}

SLOPPY_HTML = """<!doctype html><html><head><style>
body{font-family:'Inter',sans-serif}
.hero{background:linear-gradient(135deg,#6366f1,#a855f7);text-align:center}
.a{text-align:center}.b{text-align:center}.c{text-align:center}.d{text-align:center}
.g1{backdrop-filter:blur(8px)}.g2{backdrop-filter:blur(8px)}.g3{backdrop-filter:blur(8px)}
.g4{backdrop-filter:blur(8px)}.g5{backdrop-filter:blur(8px)}.g6{backdrop-filter:blur(8px)}
</style></head><body>
<h1>Unlock the power of your workflow</h1>
<p>In today's fast-paced world, our seamless, cutting-edge platform is a game-changer.</p>
<p>Lorem ipsum dolor sit amet.</p>
<ul><li>&#128640; Fast</li><li>✅ Easy</li></ul>
<img src="https://picsum.photos/400">
<p>Trusted by</p>
</body></html>"""

CLEAN_HTML = """<!doctype html><html><head><style>
body{font-family:'Fraunces',Georgia,serif;text-align:left}
h2{font-family:'Space Grotesk',sans-serif}
.hero{background:linear-gradient(180deg,#f4ede0,#e9dcc3)}
.quote{text-align:center}
</style></head><body>
<h1>Hand-cut fades since 1998</h1>
<p>Walk-ins until 6pm. Cash or card, no bookings, no fuss.</p>
<ul><li>Fade</li><li>Beard trim</li></ul>
<img src="img/shop.jpg" alt="The shop front">
</body></html>"""


def make_site(files):
    d = tempfile.TemporaryDirectory()
    for name, content in files.items():
        p = Path(d.name) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return d


class Playbooks(unittest.TestCase):
    def test_a_named_engine_wins_over_shared_words(self):
        for text, kind in (("an open world unity racing game", "game-unity"), ("open world 3d game in godot", "game-godot"),
                           ("a browser-style physics game for roblox", "game-roblox")):
            self.assertEqual(ws.detect(text)[0][0], kind, text)

    def test_all_kinds_present_and_valid(self):
        self.assertTrue(KINDS <= set(ws.list_kinds()))
        envnames = set(envs.list_envs())
        for k in KINDS:
            w = ws.load(k)
            self.assertEqual(w["kind"], k)
            for key in ("title", "description", "match_words", "environment", "departments",
                        "agents", "skills", "gates", "rubric"):
                self.assertIn(key, w, "%s missing %s" % (k, key))
            self.assertIn(w["environment"], envnames)
            self.assertTrue((ROOT / "playbooks" / k / "plan.md").is_file())
            for d in w["departments"]:
                self.assertTrue({"name", "agent", "owns_dirs", "focus"} <= set(d))
            for g in w["gates"]:
                self.assertIn("name", g)
                self.assertIn(g.get("when", "phase"), ("phase", "final"))
                if g.get("command") is None:
                    self.assertTrue(g.get("how"), "%s/%s manual gate needs 'how'" % (k, g["name"]))

    def test_templates_moved(self):
        self.assertFalse((ROOT / "templates").exists())

    def test_unknown_kind(self):
        with self.assertRaises(KeyError):
            ws.load("nope")

    def test_detect(self):
        self.assertEqual(ws.detect("make me a site for my barber shop")[0][0], "website")
        self.assertEqual(ws.detect("a roblox obby game")[0][0], "game-roblox")
        self.assertEqual(ws.detect("a snake browser game with phaser")[0][0], "game-web")
        self.assertEqual(ws.detect("a cli tool to convert csv")[0][0], "tool")
        self.assertEqual(ws.detect("a zooming presentation about coffee")[0][0], "zoom-deck")
        self.assertEqual(ws.detect("make a ppt for my class")[0][0], "zoom-deck")
        self.assertEqual(ws.detect("zzz qqq"), [])
        scores = ws.detect("portfolio landing page")
        self.assertTrue(all(s > 0 for _, s in scores))

    def test_gates_filter_and_run(self):
        phase = ws.gates("website", "phase")
        self.assertTrue(all(g.get("when", "phase") == "phase" for g in phase))
        self.assertGreater(len(ws.gates("website", "final")), len(phase))
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "index.html").write_text(CLEAN_HTML, encoding="utf-8")
            r = ws.run_gate("website", "slop check", d)
            self.assertTrue(r["ok"], r["out_tail"])
            self.assertEqual(r["exit"], 0)
            manual = ws.run_gate("website", "axe", d)
            self.assertTrue(manual["skipped"])
            self.assertIsNone(manual["ok"])
            missing = ws.run_gate("x", {"name": "m", "command": "foo", "needs": "no-such-tool-xyz"}, d)
            self.assertTrue(missing["skipped"])
            bad = ws.run_gate("x", {"name": "f", "command": 'python -c "import sys; sys.exit(3)"'}, d)
            self.assertFalse(bad["ok"])
            self.assertEqual(bad["exit"], 3)
            slow = ws.run_gate("x", {"name": "s", "command": 'python -c "import time; time.sleep(5)"'}, d, timeout=1)
            self.assertFalse(slow["ok"])
            self.assertIn("timeout", slow["out_tail"])

    def test_zoom_deck_gates_accept_a_relative_project_path(self):
        project = os.path.relpath(ROOT / "docs" / "examples" / "studio-tour")
        for name in ("pieces fit", "deck complete"):
            r = ws.run_gate("zoom-deck", name, project)
            self.assertTrue(r["ok"], r["out_tail"])

    def test_cli(self):
        out = subprocess.run([sys.executable, str(ROOT / "bridge" / "playbooks.py"), "list"],
                             capture_output=True, text=True).stdout
        self.assertIn("website", out)
        out = subprocess.run([sys.executable, str(ROOT / "bridge" / "playbooks.py"), "detect", "a landing page"],
                             capture_output=True, text=True).stdout
        self.assertIn("website", out)


class SlopCheck(unittest.TestCase):
    def rules_of(self, res):
        return {(f["rule"], f["severity"]) for f in res["findings"]}

    def test_sloppy_site_fails(self):
        with make_site({"index.html": SLOPPY_HTML}) as d:
            res = slop.scan(d)
        self.assertFalse(res["ok"])
        got = self.rules_of(res)
        for want in [("copy", "fail"), ("gradient", "fail"), ("emoji-bullet", "warn"),
                     ("placeholder-image", "warn"), ("fonts", "warn"), ("center-all", "warn"),
                     ("glassmorphism", "warn")]:
            self.assertIn(want, got)
        msgs = " ".join(f["text"].lower() for f in res["findings"])
        for phrase in ("unlock the power", "fast-paced", "lorem ipsum", "seamless", "cutting-edge", "game-changer", "trusted by"):
            self.assertIn(phrase, msgs)
        self.assertTrue(all(f["line"] >= 1 for f in res["findings"]))

    def test_clean_site_passes(self):
        with make_site({"index.html": CLEAN_HTML}) as d:
            res = slop.scan(d)
        self.assertTrue(res["ok"], res["findings"])
        self.assertEqual(res["warn"], 0, res["findings"])

    def test_gradient_hue_logic(self):
        def gr(css):
            with make_site({"a.css": css}) as d:
                return [f for f in slop.scan(d)["findings"] if f["rule"] == "gradient"]
        self.assertTrue(gr("a{background:linear-gradient(90deg, rgb(99,102,241), purple)}"))
        self.assertTrue(gr("a{background:linear-gradient(90deg, hsl(260 80% 60%), hsl(220 90% 55%))}"))
        self.assertTrue(gr("a{background:linear-gradient(violet, blue)}"))
        self.assertFalse(gr("a{background:linear-gradient(#ff7a18,#af002d)}"))
        self.assertFalse(gr("a{background:linear-gradient(#0a2540,#1d4ed8)}"))  # blue only
        self.assertFalse(gr("a{background:linear-gradient(#a855f7,#ec4899)}"))  # purple to pink
        self.assertTrue(gr('<div class="bg-gradient-to-r from-purple-500 to-blue-500">'))

    def test_dist_preferred_and_skips(self):
        files = {"src/index.html": "<p>seamless</p>", "dist/index.html": "<p>fine</p>",
                 "node_modules/x/a.js": "// cutting-edge"}
        with make_site(files) as d:
            res = slop.scan(d)
            self.assertTrue(res["ok"])
            self.assertTrue(res["root"].endswith("dist"))
        with make_site({"src/index.html": "<p>seamless</p>", "node_modules/x/a.js": "// cutting-edge",
                        ".git/x.html": "lorem ipsum"}) as d:
            res = slop.scan(d)
            self.assertEqual({f["file"] for f in res["findings"]}, {"src/index.html"})

    def test_rules_are_data_driven(self):
        rules = slop.load_rules()
        rules["phrases"] = [{"pattern": "banana", "severity": "fail", "why": "custom"}]
        with make_site({"index.html": "<p>unlock the power of banana</p>"}) as d:
            res = slop.scan(d, rules)
            self.assertEqual([f["message"] for f in res["findings"]], ["custom"])
            self.assertFalse(res["ok"])
            rules["phrases"][0]["severity"] = "warn"
            self.assertTrue(slop.scan(d, rules)["ok"])
            rp = Path(d) / "rules.json"
            rp.write_text(json.dumps(rules), encoding="utf-8")
            p = subprocess.run([sys.executable, str(SLOP), d, "--rules", str(rp), "--json"],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0)
            self.assertEqual(json.loads(p.stdout)["warn"], 1)

    def test_cli_exit_codes_and_report(self):
        with make_site({"index.html": SLOPPY_HTML}) as d:
            p = subprocess.run([sys.executable, str(SLOP), d], capture_output=True, text=True)
            self.assertEqual(p.returncode, 1)
            self.assertIn("index.html:", p.stdout)
            self.assertIn("FAIL", p.stdout)
            j = subprocess.run([sys.executable, str(SLOP), d, "--json"], capture_output=True, text=True)
            self.assertFalse(json.loads(j.stdout)["ok"])
        with make_site({"index.html": CLEAN_HTML}) as d:
            self.assertEqual(subprocess.run([sys.executable, str(SLOP), d], capture_output=True).returncode, 0)

    def test_rules_file_valid(self):
        r = slop.load_rules()
        import re
        for sect in ("phrases", "placeholder_images"):
            for rule in r[sect]:
                re.compile(rule["pattern"])
                self.assertIn(rule["severity"], ("fail", "warn"))


if __name__ == "__main__":
    unittest.main()


class References(unittest.TestCase):
    def test_every_reference_exists(self):
        root = Path(__file__).resolve().parent.parent
        for f in sorted((root / "playbooks").glob("*/playbook.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            for key in ("rubric", "taste"):
                if d.get(key):
                    self.assertTrue((f.parent / d[key]).exists(), f"{f.parent.name}: {d[key]}")
            self.assertTrue((root / "environments" / d["environment"] / "environment.json").exists())
            for skill in d.get("skills", []):
                self.assertTrue((root / ".claude/skills" / skill / "SKILL.md").exists(), skill)
            agents = set(d.get("agents", [])) | {x.get("agent") for x in d.get("departments", []) if x.get("agent")}
            for agent in agents:
                self.assertTrue((root / ".claude/agents" / f"{agent}.md").exists(), agent)

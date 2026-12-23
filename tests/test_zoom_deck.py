import base64
import contextlib
import copy
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "zoom-deck" / "scripts"))
import assemble  # noqa: E402
import build  # noqa: E402

GOOD = {
    "title": "Test", "world": {"w": 6400, "h": 3600},
    "frames": [
        {"id": "one", "title": "One", "x": 100, "y": 100, "w": 1600,
         "elements": [{"type": "text", "x": 90, "y": 300, "w": 600, "text": "Hello"}]},
        {"id": "two", "title": "Two", "x": 3000, "y": 100, "w": 1600},
    ],
}


class BuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.deck = copy.deepcopy(GOOD)
        self.el = self.deck["frames"][0]["elements"][0]

    def load(self):
        p = self.dir / "deck.json"
        p.write_text(json.dumps(self.deck), encoding="utf-8")
        return build.Deck(p)

    def fails(self, text):
        self.assertIn(text, "\n".join(self.load().errors))

    def warns(self, text):
        d = self.load()
        self.assertEqual(d.errors, [])
        self.assertIn(text, "\n".join(d.warnings))

    def test_good_deck_is_clean_and_gets_a_default_path(self):
        d = self.load()
        self.assertEqual((d.errors, d.warnings), ([], []))
        self.assertEqual(d.data["path"], ["overview", "one", "two", "overview"])

    def test_text_cannot_break_out_of_the_page(self):
        nasty = "</script><script>alert(1)</script> __TITLE__"
        self.el["text"] = nasty
        self.deck["title"] = "<b>"
        page = self.load().page()
        self.assertNotIn("<script>alert", page)
        self.assertIn("<title>&lt;b&gt;</title>", page)
        data = re.search(r'id="deck">(.*?)</script>', page, re.S)[1]
        self.assertEqual(json.loads(data)["frames"][0]["elements"][0]["text"], nasty)

    def test_page_has_no_placeholders_left_or_remote_addresses(self):
        page = self.load().page()
        self.assertIsNone(re.search(r"__[A-Z]+__", page))
        self.assertEqual(set(re.findall(r"https?://[^\s\"'<)]+", page)), {"http://www.w3.org/2000/svg"})

    def test_images_are_embedded(self):
        (self.dir / "a.svg").write_bytes(b"<svg/>")
        self.deck["world"]["background"] = "a.svg"
        self.assertIn(base64.b64encode(b"<svg/>").decode(), self.load().page())

    def test_image_paths(self):
        for src, text in (("no.png", "does not exist"), ("https://x.test/a.png", "not a local file"),
                          ("../a.png", "outside the deck's folder"), ("a.txt", "use .svg")):
            with self.subTest(src):
                self.deck["world"]["background"] = src
                self.fails(text)

    def test_mistakes_in_elements(self):
        for change, text in (({"colour": "red"}, 'unknown key "colour"'), ({"type": "video"}, '"type" must be one of'),
                             ({"x": 1200}, "outside the frame"), ({"goto": "three"}, "not a frame"),
                             ({"text": ""}, 'needs "text"'), ({"enter": "zoom"}, '"enter" is "zoom"')):
            with self.subTest(change):
                self.deck = copy.deepcopy(GOOD)
                self.deck["frames"][0]["elements"][0].update(change)
                self.fails(text)

    def test_mistakes_in_frames(self):
        for change, text in (({"id": "two"}, "same id"), ({"id": "Big One"}, "lowercase"), ({"x": 6000}, "does not fit"),
                             ({"w": "wide"}, "must be a number"), ({"title": ""}, 'needs a "title"')):
            with self.subTest(change):
                self.deck = copy.deepcopy(GOOD)
                self.deck["frames"][0].update(change)
                self.fails(text)

    def test_path_must_name_real_frames(self):
        self.deck["path"] = ["one", "nope"]
        self.fails('"nope" is not a frame id')

    def test_overlap_and_shallow_dive_warn(self):
        self.deck["frames"][1]["x"] = 900
        self.warns("overlap")
        self.deck["frames"][1].update(x=200, y=200, w=800)
        self.warns("not small enough")

    def test_close_pictures_and_titles_that_step_aside(self):
        (self.dir / "a.png").write_bytes(b"png")
        f = self.deck["frames"][0]
        f.update(close="a.png", hideTitle="away")
        d = self.load()
        self.assertEqual(d.errors, [])
        self.assertIn("a.png", d.assets)
        f.update(close="gone.png", hideTitle="sometimes")
        self.fails("gone.png")
        self.fails("hideTitle")

    def test_unreadable_colours_warn(self):
        self.deck["theme"] = {"preset": "paper", "ink": "#dddddd"}
        self.warns("hard to read")

    def test_card_style(self):
        self.deck["theme"] = {"cards": "outlined"}
        self.assertIn('<body class="outlined">', self.load().page())
        self.deck["theme"] = {"cards": "glass"}
        self.fails('"cards" is "glass"')

    def test_broken_file_writes_nothing(self):
        p = self.dir / "deck.json"
        p.write_text("{", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.main([str(p)]), 1)
        self.assertFalse((self.dir / "deck.html").exists())


MAP = {"title": "Test", "world": {"w": 6400, "h": 3600},
       "plots": [{"id": "one", "x": 100, "y": 100, "w": 1600, "point": "First"},
                 {"id": "two", "x": 3000, "y": 100, "w": 1600, "point": "Second"}]}
SVG = b"<svg xmlns='http://www.w3.org/2000/svg'/>"


class AssembleTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "deck"
        self.map = copy.deepcopy(MAP)
        self.write("map.json", self.map)
        self.write("stops/one/stop.json", {"title": "One", "elements": [
            {"type": "image", "x": 90, "y": 300, "w": 600, "src": "a.svg", "alt": "A"}]})
        self.write("stops/two/stop.json", {"title": "Two \u2192 \u0939", "notes": "Say hi"})
        (self.dir / "stops/one/a.svg").write_bytes(SVG)

    def write(self, name, data):
        p = self.dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = assemble.main([str(self.dir), *args])
        return code, out.getvalue()

    def fails(self, *texts):
        before = sorted(p for p in self.dir.rglob("*"))
        code, out = self.run_main()
        self.assertEqual(code, 1, out)
        for text in texts:
            self.assertIn(text, out)
        self.assertEqual(before, sorted(p for p in self.dir.rglob("*")), "a failed build must write nothing")

    def test_joins_pieces_and_matches_the_plain_builder(self):
        code, out = self.run_main()
        self.assertEqual(code, 0, out)
        d = json.loads((self.dir / "deck.json").read_text(encoding="utf-8"))
        self.assertEqual([(f["id"], f["x"]) for f in d["frames"]], [("one", 100), ("two", 3000)])
        self.assertEqual(d["frames"][0]["elements"][0]["src"], "stops/one/a.svg")
        self.assertNotIn("point", json.dumps(d))
        html = (self.dir / "deck.html").read_text(encoding="utf-8")
        self.assertIn(base64.b64encode(SVG).decode(), html)
        self.assertEqual(build.Deck(self.dir / "deck.json").page(), html)

    def test_map_file_and_output_can_be_named(self):
        out = self.dir.parent / "talk.html"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(assemble.main([str(self.dir / "map.json"), "-o", str(out)]), 0)
        self.assertTrue(out.is_file())

    def test_check_writes_nothing(self):
        self.assertEqual(self.run_main("--check")[0], 0)
        self.assertFalse((self.dir / "deck.json").exists() or (self.dir / "deck.html").exists())

    def test_missing_stop(self):
        (self.dir / "stops/two/stop.json").unlink()
        self.fails("stops/two/stop.json: is missing")
        code, out = self.run_main("--allow-missing")
        self.assertEqual(code, 0, out)
        d = json.loads((self.dir / "deck.json").read_text(encoding="utf-8"))
        self.assertEqual(d["frames"][1]["title"], "Second")

    def test_stop_without_a_plot(self):
        self.write("stops/three/stop.json", {"title": "Three"})
        self.fails('stops/three: map.json has no plot "three"')

    def test_loose_files_in_stops_are_ignored(self):
        self.write("stops/notes.txt", "hello")
        self.assertEqual(self.run_main("--check")[0], 0)

    def test_a_stop_cannot_place_itself(self):
        for k in ("id", "x", "y", "w"):
            with self.subTest(k):
                self.write("stops/two/stop.json", {"title": "Two", k: 5})
                self.fails(f'stops/two/stop.json: unknown key "{k}"; the map owns')

    def test_pictures_stay_in_the_stop(self):
        (self.dir / "world.svg").write_bytes(SVG)
        for src in ("../two/a.svg", "../../world.svg", "/a.svg", "C:/a.svg", "C:a.svg", "b\\a.svg", "https://x.test/a.svg", "", 5, None):
            with self.subTest(src):
                self.write("stops/one/stop.json", {"title": "One", "elements": [
                    {"type": "image", "x": 90, "y": 300, "w": 600, "src": src, "alt": "A"}]})
                self.fails("stops/one/stop.json, element 1")

    def test_mistakes_in_the_map(self):
        for change, text in (({"id": "../x"}, '"id" must be'), ({"id": "one"}, "same id"), ({"id": 4}, '"id" must be'),
                             ({"colour": 1}, 'unknown key "colour"'), ({"point": ""}, 'needs a "point"'),
                             ({"x": 6000}, 'map.json plot "two": does not fit'), ({"w": "wide"}, 'map.json plot "two": "w" must')):
            with self.subTest(change):
                m = copy.deepcopy(MAP)
                m["plots"][1].update(change)
                self.write("map.json", m)
                self.fails(text)
        for data, text in (("{", "cannot read"), ("[]", "JSON object"), ({**MAP, "plots": []}, '"plots" list'),
                           ({**MAP, "plots": ["a"]}, "plot 1: must be"), ({**MAP, "frames": []}, 'unknown key "frames"'),
                           ({**MAP, "world": 3}, "wrong kind"), ({**MAP, "theme": ["ab", 1]}, "wrong kind")):
            with self.subTest(text):
                self.write("map.json", data)
                self.fails(text)

    def test_mistakes_in_a_stop_name_its_file(self):
        for data, text in (("{", "cannot read"), ({}, 'needs a "title"'), ({"title": "T", "elements": 3}, "must be a list"),
                           ({"title": "T", "elements": [3]}, "element 1: must be"),
                           ({"title": "T", "elements": [{"type": "video", "x": 1, "y": 1, "w": 9}]}, ', element 1: "type" must')):
            with self.subTest(text):
                self.write("stops/two/stop.json", data)
                self.fails("stops/two/stop.json", text)

    def test_plain_deck_is_built_and_left_alone(self):
        (self.dir / "map.json").unlink()
        self.write("deck.json", GOOD)
        before = (self.dir / "deck.json").read_bytes()
        self.assertEqual(self.run_main()[0], 0)
        self.assertEqual((self.dir / "deck.json").read_bytes(), before)
        self.assertTrue((self.dir / "deck.html").is_file())

    def test_empty_folder(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(assemble.main([str(self.dir / "stops")]), 1)
        self.assertIn("no map.json or deck.json", out.getvalue())

    def test_examples_are_clean_and_up_to_date(self):
        for m in sorted((ROOT / "docs" / "examples").glob("*/map.json")):
            with self.subTest(m.parent.name):
                d = assemble.Assembled(m.parent)
                self.assertEqual((d.errors, d.warnings), ([], []))
                self.assertTrue(d.page().encode("utf-8") == (m.parent / "deck.html").read_bytes(), "run assemble.py on this example")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Slop check: scan a built website folder for the usual AI-generated tells.

usage: python slop.py PROJECT_DIR [--json] [--rules FILE]
Scans dist/ (or build/, out/) if it holds HTML, else the source tree. Rules live in
slop_rules.json next to this file. Exit 1 if any fail-severity finding, else 0.
"""
import argparse
import colorsys
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD_DIRS = ("dist", "build", "out")
CODE_EXT = {".html", ".htm", ".css", ".scss", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}
STYLE_EXT = {".html", ".htm", ".css", ".scss", ".vue", ".svelte", ".jsx", ".tsx"}

NAMED = {
    "purple": "#800080", "violet": "#ee82ee", "indigo": "#4b0082", "blueviolet": "#8a2be2",
    "darkviolet": "#9400d3", "mediumpurple": "#9370db", "rebeccapurple": "#663399",
    "slateblue": "#6a5acd", "mediumslateblue": "#7b68ee", "darkorchid": "#9932cc",
    "mediumorchid": "#ba55d3", "blue": "#0000ff", "royalblue": "#4169e1", "dodgerblue": "#1e90ff",
    "navy": "#000080", "mediumblue": "#0000cd", "darkblue": "#00008b", "deepskyblue": "#00bfff",
    "cornflowerblue": "#6495ed", "steelblue": "#4682b4", "skyblue": "#87ceeb",
}
TW_PURPLE = r"(?:purple|violet|indigo|fuchsia)"
TW_BLUE = r"(?:blue|sky|cyan)"

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆✅❌✨]")
HEX = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b")
FUNC = re.compile(r"\b(rgba?|hsla?)\(([^)]*)\)", re.I)
WORD = re.compile(r"\b([a-z]+)\b", re.I)


def load_rules(path=None):
    with open(path or HERE / "slop_rules.json", encoding="utf-8") as f:
        return json.load(f)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def snippet(s, n=110):
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 3] + "..."


def hue_sat(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360.0, s


def _num(tok, scale=1.0):
    tok = tok.strip()
    if tok.endswith("%"):
        return float(tok[:-1]) / 100.0 * scale
    return float(tok)


def parse_colors(body):
    """Return [(hue, sat)] for each colour found in a gradient body."""
    out = []
    for m in HEX.finditer(body):
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h[:3])
        out.append(hue_sat((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))))
    for m in FUNC.finditer(body):
        kind = m.group(1).lower()
        parts = [p for p in re.split(r"[\s,/]+", m.group(2).strip()) if p]
        try:
            if kind.startswith("rgb") and len(parts) >= 3:
                out.append(hue_sat(tuple(_num(p, 255) for p in parts[:3])))
            elif kind.startswith("hsl") and len(parts) >= 3:
                hh = float(parts[0].replace("deg", ""))
                ss = _num(parts[1])
                ll = _num(parts[2])
                r, g, b = colorsys.hls_to_rgb((hh % 360) / 360.0, ll, ss)
                out.append(hue_sat((r * 255, g * 255, b * 255)))
        except ValueError:
            pass
    stripped = HEX.sub(" ", FUNC.sub(" ", body))
    for m in WORD.finditer(stripped):
        n = m.group(1).lower()
        if n in NAMED:
            h = NAMED[n]
            out.append(hue_sat((int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))))
    return out


def balanced(text, start):
    """text[start] is '('; return index after the matching ')' (or len)."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i + 1
    return len(text)


def in_range(h, rng):
    return rng[0] <= h <= rng[1]


class Scanner:
    def __init__(self, rules):
        self.r = rules
        self.findings = []
        self.blur = []
        self.centered = []
        self.left = 0
        self.families = {}
        self.font_decls = 0
        self.files = 0

    def add(self, sev, rule, file, line, msg, text=""):
        self.findings.append({"severity": sev, "rule": rule, "file": file, "line": line,
                              "message": msg, "text": snippet(text)})

    def scan_file(self, path, rel):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return
        self.files += 1
        ext = path.suffix.lower()
        lines = text.split("\n")
        for i, ln in enumerate(lines, 1):
            if len(ln) > 5000 and ext in (".js", ".css"):
                ln = ln[:5000]
            for rule in self.r.get("phrases", []):
                if re.search(rule["pattern"], ln, re.I):
                    self.add(rule.get("severity", "warn"), "copy", rel, i, rule.get("why", "banned phrase"), ln)
            if ext in CODE_EXT:
                for rule in self.r.get("placeholder_images", []):
                    if re.search(rule["pattern"], ln, re.I):
                        self.add(rule.get("severity", "warn"), "placeholder-image", rel, i, rule.get("why", ""), ln)
        if ext in STYLE_EXT or ext == ".md":
            self.emoji_bullets(text, rel, ext)
        if ext in STYLE_EXT:
            self.gradients(text, rel)
            self.fonts(text, rel)
            for m in re.finditer(r"backdrop-filter\s*:[^;}]*blur|backdrop-blur", text, re.I):
                self.blur.append((rel, line_of(text, m.start())))
            for m in re.finditer(r"text-align\s*:\s*center|(?<![\w-])text-center\b", text, re.I):
                self.centered.append((rel, line_of(text, m.start())))
            self.left += len(re.findall(r"text-align\s*:\s*(?:left|start|justify)|(?<![\w-])text-(?:left|start)\b", text, re.I))

    def emoji_bullets(self, text, rel, ext):
        sev = self.r.get("emoji_bullets", {}).get("severity", "warn")
        pats = [r"<li[^>]*>\s*(?:<[^>]+>\s*)*(%s)" % EMOJI.pattern,
                r"list-style(?:-type)?\s*:\s*[\"'](%s)" % EMOJI.pattern]
        if ext == ".md":
            pats = [r"^[ \t]*[-*+][ \t]+(%s)" % EMOJI.pattern]
        for p in pats:
            for m in re.finditer(p, text, re.I | re.M):
                ln = line_of(text, m.start())
                self.add(sev, "emoji-bullet", rel, ln, "emoji used as a list bullet", text.split("\n")[ln - 1])

    def gradients(self, text, rel):
        g = self.r.get("gradient", {})
        sev = g.get("severity", "fail")
        prng, brng = g.get("purple_hue", [250, 295]), g.get("blue_hue", [195, 245])
        minsat = g.get("min_saturation", 0.25)
        for m in re.finditer(r"(?:repeating-)?(?:linear|radial|conic)-gradient\s*\(", text, re.I):
            end = balanced(text, m.end() - 1)
            body = text[m.end(): end]
            cols = [(h, s) for h, s in parse_colors(body) if s >= minsat]
            if any(in_range(h, prng) for h, _ in cols) and any(in_range(h, brng) for h, _ in cols):
                ln = line_of(text, m.start())
                self.add(sev, "gradient", rel, ln, "purple-to-blue gradient", text[m.start():end])
        for m in re.finditer(r"(?:bg-gradient-to-\w+|bg-linear-\w+)[^\"'`\n]*", text):
            s = m.group(0)
            if re.search(r"\bfrom-%s-\d+" % TW_PURPLE, s) and re.search(r"\b(?:to|via)-%s-\d+" % TW_BLUE, s) or \
               re.search(r"\bfrom-%s-\d+" % TW_BLUE, s) and re.search(r"\b(?:to|via)-%s-\d+" % TW_PURPLE, s):
                self.add(sev, "gradient", rel, line_of(text, m.start()), "purple-to-blue gradient (utility classes)", s)

    GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif",
               "ui-serif", "ui-monospace", "ui-rounded", "inherit", "initial", "unset", "revert",
               "-apple-system", "blinkmacsystemfont", "segoe ui", "emoji", "math", "fangsong"}

    def fonts(self, text, rel):
        for m in re.finditer(r"font-family\s*:\s*([^;}{]+)", text, re.I):
            val = m.group(1)
            if "var(" in val:
                continue
            self.font_decls += 1
            for fam in val.split(","):
                fam = fam.strip().strip("\"'").strip().lower()
                fam = re.sub(r"\s*!important$", "", fam)
                if fam and fam not in self.GENERIC:
                    self.families.setdefault(fam, (rel, line_of(text, m.start())))
        for m in re.finditer(r"fonts\.googleapis\.com/css2?\?([^\"'>\s)]+)", text):
            for fam in re.findall(r"family=([^:&;]+)", m.group(1)):
                fam = fam.replace("+", " ").lower()
                self.families.setdefault(fam, (rel, line_of(text, m.start())))

    def finish(self):
        f = self.r.get("fonts", {})
        sev = f.get("severity", "warn")
        fams = self.families
        if len(fams) > f.get("max_families", 3):
            rel, ln = next(iter(fams.values()))
            self.add(sev, "fonts", rel, ln, "%d font families (%s); max %d" % (
                len(fams), ", ".join(sorted(fams)), f.get("max_families", 3)))
        elif self.font_decls and (not fams or set(fams) <= set(f.get("single_generic", []))) and len(fams) <= 1:
            rel, ln = next(iter(fams.values()), ("", 0))
            what = ", ".join(fams) if fams else "only generic fallbacks"
            self.add(sev, "fonts", rel, ln, "a single stock typeface for everything (%s): pick a deliberate pairing" % what)
        c = self.r.get("center_all", {})
        n = len(self.centered)
        if n >= c.get("min_centered_blocks", 4) and n / float(n + self.left) >= c.get("ratio", 0.8):
            rel, ln = self.centered[0]
            self.add(c.get("severity", "warn"), "center-all", rel, ln,
                     "text-align:center used %d times vs %d left-aligned: everything is centred" % (n, self.left))
        b = self.r.get("backdrop_blur", {})
        if len(self.blur) > b.get("max", 5):
            rel, ln = self.blur[0]
            self.add(b.get("severity", "warn"), "glassmorphism", rel, ln,
                     "backdrop blur used %d times (max %d)" % (len(self.blur), b.get("max", 5)))


def pick_root(project, rules):
    project = Path(project)
    for d in BUILD_DIRS:
        p = project / d
        if p.is_dir() and any(p.rglob("*.html")):
            return p
    return project


def scan(project, rules=None):
    rules = rules or load_rules()
    project = Path(project)
    root = pick_root(project, rules)
    exts = {e.lower() for e in rules.get("scan_ext", [])}
    skip = set(rules.get("skip_dirs", [])) | (set(BUILD_DIRS) if root == project else set())
    sc = Scanner(rules)
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in exts:
            continue
        parts = path.relative_to(root).parts[:-1]
        if any(p in skip for p in parts) or path.name.endswith(".min.js") or path.name.endswith(".min.css"):
            continue
        sc.scan_file(path, path.relative_to(root).as_posix())
    sc.finish()
    fails = sum(1 for f in sc.findings if f["severity"] == "fail")
    warns = sum(1 for f in sc.findings if f["severity"] == "warn")
    return {"root": str(root), "files_scanned": sc.files, "fail": fails, "warn": warns,
            "ok": fails == 0, "findings": sc.findings}


def report(res):
    lines = ["Slop check: %s (%d files)" % (res["root"], res["files_scanned"])]
    for sev in ("fail", "warn"):
        for f in [x for x in res["findings"] if x["severity"] == sev]:
            lines.append("  %-4s %s:%s [%s] %s" % (sev.upper(), f["file"], f["line"], f["rule"], f["message"]))
            if f["text"]:
                lines.append("         > " + f["text"])
    lines.append("%s: %d fail, %d warn" % ("PASS" if res["ok"] else "FAIL", res["fail"], res["warn"]))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--rules")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not Path(a.project).is_dir():
        print("not a folder: %s" % a.project, file=sys.stderr)
        return 2
    res = scan(a.project, load_rules(a.rules))
    print(json.dumps(res, indent=2) if a.json else report(res))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

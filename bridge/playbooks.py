"""Playbooks: one bundle per kind of project (plan, gates, taste, quality bar).

CLI: python bridge/playbooks.py list|show KIND|detect "text"|gates KIND PROJECT [phase|final]
"""
import json
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WS_DIR = ROOT / "playbooks"
GATE_TIMEOUT = 300


def list_kinds():
    if not WS_DIR.is_dir():
        return []
    return sorted(p.parent.name for p in WS_DIR.glob("*/playbook.json"))


def load(kind):
    path = WS_DIR / kind / "playbook.json"
    if not path.is_file():
        raise KeyError("unknown playbook: %s" % kind)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data["dir"] = str(path.parent)
    return data


NAMED_TOOLS = {"unity", "unreal", "godot", "roblox", "blender"}


def detect(text):
    """Score each kind: each distinct match_word found in text adds 1 point
    (multi-word phrases add their word count). Whole-word, case-insensitive.
    Returns [(kind, score)] with score > 0, best first (ties by kind name)."""
    low = (text or "").lower()
    out = []
    for kind in list_kinds():
        score = 0
        for w in load(kind).get("match_words", []):
            w = w.lower().strip()
            if w and re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(w), low):
                score += len(w.split())
        tool = kind.rsplit("-", 1)[-1]
        if tool in NAMED_TOOLS and re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % tool, low):
            score += 10  # the user named the tool: that beats words any game could share
        if score:
            out.append((kind, score))
    return sorted(out, key=lambda t: (-t[1], t[0]))


def gates(kind, when=None):
    """Gates of a kind. when=None: all; 'phase': phase gates; 'final': every gate
    (final run includes the per-phase ones)."""
    gs = load(kind).get("gates", [])
    if when == "phase":
        return [g for g in gs if g.get("when", "phase") == "phase"]
    return list(gs)


def run_gate(kind, gate, project, studio=None, timeout=GATE_TIMEOUT):
    """Run one gate from the project folder. Returns {name, ok, exit, out_tail, skipped?}.
    ok is None when skipped (manual gate or missing tool)."""
    if isinstance(gate, str):
        gate = next((g for g in load(kind).get("gates", []) if g["name"] == gate), None)
        if gate is None:
            raise KeyError("unknown gate")
    name = gate["name"]
    res = {"name": name, "ok": None, "exit": None, "out_tail": "", "skipped": True,
           "required": bool(gate.get("required", True))}
    cmd = gate.get("command")
    if not cmd:
        res["out_tail"] = "manual gate: " + gate.get("how", "run by the tester")
        return res
    need = gate.get("needs")
    if need and not shutil.which(need):
        res["out_tail"] = "skipped: tool not found: %s" % need
        return res
    project = Path(project).resolve()  # gates run from the project folder, so a relative path would break
    studio = str(Path(studio) if studio else ROOT)
    cmd = cmd.replace("{project}", str(project)).replace("{studio}", studio)
    # make "python" resolve to the running interpreter
    if cmd.startswith("python "):
        cmd = '"%s" %s' % (sys.executable, cmd[7:])
    res["skipped"] = False
    try:
        p = subprocess.run(cmd, shell=True, cwd=str(project), capture_output=True,
                           text=True, errors="replace", timeout=timeout)
        res["exit"] = p.returncode
        res["ok"] = p.returncode == 0
        res["out_tail"] = ((p.stdout or "") + (p.stderr or ""))[-1500:]
    except subprocess.TimeoutExpired:
        res["exit"], res["ok"] = None, False
        res["out_tail"] = "timeout after %ss" % timeout
    return res


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    cmd = a[0]
    if cmd == "list":
        for k in list_kinds():
            w = load(k)
            print("%-14s %s" % (k, w.get("description", "")))
    elif cmd == "show" and len(a) > 1:
        print(json.dumps(load(a[1]), indent=2))
    elif cmd == "detect" and len(a) > 1:
        r = detect(" ".join(a[1:]))
        for k, s in r:
            print("%-14s %d" % (k, s))
        if not r:
            print("no match")
    elif cmd == "gates" and len(a) > 2:
        when = a[3] if len(a) > 3 else "final"
        bad = 0
        for g in gates(a[1], when):
            r = run_gate(a[1], g, a[2])
            state = "SKIP" if r["skipped"] else ("PASS" if r["ok"] else "FAIL")
            print("[%s] %s%s" % (state, r["name"], "" if r["required"] else " (optional)"))
            if r["out_tail"].strip():
                print("    " + r["out_tail"].strip().replace("\n", "\n    ")[-600:])
            if state == "FAIL" and r["required"]:
                bad += 1
        return 1 if bad else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

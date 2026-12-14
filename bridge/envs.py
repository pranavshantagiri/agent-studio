"""Connector environments: presets of MCP servers per kind of work.

CLI: python bridge/envs.py list|show NAME|check NAME|write NAME OUT
"""
import json
import os
import shutil
import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_DIR = ROOT / "environments"
BRIDGE_SCRIPT = Path(__file__).resolve().parent / "studio_bridge.py"


def list_envs():
    if not ENV_DIR.is_dir():
        return []
    return sorted(p.parent.name for p in ENV_DIR.glob("*/environment.json"))


def load(name):
    path = ENV_DIR / name / "environment.json"
    if not path.is_file():
        raise KeyError("unknown environment: %s" % name)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _expand(s):
    return os.path.expandvars(os.path.expanduser(s)) if isinstance(s, str) else s


def _port_open(port, timeout=0.5):
    try:
        with socket.create_connection(("127.0.0.1", int(port)), timeout=timeout):
            return True
    except (OSError, ValueError):
        return False


def check_requirement(req):
    kind, value = req.get("check"), str(req.get("value", ""))
    if kind == "command":
        found = shutil.which(value)
        ok, detail = bool(found), found or "not found on PATH"
    elif kind == "path":
        p = _expand(value)
        ok, detail = os.path.exists(p), p
    elif kind == "port":
        ok = _port_open(value)
        detail = "127.0.0.1:%s %s" % (value, "open" if ok else "closed")
    else:
        ok, detail = False, "unknown check type: %s" % kind
    return {"what": req.get("what", value), "ok": ok, "detail": detail,
            "install_hint": req.get("install_hint", "")}


def check(name):
    return [check_requirement(r) for r in load(name).get("requires", [])]


def mcp_config(name):
    servers = {}
    for sname, spec in load(name).get("mcpServers", {}).items():
        if spec.get("disabled"):
            continue
        s = {k: v for k, v in spec.items() if k != "disabled"}
        if "command" in s:
            s["command"] = _expand(s["command"])
        if "args" in s:
            s["args"] = [_expand(a) for a in s["args"]]
        servers[sname] = s
    servers["studio-bridge"] = {"command": sys.executable, "args": [str(BRIDGE_SCRIPT)]}
    return {"mcpServers": servers}


def materialize(name, out_path):
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(mcp_config(name), indent=2) + "\n", encoding="utf-8")
    return out


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd, args = argv[0], argv[1:]
    try:
        if cmd == "list":
            for n in list_envs():
                print("%-15s %s" % (n, load(n).get("description", "")))
        elif cmd == "show" and args:
            print(json.dumps(load(args[0]), indent=2))
        elif cmd == "check" and args:
            bad = 0
            for r in check(args[0]):
                print("%s %s: %s" % ("OK " if r["ok"] else "FAIL", r["what"], r["detail"]))
                if not r["ok"]:
                    bad += 1
                    print("     fix: %s" % r["install_hint"])
            return 1 if bad else 0
        elif cmd == "write" and len(args) >= 2:
            print(materialize(args[0], args[1]))
        else:
            print(__doc__)
            return 2
    except KeyError as e:
        print(e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

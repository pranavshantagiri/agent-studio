"""Studio doctor: read-only environment checks. Never sends a prompt to claude.

Usage: python bridge/doctor.py [--env NAME]
Exit code 0 if no check failed.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OK, BAD, WARN = "ok", "fail", "warn"
SYMBOL = {OK: "✓", BAD: "✗", WARN: "!"}


def run(cmd, timeout=8):
    """Run a safe read-only command; return (rc, text) or (None, error)."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return None, str(e)


def r(name, status, detail="", fix=""):
    return {"name": name, "status": status, "detail": detail, "fix": fix}


def _config():
    try:
        return json.loads((ROOT / "studio.config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def check_python():
    v = sys.version_info
    ok = v >= (3, 9)
    return r("python", OK if ok else BAD, "%d.%d.%d" % v[:3], "" if ok else "Install Python 3.9+.")


def check_cmd(name, label, optional=False, hint=""):
    path = shutil.which(name)
    if not path:
        return r(label, WARN if optional else BAD, "not found", hint)
    rc, out = run([path, "--version"])
    return r(label, OK, (out.splitlines()[0] if out else path))


def check_gh():
    if not shutil.which("gh"):
        return [r("gh", WARN, "not found", "Install GitHub CLI: winget install GitHub.cli")]
    res = [check_cmd("gh", "gh")]
    rc, out = run(["gh", "auth", "status"])
    if rc == 0:
        acct = ""
        for line in out.splitlines():
            if "Logged in to" in line:
                acct = line.strip().lstrip("✓ ").strip()
                break
        active = "Active account: true" in out
        res.append(r("gh account", OK, acct or "logged in" + (" (active)" if active else "")))
    else:
        res.append(r("gh account", WARN, "not logged in", "Run: gh auth login"))
    return res


def check_claude():
    cfg = _config().get("claude", "claude")
    path = shutil.which(cfg) or shutil.which("claude")
    if not path:
        return [r("claude", BAD, "not on PATH", "Install Claude Code: https://claude.com/claude-code")]
    res = [check_cmd(path, "claude")]
    rc, out = run([path, "auth", "status"], timeout=15)
    if rc is None:
        res.append(r("claude sign-in", WARN, "can't check: " + out[:80], "Run: claude auth login"))
    elif rc == 0:
        try:
            j = json.loads(out)
            if j.get("loggedIn") is False:
                res.append(r("claude sign-in", BAD, "not signed in", "Run: claude auth login"))
            else:
                m = j.get("authMethod", "?")
                res.append(r("claude sign-in", WARN if m == "api_key" else OK, "signed in via " + str(m),
                             "Auth method is an API key (billed per token); use `claude auth login` for a subscription." if m == "api_key" else ""))
        except ValueError:
            res.append(r("claude sign-in", OK, " ".join(out.split())[:100] or "signed in"))
    else:
        res.append(r("claude sign-in", BAD, " ".join(out.split())[:100] or "not signed in", "Run: claude auth login"))
    return res


def check_api_key():
    if os.environ.get("ANTHROPIC_API_KEY"):
        return r("ANTHROPIC_API_KEY", WARN, "set (value hidden)",
                 "It overrides subscription login and bills the API. Remove it to use your subscription.")
    return r("ANTHROPIC_API_KEY", OK, "not set")


def check_cdesk():
    res = []
    d = _config().get("cdeskd")
    if not d:
        return [r("cdeskd", WARN, "no 'cdeskd' in studio.config.json", "Optional: set the path to cdeskd.exe.")]
    exe = Path(d)
    repo = exe.parent.parent.parent if exe.parent.name in ("debug", "release") else exe.parent
    res.append(r("CDESK repo", OK if repo.is_dir() else WARN, str(repo),
                 "" if repo.is_dir() else "Optional: clone CDESK or fix 'cdeskd' in studio.config.json."))
    res.append(r("cdeskd.exe", OK if exe.is_file() else WARN, str(exe),
                 "" if exe.is_file() else "Run: .\\install.ps1 -BuildCdesk (needs cargo)."))
    return res


def check_hooks():
    p = ROOT / ".claude" / "settings.json"
    try:
        hooks = json.loads(p.read_text(encoding="utf-8")).get("hooks")
    except (OSError, ValueError):
        return r("studio hooks", BAD, "cannot read .claude/settings.json", "Restore .claude/settings.json from git.")
    if hooks and "hook.py" in json.dumps(hooks):
        return r("studio hooks", OK, "registered in .claude/settings.json")
    return r("studio hooks", BAD, "no hook.py hook registered", "Restore hooks in .claude/settings.json (see docs/CONTROL.md).")


def check_mcp_json():
    try:
        s = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8")).get("mcpServers", {})
    except (OSError, ValueError):
        s = {}
    if "studio-bridge" in s:
        return r("studio-bridge in .mcp.json", OK)
    return r("studio-bridge in .mcp.json", BAD, "missing", "Add studio-bridge to .mcp.json.")


def check_runtime():
    d = ROOT / ".runtime"
    try:
        d.mkdir(exist_ok=True)
        t = d / ".doctor_probe"
        t.write_text("x")
        t.unlink()
        return r(".runtime writable", OK, str(d))
    except OSError as e:
        return r(".runtime writable", BAD, str(e), "Fix folder permissions on .runtime.")


def check_env(name):
    try:
        reqs = envs.check(name)
    except KeyError as e:
        return [r("env " + name, BAD, str(e), "Run: python bridge/envs.py list")]
    return [r("env %s: %s" % (name, q["what"]), OK if q["ok"] else WARN, q["detail"], q["install_hint"]) for q in reqs]


def run_checks(env=None):
    res = [check_python(), check_cmd("git", "git", hint="Install Git for Windows.")]
    res += check_gh()
    res.append(check_cmd("node", "node", hint="Install Node.js 20+: https://nodejs.org"))
    res.append(check_cmd("npx", "npx", hint="Comes with Node.js."))
    res.append(check_cmd("uv", "uv", optional=True, hint="Optional (Blender/Unity MCP): https://docs.astral.sh/uv/"))
    res.append(check_cmd("uvx", "uvx", optional=True, hint="Comes with uv."))
    res += check_claude()
    res.append(check_api_key())
    res += check_cdesk()
    res += [check_hooks(), check_mcp_json(), check_runtime()]
    if env:
        res += check_env(env)
    return res


def main(argv):
    env = argv[argv.index("--env") + 1] if "--env" in argv and argv.index("--env") + 1 < len(argv) else None
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    results = run_checks(env)
    for x in results:
        line = "%s %-28s %s" % (SYMBOL[x["status"]], x["name"], x["detail"])
        print(line.rstrip())
        if x["status"] != OK and x["fix"]:
            print("    fix: " + x["fix"])
    fails = sum(1 for x in results if x["status"] == BAD)
    warns = sum(1 for x in results if x["status"] == WARN)
    print("\n%d failed, %d warnings" % (fails, warns))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

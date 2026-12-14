"""CLI providers for trusted Git checkouts that do not supply their own relay.

The Studio caller owns the checkout lock, records status and handles user orders.
Only a provider's terminal error can trigger a single transfer to its peer.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys

_OTHER = {"codex": "claude", "claude": "codex"}
_LIMIT = re.compile(
    r"\b(?:context_length_exceeded|context_window_exceeded|context window exhausted|"
    r"usage[_ ]limit[_ ]reached|insufficient_quota|quota_exceeded|"
    r"you(?:['’]ve| have)? (?:hit|reached|exceeded) (?:your |the )?"
    r"(?:claude |codex |weekly |daily |session )?(?:usage |rate )?limit|"
    r"(?:usage|session|weekly|daily) limit (?:reached|exceeded)|"
    r"exceeded your current quota|out of (?:usage )?credits)\b", re.I)
_WINDOWS = os.name == "nt"


def _command(provider, review):
    name = provider + (".exe" if _WINDOWS else "")
    exe = shutil.which(os.getenv("STUDIO_CODEX_EXE", name) if provider == "codex" else name)
    if not exe:
        raise FileNotFoundError(f"Install {name} and sign in before starting a worker.")
    if provider == "codex":
        return [exe, "exec", "--ephemeral", "--json", "--sandbox",
                "read-only" if review else "workspace-write", "-"]
    return [exe, "-p", "--output-format", "json", "--no-session-persistence",
            "--strict-mcp-config", "--permission-mode", "dontAsk" if review else "acceptEdits",
            "--tools", "Read,Glob,Grep" if review else "Read,Glob,Grep,Edit,Write,Bash"]


def _classify(provider, event, code):
    kind = event.get("type")
    if code < 0:
        return "failed"
    if provider == "codex":
        if code == 0:
            return "completed" if kind == "turn.completed" else "failed"
        if kind not in ("turn.failed", "error"):
            return "failed"
        fields = [event.get("message")]
    else:
        if kind != "result":
            return "failed"
        subtype = event.get("subtype")
        if not event.get("is_error"):
            return "completed" if code == 0 and subtype == "success" else "failed"
        if subtype in ("error_max_budget_usd", "error_max_turns"):
            return "failed"
        fields = [event.get("result")]
        if isinstance(event.get("errors"), list):
            fields.extend(event["errors"])
    fields.append(event.get("error"))
    for field in fields:
        if isinstance(field, dict):
            field = f"{field.get('code')} {field.get('message')}"
        if isinstance(field, str) and _LIMIT.search(field):
            return "quota"
    return "failed"


def _parse(provider, data, code):
    last = {}
    runtime_failed = False
    for line in data.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            continue
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            continue
        last = event
        item = event.get("item")
        if (isinstance(item, dict) and item.get("type") == "command_execution"
                and item.get("status") == "failed" and
                re.search("runtime provisioning service is unavailable|registered Core launch requires an installed app", str(item.get("aggregated_output")))):
            runtime_failed = True
        if event["type"] == "item.completed" and isinstance(item, dict) and item.get("type") == "agent_message":
            print(item.get("text", ""), flush=True)
        elif event["type"] == "result":
            print(event.get("result", ""), flush=True)
        elif event["type"] in ("turn.failed", "error"):
            print(event.get("error") or event.get("message"), file=sys.stderr)
    if runtime_failed:
        print("Codex workspace unavailable. Check STUDIO_CODEX_EXE and resume.", file=sys.stderr)
        return "failed"
    return _classify(provider, last, code)


def _revision(cwd):
    return subprocess.check_output(
        ["git", "rev-parse", "--symbolic-full-name", "HEAD"], cwd=cwd
    ).strip(), subprocess.check_output(["git", "rev-parse", "--verify", "HEAD"], cwd=cwd).strip()


def _terminate(child):
    if child.poll() is not None:
        return
    if _WINDOWS:
        subprocess.run(["taskkill.exe", "/T", "/F", "/PID", str(child.pid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if child.poll() is None:
        child.kill()
    child.communicate()


def _attempt(cwd, provider, prompt, review, should_stop):
    # A new CLI owns its own session. Desktop IPC belongs to the parent only.
    env = {**os.environ, "STUDIO_RELAY": "1"}
    for key in ("CODEX_WINDOWS_REGISTERED_CORE", "CODEX_APP_RUNTIME_CLI_PATH",
                "CODEX_APP_TOOLS_PIPE_PATH", "CODEX_INTERNAL_ORIGINATOR_OVERRIDE",
                "CODEX_SESSION_ID", "CODEX_THREAD_ID", "CODEX_TOOL_CALL_ID"):
        env.pop(key, None)
    with subprocess.Popen(
        _command(provider, review), cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        start_new_session=not _WINDOWS, env=env,
    ) as child:
        data = prompt.encode("utf-8")
        try:
            while True:
                if should_stop():
                    return "stopped"
                try:
                    output, _ = child.communicate(data, timeout=0.25)
                    break
                except subprocess.TimeoutExpired:
                    data = None  # communicate resumes the original transmission
        finally:
            _terminate(child)
    return _parse(provider, output, child.returncode)


def run(cwd, provider, task, review, on_status, should_stop):
    """Return a terminal status. Never replay the task on an ambiguous failure."""
    if provider not in _OTHER:
        raise ValueError("Choose claude or codex.")
    prompt = (
        "Agent Studio assigned you one task in this checkout. Read any local working agreement "
        "and handoff. Preserve existing changes. Do not launch agent CLIs, commit, push, deploy "
        "or modify running previews.\n"
        + ("Review only. Do not edit files or run commands that write data.\n" if review else
           "Inspect git status and diffs before editing. Implement and verify only this task locally.\n")
        + "User task: " + task
    )
    for current in (provider, _OTHER[provider]):
        on_status(current, "running")
        try:
            if should_stop():
                status = "stopped"
            else:
                before = _revision(cwd)
                status = _attempt(cwd, current, prompt, review, should_stop)
                if should_stop():
                    status = "stopped"
                elif status == "quota" and before != _revision(cwd):
                    print("HEAD changed. Inspect the checkout before switching.", file=sys.stderr)
                    status = "failed"
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"{current} failed. {exc}", file=sys.stderr)
            status = "failed"
        on_status(current, status)
        if status != "quota":
            return status
        prompt = "Continue interrupted work. Verify the previous step before proceeding.\n" + prompt
    return "quota"

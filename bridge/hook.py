"""Claude Code hook: records every studio worker's activity and enforces the user's orders.

Registered for SubagentStart, PreToolUse and SubagentStop (see .claude/settings.json and
bridge/department-settings.json). Reads the hook JSON on stdin.

Who is calling:
  agent_id present          -> a subagent (inside the Director, or inside a department)
  STUDIO_DEPT env, no agent  -> a department lead session on the studio floor
  otherwise                  -> the Director (main session)

Orders (runtime.order): pause holds the tool call here, costing no tokens, until resumed;
stop and redirect block the call (exit 2) with a message the worker reads.
Any internal error lets the call through: the hook must never break a worker.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runtime as rt  # noqa: E402

EXEMPT = {"SubagentHandback"}  # the tool a subagent uses to deliver its final report
PAUSE_LIMIT = 55 * 60  # stay under the hook timeout (3600 s)
STOP_MSG = ("STUDIO CONTROL: STOP. The user stopped you from the studio control panel. Do not call any more tools. "
            "Reply now with STATUS: stopped, what you finished, and what is left undone.")
HOLD_MSG = ("STUDIO CONTROL: HOLD. The user is changing your task from the studio control panel, so tool "
            "calls are blocked for now. Make no more tool calls. Reply now with STATUS: awaiting new "
            "instructions, what you finished, and what is left. Your lead will send you the new instructions.")


def identify(data: dict) -> dict:
    dept = os.environ.get("STUDIO_DEPT") or None
    project = os.environ.get("STUDIO_PROJECT") or None
    if data.get("agent_id"):
        return {"id": rt.safe_id(data["agent_id"]), "kind": "subagent",
                "type": data.get("agent_type") or "general-purpose", "dept": dept,
                "parent": f"dept-{dept}" if dept else "director", "project": project}
    if dept:
        return {"id": f"dept-{dept}", "kind": "department", "type": "department", "dept": dept,
                "parent": "director", "project": project}
    return {"id": "director", "kind": "director", "type": "director", "dept": None,
            "parent": None, "project": project}


def load(who: dict, data: dict) -> dict:
    worker = rt.get_worker(who["id"])
    if worker is None or (who["kind"] != "subagent" and worker.get("state") in ("done", "stopped")):
        t = rt.now()
        worker = dict(who, task="", prompt="", state="running", started=t, last_ts=t,
                      last_action="", calls=0, seen=[], result="")
    worker["project"] = (worker.get("project") or who.get("project")
                         or rt.project_of(data.get("cwd")))
    return worker


def block(message: str) -> None:
    sys.stderr.buffer.write(message.encode("utf-8"))  # not the console code page
    sys.stderr.flush()
    sys.exit(2)


def on_start(data: dict) -> None:
    who = identify(data)
    worker = load(who, data)
    pending = None if worker.get("task") else rt.claim_pending(who["type"])  # resumed: keep its task
    if pending:
        worker["task"] = pending["description"]
        worker["prompt"] = pending["prompt"]
        worker["project"] = worker["project"] or rt.project_of(pending["prompt"])
    worker["state"] = "running"
    rt.save_worker(worker)
    rt.log_event(worker["id"], "start", worker["task"] or who["type"])


def on_pre_tool(data: dict) -> None:
    who = identify(data)
    worker = load(who, data)
    tool, args = data.get("tool_name", "?"), data.get("tool_input") or {}
    if tool in EXEMPT:  # a held or stopped worker must still be able to report back
        rt.log_event(worker["id"], "tool", tool)
        return

    mode, redirects = rt.standing(worker)
    if mode == "pause":
        worker["state"] = "paused"
        rt.save_worker(worker)
        why = rt.pause_reason(worker)
        rt.log_event(worker["id"], "paused", f"held {why}")
        deadline = time.time() + PAUSE_LIMIT
        while mode == "pause" and time.time() < deadline:
            time.sleep(1.5)
            mode, redirects = rt.standing(worker)
        if mode == "pause":
            block(f"STUDIO CONTROL: PAUSED {why}. Stop here and reply with STATUS: paused "
                  "and a summary of your progress.")
        worker["state"] = "running"
        rt.log_event(worker["id"], "resumed", "")
    if mode == "stop":
        worker["state"] = "stopping"
        rt.save_worker(worker)
        rt.log_event(worker["id"], "stop", "stopped by the user")
        block(STOP_MSG)
    if redirects:
        # Held (every call blocked) until the Director delivers the new instructions through a channel
        # the worker trusts (SendMessage / typed input) and acks them. Models rightly ignore
        # instructions that arrive inside tool results, so the hook only enforces the hold.
        if worker.get("state") != "redirected":
            rt.log_event(worker["id"], "redirect", "\n".join(r["message"] for r in redirects))
        worker["state"] = "redirected"
        rt.save_worker(worker)
        block(HOLD_MSG)

    if tool in ("Agent", "Task"):
        rt.add_pending(args.get("subagent_type") or "general-purpose",
                       args.get("description", ""), args.get("prompt", ""), worker["id"])
    action = rt.summarize(tool, args)
    worker.update(state="running", last_ts=rt.now(), last_action=action,
                  calls=worker.get("calls", 0) + 1)
    worker["project"] = worker["project"] or rt.project_of(*args.values())
    rt.save_worker(worker)
    rt.log_event(worker["id"], "tool", action)


def on_stop(data: dict) -> None:
    who = identify(data)
    worker = load(who, data)
    state = worker.get("state")
    worker["state"] = {"stopping": "stopped", "redirected": "redirected"}.get(state, "done")
    worker["result"] = str(data.get("last_assistant_message") or "")[:1500]
    worker["last_ts"] = rt.now()
    rt.save_worker(worker)
    rt.log_event(worker["id"], worker["state"], worker["result"][:300])
    track_spend(data, worker, force=True)


SHELLS = ("Bash", "PowerShell")
EXIT_LINE = re.compile(r"^Exit code (-?\d+)")


def receipt(data: dict, exit_code, output: str) -> None:
    """Proof that a shell command ran: command, exit code, tail of output."""
    who = identify(data)
    worker = load(who, data)
    cmd = " ".join(str((data.get("tool_input") or {}).get("command", "")).split())[:300]
    out = (output or "").strip()[-400:]
    entry = {"ts": rt.now(), "cmd": cmd, "exit": exit_code, "out": out}
    worker["receipts"] = (list(worker.get("receipts", [])) + [entry])[-10:]
    worker["last_ts"] = rt.now()
    rt.save_worker(worker)
    rt._append(rt.WORKERS / f"{rt.safe_id(worker['id'])}.jsonl",
               {"ts": entry["ts"], "event": "result", "text": cmd, "exit": exit_code, "out": out})
    track_spend(data, worker)


def on_post_tool(data: dict) -> None:
    if data.get("tool_name") not in SHELLS:
        return
    resp = data.get("tool_response")
    if isinstance(resp, dict):
        out = (resp.get("stdout") or "") + ("\n" + resp["stderr"] if resp.get("stderr") else "")
        code = None if resp.get("interrupted") else 0
    else:
        out, code = str(resp or ""), 0
    receipt(data, code, out)


def on_post_fail(data: dict) -> None:
    if data.get("tool_name") not in SHELLS:
        return
    error = str(data.get("error") or "")
    match = EXIT_LINE.match(error)
    code = None if data.get("is_interrupt") else (int(match[1]) if match else None)
    receipt(data, code, error.split("\n", 1)[1] if match and "\n" in error else error)


def track_spend(data: dict, worker: dict, force: bool = False) -> None:
    """Measure spend from the transcript and enforce budgets (bridge/usage.py, if present)."""
    try:
        import usage
    except ImportError:
        return
    usage.track(data, worker, force=force)


HANDLERS = {"SubagentStart": on_start, "PreToolUse": on_pre_tool, "PostToolUse": on_post_tool, "PostToolUseFailure": on_post_fail,
            "SubagentStop": on_stop}


def main() -> None:
    try:
        data = json.loads(sys.stdin.buffer.read() or b"{}")
        handler = HANDLERS.get(data.get("hook_event_name"))
        if handler:
            handler(data)
    except SystemExit:
        raise
    except Exception as error:  # never break the worker
        try:
            rt.log_event("hook-errors", "error", repr(error))
        except Exception:
            pass
    sys.exit(0)


if __name__ == "__main__":
    main()

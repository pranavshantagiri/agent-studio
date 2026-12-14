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
        rt.log_event(worker["id"], "paused", "held by the user")
        deadline = time.time() + PAUSE_LIMIT
        while mode == "pause" and time.time() < deadline:
            time.sleep(1.5)
            mode, redirects = rt.standing(worker)
        if mode == "pause":
            block("STUDIO CONTROL: PAUSED by the user for a long time. Stop here and reply with STATUS: paused "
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


HANDLERS = {"SubagentStart": on_start, "PreToolUse": on_pre_tool, "SubagentStop": on_stop}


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

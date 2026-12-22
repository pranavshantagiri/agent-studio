"""Worker runtime: what every studio worker is doing, and the user's orders to them.

Shared by the hook (bridge/hook.py), the MCP bridge, the studioctl CLI and the CDESK
Studio screen. Standard library only. Format: docs/CONTROL.md.

.runtime/
  workers/<id>.json     one file per worker (written only by that worker's hooks)
  workers/<id>.jsonl    that worker's activity, one event per line
  control.jsonl         orders, append-only: pause / resume / stop / redirect
  pending/*.json        Agent-tool launches waiting to be matched to a SubagentStart
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNTIME = Path(os.environ.get("STUDIO_RUNTIME", ROOT / ".runtime"))
WORKERS = RUNTIME / "workers"
PENDING = RUNTIME / "pending"
CONTROL = RUNTIME / "control.jsonl"
ACTIONS = ("pause", "resume", "stop", "redirect")
INTERNAL = ("ack",)  # the Director confirms it delivered a redirect (message = its seq)
SAFE = re.compile(r"[^A-Za-z0-9_.:-]")
TARGET = re.compile(r"^(all|director|[A-Za-z0-9_.-]{1,80}|(type|dept|project):[a-z0-9-]{1,63})$")
PROJECT_IN_PATH = re.compile(r"projects[\\/]+([a-z0-9][a-z0-9-]{0,62})(?:[\\/]|$)")


def now() -> float:
    return time.time()


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def safe_id(value: str) -> str:
    return SAFE.sub("_", str(value))[:80] or "unknown"


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{uuid.uuid4().hex[:8]}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for _ in range(20):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:  # a reader has it open on Windows
            time.sleep(0.05)
    tmp.unlink(missing_ok=True)


def _read(path: Path, default=None):
    for _ in range(5):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return default
        except (PermissionError, ValueError):
            time.sleep(0.03)
    return default


def _append(path: Path, entry: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ workers
def get_worker(wid: str) -> dict | None:
    return _read(WORKERS / f"{safe_id(wid)}.json")


def save_worker(worker: dict) -> None:
    _write(WORKERS / f"{safe_id(worker['id'])}.json", worker)


def log_event(wid: str, event: str, text: str = "") -> None:
    _append(WORKERS / f"{safe_id(wid)}.jsonl", {"ts": now(), "event": event, "text": text[:500]})


def workers(include_finished: bool = True, max_age_h: float = 24) -> list[dict]:
    out = []
    if WORKERS.is_dir():
        cutoff = now() - max_age_h * 3600
        for path in WORKERS.glob("*.json"):
            w = _read(path)
            if not w or w.get("last_ts", 0) < cutoff:
                continue
            if include_finished or w.get("state") not in ("done", "stopped"):
                out.append(w)
    order = {"running": 0, "redirected": 1, "paused": 2, "stopping": 3, "done": 4, "stopped": 5}
    return sorted(out, key=lambda w: (order.get(w.get("state"), 9), -w.get("started", 0)))


def activity(wid: str, limit: int = 30) -> list[dict]:
    path = WORKERS / f"{safe_id(wid)}.jsonl"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    out = []
    for line in lines[-limit:]:
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def project_of(*values) -> str | None:
    for value in values:
        match = PROJECT_IN_PATH.search(str(value or ""))
        if match:
            return match[1]
    return None


# ------------------------------------------------------------------ orders
def order(target: str, action: str, message: str = "", by: str = "user") -> dict:
    target = (target or "").strip()
    if action not in ACTIONS + INTERNAL:
        raise ValueError(f"action must be one of {', '.join(ACTIONS)}")
    if not TARGET.match(target):
        raise ValueError("target must be a worker id, all, director, type:<agent>, dept:<name> or project:<slug>")
    if action == "redirect" and not message.strip():
        raise ValueError("redirect needs a message with the new instructions")
    entry = {"seq": uuid.uuid4().hex[:12], "ts": now(), "target": target, "action": action,
             "message": message.strip()[:4000], "by": by[:40]}
    _append(CONTROL, entry)
    return entry


def orders() -> list[dict]:
    try:
        lines = CONTROL.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    out = []
    for line in lines:
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def matches(worker: dict, target: str) -> bool:
    if target == "all":
        return worker.get("kind") != "director"
    if target == worker.get("id"):
        return True
    kind, _, value = target.partition(":")
    return bool(value) and (
        (kind == "type" and value == worker.get("type")) or
        (kind == "dept" and value == worker.get("dept")) or
        (kind == "project" and value == worker.get("project")))


def is_director(worker: dict) -> bool:
    return worker.get("id") == "director" or worker.get("kind") == "director"


def standing(worker: dict) -> tuple[str, list[dict]]:
    """Return (mode, undelivered redirects) for a worker.

    pause/resume apply to every matching worker, including ones started later (pausing
    the run pauses new workers too). stop and redirect apply only to workers that
    already existed when the order was given.
    """
    mode, redirects = "run", []
    all_orders = orders()
    seen = set(worker.get("seen", [])) | {e.get("message") for e in all_orders
                                          if e.get("action") == "ack" and e.get("target") == worker.get("id")}
    for entry in all_orders:
        if not matches(worker, entry.get("target", "")):
            continue
        if entry.get("by") == "budget" and is_director(worker):
            continue  # budgets never freeze the user's own session; only a direct order can
        action, older = entry.get("action"), worker.get("started", 0) <= entry.get("ts", 0)
        if action == "pause":
            mode = "pause" if mode != "stop" else mode
        elif action == "resume":
            mode = "run"
        elif action == "stop" and older:
            mode = "stop"
        elif action == "redirect" and older and entry.get("seq") not in seen:
            redirects.append(entry)
    return mode, redirects


def pause_reason(worker: dict) -> str:
    """Say who paused a worker and when, so a budget limit isn't reported as the user's doing."""
    last = next((e for e in reversed(orders()) if e.get("action") == "pause" and matches(worker, e.get("target", ""))), None)
    if not last:
        return "by the user"
    when = time.strftime("%d %b %H:%M", time.localtime(last.get("ts", 0)))
    if last.get("by") == "budget":
        return f"by the budget guard on {when} ({last.get('message') or 'limit reached'}). Only the user can resume it"
    return f"by the user on {when}"


# ------------------------------------------------------------------ pending launches
def add_pending(agent_type: str, description: str, prompt: str, parent: str) -> None:
    _write(PENDING / f"{time.time_ns()}-{uuid.uuid4().hex[:6]}.json",
           {"type": agent_type, "description": description[:200], "prompt": prompt[:3000],
            "parent": parent, "ts": now()})


def claim_pending(agent_type: str) -> dict | None:
    if not PENDING.is_dir():
        return None
    for path in sorted(PENDING.glob("*.json")):
        data = _read(path)
        if not data or now() - data.get("ts", 0) > 600:
            path.unlink(missing_ok=True)
            continue
        if data.get("type") == agent_type:
            claimed = path.with_suffix(".claimed")
            try:
                os.replace(path, claimed)  # atomic: only one SubagentStart wins
            except OSError:
                continue
            claimed.unlink(missing_ok=True)
            return data
    return None


def summarize(tool: str, data: dict) -> str:
    data = data or {}
    for key in ("command", "file_path", "path", "pattern", "url", "query", "description", "prompt"):
        if data.get(key):
            value = " ".join(str(data[key]).split())
            return f"{tool} {value[:160]}"
    return tool


def inbox() -> list[dict]:
    """Redirects that are holding a worker until the Director delivers them."""
    out = []
    for w in workers():
        _, pending = standing(w)
        if pending:
            out.append({"worker": w, "orders": pending})
    return out

"""Publish each provider attempt as a worker in the existing CDESK Studio protocol."""
from __future__ import annotations

import uuid

if __package__:
    from . import runtime as rt
else:
    import runtime as rt


_STATES = {"running": "running", "paused": "paused", "completed": "done",
           "failed": "stopped", "stopped": "stopped", "quota": "stopped"}


class Worker:
    """One relay attempt. Pass only display-safe task descriptions and status messages."""

    def __init__(self, project: str, task: str, provider: str, job_id: str):
        if provider not in ("claude", "codex"):
            raise ValueError("Unknown relay provider")
        self.id = f"relay-{provider}-{uuid.uuid4().hex[:12]}"
        now = rt.now()
        self._row = dict(id=self.id, kind="subagent", type=provider, provider=provider,
                         job_id=job_id, project=project, dept=None, parent=None,
                         task=task[:200], prompt=task[:3000], started=now, last_ts=now,
                         calls=0, seen=[], result="", state="running", relay_state="running",
                         last_action=f"{provider} started")
        self._seen = set()
        self._redirects = []
        self._first_poll = True
        rt.save_worker(self._row)
        rt.log_event(self.id, "start", self._row["task"])

    def update(self, state: str, message: str = "") -> None:
        if state not in _STATES:
            raise ValueError(f"Unknown relay state {state}")
        display = _STATES[state]
        text = f"{state}: {message}" if message else state
        event = display
        if display == "running":
            event = "resumed" if self._row["state"] == "paused" else "progress"
        self._row.update(state=display, relay_state=state, last_ts=rt.now(),
                         last_action=text[:200], result=text[:1500] if display in ("done", "stopped") else "")
        rt.save_worker(self._row)
        rt.log_event(self.id, event, text)

    def orders(self) -> list[tuple[str, str]]:
        """Poll before launching and during execution. Only pauses persist across attempts."""
        entries = [e for e in rt.orders() if isinstance(e, dict) and isinstance(e.get("target"), str)
                   and rt.matches(self._row, e["target"])]
        acked = {e.get("message") for e in entries if e.get("action") == "ack"
                 and e["target"] == self.id and isinstance(e.get("message"), str)}
        pending = []
        inherited_pause = None
        for entry in entries:
            seq, action = entry.get("seq"), entry.get("action")
            ts, msg = entry.get("ts"), entry.get("message", "")
            if (not isinstance(seq, str) or not seq or seq in self._seen or action not in rt.ACTIONS
                    or not isinstance(ts, (float, int)) or not isinstance(msg, str)):
                continue
            self._seen.add(seq)
            if ts < self._row["started"]:
                if self._first_poll and action in ("pause", "resume"):
                    inherited_pause = ("pause", msg) if action == "pause" else None
                continue
            if action == "redirect":
                if seq in acked or not msg.strip():
                    continue
                self._redirects.append(seq)
            pending.append((action, msg[:4000]))
        self._first_poll = False
        if inherited_pause:
            pending.insert(0, inherited_pause)
        return pending

    def ack_redirects(self) -> None:
        """Call only after the orchestrator has accepted the redirects from orders()."""
        for seq in self._redirects:
            rt.order(self.id, "ack", seq, by="relay")
        self._redirects.clear()

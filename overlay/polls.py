"""Audience polls for streamer mode. State: .runtime/polls.json (format: docs/CONTROL.md).

Safety model: only the streamer writes the question and the options. Viewers can only
increase vote counts for those options. Nothing reaches an agent (an order or a channel
message) until the streamer explicitly calls apply() or post().

Voting rule: FIRST VOTE WINS. A user's first vote in a poll is final; later votes by the
same user (same name, case-insensitive) are ignored. Ties go to the lowest option number.
Thread-safe (one lock) with atomic file writes.
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bridge"))
import runtime as rt  # noqa: E402

PROJECTS = ROOT / "projects"      # patchable in tests
HISTORY_MAX = 30
LOCK = threading.RLock()


class PollError(ValueError):
    pass


def _path() -> Path:
    return rt.RUNTIME / "polls.json"


def _load() -> dict:
    data = rt._read(_path(), {}) or {}
    data.setdefault("active", None)
    data.setdefault("history", [])
    data.setdefault("n", 0)
    return data


def _save(data: dict) -> None:
    rt._write(_path(), data)


def _public(poll: dict | None) -> dict | None:
    """A poll without the private voter map."""
    if poll is None:
        return None
    return {k: v for k, v in poll.items() if k != "voted"}


def _clean(text, limit: int) -> str:
    return " ".join(str(text or "").split())[:limit]


# ---------------------------------------------------------------- lifecycle
def open_poll(question: str, options: list, source: str = "streamer") -> dict:
    question = _clean(question, 200)
    options = [_clean(o, 80) for o in (options or [])]
    if not question:
        raise PollError("a poll needs a question")
    if not 2 <= len(options) <= 5 or not all(options):
        raise PollError("a poll needs 2 to 5 non-empty options")
    with LOCK:
        data = _load()
        if data["active"]:
            raise PollError("a poll is already open: close it first")
        data["n"] += 1
        poll = {"id": f"p{data['n']}", "question": question, "options": options,
                "votes": {str(i): 0 for i in range(len(options))}, "voters": 0,
                "opened": rt.now(), "source": _clean(source, 60) or "streamer", "voted": {}}
        data["active"] = poll
        _save(data)
        return _public(poll)


open = open_poll  # noqa: A001  (documented name; this module never uses the builtin open)


def vote(user: str, option_index: int) -> bool:
    """Record a vote. False if no poll is open, the option is out of range, or the user already voted."""
    user = _clean(user, 40).lower()
    if not user or not isinstance(option_index, int) or isinstance(option_index, bool):
        return False
    with LOCK:
        data = _load()
        poll = data["active"]
        if not poll or not 0 <= option_index < len(poll["options"]) or user in poll["voted"]:
            return False
        poll["voted"][user] = option_index
        poll["votes"][str(option_index)] = poll["votes"].get(str(option_index), 0) + 1
        poll["voters"] = len(poll["voted"])
        _save(data)
        return True


def close() -> dict | None:
    """Close the active poll; returns the history entry (with `winner`, None if nobody voted)."""
    with LOCK:
        data = _load()
        poll = data["active"]
        if not poll:
            return None
        counts = [poll["votes"].get(str(i), 0) for i in range(len(poll["options"]))]
        best = max(counts) if counts else 0
        entry = _public(poll)
        entry.update({"winner": counts.index(best) if best > 0 else None, "closed": rt.now(),
                      "applied": False, "posted": False})
        data["active"] = None
        data["history"] = (data["history"] + [entry])[-HISTORY_MAX:]
        _save(data)
        return entry


def state() -> dict:
    with LOCK:
        data = _load()
        return {"active": _public(data["active"]), "history": data["history"]}


def _find(data: dict, poll_id: str | None) -> dict:
    hist = data["history"]
    if not hist:
        raise PollError("no closed poll yet")
    if poll_id is None:
        return hist[-1]
    for entry in hist:
        if entry.get("id") == poll_id:
            return entry
    raise PollError(f"unknown poll {poll_id}")


def _winner_of(entry: dict, winner) -> int:
    if winner is None:
        winner = entry.get("winner")
    if not isinstance(winner, int) or isinstance(winner, bool) or not 0 <= winner < len(entry["options"]):
        raise PollError("this poll has no winner (nobody voted)")
    return winner


# ---------------------------------------------------------------- explicit streamer actions
def apply(winner, target: str, poll_id: str | None = None) -> dict:
    """Send the winning option to `target` as a redirect order. Call only on an explicit click."""
    with LOCK:
        data = _load()
        entry = _find(data, poll_id)
        index = _winner_of(entry, winner)
        order = rt.order(target, "redirect",
                         f"Audience vote: {entry['question']} → {entry['options'][index]}",
                         by="streamer-poll")
        entry["applied"] = True
        _save(data)
        return order


def post(slug: str, poll_id: str | None = None, winner=None) -> dict:
    """Post the winner to the project's team channel as sender 'audience'. Explicit click only."""
    slug = str(slug or "")
    if not slug or "/" in slug or "\\" in slug or ".." in slug:
        raise PollError("a valid project is needed")
    studio = PROJECTS / slug / ".studio"
    if not studio.is_dir():
        raise PollError(f"unknown project {slug}")
    with LOCK:
        data = _load()
        entry = _find(data, poll_id)
        index = _winner_of(entry, winner)
        line = {"ts": rt.now(), "from": "audience", "to": "all",
                "msg": f"Audience voted: {entry['question']} → {entry['options'][index]}"}
        with (studio / "channel.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(line, ensure_ascii=False) + "\n")
        entry["posted"] = True
        _save(data)
        return line

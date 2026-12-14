"""Streamer mode: OBS overlay + control page + audience polls. Local only (127.0.0.1).

    python overlay/server.py [--port 7777] [--twitch CHANNEL] [--project SLUG]

GET /          overlay for an OBS Browser Source   (?layout=bar | side)
GET /control   streamer control page (holds the POST token)
GET /api/state JSON for the overlay
POST /api/order, /api/poll   need header X-Studio-Token and a local Origin/Host.
"""
from __future__ import annotations

import argparse
import json
import re
import secrets
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "bridge"))
sys.path.insert(0, str(HERE))
import runtime as rt  # noqa: E402
import polls  # noqa: E402

MAX_BODY = 16 * 1024
LOCAL_HOSTS = ("127.0.0.1", "localhost", "[::1]")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
       "connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'")


def _read_json(path: Path, default):
    return rt._read(path, default)


def _tasks(plan: dict):
    for phase in plan.get("phases", []) or []:
        for sub in phase.get("subphases", []) or []:
            for task in sub.get("tasks", []) or []:
                yield task


def pick_project(preferred: str | None) -> str | None:
    root = polls.PROJECTS
    if preferred:
        return preferred if SLUG.match(preferred) and (root / preferred / ".studio").is_dir() else None
    best, best_ts = None, -1.0
    if root.is_dir():
        for path in root.iterdir():
            studio = path / ".studio"
            if not studio.is_dir():
                continue
            stamps = [p.stat().st_mtime for p in (studio / "state.json", studio / "plan.json", studio / "channel.jsonl")
                      if p.exists()]
            if stamps and max(stamps) > best_ts:
                best, best_ts = path.name, max(stamps)
    return best


def progress_of(slug: str | None) -> dict:
    if not slug:
        return {"done": 0, "total": 0, "failed": 0, "status": None, "phase": None}
    studio = polls.PROJECTS / slug / ".studio"
    state = _read_json(studio / "state.json", {}) or {}
    plan = _read_json(studio / "plan.json", {}) or {}
    return {"done": len(state.get("done_tasks", []) or []), "total": sum(1 for _ in _tasks(plan)),
            "failed": len(state.get("failed_tasks", []) or []),
            "status": state.get("status"), "phase": state.get("phase")}


def channel_tail(slug: str | None, limit: int = 8) -> list[dict]:
    if not slug:
        return []
    path = polls.PROJECTS / slug / ".studio" / "channel.jsonl"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()[-limit:]
    except OSError:
        return []
    out = []
    for line in lines:
        try:
            e = json.loads(line)
            out.append({"ts": e.get("ts", 0), "from": str(e.get("from", ""))[:40],
                        "to": str(e.get("to", ""))[:40], "msg": str(e.get("msg", ""))[:400]})
        except (ValueError, AttributeError):
            pass
    return out


def spend_of(slug: str | None) -> dict | None:
    data = _read_json(rt.RUNTIME / "usage-summary.json", None)
    if not isinstance(data, dict) or not isinstance(data.get("total_usd"), (int, float)):
        return None
    by_project = data.get("by_project") or {}
    return {"total_usd": round(float(data["total_usd"]), 4), "total_tokens": data.get("total_tokens", 0),
            "project_usd": by_project.get(slug) if slug else None}


def worker_view(w: dict) -> dict:
    return {"id": str(w.get("id", ""))[:80], "kind": w.get("kind"), "type": w.get("type"),
            "dept": w.get("dept"), "project": w.get("project"), "task": str(w.get("task") or "")[:200],
            "state": w.get("state"), "last_action": str(w.get("last_action") or "")[:200],
            "calls": w.get("calls", 0), "last_ts": w.get("last_ts", 0)}


def build_state(project_arg: str | None = None) -> dict:
    slug = pick_project(project_arg)
    ws = [worker_view(w) for w in rt.workers(include_finished=False)
          if not slug or w.get("project") in (None, slug)]
    p = polls.state()
    last = p["history"][-1] if p["history"] else None
    return {"project": slug, "progress": progress_of(slug), "workers": ws,
            "channel": channel_tail(slug), "spend": spend_of(slug),
            "poll": {"active": p["active"], "last_closed": last}, "now": rt.now()}


def local_host(value: str | None) -> bool:
    if not value:
        return False
    host = value.strip().lower()
    host = host[:host.index("]") + 1] if host.startswith("[") else host.split(":")[0]
    return host in LOCAL_HOSTS


class Handler(BaseHTTPRequestHandler):
    server_version = "StudioOverlay"
    protocol_version = "HTTP/1.0"

    def log_message(self, *args):  # quiet
        pass

    # ------------------------------------------------------------ helpers
    def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, data):
        body = json.dumps(data).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        self._send(code, body.encode(), "application/json; charset=utf-8")

    def _host_ok(self) -> bool:
        return local_host(self.headers.get("Host"))

    def _origin_ok(self) -> bool:
        origin = self.headers.get("Origin")
        if origin is None:
            return True  # same-origin fetches and non-browser clients
        return local_host(urlparse(origin).netloc) and urlparse(origin).scheme == "http"

    def _page(self, name: str, replace: dict | None = None, frame: bool = True):
        html = (HERE / name).read_text(encoding="utf-8")
        for k, v in (replace or {}).items():
            html = html.replace(k, v)
        extra = {"Content-Security-Policy": CSP}
        if not frame:
            extra["X-Frame-Options"] = "DENY"
        self._send(200, html.encode("utf-8"), "text/html; charset=utf-8", extra)

    # ------------------------------------------------------------ GET
    def do_GET(self):
        if not self._host_ok():
            return self._json(403, {"error": "local access only"})
        path = urlparse(self.path).path
        if path == "/":
            return self._page("overlay.html")
        if path == "/control":
            return self._page("control.html", {"__TOKEN__": self.server.token}, frame=False)
        if path == "/api/state":
            return self._json(200, build_state(self.server.project))
        self._json(404, {"error": "not found"})

    # ------------------------------------------------------------ POST
    def do_POST(self):
        if not self._host_ok() or not self._origin_ok():
            return self._json(403, {"error": "cross-origin request refused"})
        token = self.headers.get("X-Studio-Token", "")
        if not secrets.compare_digest(token.encode(), self.server.token.encode()):
            return self._json(403, {"error": "missing or wrong X-Studio-Token"})
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if length < 0 or length > MAX_BODY:
            left = min(max(length, 0), 1 << 20)  # drain a bounded amount so the client sees the 413
            while left > 0:
                chunk = self.rfile.read(min(left, 65536))
                if not chunk:
                    break
                left -= len(chunk)
            return self._json(413, {"error": "body too large (16 KB max)"})
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(body, dict):
                raise ValueError
        except ValueError:
            return self._json(400, {"error": "body must be a JSON object"})
        path = urlparse(self.path).path
        try:
            if path == "/api/order":
                return self._json(200, {"ok": True, "order": self._order(body)})
            if path == "/api/poll":
                return self._json(200, {"ok": True, **self._poll(body)})
        except (ValueError, polls.PollError) as exc:
            return self._json(400, {"error": str(exc)})
        self._json(404, {"error": "not found"})

    def _order(self, body: dict) -> dict:
        message = str(body.get("message") or "")
        return rt.order(str(body.get("target") or ""), str(body.get("action") or ""), message, by="streamer")

    def _poll(self, body: dict) -> dict:
        action = body.get("action")
        if action == "open":
            options = body.get("options")
            if not isinstance(options, list):
                raise ValueError("options must be a list")
            return {"poll": polls.open_poll(str(body.get("question") or ""), options, "streamer")}
        if action == "close":
            return {"poll": polls.close()}
        winner = body.get("winner")
        poll_id = body.get("poll_id")
        if action == "apply":
            return {"order": polls.apply(winner, str(body.get("target") or ""), poll_id)}
        if action == "post":
            slug = pick_project(self.server.project)
            return {"message": polls.post(slug, poll_id, winner)}
        raise ValueError("action must be open, close, apply or post")


class OverlayServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def __init__(self, port: int = 7777, project: str | None = None, token: str | None = None):
        super().__init__(("127.0.0.1", port), Handler)  # loopback only, never 0.0.0.0
        self.project = project
        self.token = token or secrets.token_urlsafe(24)


def make_server(port: int = 7777, project: str | None = None, token: str | None = None,
                save_token: bool = True) -> OverlayServer:
    srv = OverlayServer(port, project, token)
    if save_token:
        rt.RUNTIME.mkdir(parents=True, exist_ok=True)
        (rt.RUNTIME / "overlay-token").write_text(srv.token, encoding="utf-8")
    return srv


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Streamer mode overlay for Agent Studio")
    ap.add_argument("--port", type=int, default=7777)
    ap.add_argument("--twitch", metavar="CHANNEL", help="read !vote N from this Twitch channel (read-only)")
    ap.add_argument("--project", metavar="SLUG", help="project to show (default: most recently updated)")
    args = ap.parse_args(argv)
    if args.project and not SLUG.match(args.project):
        ap.error("--project must be a project slug")
    try:
        srv = make_server(args.port, args.project)
    except OSError as exc:
        print(f"Cannot bind 127.0.0.1:{args.port}: {exc}", file=sys.stderr)
        return 1
    port = srv.server_address[1]
    reader = None
    if args.twitch:
        import twitch
        reader = twitch.TwitchReader(args.twitch)
        reader.start()
    print(f"Overlay (OBS Browser Source, 1920x1080): http://127.0.0.1:{port}/")
    print(f"Control page (keep off stream):          http://127.0.0.1:{port}/control")
    if reader:
        print(f"Twitch: reading !vote N from #{reader.channel} (read-only, anonymous)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if reader:
            reader.stop()
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

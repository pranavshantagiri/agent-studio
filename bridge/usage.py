"""Cost tracking and budgets, measured from Claude Code transcripts.

Called from bridge/hook.py via track(). Standard library only. Format: docs/CONTROL.md ("Spend", "Budgets").
Dollar figures are estimates at API list prices ("API-equivalent"); a subscription is not billed per token.

.runtime/
  usage/<id>.json         per-worker totals + byte offset into its transcript
  usage/<id>.ids          message ids already counted (bounded, one per line)
  usage-summary.json      aggregate (total, by worker / project / dept)
  budget-state.json       warnings and limits already emitted
  budget.jsonl            budget events, append-only
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runtime as rt  # noqa: E402

THROTTLE_S = 20
MAX_IDS = 4000
FIELDS = ("input", "output", "cache_write_5m", "cache_write_1h", "cache_read")


# ------------------------------------------------------------------ paths (call-time, so tests can patch rt.RUNTIME)
def usage_dir() -> Path:
    return rt.RUNTIME / "usage"


def usage_file(worker_id: str) -> Path:
    return usage_dir() / f"{rt.safe_id(worker_id)}.json"


def ids_file(worker_id: str) -> Path:
    return usage_dir() / f"{rt.safe_id(worker_id)}.ids"


def summary_file() -> Path:
    return rt.RUNTIME / "usage-summary.json"


def state_file() -> Path:
    return rt.RUNTIME / "budget-state.json"


def budget_log() -> Path:
    return rt.RUNTIME / "budget.jsonl"


def load_config() -> dict:
    return rt._read(rt.ROOT / "studio.config.json", {}) or {}


def format_usd(x) -> str:
    x = float(x or 0)
    return f"${x:,.2f}" if x < 1000 else f"${x:,.0f}"


# ------------------------------------------------------------------ transcripts
def transcript_for(hook_data: dict) -> Path | None:
    tp = (hook_data or {}).get("transcript_path")
    if not tp:
        return None
    base = Path(tp)
    agent_id = hook_data.get("agent_id")
    if agent_id:
        session = hook_data.get("session_id") or base.stem
        path = base.parent / session / "subagents" / f"agent-{agent_id}.jsonl"
    else:
        path = base
    return path if path.is_file() else None


# ------------------------------------------------------------------ pricing
def _price(cfg: dict, model: str) -> dict:
    prices = cfg.get("prices", {}) or {}
    return prices.get(model) or prices.get("default") or {}


def message_usd(price: dict, tokens: dict, fast: bool) -> float:
    per_m = (tokens["input"] * price.get("input", 0) + tokens["output"] * price.get("output", 0)
             + tokens["cache_write_5m"] * price.get("cache_write_5m", 0)
             + tokens["cache_write_1h"] * price.get("cache_write_1h", 0)
             + tokens["cache_read"] * price.get("cache_read", 0)) / 1_000_000
    if fast:
        per_m *= price.get("fast_multiplier", 1) or 1
    return per_m


def _tokens(usage: dict) -> dict:
    cc = usage.get("cache_creation") or {}
    w5, w1 = cc.get("ephemeral_5m_input_tokens"), cc.get("ephemeral_1h_input_tokens")
    if w5 is None and w1 is None:
        w5, w1 = usage.get("cache_creation_input_tokens") or 0, 0
    return {"input": int(usage.get("input_tokens") or 0), "output": int(usage.get("output_tokens") or 0),
            "cache_write_5m": int(w5 or 0), "cache_write_1h": int(w1 or 0),
            "cache_read": int(usage.get("cache_read_input_tokens") or 0)}


# ------------------------------------------------------------------ scan
def scan(worker_id: str, transcript: Path, cfg: dict | None = None) -> dict:
    cfg = cfg if cfg is not None else load_config()
    transcript = Path(transcript)
    path = usage_file(worker_id)
    data = rt._read(path) or {}
    if data.get("transcript") != str(transcript):
        data = {}
    data.setdefault("worker", worker_id)
    data["transcript"] = str(transcript)
    models = data.setdefault("models", {})
    offset = int(data.get("offset", 0))
    try:
        size = transcript.stat().st_size
    except OSError:
        return data
    ids_path = ids_file(worker_id)
    if size < offset:  # transcript replaced or truncated: start over
        data, models, offset = {"worker": worker_id, "transcript": str(transcript), "models": {}}, {}, 0
        data["models"] = models
        ids_path.unlink(missing_ok=True)
    try:
        seen_list = ids_path.read_text(encoding="utf-8").split()
    except FileNotFoundError:
        seen_list = []
    seen = set(seen_list)
    new_ids: list[str] = []

    if size > offset:
        with transcript.open("rb") as fh:
            fh.seek(offset)
            chunk = fh.read(size - offset)
        end = chunk.rfind(b"\n") + 1  # never advance past a partial last line
        for raw in chunk[:end].splitlines():
            try:
                entry = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(entry, dict) or entry.get("type") != "assistant":
                continue
            msg = entry.get("message")
            usage = msg.get("usage") if isinstance(msg, dict) else None
            if not isinstance(usage, dict):
                continue
            mid = msg.get("id") or entry.get("uuid")
            if mid:
                if mid in seen:
                    continue
                seen.add(mid)
                new_ids.append(mid)
            model = msg.get("model") or "unknown"
            tokens = _tokens(usage)
            bucket = models.setdefault(model, {f: 0 for f in FIELDS} | {"messages": 0, "usd": 0.0})
            for f in FIELDS:
                bucket[f] += tokens[f]
            bucket["messages"] += 1
            bucket["usd"] += message_usd(_price(cfg, model), tokens, usage.get("speed") == "fast")
        offset += end

    if new_ids:
        keep = (seen_list + new_ids)[-MAX_IDS:]
        ids_path.parent.mkdir(parents=True, exist_ok=True)
        ids_path.write_text("\n".join(keep) + "\n", encoding="utf-8")
        seen_list = keep
    for bucket in models.values():
        bucket["usd"] = round(bucket["usd"], 6)
    data["offset"] = offset
    data["seen_ids"] = len(seen_list)
    data["usd"] = round(sum(b["usd"] for b in models.values()), 6)
    data["tokens"] = sum(b[f] for b in models.values() for f in FIELDS)
    data["updated"] = rt.now()
    rt._write(path, data)
    return data


# ------------------------------------------------------------------ summary
def summarize(max_age_h: float = 24) -> dict:
    by_id = {rt.safe_id(w["id"]): w for w in rt.workers(max_age_h=max_age_h) if w.get("id")}
    out = {"total_usd": 0.0, "total_tokens": 0, "by_worker": {}, "by_project": {}, "by_dept": {}}
    if usage_dir().is_dir():
        for path in usage_dir().glob("*.json"):
            worker = by_id.get(path.stem)
            data = rt._read(path)
            if not worker or not isinstance(data, dict):
                continue
            usd = float(data.get("usd", 0))
            out["total_usd"] += usd
            out["total_tokens"] += int(data.get("tokens", 0))
            out["by_worker"][worker["id"]] = round(usd, 6)
            for key, name in (("by_project", worker.get("project") or "-"), ("by_dept", worker.get("dept") or "-")):
                out[key][name] = out[key].get(name, 0.0) + usd
    out["total_usd"] = round(out["total_usd"], 6)
    for key in ("by_project", "by_dept"):
        out[key] = {k: round(v, 6) for k, v in out[key].items()}
    out["updated"] = rt.now()
    rt._write(summary_file(), out)
    return out


# ------------------------------------------------------------------ budgets
def check_budgets(worker: dict, summary: dict, cfg: dict) -> list[dict]:
    budgets = cfg.get("budgets", cfg) or {}
    warn_at = budgets.get("warn_at", 0.8)
    wid = worker.get("id")
    checks = [
        ("worker", wid, summary.get("by_worker", {}).get(wid, 0), budgets.get("worker_usd"), bool(wid)),
        ("department", f"dept:{worker.get('dept')}", summary.get("by_dept", {}).get(worker.get("dept"), 0),
         budgets.get("department_usd"), bool(worker.get("dept"))),
        ("project", f"project:{worker.get('project')}", summary.get("by_project", {}).get(worker.get("project"), 0),
         budgets.get("project_usd"), bool(worker.get("project"))),
        ("run", "all", summary.get("total_usd", 0), budgets.get("run_usd"), True),
    ]
    state = rt._read(state_file(), {}) or {}
    events, changed = [], False
    for scope, target, usd, limit, applicable in checks:
        if not applicable or not limit or limit <= 0:
            continue
        level = "limit" if usd >= limit else "warn" if usd >= warn_at * limit else None
        # Spend is a rolling total. Once it has dropped back, the same limit must be able to fire again.
        for lv in {"limit": (), "warn": ("limit",), None: ("warn", "limit")}[level]:
            changed = state.pop(f"{scope}|{target}|{lv}", None) is not None or changed
        if not level:
            continue
        levels = ["warn", "limit"] if level == "limit" else ["warn"]
        keys = [f"{scope}|{target}|{lv}" for lv in levels]
        if state.get(keys[-1]) == limit:
            continue
        for k in keys:
            state[k] = limit
        changed = True
        events.append({"scope": scope, "target": target, "usd": round(usd, 4), "limit": limit, "level": level})
    if changed:
        rt._write(state_file(), state)
    return events


def enforce(events: list[dict], cfg: dict | None = None) -> None:
    cfg = cfg if cfg is not None else load_config()
    on_limit = (cfg.get("budgets", cfg) or {}).get("on_limit", "pause")
    for ev in events:
        rt._append(budget_log(), {"ts": rt.now(), **ev})
        if ev.get("level") == "limit" and on_limit == "pause":
            try:
                rt.order(ev["target"], "pause", message=f"budget {ev['scope']} limit {format_usd(ev['limit'])} reached",
                         by="budget")
            except ValueError:
                pass


def track(hook_data: dict, worker: dict, force: bool = False) -> list[dict]:
    """Single entry point for the hook. Never raises, prints nothing."""
    try:
        wid = worker.get("id")
        transcript = transcript_for(hook_data)
        if not wid or transcript is None:
            return []
        prev = rt._read(usage_file(wid)) or {}
        if not force and rt.now() - prev.get("updated", 0) < THROTTLE_S:
            return []
        cfg = load_config()
        scan(wid, transcript, cfg)
        summary = summarize()
        events = check_budgets(worker, summary, cfg)
        enforce(events, cfg)
        return events
    except Exception:
        return []


# ------------------------------------------------------------------ CLI
def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):  # older Windows consoles can't print every character
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    s = summarize()
    print(f"Spend (≈ API-equivalent, last 24 h): {format_usd(s['total_usd'])}  "
          f"{s['total_tokens']:,} tokens")
    for title, key in (("By project", "by_project"), ("By department", "by_dept")):
        print(f"\n{title}")
        for name, usd in sorted(s[key].items(), key=lambda kv: -kv[1]):
            print(f"  {name:<28}{format_usd(usd):>10}")
    print("\nTop workers")
    for name, usd in sorted(s["by_worker"].items(), key=lambda kv: -kv[1])[:10]:
        print(f"  {name:<28}{format_usd(usd):>10}")


if __name__ == "__main__":
    main()

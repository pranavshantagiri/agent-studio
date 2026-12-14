# Worker control protocol (v1)

How the studio records what every worker is doing, and how the user steers them. Written by
`bridge/hook.py` (Claude Code hooks), read and commanded by the MCP bridge, `bridge/studioctl.py`
and the CDESK Studio screen. Reference implementation: `bridge/runtime.py`.

Location: `<studio>/.runtime/` (default studio = `~/Desktop/agent-studio`; env `STUDIO_RUNTIME` overrides).
All files are UTF-8 JSON. Timestamps are Unix seconds (float).

## Workers — `.runtime/workers/<id>.json`
One file per worker, rewritten atomically (temp file + replace) by that worker's hook only.

| Field | Meaning |
|---|---|
| `id` | `director`, `dept-<name>`, or the subagent's `agent_id` (chars outside `[A-Za-z0-9_.:-]` → `_`) |
| `kind` | `director` · `department` · `subagent` |
| `type` | agent type (`builder`, `tester`, …), `department` or `director` |
| `dept` | department name if it runs on the studio floor, else null |
| `parent` | `director`, `dept-<name>` or null |
| `project` | project slug if known, else null |
| `task` | short task description (from the Agent call's `description`) |
| `prompt` | first 3000 chars of the instructions it was given |
| `state` | `running` · `redirected` (held, waiting for new instructions) · `paused` · `stopping` · `done` · `stopped` |
| `started`, `last_ts` | timestamps |
| `last_action` | e.g. `Edit C:\…\src\game.js`, `Bash npm test` |
| `calls` | number of tool calls so far |
| `seen` | `seq`s of redirect orders already delivered |
| `result` | final message (first 1500 chars) when done/stopped |

Treat workers whose `last_ts` is older than 24 h as history.

## Activity — `.runtime/workers/<id>.jsonl`
Appended, one event per line: `{"ts", "event", "text"}`. Events: `start`, `tool`, `paused`, `resumed`,
`redirect`, `stop`, `done`, `stopped`.

## Orders — `.runtime/control.jsonl`
Append-only; anyone may append one line (never rewrite the file):
```json
{"seq": "a1b2c3d4e5f6", "ts": 1765700000.0, "target": "dept:gameplay", "action": "redirect",
 "message": "Use WASD instead of arrow keys", "by": "user"}
```
- `seq`: 12 hex chars, unique. `by`: who gave it (`user`, `director`, `cdesk`, …).
- `target`: a worker `id`, `all` (every worker except the Director), `director`, `type:<agent type>`,
  `dept:<name>`, or `project:<slug>`.
- `action`:
  - `pause` — the worker's next tool call is held inside the hook (no tokens used) until a matching `resume`
    or `stop`. Applies to matching workers started later too.
  - `resume` — undoes `pause` for matching workers.
  - `stop` — the next tool call is blocked; the worker is told to stop and report. Applies only to workers
    that existed when the order was given.
  - `redirect` — the worker is **held**: every tool call is blocked with `STUDIO CONTROL: HOLD` and its
    state becomes `redirected`. The new instructions (`message`, non-empty) are *not* put in the tool result
    — models correctly ignore instructions found there. The orchestrator delivers them through a trusted
    channel (SendMessage to a subagent, typed input to a department) and then appends an `ack`. Same
    "existing workers only" rule.
  - `ack` — internal, written by the orchestrator: `target` = worker id, `message` = the redirect's `seq`.
    Marks that redirect delivered and releases the hold.
- Orders take effect at the worker's **next tool call**. A worker thinking without tools finishes that
  thought first.

A worker's effective state = fold over matching orders in file order (see `runtime.standing`).

---

# v2 additions

## Spend — `.runtime/usage/<worker id>.json`  (written by `bridge/usage.py`, called from the hook)
Measured from Claude Code transcripts (every assistant message carries `message.usage` and `message.model`;
lines of one message share `message.id` — count each id once). Transcript of a worker:
- Director / department lead: the hook input's `transcript_path`.
- Subagent: `<dirname(transcript_path)>/<session_id>/subagents/agent-<agent_id>.jsonl`.
```json
{"worker": "a1b2", "transcript": "...jsonl", "offset": 18234, "seen_ids": 42,
 "models": {"claude-sonnet-5-5": {"input": 120, "output": 3400, "cache_write_5m": 0, "cache_write_1h": 15000,
                                  "cache_read": 90000, "messages": 12, "usd": 0.081}},
 "usd": 0.081, "tokens": 108520, "updated": 1765700000.0}
```
`usd` is an **estimate at API list prices** (`prices` in `studio.config.json`); on a subscription nothing is
billed per token. Always label it "≈ API-equivalent".

`.runtime/usage-summary.json` (rewritten by `usage.summarize()`): `{"total_usd", "total_tokens",
"by_worker": {id: usd}, "by_project": {slug: usd}, "by_dept": {name: usd}, "updated"}`.

## Budgets (`studio.config.json` → `budgets`)
```json
"budgets": {"run_usd": 25, "project_usd": 15, "department_usd": 5, "worker_usd": 3,
            "warn_at": 0.8, "on_limit": "pause"}
```
Any limit may be null (= none). At `warn_at` × limit a `budget-warning` event is logged and posted to the
team channel. At the limit the hook appends a `pause` order (`by: "budget"`) for the matching target
(`all`, `project:<slug>`, `dept:<name>` or the worker id) — the user resumes it deliberately.
Budget events go to `.runtime/budget.jsonl`: `{"ts", "scope", "target", "usd", "limit", "level": "warn"|"limit"}`.

## Receipts — proof that things ran
The hook's PostToolUse step records, for shell tools (`Bash`, `PowerShell`), a `result` event in the
worker's activity: `{"ts", "event": "result", "text": "<command>", "exit": <int|null>, "out": "<last 400 chars>"}`
and keeps the last 10 in the worker file as `receipts: [{ts, cmd, exit, out}]`.
Verified tasks get `projects/<slug>/.studio/evidence/<task id>.md` (written by the Director from the
tester's EVIDENCE lines: command, result, and screenshot paths). The board shows `✓` only for tasks
with evidence, `◐` for "done but unverified".

## Streamer polls — `.runtime/polls.json`
```json
{"active": {"id": "p1", "question": "What should the boss be?", "options": ["Dragon", "Robot", "Giant crab"],
            "votes": {"0": 12, "1": 30, "2": 7}, "voters": 49, "opened": 1765700000.0, "source": "twitch:channel"},
 "history": [{"id": "p0", "question": "...", "options": [...], "votes": {...}, "winner": 1,
              "closed": 1765690000.0, "applied": true}]}
```
Viewer text never reaches agents: only vote counts for options the streamer wrote. A winner becomes an
order or channel message only when the streamer clicks Apply.

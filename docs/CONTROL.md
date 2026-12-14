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

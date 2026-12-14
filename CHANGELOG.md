# Changelog

## Unreleased

## 0.3.0 — 2026-12-14
- **See and steer every worker.** Claude Code hooks record what each worker (Director, department
  leads and every subagent) is doing: task, instructions, current action, call count, activity log.
- Orders from you: **pause** (held at the next tool call, no tokens used), **resume**, **stop**, and
  **redirect** with new instructions. Target one worker, a type, a department, a project or all.
- `studioctl` CLI (`watch`, `ps`, `log`, `pause`, `resume`, `stop`, `say`) and `.\studio.ps1 -Watch`.
- Bridge tools `workers_list`, `worker_activity`, `worker_control`; protocol in `docs/CONTROL.md`
  (shared with the CDESK Studio screen).
- Departments start with a clean terminal-like environment and the tracking hooks.
- Director treats messages sent mid-run as changes to the run, not a reason to drop it.

## 0.2.0 — 2026-12-14
- **studio-bridge** MCP server (zero dependencies) linking the studio to CDESK: project board,
  shared team channel, and department sessions running as persistent Claude Code hosts in `cdeskd`
  (spawn, peek, send, stop). Refuses to type into permission or trust prompts.
- **Studio floor** mode: department leads as live sessions you can watch in CDESK F8, each able to
  swarm its own subagents. Chosen automatically for big plans, or with `--floor` / `--lite`.
- Planner groups work into departments with exclusive folders.
- `/swarm` command for quick parallel fan-out ("swarm it").
- Worker agents (builder, tester, debugger, researcher) run on Sonnet to cut cost.
- Each project gets its own git repo with a commit per phase.
- Tests for the protocol, board, channel and real `cdeskd` hosts.

## 0.1.0 — 2026-12-14
- `/studio` Director pipeline: kickoff, research, plan, parallel waves, phase gates, fix loop,
  review, delivery. Seven specialist subagents. Resumable state in `.studio/`.

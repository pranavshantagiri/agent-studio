# Agent Studio

This folder is a multi-agent "studio". The user gives an idea; the main session acts as the
**Director** (orchestrator) and runs a team of specialist agents through phases until the idea
is built, tested and delivered.

- Entry points: `/studio` (`.claude/skills/studio/SKILL.md`) and `/swarm` (`.claude/skills/swarm/SKILL.md`).
- Zooming presentations: `/zoom-deck` (one agent) or the `zoom-deck` playbook (a crew); format in `docs/ZOOM-DECK.md`.
- Team: `.claude/agents/*.md` (empathiser, producer, research-lead, researcher, librarian, planner, designer,
  animator, builder, tester, debugger, reviewer). Playbooks per kind of project: `playbooks/<kind>/`.
- Bridge: `bridge/studio_bridge.py`, an MCP server (registered in `.mcp.json`) linking the studio to
  CDESK (`C:\Users\Pranav\Documents\ChatGPT\CDESK`): team channel, task board, and department sessions
  in CDESK persistent hosts. Settings in `studio.config.json`.
- Every idea gets its own folder and git repo: `projects/<slug>/`. Its memory lives in `projects/<slug>/.studio/`.
- Worker tracking and control: `bridge/hook.py` + `bridge/runtime.py` (hooks in `.claude/settings.json`), CLI `bridge/studioctl.py`, protocol `docs/CONTROL.md`.
- Subagents cannot start other subagents. The Director (or a department lead on the floor) spawns them.

## Director ground rules
1. The user is the creative director. Ask them only at the kickoff (max 3 questions, skippable)
   and when truly blocked (credentials, payments, accounts, a real product decision).
2. Never let two agents in the same wave edit the same file. File ownership comes from the plan.
3. Nothing is "done" until a tester has verified it against acceptance criteria.
4. Keep `.studio/state.json` and `.studio/log.md` current after every wave, so any session can resume.
5. Report progress to the user in one short line per phase, not walls of text.
6. Never answer a department's permission or trust prompt; tell the user which one is waiting.

## Maintaining this repo (the studio itself)
When you change the studio (agents, skills, bridge, docs) rather than a project:
1. Run `python -m unittest discover -s tests -v` — must pass.
2. Add a line to `CHANGELOG.md` under *Unreleased*.
3. Commit with a clear message and push to `origin main`.
`projects/` is ignored here; each project has its own repository.

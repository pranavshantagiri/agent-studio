# Changelog

## Unreleased
- **Bigger zoom decks**: a canvas can now be 12800 x 7200, four times the old area. Each stop can have a `close` picture, so
  diving in stays sharp, in the browser and in PowerPoint. `"hideTitle": "away"` keeps a crowded overview clean. Example:
  `docs/examples/the-box/deck.html`, 11 stops from a factory to a pair of trainers.
- **Ordinary slides redesigned**: pictures that fill the slide, much larger type, light, bold and dark slides, charts across the full
  width. It warns when words are hard to read on a picture.
- **Ordinary PowerPoint slides**: `/ppt <topic> --plain`. `make_pptx.py` turns a short `slides.json` into 13 kinds of slide with
  native charts, tables and notes, in four styles or the colours and fonts of an existing .pptx. Example: `docs/examples/the-box/slides.pptx`.
- **Make any PowerPoint fly**: `/ppt --fly talk.pptx`. `fly_pptx.py` lays the slides on one board and moves between them with Morph,
  in a copy; `--html` also makes a browser version.
- Fixed: after a budget limit fired once it never fired again, even when spend had dropped and climbed back.
- Fixed: `python bridge/usage.py` crashed on older Windows consoles.
- Fixed: removing AI credit twice within one second failed, because both backups wanted the same name.
- **PowerPoint mode**: `/ppt <what you want>` and `.\studio.ps1 -Ppt`. `to_pptx.py` turns a zoom deck into a .pptx with editable
  text, pictures, links, steps and notes; one cropped picture and the Morph transition do the camera flight.
- **Better-looking decks**: `diorama.py` builds lit miniature and cut-paper scenes with Blender; new `plain` cards (words straight
  on the art); controls that float and fade away; the overview fills the screen. The studio tour has new art, and there
  is a second example, `docs/examples/deep-sea/`.
- **Art direction**: new `art-direction` skill, and `taste-copywriting` from Taste Skill (MIT). The designer uses both.
- **`/no-ai-credit`**: keeps AI credit lines out of a project's commits from the start, or removes them later
  (`bridge/credit.py`). It never pushes, and it keeps a backup branch.
- Fixed: "an open world Unity game" picked the Godot playbook. Naming an engine now decides it.
- Fixed: a worker held by a budget limit was told that the user had paused it. It now says which limit, and when.
- MIT licence, `CONTRIBUTING.md`, `ROADMAP.md` and issue forms: contributors welcome.
- **Zoom decks**: the `zoom-deck` skill (zooming, Prezi-style presentations as one offline HTML file) is now part of
  the studio, with a `zoom-deck` playbook. A deck can be split into a `map.json` and one folder per stop, so
  several agents build one canvas at once; `assemble.py` joins and checks them (`docs/ZOOM-DECK.md`).
  Example: a tour of the studio in `docs/examples/studio-tour/`.
- **`/zoom <what you want>`**: short command for a complete deck, from a topic or from your own content.
- **`/studio --review`** (`.\studio.ps1 -Review`): stops for your OK after the plan and after every phase gate. Off by default.
- Fixed: automatic playbook gates failed when given a relative project path (`projects/<slug>`).
- **Help**: `/studio help` and `.\studio.ps1 -Help` show `docs/HELP.md`; `.\studio.ps1 -Deck "<topic>"` starts a deck.
- **Godot playbook** (`playbooks/game-godot/`, `environments/game-godot/`) with a vetted stack: Jolt physics
  (built in, experimental), Terrain3D, Voxel Tools, Effekseer (unverified), NavigationServer/Recast. Addons are
  added only with the user's OK.
- **Any prompt becomes a real brief**: new `empathiser` (who wants it, who it's for → `person.md`) and
  `producer` (one-liner or rant → full brief with kind, scope, acceptance criteria, assumptions, ≤ 3 questions).
- **Research wide then deep**: new `research-lead` surveys every aspect and lists deep-dive questions for
  `researcher`s.
- **Playbooks** (`playbooks/<kind>/`, replaces `templates/`): per-kind plan, connectors, departments, skills,
  quality rubric and gates for website, web-app, game-web, game-roblox, game-unity, 3d-blender and tool;
  `bridge/playbooks.py` (detect kind, run gates). Named "playbooks" so "workstation" stays CDESK's word.
- **Anti-slop websites**: taste guide with 8 design directions, `playbooks/website/checks/slop.py` (AI copy
  phrases, purple-blue gradients, emoji bullets, template layouts), and a critic loop in final review
  (rubric + empathiser "feels made for me" score, max 2 rounds).
- Worked examples (one-liner, rant, vague idea → person + brief) in `docs/examples/`.
- New team members: **animator** (motion and game feel) and **librarian** (shared `library/` of reusable
  code, assets and lessons across projects). New skills: `design`, `animation`, `library`.
- Added an external Git checkout queue with Claude and Codex, automatic transfer on usage exhaustion, paired reviews and CDESK F9 controls. Existing Studio projects keep their original workflow.
- **Cost control**: `bridge/usage.py` measures every worker's tokens from Claude Code transcripts and
  prices them (API-equivalent estimate, prices in `studio.config.json`). Budgets per worker, department,
  project and run warn at 80 % and pause at the limit. A budget never pauses the Director (found live:
  it froze the session for an hour).
- **Receipts**: the hook records every shell command's exit code and output tail (PostToolUse /
  PostToolUseFailure); verified tasks need evidence files.
- **Streamer mode**: `overlay/` — OBS overlay (3 layouts), a local control page, and Twitch `!vote` polls
  that only the streamer can apply.
- **Environments**: connector presets in `environments/` (core, web-app, game-web, game-roblox, game-unity,
  3d-blender, research-docs); `department_spawn(environment=...)`; `python bridge/envs.py check <env>`.
- **Windows setup**: `bridge/doctor.py` health check and `install.ps1`.
- **Templates** for game-web, Roblox, Unity and web apps that the planner starts from.
- **Redirect now works for real** (found in live tests): agents rightly ignore instructions that arrive
  inside a blocked tool call, so a redirect now *holds* the worker (every call blocked) and the Director
  delivers the new instructions over a trusted channel — SendMessage to a subagent (it resumes with its
  context) or typed input to a department — then releases it. New bridge tools `worker_inbox`, `worker_ack`;
  new worker state `redirected`.
- Studio agents know `STUDIO CONTROL` messages come from the user via the studio's own hook.
- A held or stopped worker can always deliver its final report.
- Hook messages are written as UTF-8 (no garbled characters on Windows).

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

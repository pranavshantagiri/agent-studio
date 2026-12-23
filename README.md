# Agent Studio

Type an idea. A Director agent plans it, runs a team of AI agents in parallel, tests the result, fixes what breaks
and hands you a finished project. It runs inside Claude Code, on Windows.

[![A camera flies through a wooden cabinet of seven rooms, one for each part of the studio](docs/media/studio-tour.webp)](docs/examples/studio-tour)

That tour is itself something the studio makes: one offline HTML file, or an editable PowerPoint. Download the repository and
open [`docs/examples/studio-tour/deck.html`](docs/examples/studio-tour/deck.html), then press the right arrow.

**Want to help build it?** The studio has no Unreal Engine playbook, has never run on a Mac, and needs people who know their tools.
See [good places to start](#help-build-it).

> **Agent Studio vs CDESK.** Agent Studio is the *crew and the method*: agents, skills, playbooks and a small
> Python bridge that run inside Claude Code. [CDESK](https://github.com/pranavshantagiri/CDESK) is the
> *building and the monitors*: a Rust terminal workspace that keeps sessions alive and lets you watch and type
> into them. They talk only through `docs/CONTROL.md`; each works without the other.

## Claude and Codex on an existing checkout

From Agent Studio, point the launcher at a trusted Git project with an initial commit.
The pair command runs a writer and then a read-only review. It leaves edits local.

```powershell
.\studio.ps1 -Repo C:\work\example -Action pair -Provider claude "Add a regression test for empty input"
.\studio.ps1 -Repo C:\work\example -Action status
```

Open CDESK and press **F9** to monitor or steer these workers.
See [existing projects](docs/EXTERNAL.md) for resuming, queueing and usage limits.

## Use it

In the Claude desktop app (Code tab), open this folder and type:
```
/studio a habit tracker web app with streaks and dark mode
```
Or from a terminal:
```powershell
cd $HOME\Desktop\agent-studio
.\studio.ps1 "a habit tracker web app with streaks and dark mode"
```

| Command | What it does |
|---|---|
| `/studio <idea>` | New project. Up to 3 quick questions if the idea is vague. |
| `/studio --auto <idea>` | No questions — fully hands-off. |
| `/studio --review <idea>` | Stops for your OK after the plan and after each phase. |
| `/studio --floor <idea>` | Force the studio floor (departments live in CDESK). |
| `/studio --lite <idea>` | Never use the floor (cheapest). |
| `/studio resume <slug>` | Continue a stopped project. |
| `/studio status` | Status of every project. |
| `/studio help` | What to type, and what to do when something goes wrong ([docs/HELP.md](docs/HELP.md)). |
| `/ppt <what you want>` | A designed, editable PowerPoint file with camera flights between slides. |
| `/ppt <what you want> --plain` | Ordinary PowerPoint slides, with real charts and tables. |
| `/ppt --fly talk.pptx` | A flying copy of a PowerPoint you already have. |
| `/zoom <what you want>` | A zooming, Prezi-style presentation as one offline HTML file. |
| `/no-ai-credit [idea]` | No AI co-author lines in your commits, from the start or cleaned up afterwards. |
| `/swarm <job>` | "Swarm it": split a job into parallel agents right now. |

Each idea is built in `projects/<slug>/`, its own git repo with a commit per phase.

## What makes it different
- **Windows-native**: runs on PowerShell + CDESK terminals. `python bridge/doctor.py` checks your setup;
  `install.ps1 -Env game-web` prepares a connector set.
- **Steer, not just watch**: pause, resume, stop or redirect any worker (`studioctl`, CDESK F9, overlay).
- **Cost control**: live spend per worker/department/project (`python bridge/usage.py`), budgets that pause
  workers automatically (`budgets` in `studio.config.json`). Spend is an API-list-price estimate.
- **Receipts**: every command a worker runs is logged with its exit code; tasks count as verified only with
  evidence.
- **Streamer mode**: `python overlay/server.py [--twitch CHANNEL]` → add `http://127.0.0.1:7777/` as an OBS
  Browser Source; steer from `/control`. Chat can vote on options you write; nothing reaches agents
  until you click Apply. See `overlay/README.md`.
- **Environments**: `environments/<name>/` connector presets (Playwright, Roblox Studio, Unity, Blender…),
  chosen per department by the planner. `python bridge/envs.py list`.

## The pipeline

```
 Idea
  │
 P0 Kickoff ─── Director: brief, ≤3 questions, project folder + git repo
 P1 Research ── researcher ×1–3 in parallel (only if needed)
 P2 Plan ────── planner → spec.md + plan.json (phases → sub-phases → departments → tasks)
  │               Director validates deps, cycles, file ownership; picks the mode
  ▼
 P3 Execute
  ├─ subagents: waves of ≤4 parallel agents, each owning its own files
  └─ floor:     P1 foundation by subagents, then department sessions in CDESK
                (gameplay ‖ art ‖ world ‖ audio …), each swarming its own subagents,
                talking through the team channel, Director routing and checking in
  │  phase gate: tester verifies ──fail──► debugger ► tester (≤3 tries)
  ▼
 P4 Verify ──── tester (definition of done) ‖ reviewer (spec, bugs, security)
 P5 Deliver ─── README, run command, report, next ideas
```

**The studio floor is used when** you pass `--floor`, or the plan has ≥ 3 departments and ≥ 12 tasks
and CDESK is built. Otherwise everything runs as subagents inside one session.

## The team

| Agent | Model | Role |
|---|---|---|
| Director (main session) | your choice | Plans the run, delegates, routes, verifies, reports |
| **empathiser** | main | Who wants it and who it's for (`person.md`); checks the result feels like theirs |
| **producer** | main | Turns a one-liner or a rant into a full brief; picks the playbook |
| **research-lead** | Sonnet | Surveys every aspect, then lists deep-dive questions for researchers |
| **planner** | main | Spec + phased plan with departments, file ownership, acceptance criteria |
| **designer** | main | Visual/UX direction and UI files |
| **reviewer** | main | Final critical review |
| **animator** | main | Motion, game feel, UI transitions (`animation` skill) |
| **librarian** | Sonnet | Shared `library/` of reusable code, assets and lessons: finds before, harvests after |
| **builder** | Sonnet | Implements one task in its own files, self-checks |
| **tester** | Sonnet | Runs things to verify; never fixes code |
| **debugger** | Sonnet | Root-causes and fixes failures |
| **researcher** | Sonnet | Libraries, APIs, docs; read-only |
| Department leads | Sonnet (config) | Live CDESK sessions on the floor, one per department |

Limits: ≤ 4 subagents at once, ≤ 4 departments on the floor (`max_departments`). More agents cost
more and can freeze a PC; xQc's crashed at 53.

## Presentations

One idea, two files. `/zoom` makes a page where a camera flies around one big picture. `/ppt` makes the same thing for
PowerPoint: the words, pictures and notes are real objects you can edit, and the Morph transition flies the camera.

![The deep-sea example playing in PowerPoint, from a paper boat down to an anglerfish](docs/media/powerpoint.webp)

| Example | In the browser | In PowerPoint | How the art was made |
|---|---|---|---|
| How the studio works | [deck.html](docs/examples/studio-tour/deck.html) | [deck.pptx](docs/examples/studio-tour/deck.pptx) | [scene.py](docs/examples/studio-tour/scene.py) |
| How deep is the sea? | [deck.html](docs/examples/deep-sea/deck.html) | [deck.pptx](docs/examples/deep-sea/deck.pptx) | [scene.py](docs/examples/deep-sea/scene.py) |

### Bigger canvases

A canvas can hold a whole journey. This one follows a red shipping container from a factory to a shop, 11 stops on one picture:

![The camera flying over a tabletop world: factory, lorry, port, ship, train, town and shop](docs/media/the-box.webp)

Open it: [deck.html](docs/examples/the-box/deck.html), [deck.pptx](docs/examples/the-box/deck.pptx), and the scene as code,
[world.py](docs/examples/the-box/world.py).

### Ordinary slides, and making them fly

`/ppt <topic> --plain` makes normal slides. The charts, tables, words and notes can all be edited in PowerPoint, and it can
copy the colours and fonts of a deck you already have.

![Nine slides about shipping containers: a red box on a crane, the number 194,582, a cargo ship, two charts, road, rail and sea, four steps and a table](docs/media/slides.webp)

`/ppt --fly talk.pptx` takes any finished PowerPoint, lays its slides on one board and flies between them:

![The same slides on one board, with the camera moving from slide to slide in PowerPoint](docs/media/flying.webp)

Open the example: [slides.pptx](docs/examples/the-box/slides.pptx), [the flying copy](docs/examples/the-box/slides-flying.pptx),
and [the file they were made from](docs/examples/the-box/slides.json).

The zoom decks' pictures are real 3D scenes, built and lit by a short Python file in [Blender](https://www.blender.org), so an agent can
make a new one for your topic. Without Blender, decks use your photos or drawn art.

For a bigger deck, `/studio a zooming presentation about <topic>` puts a crew on it: one agent makes the canvas and others each
write a stop at the same time. How that works: [docs/ZOOM-DECK.md](docs/ZOOM-DECK.md). The skill is also available
by itself: [zoom-deck](https://github.com/pranavshantagiri/zoom-deck).

## The bridge: `studio-bridge` ↔ CDESK

`bridge/studio_bridge.py` is an MCP server with no dependencies, registered in `.mcp.json`.
Claude asks once to enable it the first time you open this folder.

| Tool | Does |
|---|---|
| `studio_projects`, `studio_board` | Project list; task board (✓ ✗ ·) with departments |
| `channel_post`, `channel_read` | Shared team channel per project (`.studio/channel.jsonl`) |
| `cdesk_hosts` | CDESK hosts, tagged with their studio department |
| `department_spawn` | Start a department lead as a persistent Claude session in a `cdeskd` host |
| `department_peek` | Read its current screen; flags when it waits for your approval |
| `department_send` | Type orders into it. **Refuses** if a permission or trust prompt is showing |
| `department_stop` | Stop it |

**Watching the floor:** run `.\cdesk.cmd` in CDESK, press **F8**, and open the department hosts in
tabs or split panes. Approve their permission prompts there; the Director never does it for you.

Setup: CDESK's host must be built once (`cargo build --locked -p cdesk-daemon` in CDESK). Paths
and limits live in `studio.config.json`:
```json
{ "cdeskd": "...\\CDESK\\target\\debug\\cdeskd.exe", "claude": "claude.exe",
  "max_departments": 4, "department_model": "sonnet" }
```

## See and steer every worker

Every worker is tracked automatically by Claude Code hooks (`bridge/hook.py`, registered in
`.claude/settings.json`). That covers the Director, each department lead, and every subagent
(builder, tester, …), including subagents that departments swarm. You see each one's task, its
instructions, what it's doing right now, and its full activity log.

You can give orders to one worker, a type, a department, a project or everyone:

| Order | Effect (at the worker's next tool call) |
|---|---|
| **pause** | Held right there. Uses no tokens until you resume. |
| **resume** | Carries on. |
| **stop** | Told to stop and report what's done and what's left. |
| **redirect** "…" | Held immediately; the Director hands it your new instructions and it carries on with them. |

Where to do it:
- **CDESK**: press **F9** (Studio screen). Keys: `p` pause, `r` resume, `s` stop, `e` redirect,
  `P`/`R` pause/resume all, Enter on a department opens its live terminal.
- **Terminal**: `.\studio.ps1 -Watch` for a live view, or
  `python bridge\studioctl.py pause type:builder`, `... say dept:art "make it darker"`, `... stop all`.
- **Just tell the Director** in chat ("pause the tester", "tell gameplay to use WASD"). It uses the
  same controls (`worker_control`).

Protocol: [docs/CONTROL.md](docs/CONTROL.md). Live state is in `.runtime/` (not committed).

## Project memory (`projects/<slug>/.studio/`)
`brief.md` · `research.md` · `spec.md` · `design.md` · `plan.json` · `state.json` · `log.md` ·
`channel.jsonl` · `departments.json` · `departments/<name>.md` (standing orders)

## Develop the studio
```powershell
python -m unittest discover -s tests -v
```
The CDESK tests start real `cdeskd` hosts running `cmd.exe` (never Claude) and stop them.
They're skipped if CDESK isn't built. See `CHANGELOG.md`.

## Connect more tools (MCP)
Every agent inherits the MCP servers connected to Claude Code. Add a browser for testing web apps,
Blender for 3D, Figma for design, Roblox Studio for Roblox games, and the whole team gains that
ability. Use the Claude app's connector settings or `claude mcp add`.

## Help build it

The studio is only as good as what it knows about each kind of project. If you know a tool well, you can teach it to every
agent, often without writing code: a playbook is a few Markdown and JSON files.

![Commands running in a terminal: health check, building a deck, exporting PowerPoint, and removing AI credit](docs/media/commands.webp)

| Wanted | You should know |
|---|---|
| **Unreal Engine playbook** and connector | Unreal 5, Blueprints or C++ |
| **Unity and Roblox**, proven on real projects | either engine |
| **Mac and Linux support** | shell scripts, Claude Code |
| **Decks in Safari, Firefox and Keynote** | nothing, just have them |
| **More art kits** for decks | Blender and Python |
| **A second-screen presenter view** | plain JavaScript |

Start with [CONTRIBUTING.md](CONTRIBUTING.md), see everything planned in [ROADMAP.md](ROADMAP.md), or pick a
[good first issue](https://github.com/pranavshantagiri/agent-studio/issues?q=is%3Aopen+label%3A%22good+first+issue%22).

## Licence

[MIT](LICENSE). The writing guide in `.claude/skills/taste-copywriting` is from
[Taste Skill](https://github.com/Leonxlnx/taste-skill) (MIT). The examples embed Bricolage Grotesque, Familjen Grotesk and
Anybody under the SIL Open Font License; each licence is beside its font.

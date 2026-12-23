# Agent Studio help

Type these in Claude Code with this folder open. You don't need a polished prompt: a rough sentence is enough.

## Which one do I want?

| I want to... | Type |
|---|---|
| Build something new, start to finish | `/studio <idea>` |
| The same, but approve each step | `/studio --review <idea>` |
| Do one job quickly with several agents | `/swarm <job>` |
| Make a PowerPoint file that flies | `/ppt <what presentation you want>` |
| Make ordinary PowerPoint slides | `/ppt <what you want> --plain` |
| Make a PowerPoint you already have fly | `/ppt --fly talk.pptx` |
| Make a zooming presentation for the browser | `/zoom <what presentation you want>` |
| Make a zooming presentation with a whole crew | `/studio a zooming presentation about <topic>` |
| Keep AI credit out of commits, or remove it | `/no-ai-credit` |
| Continue a project that stopped | `/studio resume <name>` |
| See all projects | `/studio status` |
| See this help | `/studio help` |

`/studio` runs to the end by itself after up to 3 questions at the start. Options: `--auto` skips those questions,
`--review` stops for your OK after the plan and after each phase, `--floor` runs departments as live sessions in CDESK, `--lite` never
does (cheapest). A crew costs more than a single agent, so start small if you are unsure.

## While it's working

Just say it in the chat: "pause the tester", "make it darker", "stop everything". To watch every worker, run
`.\studio.ps1 -Watch`, or press F9 in CDESK. If a department waits for a permission prompt, only you can answer it.

## Zooming presentations

- **Only have a topic?** `/zoom how vaccines work, for class 9, about 6 stops`. You get the whole talk: text, visuals
  and speaker notes.
- **Have the content already?** `/zoom` plus your text, or the path to your notes and photos. Your facts are kept, and
  you're told what was shortened or left out.
- Agents are told not to invent figures or quotes. Check the facts before you present anyway.
- `/zoom-deck` is the same command.
- **You get** `deck.html`, one file that opens in a browser and works offline.
- **Change it** by asking ("make the third stop shorter"). Edit `map.json` and `stops/`, not `deck.html`, which is
  regenerated. A quick deck has a `deck.json` to edit instead.

| Key | Does |
|---|---|
| Right / Left | Next / back |
| O | The whole map |
| N | Speaker notes (your audience can see them too) |
| F | Full screen |
| Mouse wheel, drag | Look around; Right returns to the talk |

Try the examples: open `docs/examples/studio-tour/deck.html`, `docs/examples/deep-sea/deck.html`, or the biggest,
`docs/examples/the-box/deck.html`. The same folder has ordinary slides (`slides.pptx`) and their flying copy.

## PowerPoint

`/ppt why we should switch to solar, 6 slides, for the school board` gives you `deck.pptx`. Text, pictures, links and speaker
notes are real PowerPoint objects that you can edit. The scene behind them is one picture, and the Morph transition flies
across it. PowerPoint 2019, 2021 and Microsoft 365 play the flight; older versions show a fade.

**Ordinary slides.** Add `--plain`, or just say "normal slides". You get `slides.pptx` with editable charts, tables, text and
notes, in one of four styles or in the colours and fonts of a deck you already have.

**Make any deck fly.** `/ppt --fly talk.pptx` lays its slides on one board and moves a camera between them. You get a copy,
`talk-flying.pptx`; your file isn't changed. It takes pictures of the slides with PowerPoint on Windows. The board is a
picture, so to change a slide, edit the original and run it again.

Already have a zoom deck? `python .claude/skills/zoom-deck/scripts/to_pptx.py <deck folder>`. It needs
`python -m pip install python-pptx pillow`. A .pptx uses fonts from the computer it opens on, so choose them with
`--heading "Arial Black"` and `--body "Segoe UI"`, then look through the slides once.

## No AI credit in your commits

- **At the start**: `/no-ai-credit <your idea>` builds it with no "Co-Authored-By" or "Generated with" lines, ever.
- **At the end**: `/no-ai-credit` removes those lines from commits you haven't pushed, and keeps a backup branch.
- **Already pushed?** It asks first, because removing them rewrites public history.
- `/no-ai-credit undo` turns it off. People who co-wrote a commit are never removed.

## From PowerShell

```powershell
.\studio.ps1 "a habit tracker with streaks"
.\studio.ps1 -Deck "how coffee gets from farm to cup"
.\studio.ps1 -Review "a budget planner"
.\studio.ps1 -Swarm "add sound effects to every button"
.\studio.ps1 -Status
.\studio.ps1 -Help
```

## Something's wrong

| Problem | Try |
|---|---|
| Not sure the setup is right | `python bridge/doctor.py` lists what is missing and how to fix it |
| `/studio` or `/zoom` isn't recognised | Open Claude Code in the Agent Studio folder, in a new session |
| A run stopped half way | `/studio resume <name>` |
| A deck won't build | Run `python .claude/skills/zoom-deck/scripts/assemble.py <deck folder> --check`; each error names the file to fix |
| An agent is stuck or doing the wrong thing | Tell the chat, or `python bridge/studioctl.py stop all` |

More: [README](../README.md), [how zoom decks are split up](ZOOM-DECK.md), [steering workers](CONTROL.md).

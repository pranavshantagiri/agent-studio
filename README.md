# Agent Studio

Type an idea and a small team of AI agents plans it, builds it and tests it, inside Claude Code on Windows. You can watch any of them, pause them, or tell them they're doing it wrong.

[![A camera flies through a wooden cabinet of seven rooms, one for each part of the studio](docs/media/studio-tour.webp)](docs/examples/studio-tour)

**Where it stands:** the pieces work and are tested, and the presentation tools are the most finished part. The full run from one idea to a finished project hasn't gone all the way through yet.

## Try it

You need [Claude Code](https://code.claude.com/docs) and Python. Download this repo, open the folder in Claude Code and type:

```
/studio a habit tracker web app with streaks and dark mode
```

It asks up to three questions, writes a plan, then starts building in `projects/`. `python bridge/doctor.py` tells you if something is missing.

| Command | What you get |
|---|---|
| `/studio <idea>` | A new project |
| `/studio --review <idea>` | The same, but it waits for your OK after each step |
| `/studio resume <name>` | Carry on with a stopped one |
| `/ppt <topic>` | A PowerPoint with camera moves, still editable |
| `/ppt --fly talk.pptx` | Your own PowerPoint, flying |
| `/zoom <topic>` | A zooming presentation in one HTML file |

## How it works

- **The Director** is your main Claude session. It splits the plan into tasks and hands them out, at most four at a time.
- **Every file has one owner**, because two agents editing the same file overwrite each other.
- **The tester isn't the builder.** The one who wrote it is bad at doubting it.
- **You can step in.** `.\studio.ps1 -Watch` shows what everyone is doing. Pause, stop or redirect one agent, or all of them.
- **It counts the cost.** Set a budget and agents pause when they reach it. The figure is an estimate from list prices.

[Every command, agent and setting](docs/REFERENCE.md) · [when something goes wrong](docs/HELP.md)

## The presentations

One picture, and a camera that flies around it. This one follows a red shipping container from the factory to the shop:

![The camera flying over a tabletop world: factory, lorry, port, ship, train, town and shop](docs/media/the-box.webp)

The scene is real 3D, built in Blender by [a short Python file](docs/examples/the-box/world.py). Open it [in the browser](docs/examples/the-box/deck.html) or [in PowerPoint](docs/examples/the-box/deck.pptx).

Only want this part? It's also on its own: [zoom-deck](https://github.com/pranavshantagiri/zoom-deck).

## With CDESK

[CDESK](https://github.com/pranavshantagiri/CDESK) is my terminal app that keeps agents running after you close the window. If you have it, press **F9** there to watch and steer the team. Neither needs the other.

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

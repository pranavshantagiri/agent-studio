# Contributing

Thanks for looking. You don't need to understand the whole studio to improve one part of it.

## Pick something

| If you know | Work on | Where |
|---|---|---|
| A game engine, framework or craft | A playbook: what a good project of that kind needs, and how to check it | `playbooks/<kind>/` |
| A tool with an MCP server | A connector preset | `environments/<name>/` |
| Python | The bridge, hooks, budgets and tests | `bridge/`, `tests/` |
| JavaScript | The presentation engine, one file with no dependencies | `.claude/skills/zoom-deck/assets/template.html` |
| Blender | Art kits for decks | `.claude/skills/zoom-deck/scripts/diorama.py` |
| Writing or design | Agent instructions and taste guides | `.claude/agents/`, `.claude/skills/` |

Issues marked [good first issue](https://github.com/pranavshantagiri/agent-studio/labels/good%20first%20issue) are small and described in
full. Comment on one before you start, so two people don't do the same work. For a big idea, open an issue first.

## Set up

You need Python 3.11 or newer and Git. Claude Code is only needed to run the agents, not to work on the code.

```
git clone https://github.com/pranavshantagiri/agent-studio
cd agent-studio
python -m pip install python-pptx pillow
python -m unittest discover -s tests
```

Tests that need CDESK or PowerPoint tools skip themselves if those aren't installed. `python bridge/doctor.py` tells you
what your computer is missing for real runs.

## Add a playbook

Copy the closest folder in `playbooks/`. `playbook.json` holds the words that identify this kind of project, its connectors, team and
checks. `plan.md` is the usual order of work, `quality.md` is how a reviewer scores it, and `taste.md` is what good looks like.
Then add it to `tests/test_playbooks.py`.

The best playbooks come from finished projects. Write what went wrong for you, with the version you used, and link the official
docs. Mark anything you haven't tried as untested.

## Send a pull request

1. One change per pull request, with a line in `CHANGELOG.md`.
2. Run the tests. If you changed something you can see, add a screenshot.
3. Say what you tested and what you didn't. "I couldn't test this on Windows" is useful.

AI-written changes are fine if you have read them, run them and can explain them. Please don't add packages to `bridge/` or the
presentation engine; staying free of them is why both work anywhere. Only add art, fonts and text that you have the right to share.

Be kind. Assume the other person is trying to help.

# Playbook: zooming presentation

Environment: `web-app` (someone has to look at the deck in a browser). Files, formats and the assembler:
`docs/ZOOM-DECK.md`. Drawing and field reference: `.claude/skills/zoom-deck/`. All in the studio folder, so give
agents full paths. Output is one offline `deck.html`, and `deck.pptx` from `scripts/to_pptx.py` when they want PowerPoint.

A deck of 5 stops or fewer with simple content doesn't need a crew: one `designer` task following the skill is enough.

## Departments and owned files
| Department | Owns | Notes |
|---|---|---|
| canvas (designer) | `map.json`, `world.svg`, `decor/` | one task, one agent; finishes before any stop starts |
| stops (builder) | `stops/<id>/` | one task per stop, up to 4 at once; `designer` for a stop that is mostly picture |
| qa (tester) | `.studio/qa/`, `.studio/evidence/` | screenshots, rehearsal |

`animator` has no folder of its own: its task owns `stops/` and `map.json` in phase 4, after every stop is finished.

## Phases (gate in brackets)
1. **Story**: `.studio/story.md`: the one thing the audience should remember, then one point per stop in order, each
   with its source (the user's material, a reference, or common knowledge). [no point without a source; no invented figures]
2. **Canvas**: the picture, plots and route; stops show as placeholders (`--allow-missing`). The designer records each
   plot's calm area, background colour and ink in `.studio/design.md`. [the overview reads as one picture; "pieces fit"]
3. **Stops, in parallel**: each author gets the plot's `point`, its lines from story.md and its calm area, and delivers
   text, something to look at and speaker notes. [audit empty; every stop seen]
4. **Motion**: `animator` makes entrances, `step` order, loops and `speed` consistent. [rehearsal feels calm]
5. **Rehearsal**: the final gates, then the critic loop against `quality.md`. [all gates green]

Phase 1 has no `map.json` yet, so the playbook's automatic gates start with phase 2.

## Example task for one stop
```json
{ "id": "P3-T2", "agent": "builder", "department": "stops", "title": "Stop: test-lab",
  "owns": ["stops/test-lab/"], "depends_on": ["P2-T1"],
  "instructions": "Write stops/test-lab/stop.json for the plot 'test-lab' in map.json. Use its lines in .studio/story.md and its calm area and ink in .studio/design.md. Format: <studio>/docs/ZOOM-DECK.md.",
  "acceptance": ["assemble.py --check --allow-missing passes", "zoomDeck.audit() lists nothing for test-lab", "title states the point; notes say what the speaker adds"] }
```

## Typical acceptance criteria
- Every stop has a title that makes a claim, something to look at, and notes. At most 45 words on screen per stop.
- Swapping two stops would break the picture. If not, the picture isn't doing any work.
- Every figure, name and quote traces to story.md.
- `deck.html` works from disk with no network.

## Pitfalls
- Writing stops before the canvas is settled: the calm areas move and the text lands on art.
- Two agents editing `map.json`. A stop author who needs more room reports `NEEDS:` and the canvas owner changes it.
- Editing `deck.json` or `deck.html` by hand: the next build overwrites it.
- Judging the art only from the overview. Look at it from inside every stop.

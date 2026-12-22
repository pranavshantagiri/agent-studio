---
name: ppt
description: Makes a finished, designed PowerPoint file (.pptx) from a topic or the user's own content, with editable text, speaker notes and camera flights between slides using Morph. Use when the user types /ppt <what presentation they want>, or asks for a PPT, PowerPoint, .pptx or slides made with the studio.
argument-hint: "<what presentation you want>" [--plain] [+ your notes, files or photos]
---

# /ppt

The user wants: `$ARGUMENTS`. With nothing typed, ask what it is about and who it's for.

1. Follow `.claude/skills/zoom-deck/SKILL.md` (studio folder) from step 1 through its checks. Same content rules, same
   art direction. This gives a `deck.json`, or a `map.json` with stops, and a `deck.html`.
   With `--plain`, or for a report that people read at a desk, keep one scene but avoid dives and long flights.
2. `python .claude/skills/zoom-deck/scripts/to_pptx.py <deck folder>` writes `deck.pptx` beside it. It needs
   `python-pptx` and `pillow`; if they're missing, ask before installing.
3. **Fonts**: a .pptx can't carry the deck's embedded font. Pick a heading and body font the presenter's computer has
   with `--heading` and `--body`; the default is chosen from the theme.
4. **Look at every slide** at full size. On Windows with PowerPoint, export slides as pictures; otherwise use LibreOffice.
   Check wrapping first: the substitute font is wider or narrower than the web one. Fix the deck, not the .pptx, and rebuild.
5. Hand over `deck.pptx` and `deck.html`. Say that PowerPoint 2019, 2021 or Microsoft 365 plays the flights and that other
   versions show a fade; that text, pictures and notes are editable; and that the canvas behind them is one picture.

Changing an existing .pptx is a different job: use a PowerPoint editing skill if there is one.

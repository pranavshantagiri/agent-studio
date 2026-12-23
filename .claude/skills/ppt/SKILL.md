---
name: ppt
description: Makes a finished, designed PowerPoint file (.pptx) from a topic or the user's own content, with editable text, charts, tables and speaker notes. Makes ordinary slides, or a scene with camera flights between slides, and can make an existing .pptx fly. Use when the user types /ppt <what presentation they want>, or asks for a PPT, PowerPoint, .pptx or slides made with the studio.
argument-hint: "<what presentation you want>" [--plain | --fly file.pptx] [+ your notes, files or photos]
---

# /ppt

The user wants: `$ARGUMENTS`. With nothing typed, ask what it is about and who it's for.

`SKILL` below is `.claude/skills/zoom-deck` in the studio folder. All three ways need `python-pptx` and `pillow`; if they're
missing, ask before installing.

## Which one

- **Ordinary slides**: `--plain`, or the words "normal", "simple" or "ordinary", or slides with charts and tables, or
  something people read at a desk.
- **A scene with flights**: everything else.
- **Make this file fly**: `--fly file.pptx`, or a finished .pptx and a wish for zooming.

## Ordinary slides

1. Settle the audience, the one thing they should remember, and the length: about one slide for each 1.5 to 2 minutes.
   Read `SKILL/references/slides-format.md` and the `art-direction` skill.
2. Write `slides.json` in the user's folder with its pictures beside it. Choose each slide's kind from what it says, and vary
   them. Only use facts, numbers and quotes the user gave you or that you looked up; put where they came from in `source`.
   Give the cover, the end and one or two in between a picture that fills the slide (make one with `SKILL/scripts/diorama.py`, or
   use the user's photos), and mix light, bold and dark slides. Write notes for every slide. If the user has a deck they like, or a company one, use `match`.
3. `python SKILL/scripts/make_pptx.py slides.json`. Fix every error, and the warnings too, or know why one is fine.
4. Look at every slide (below), then hand over `slides.pptx`. Say that everything on it is editable, charts included.
   Offer the flying version once.

## A scene with flights

1. Follow `SKILL/SKILL.md` from step 1 through its checks. This gives a `deck.json`, or a `map.json` with stops, and a
   `deck.html`.
2. `python SKILL/scripts/to_pptx.py <deck folder>` writes `deck.pptx` beside it. Pick fonts the presenter's computer has
   with `--heading` and `--body`: a .pptx can't carry the deck's embedded font.
3. Look at every slide. Fix the deck, not the .pptx, and rebuild.
4. Hand over `deck.pptx` and `deck.html`. Say that text, pictures and notes are editable and the canvas is one picture.

## Make a file fly

1. `python SKILL/scripts/fly_pptx.py file.pptx` writes `file-flying.pptx`. It never changes the original. `--html FOLDER`
   also makes a browser version, and `--colour "#0f2b33"` sets the board: take a colour from the deck.
2. Without PowerPoint on Windows, ask the user to export the slides as pictures and use `--pictures FOLDER`.
3. Tell the user: the board is a picture, so after editing a slide they should edit the original and run this again.

## Looking at it

Look at every slide at full size. On Windows with PowerPoint, export slides as pictures; otherwise use LibreOffice. Check
wrapping first, because fonts differ between computers. If you can't look, say so.

PowerPoint 2019, 2021 and Microsoft 365 play the flights. Other versions show a fade.

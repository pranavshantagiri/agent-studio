---
name: library
description: The studio's shared library of reusable code, assets, prompts and lessons across all projects (library/ in the studio folder) — how to search it, how to add entries, and the entry format. Used by the librarian agent; any agent may read it. Use directly when the user asks what the studio already has or to save something for reuse.
---

# Studio library

Layout (studio folder):
```
library/
  INDEX.md          one line per entry: - [name](entries/<name>/) — kind — stack — one-line use
  lessons.md        dated lessons: problem → cause → fix (newest first)
  entries/<name>/
    README.md       what, when to use, how to adapt, source project, license, verified-by
    ...files        the reusable code/assets themselves, small and self-contained
```
`kind` is one of: component, system, shader, animation, test-harness, prompt, asset, config, template.

## Search
1. `grep -i` INDEX.md for the stack and feature words; then open the matching entries' READMEs.
2. Check `lessons.md` for the stack — past mistakes are the cheapest thing to reuse.
3. Report matches with paths and how to adapt; never edit an entry while searching.

## Add (harvest)
- Only pieces that worked and were verified (evidence exists) and that are general (no project names,
  hard-coded content or secrets). Strip project-specific bits; keep it small.
- Entry name: lowercase-dashes, e.g. `phaser-platformer-controller`. README must state source project,
  date, license (own work = the user's; external code: its license and URL), and how it was verified.
- Add one INDEX line, alphabetically within its kind. Update an existing entry instead of duplicating.

## Never
Copy secrets/keys/personal data, code whose license forbids reuse, or large binary assets (> 2 MB —
reference them instead).

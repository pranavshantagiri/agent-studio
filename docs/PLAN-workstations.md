# Plan: workstations, anti-slop websites, brief expansion

Goal: any prompt, whether a one-liner ("make me a site for my barber shop") or a rant ("every portfolio
site looks the same AI garbage, I want mine to actually feel like me"), becomes a project that gets
care specific to its kind, and the output doesn't look AI-made.

## 1. Brief expansion: a new `producer` agent (Phase 0)
Input: the user's words, verbatim. Output: `.studio/brief.md` in this structure:

| Section | What it holds |
|---|---|
| **What you said** | The prompt, verbatim |
| **What we heard** | The intent behind it. A rant becomes requirements: "slow and ugly" means a performance budget and a design pass; "looks like AI" means the anti-slop rules are on |
| **Kind** | Which workstation runs it (website, web-app, game-web, game-roblox, game-unity, 3d, tool), plus the confidence of that guess |
| **Audience and feel** | Who it's for, 3 mood words, 1–2 real references |
| **Must / Won't** | Scope, and non-goals, so the team doesn't overbuild |
| **Content** | Real copy and the assets we have; anything missing is listed as a placeholder for the user, never lorem ipsum |
| **How we'll know it's good** | 5–8 checkable acceptance criteria. The workstation's quality bar is added on top |
| **Assumptions** | Every default we chose, so the user can overrule one with one line |

Rules:
- At most 3 questions, and only ones whose answer changes the build (e.g. a brand name or real content).
- Everything else gets an opinionated default, written under Assumptions.
- The user sees a 5-line summary and the work continues.

## 2. Workstations: one per kind of project
`workstations/<kind>/` replaces today's separate `templates/` and `environments/` choice with one bundle:
```
workstation.json   kind, environment (connectors), departments + agents, skills to load,
                   quality gates (commands), rubric file
plan.md            phase skeleton (from today's templates)
quality.md         the bar: what "good" means for this kind, with a scored rubric
taste.md           direction archetypes + references + banned patterns (anti-slop)
checks/            automated gate scripts (run by the tester)
```
Kinds:
- **First:** website (marketing/portfolio/landing), web-app, game-web
- **Moved over from today's templates:** game-roblox, game-unity, 3d-blender
- **New:** tool/CLI

The planner reads the workstation. The Director runs its gates at every phase gate. The librarian searches the library by kind.

## 3. The website workstation: anti-slop
- **Direction before pixels:**
  - The designer picks 1 of ~8 distinct archetypes in `taste.md`: editorial, brutalist, Swiss grid, playful/illustrated, luxury minimal, retro/terminal, organic/craft, bold product.
  - The pick must fit the brief's mood words, and the designer writes `design.md` before any page.
- **Banned patterns:** `checks/slop.py` scans the built HTML, CSS and copy and fails the gate on:
  - **Visual:** purple-blue hero gradients; the hero + 3-icon-cards + testimonial + CTA stack; emoji as bullets; centre-aligned everything; one font for everything; glassmorphism on everything.
  - **Copy:** "unlock / elevate / seamless / revolutionize / in today's fast-paced world", lorem ipsum, fake testimonials and fake logos.
- **Real content:** copy comes from the brief in the user's own voice. Images are the user's own or clearly marked placeholders.
- **Quality gates (tester):**
  - Screenshots at 375 / 768 / 1440 px
  - Lighthouse performance and accessibility ≥ 90, if `npx lighthouse` is available
  - axe: 0 serious issues, via the Playwright MCP
  - No console errors
  - All links work
- **Critic loop:**
  - A reviewer pass scores the screenshots against `quality.md`: distinctiveness, hierarchy, typography, spacing, copy specificity, brief fit (0–5 each).
  - Below 4 on any → back to the designer with specific notes, at most 2 rounds.
  - The scores and screenshots go into `.studio/evidence/`.

## 4. Build order
1. `producer` agent + Phase 0 rewrite + brief format
2. Workstation format + `bridge/workstations.py` (load, gates); migrate today's templates/environments
3. Website workstation: taste.md, quality.md, `checks/slop.py`, gate wiring, critic loop
4. web-app and game-web workstations (quality bars: playable in 60 s, 60 fps, controls shown)
5. Remaining workstations deepened
6. Dry run on 3 prompts: a one-liner, a rant, a vague idea. Check: brief quality, kind detection, slop check passes, critic scores. Fix what's weak.

Each step: tests, CHANGELOG line, commit and push.

## Cost
Mostly prompt and docs work plus two small Python modules. The dry run in step 6 spends real tokens: one small website build per prompt.

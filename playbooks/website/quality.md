# Website quality bar

**Pass = every criterion scores ≥ 4 and every automatic gate is green.** The critic scores the
screenshots at 375 / 768 / 1440 px, not the code. Scores and screenshots go to `.studio/evidence/`.
Below 4 on any criterion: back to the designer with one concrete note per low score. At most 2 rounds.

## Rubric (0–5 each)
| Criterion | 2 looks like | 5 looks like |
|---|---|---|
| **Distinctiveness** | Could be any company's site with the logo swapped; template section stack | One archetype committed to; you could name the person/place from a screenshot with the logo hidden |
| **Hierarchy** | Several things compete per screen; the eye has nowhere to land; CTA lost | One focal point per screen; reading order obvious in a 3-second glance; the next action is clear |
| **Typography** | One font at default weights; body < 16 px; lines > 90 ch; widows in headlines | The design.md pairing; a clear scale (display ≥ 3× body); body 17–21 px, 50–75 ch; deliberate line breaks |
| **Spacing and grid** | Uneven gaps; elements off-grid; same padding everywhere; cramped on mobile | 4/8 px grid holds at all three widths; rhythm varies on purpose; mobile has room to breathe |
| **Copy specificity** | Generic claims, banned words, placeholders without labels, invented stats | Every section has a real name, number, place or quote from the brief; reads in the person's voice |
| **Craft and states** | Missing hover/focus; images stretched or blurry; layout jumps on load | Every link/button has hover, focus-visible, active; images sized and crisp; no layout shift; reduced-motion respected |
| **Brief fit** | Mood words not visible; must-haves missing or won'ts built | All acceptance criteria met; the 3 mood words visibly present; nothing from Won't |

## Automatic gates (tester runs these; all must pass)
- `python checks/slop.py <build dir>`: 0 failures (banned visual, layout and copy patterns; see taste.md).
- Screenshots at 375, 768 and 1440 px wide, full page, saved to `.studio/evidence/`.
- Lighthouse performance ≥ 90 and accessibility ≥ 90 (mobile preset), if `npx lighthouse` is available; otherwise note "skipped: not available".
- axe: 0 serious or critical violations on every page.
- Browser console: 0 errors on load and after scrolling to the bottom.
- Every internal link and anchor resolves (no 404, no dead `#`); external links return < 400 or are listed.
- No horizontal scroll at 375 px. Text contrast ≥ 4.5:1 (≥ 3:1 for ≥ 24 px text).
- `<title>`, meta description, `lang`, favicon, and alt text on every content image.

## Brief fit: how the critic checks
1. Open `.studio/brief.md`. Tick each acceptance criterion against the screenshots; any unticked one caps Brief fit at 2.
2. Name the 3 mood words, then point to where each shows up (a colour, a font, a photo, a line of copy). A word with nothing to point at caps Brief fit at 3.
3. Check Must / Won't: every Must present, no Won't built.
4. Open `.studio/person.md`. Find at least 3 things on the page that came from it (their phrase, their photo, their detail). Fewer than 3 caps Distinctiveness at 3.
5. Logo test: hide the name. Could a competitor use this page unchanged? Yes = Distinctiveness ≤ 2.
6. Write the result as: score, one line of evidence, and for any score < 4 one fix ("hero headline is generic; use her line 'I only cut on Saturdays'").

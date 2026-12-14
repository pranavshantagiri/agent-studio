# Web app quality bar

**Pass = every criterion scores ≥ 4 and every automatic gate is green.** The critic uses the app, not just
screenshots: it runs the main task from a cold start. Evidence goes to `.studio/evidence/`.

## Rubric (0–5 each)
| Criterion | 2 looks like | 5 looks like |
|---|---|---|
| **Core task flow** | Main task needs a guide; dead ends; reloading loses work | A new user finishes the main task in ≤ 3 minutes without help; work persists across reload |
| **States** | Blank screens while loading; raw error text or stack traces; empty lists show nothing | Every view has designed loading, empty (with a first action), error (says what to do) and success states |
| **Feedback and speed** | Clicks with no response; spinners > 1 s on local actions; double-submits possible | Every action responds in < 100 ms (optimistic or pressed state); buttons disable while busy; undo where destructive |
| **Visual system** | Mixed spacing, fonts and button styles; default-blue everything | Tokens from design.md used everywhere; one button hierarchy; consistent density; one focal point per view |
| **Accessibility** | Mouse-only; focus invisible; icon buttons unlabeled | Whole flow works by keyboard; visible focus; labels on all inputs and icon buttons; works at 200% zoom |
| **Data integrity** | Invalid input accepted silently; data lost on error | Inputs validated inline with clear messages; nothing lost on failure; destructive actions confirm |
| **Brief fit** | Features missing or extras nobody asked for | Every acceptance criterion met; nothing from Won't; copy and labels use the user's domain words |

## Automatic gates
- Build and the project's tests pass (`npm test` or equivalent), 0 failures.
- Type check / lint clean if configured.
- Screenshots at 375, 768 and 1440 px of every main view, plus empty, loading and error states.
- axe: 0 serious or critical violations per view. Lighthouse accessibility ≥ 90 if available.
- Browser console: 0 errors through the full main-task walkthrough.
- Main task scripted end to end (Playwright or equivalent) and green.
- `python checks/slop.py` on the UI copy: no lorem ipsum, no banned marketing words in the app UI.
- No secrets in the client bundle; API errors never show stack traces to the user.

## Brief fit: how the critic checks
1. Read `.studio/brief.md`; perform each acceptance criterion by hand and tick it. Any fail caps Brief fit at 2.
2. Use the labels from the brief's domain: if the user says "jobs" and the app says "items", Brief fit ≤ 3.
3. From `.studio/person.md`: who uses it, on what device, how often. Test on that device size first. A phone user's app that only works at 1440 px caps Core task flow at 2.
4. Check Won't: an unrequested feature that adds a screen or a setting costs 1 point.
5. Report each score with one line of evidence and one fix for anything < 4.

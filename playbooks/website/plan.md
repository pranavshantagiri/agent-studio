# Playbook: website (marketing, portfolio, landing)

Environment: `web-app` (Playwright MCP for screenshots and axe). Stack default: static HTML/CSS with a little JS, or Vite if the site needs components. No backend unless a form must be stored.

## Departments and owned folders
| Department | Owns | Notes |
|---|---|---|
| design | `.studio/design.md`, `src/styles/`, `public/fonts/` | picks one direction from taste.md before any page; tokens, type, spacing |
| build | `index.html`, `src/` (pages, components, scripts) | semantic HTML, responsive layout, no framework unless needed |
| content | `src/content/`, `public/img/` | real copy from the brief, user's own images or marked placeholders |
| motion | `src/styles/motion.css`, `src/scripts/motion.*` | restrained, purposeful, reduced-motion respected |
| qa | `tests/`, `.studio/qa/`, `.studio/evidence/` | screenshots, axe, link check, slop check |

## Phases (gate in brackets)
1. **Direction**: brief read, one archetype chosen, `design.md` written (type pair, palette, spacing, tone of voice). [designer's choice fits the brief's mood words]
2. **Structure**: page list, section outline per page, real copy drafted. [no lorem ipsum, no invented testimonials]
3. **Build**: pages, responsive layout, assets. [page loads, 0 console errors; slop check passes]
4. **Polish**: motion, states (hover, focus), performance, accessibility. [axe 0 serious; Lighthouse >= 90 if available]
5. **Critique**: reviewer scores screenshots at 375/768/1440 against quality.md; max 2 rounds. [every score >= 4]
6. **Ship**: production build or static folder, README. [links all work, served and viewed]

## Typical acceptance criteria
- Renders cleanly at 375, 768 and 1440 px, no horizontal scroll.
- Zero console errors, zero broken links or images.
- `slop.py` reports no fail-severity findings.
- Copy is specific to the client; no generic marketing filler.
- Keyboard focus is visible; contrast meets WCAG AA.

## Pitfalls
- Generic hero + three icon cards + testimonial + CTA stack: choose a structure that fits the content instead.
- One font family for everything, or purple-blue gradients: the usual AI tells.
- Placeholder images from random services; use the user's assets or clearly marked blanks.
- Do not let two departments edit the same stylesheet; design owns tokens, others consume them.

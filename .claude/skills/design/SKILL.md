---
name: design
description: Studio design rules — pick one visual direction, write the project's design system (.studio/design.md), and build UI and game screens that look intentional, not templated. Used by the designer agent; use directly when the user asks to design or restyle a screen, HUD, menu or page.
---

# Design

## 1. Direction first (write `.studio/design.md` before any UI)
Use the `art-direction` skill to choose the look. Then record:
- One sentence of intent: who plays/uses it, the mood, and one reference ("arcade neon, like a 90s cabinet").
- **Palette**: 1 background, 1 surface, 1 text, 1 muted text, 1 accent, 1 danger/success. Hex values.
  Check text contrast ≥ 4.5:1 (≥ 3:1 for large text/HUD numbers).
- **Type**: at most 2 families (display + body; a mono for numbers/code is allowed). A scale of 5–6 sizes.
- **Space**: a 4 or 8 px grid; radius and border rules; one shadow/elevation style.
- **Components**: buttons (primary/secondary/disabled/focus), panels, inputs, HUD elements, toasts.
- **Do / don't** list (e.g. "no gradients on text", "icons always 2 px stroke").

## 2. Build
- Use tokens (CSS variables, a theme table in Lua/C#) — never hard-code a colour twice.
- Layout: clear hierarchy (one focal point per screen), alignment to the grid, generous spacing.
- Games: HUD stays out of the play area's centre; numbers in tabular figures; important state
  readable at a glance and at small sizes; colour is never the only signal (shape/icon too).
- Every interactive element has hover, pressed, focus and disabled states; keyboard/gamepad reachable.
- Responsive: test the smallest and largest target sizes (phone 375 px, 1080p, ultrawide for games).
- Copy: short, active, consistent tone; no lorem ipsum in delivered work.

## 3. Avoid the generic look
Default-blue buttons, centred-everything, random emoji icons, five fonts, purple gradients everywhere,
drop shadows on everything, and stock "hero + three cards" layouts. Pick something specific and commit.

## 4. Prove it
Render it (browser tool screenshot, or engine screenshot) at two sizes; list the screenshot paths as EVIDENCE.
Check the screen against design.md before you reply.

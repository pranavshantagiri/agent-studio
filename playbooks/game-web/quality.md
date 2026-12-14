# Web game quality bar

**Pass = every criterion scores ≥ 4 and every automatic gate is green.** The critic plays at least
3 full runs (one deliberately bad) before scoring. Evidence goes to `.studio/evidence/`.

## Rubric (0–5 each)
| Criterion | 2 looks like | 5 looks like |
|---|---|---|
| **First minute** | Menus or text walls before play; unclear goal; first death feels unfair | Playing within 60 s of load; goal clear from the first screen; the first challenge teaches by doing |
| **Game feel** | Input lag; floaty or stiff movement; hits with no feedback | Input acts in the same frame; anticipation, hit-stop, shake, particles and sound on key events (animation skill) |
| **Readability** | Player lost in clutter; hazards and pickups look alike; HUD over the action | Player, threats and rewards distinct by shape and colour; HUD at the edges, tabular numbers, readable at 375 px |
| **Loop and difficulty** | One trick repeated; difficulty flat or spikes; nothing to come back for | Core loop varied within 2 minutes; difficulty ramps; score/best or progress gives a reason to retry |
| **Art and audio cohesion** | Mixed art styles; placeholder squares; silent or one looping clip | One style from design.md; consistent palette and scale; sound on every important event; mute toggle |
| **Robustness** | Softlocks; can't restart; breaks on resize or tab switch | No softlocks; restart in one input; pauses on blur; handles resize and fullscreen |
| **Brief fit** | Genre or mood drifted; features from Won't | Mood words visible and audible; every acceptance criterion playable |

## Automatic gates
- Loads from a cold cache to playable in ≤ 60 s total, ≤ 5 s on localhost; no console errors.
- Holds a 60 fps target: median frame time ≤ 16.7 ms and p95 ≤ 25 ms over a 30 s scripted run (log `performance.now()` deltas).
- Controls shown on screen or the start screen; keyboard works; touch works if the brief says mobile.
- Softlock test: scripted run that idles, spams input, dies, and restarts 5 times; the game must return to playable every time.
- Pause on `visibilitychange`; resize to 375 px and 1440 px without breaking the canvas.
- Screenshots: title, mid-play, game over; a short frame sequence or recording of the core action.
- Mute toggle works; audio starts only after the first user input (browser autoplay rules).

## Brief fit: how the critic checks
1. Read `.studio/brief.md`: genre, mood words, acceptance criteria. Play each criterion; any not playable caps Brief fit at 2.
2. For each mood word, name the moment in play that delivers it ("tense: the last 10 s timer pulse"). A word with no moment caps Brief fit at 3.
3. From `.studio/person.md`: who plays (age, device, session length). A 5-minute-break game with 10-minute runs, or a kid's game with reading-heavy UI, caps First minute at 2.
4. Report each score with one line of evidence and one fix for anything < 4.

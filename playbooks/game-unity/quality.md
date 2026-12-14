# Unity game quality bar

**Pass = every criterion scores ≥ 4 and every automatic gate is green.** The critic plays a development
build (not only the Editor) for at least 3 full runs. Evidence goes to `.studio/evidence/`.

## Rubric (0–5 each)
| Criterion | 2 looks like | 5 looks like |
|---|---|---|
| **First minute** | Long logos and menus before play; goal unclear | Playing within 60 s of launch; first challenge teaches by doing; controls shown |
| **Game feel** | Floaty or laggy movement; hits with no response | Input handled in Update with no lag; anticipation, hit-stop, Cinemachine impulse, particles and sound on key events |
| **Readability and UI** | UI breaks at other aspect ratios; HUD over the action | Canvas Scaler set; works 16:9, 16:10, 21:9; HUD at edges; threats and pickups distinct by shape and colour |
| **Loop and difficulty** | Flat difficulty; one trick | Varied loop within 2 minutes; difficulty ramps; progress or score to beat |
| **Art, lighting and audio** | Default skybox and materials; mixed asset styles; silent | One style from design.md; tuned lighting and post; consistent scale; mixed audio with a volume setting |
| **Robustness** | Softlocks; can't restart; errors in the console | No softlocks; restart and quit always work; pause menu; 0 errors and no repeating warnings in the Player log |
| **Brief fit** | Genre or mood drifted | Every acceptance criterion playable; mood words visible and audible |

## Automatic gates
- Project compiles with 0 errors; EditMode and PlayMode tests pass (`-runTests` in batch mode).
- Development build for the target platform succeeds from the command line.
- Holds a 60 fps target on the target machine: median frame ≤ 16.7 ms, p95 ≤ 25 ms over 30 s (Profiler or a frame-time logger).
- Softlock test: idle, spam input, die, restart 5 times, alt-tab, change resolution; always back to playable.
- Controls shown in game; keyboard and gamepad both work if the brief names a controller.
- Player log: 0 exceptions during the walkthrough.
- Screenshots: title, mid-play, game over at 1080p and one ultrawide; a short capture of the core action.

## Brief fit: how the critic checks
1. Play each acceptance criterion in `.studio/brief.md`; any fail caps Brief fit at 2.
2. Name the moment that delivers each mood word; a word with no moment caps Brief fit at 3.
3. From `.studio/person.md`: target players and hardware. A build that only runs well on a high-end GPU when the brief says "laptop" caps Robustness at 2.
4. Report each score with one line of evidence and one fix for anything < 4.

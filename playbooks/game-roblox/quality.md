# Roblox game quality bar

**Pass = every criterion scores ≥ 4 and every automatic gate is green.** The critic play-tests in Studio
with at least 2 simulated players (Test > Clients and Servers). Evidence goes to `.studio/evidence/`.

## Rubric (0–5 each)
| Criterion | 2 looks like | 5 looks like |
|---|---|---|
| **First minute** | Spawn in an empty baseplate; goal unclear; tutorial is a wall of text | Playing within 60 s of joining; spawn faces the first objective; the goal is shown, not explained |
| **Game feel** | Default everything; actions without feedback | TweenService UI motion, sounds and particles on key events; actions respond on the client immediately, server confirms |
| **Readability and UI** | UI scaled for one resolution; overlaps the thumbstick/jump button on mobile | Scale-based UI with UIAspectRatioConstraint; clear on phone, tablet, PC; avoids mobile control zones; colour never the only signal |
| **Loop and retention** | One activity; no reason to return | Core loop clear in 2 minutes; progression (levels, unlocks, leaderstats) saves via DataStore with retries |
| **World and art cohesion** | Free-model mix of styles; floating parts; default lighting | One style from design.md; consistent materials and scale; tuned Lighting/Atmosphere; anchored, tidy parts |
| **Robustness and security** | Client can award itself currency; errors in Output; breaks with 2 players | Server is authoritative; RemoteEvents validate every argument and rate-limit; 0 errors in Output with 2+ players |
| **Brief fit** | Genre drifted; Won't features built | Every acceptance criterion playable; the mood words visible in the world |

## Automatic gates
- Rojo/project builds; Selene (or luau-lsp) lint clean if configured; any TestEZ specs pass.
- Play-test with 2 clients: 0 errors in Output across join, a full loop, death/reset and leave.
- No softlocks: reset character and rejoin mid-loop; the player returns to a playable state.
- Exploit check: fire each RemoteEvent with bad types, huge numbers and spam; the server rejects all.
- DataStore: data saves on leave and on `BindToClose`; uses `pcall` and retries; Studio API access noted.
- Performance: stays ≥ 60 fps on PC and target ≥ 30 fps on the mobile emulator; part count and scripts reasonable (MicroProfiler spot check).
- Screenshots from the emulator at Phone, Tablet and 1080p desktop.

## Brief fit: how the critic checks
1. Play each acceptance criterion in `.studio/brief.md`; any fail caps Brief fit at 2.
2. Name where each mood word appears (lighting, music, UI, map). Missing word caps Brief fit at 3.
3. From `.studio/person.md`: the age and device of the players. Most Roblox players are on phones; a PC-only UI caps Readability at 2.
4. Report each score with one line of evidence and one fix for anything < 4.

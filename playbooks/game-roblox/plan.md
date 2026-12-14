# Template: Roblox game

Environment: `game-roblox` (Roblox Studio built-in MCP; Studio must be open on the place with the MCP server enabled). Check with `python bridge/envs.py check game-roblox`.

## Source of truth
Prefer a Rojo-style file project in `projects/<slug>/` (`default.project.json`, `src/`) so departments edit files, not the live DataModel. If using Studio MCP only, serialize one department at a time: Studio is a single shared document.

## Departments and owned folders
| Department | Owns | Notes |
|---|---|---|
| scripting | `src/server/`, `src/shared/` | server logic, remotes, data stores, anti-exploit validation |
| client | `src/client/`, `src/StarterGui/` | input, camera, UI scripts, effects |
| level-design | `src/Workspace/`, `assets/maps/` | maps, spawns, terrain, lighting |
| ui | `src/StarterGui/` (UI layouts only) | split from client by file, never the same file |
| qa | `tests/`, `.studio/qa/` | TestEZ/Luau tests, playtest checklists |

## Phases (gate in brackets)
1. **Design**: game loop, session length, progression, monetization stance (none by default). [GDD approved]
2. **Skeleton**: project syncs into Studio, player spawns, one remote round trip. [Studio playtest runs, no output errors]
3. **Core loop**: one full round start to end with a placeholder map. [QA completes a round in solo and 2-player test]
4. **Content**: maps, items, enemies, progression, persistence. [all content reachable]
5. **Polish**: UI, sounds, tutorials, mobile/gamepad support. [QA pass on 3 device emulations]
6. **Publish prep**: place settings, description, thumbnails list, checklist. Publishing itself is the user's action.

## Typical acceptance criteria
- Playtest (Play and Run-with-server modes) produces no red errors in the Output.
- All client-originated remotes validated on the server (type, range, rate limit).
- Player data saves and loads with DataStore (pcall + retry); join/leave cleanly handled.
- UI scales across phone, tablet and desktop emulation.
- No Instance leaks: loops use `Heartbeat` connections that are disconnected on cleanup.

## Pitfalls
- Never trust the client; all game-affecting state lives on the server.
- Studio MCP calls like `execute_luau` need a `datamodel_type` (Edit, Client or Server); use Edit for building, Server for logic checks.
- DataStores and publishing need an account/permissions: those are the user's actions, never automated.
- Assets from the Creator Store need the user's approval and license review; prefer built-in parts and primitives.
- Studio must stay open and focused-safe; if the MCP bridge is down, the doctor reports the missing launcher.
- Do not use the archived `studio-rust-mcp-server`; the built-in server replaces it.
- Roblox content policy and age-rating rules apply: keep themes within them.

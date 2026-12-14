# Plan skeleton: Godot game

**Environment:** game-godot. **Stack:** read `stack.md` first; prefer built-ins, add addons only with the user's OK.

## Phases (each ends with a gate)
1. **Core feel (vertical slice)**: player controller, camera, one interaction (jump/shoot/dig), hit feedback.
   Gate: import + tests pass; the controller feels good in a grey-box room (tester records a clip or frames).
2. **World**: one level: terrain (Terrain3D or hand-built), lighting, navmesh baked. Gate: 60 fps on the
   target machine in the level; no falling through the world.
3. **Opponents & systems**: enemy AI on NavigationServer, combat/rules, save/settings. Gate: a scripted
   play-through reaches the end without softlocks.
4. **VFX, audio & polish** (animator): particles, hit-stop, screen shake, sounds on every action, UI pass.
   Gate: rubric pass in quality.md.
5. **Ship**: export build (`godot --headless --export-release`), README with controls. Gate: the exported build
   runs from a clean folder.

## Departments
gameplay · world · vfx (animator) · ai-navigation · ui (designer) · qa. One owner per scene file (.tscn
files merge badly).

## Pitfalls
- Editing .tscn/.tres by hand: keep diffs small, re-open in Godot headless (`--import`) to validate.
- GDExtensions are per-platform binaries: commit the addon folder, record the version.
- Jolt is experimental in 4.4+: if physics misbehaves, compare with Godot Physics before debugging your code.
- Scope: one great level beats a big empty open world.

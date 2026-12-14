# Godot stack: vetted building blocks

Use these instead of writing engines from scratch. **Adding any third-party addon downloads binaries: the
Director asks the user first.** Check each project's README for the Godot version it supports before adding it.

| Need | Use | Status (checked 2026-12) | Notes |
|---|---|---|---|
| Physics | **Jolt** (built into Godot 4.4+; Project Settings → Physics → 3D → Physics Engine = Jolt) | Built-in but *experimental* per Godot docs; the separate godot-jolt extension (MIT) is in maintenance mode | Better stacking/stability and speed than Godot Physics for many-body scenes. Test your game's edge cases: features differ from Godot Physics. |
| Big landscapes | **Terrain3D** (TokisanGames, C++ GDExtension) | Works with official builds; MIT per its licence | Sculpt, paint, foliage instancing. Huge open worlds still need LOD/streaming discipline. |
| Destructible / diggable worlds | **Voxel Tools** (Zylann/godot_voxel) | Godot 4; available as module and GDExtension; verify licence in its repo | Caves/tunnels, streaming as the player explores. Heavy: only when digging is core to the game. |
| Particles & spell/combat VFX | Godot's own GPUParticles3D first; **Effekseer** for Godot if you need its editor's effects | Effekseer not verified by us yet: check its Godot plugin's version support and licence | Most hit/explosion effects are fine with built-in particles + shaders. |
| AI navigation & crowds | **NavigationServer** (Godot's built-in navmesh, built on Recast/Detour) with NavigationAgent avoidance | Built-in | Use the standalone Recast library only for a custom engine. |

Honest scope: these make a *small, polished* 3D game feasible for an AI team, not a AAA production.
AAA means art, animation, design and content volume made by large teams. Aim for one excellent level
with great feel.

# Playbook: 3D / Blender

Environment: `3d-blender` (Blender MCP; Blender must be open with the add-on connected). Check with `python bridge/envs.py check 3d-blender`. Blender is a single shared document: serialize departments that touch the live scene.

## Departments and owned folders
| Department | Owns | Notes |
|---|---|---|
| modelling | `scripts/model_*.py`, `blend/` | geometry from reproducible bpy scripts where possible |
| materials | `scripts/material_*.py`, `textures/` | shader setup, UVs, texture sources and licenses |
| export | `exports/`, `scripts/export.py` | glTF/FBX/render outputs, naming, scale and axis |
| qa | `.studio/qa/`, `renders/` | reference renders, polygon and scale checks |

## Phases (gate in brackets)
1. **Brief**: subject, style, poly budget, target use (render, game asset, print). [approved]
2. **Blockout**: primary forms at correct scale. [viewport screenshot matches the brief's proportions]
3. **Detail**: modelling, UVs, materials. [no n-gons or flipped normals where it matters; textures resolve]
4. **Lighting and render** (if a render is promised): lights, camera, test render. [render saved]
5. **Export**: final files in the requested format. [re-import test passes]

## Typical acceptance criteria
- Real-world scale and applied transforms; origin sensible.
- Poly count within budget; clean topology on deforming parts.
- Exported file opens elsewhere with materials intact.
- Scene saved as `.blend` with a script that rebuilds it.

## Pitfalls
- MCP calls run in Blender's main thread; keep scripts short and idempotent.
- Save the `.blend` often; a Blender crash loses the live scene.
- Record the source and license of any texture or reference.

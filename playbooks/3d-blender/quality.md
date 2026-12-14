# 3D (Blender) quality bar

**Pass = every criterion scores ≥ 4 and every automatic gate is green.** The critic scores the renders and
inspects the .blend/.glb, not just a viewport grab. Evidence goes to `.studio/evidence/`.

## Rubric (0–5 each)
| Criterion | 2 looks like | 5 looks like |
|---|---|---|
| **Form and silhouette** | Primitive-looking shapes; reads as a blob at thumbnail size | Clear silhouette at 64 px; believable proportions; bevelled edges catch light |
| **Topology and scale** | N-gons and stretched faces where it deforms; random scale; unapplied transforms | Clean quads where it bends; real-world scale (1 unit = 1 m); transforms applied; origin sensible |
| **Materials and texture** | Default grey or flat colour; stretched UVs; plastic everything | PBR materials with roughness variation; UVs unwrapped without stretching; textures at consistent texel density |
| **Lighting and render** | Default light, black shadows, noisy render | Deliberate key/fill/rim or HDRI; tone-mapped (AgX/Filmic); denoised; composition with a focal point |
| **Animation (if any)** | Linear interpolation; pops; feet slide | Eased curves, anticipation and follow-through; clean loops; no sliding (animation skill) |
| **Export and use** | Wrong axis, missing textures, giant file | glTF opens in a web viewer and the target engine with correct scale, axis, materials and animations; poly and file budget met |
| **Brief fit** | Style or subject drifted | Every acceptance criterion met; mood words visible in shape, colour and light |

## Automatic gates
- Scripted checks via Blender Python (or the Blender MCP): no unapplied scale, no non-manifold geometry on solids, no missing image textures, polycount within the brief's budget (default 50k tris for real-time).
- glTF/GLB export succeeds and re-imports; validated with glTF-Validator if available (0 errors).
- Renders: a hero shot plus front, side and three-quarter views at ≥ 1920 px, saved to `.studio/evidence/`.
- A turntable or animation preview (frame sequence or MP4) if animated.
- File size within budget (default ≤ 10 MB GLB for web).

## Brief fit: how the critic checks
1. Check each acceptance criterion in `.studio/brief.md` against the renders and the file; any fail caps Brief fit at 2.
2. Point to where each mood word lives (shape language, palette, lighting). A missing word caps Brief fit at 3.
3. From `.studio/person.md`: where the asset will be used (game, web, print). An asset that fails that destination's budget caps Export and use at 2.
4. Report each score with one line of evidence and one fix for anything < 4.

---
name: animation
description: Studio animation rules and per-engine recipes — timing, easing, game feel, UI motion, sprite/skeletal animation, and how to verify motion. Used by the animator agent; use directly when the user asks to animate something or improve game feel.
---

# Animation

## 1. Motion system (write `.studio/motion.md` first)
- Durations: micro 100–150 ms (hover, press), UI 200–300 ms (panels, screens), emphasis 400–700 ms.
- Easing: ease-out for things entering, ease-in for leaving, ease-in-out for moving on screen; springs
  for playful UI. Name them (`--ease-out: cubic-bezier(.2,.8,.2,1)`), reuse them.
- What never animates (score changes that must be instant, input feedback delays) and reduced-motion rules.

## 2. Principles that matter most in games
Anticipation (wind-up before a jump/attack), squash & stretch, follow-through, easing, arcs, secondary
motion, and **juice**: hit-stop (40–80 ms), screen shake (small, decaying), particles on impact, flash on hit,
sound on every important event. Input must respond within one frame even when an animation plays.

## 3. Recipes by engine
- **Web UI**: CSS transitions/keyframes or the Web Animations API; GSAP for timelines. Animate only
  `transform` and `opacity`. `@media (prefers-reduced-motion: reduce)` → cut to fades or none.
- **Phaser**: `this.tweens.add({targets, x, duration, ease})`, `this.anims.create` from spritesheets;
  camera `shake`/`flash`; particles via `this.add.particles`.
- **Three.js**: `AnimationMixer` + `clock.getDelta()` for glTF clips; tween uniforms/positions per frame.
- **Roblox (Luau)**: `TweenService:Create(part, TweenInfo.new(t, Enum.EasingStyle.Quad), goal):Play()`;
  characters via `Animator:LoadAnimation(anim)`; client-side for UI and cosmetic effects.
- **Unity**: Animator controller + blend trees for characters; DOTween or coroutines with `Time.deltaTime`
  for UI/props; Cinemachine impulse for shake.
- **Blender (MCP)**: keyframes on the object/armature, set interpolation, export glTF with animations.

## 4. Rules
- Frame-rate independent: scale by delta time; never tie gameplay to animation length unless intended.
- One source of truth for timings (the tokens in motion.md / a constants file).
- Don't animate layout properties on the web (width/top) — use transforms.

## 5. Prove it
Run it and capture frames at the start, middle and end (or a short recording). Report the FPS if you can
measure it. List paths and commands as EVIDENCE.

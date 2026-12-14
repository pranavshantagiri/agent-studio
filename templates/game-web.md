# Template: web game (Phaser / Three.js)

Environment: `game-web` (Playwright MCP for QA). Stack default: Vite + Phaser 3 (2D) or Three.js (3D), plain JS/TS, no backend.

## Departments and owned folders
| Department | Owns | Notes |
|---|---|---|
| engine | `package.json`, `vite.config.*`, `src/main.*`, `src/core/` | loop, scenes, input, asset loader, save |
| gameplay | `src/game/` | entities, rules, scoring, difficulty |
| art-audio | `public/assets/`, `src/art/` | sprites/models, generated or procedural; sfx/music; license file |
| ui | `src/ui/`, `index.html`, `src/style.css` | menus, HUD, pause, game over, touch controls |
| qa | `tests/`, `.studio/qa/` | Playwright scripts, balance checks |

## Phases (gate in brackets)
1. **Design**: one-page GDD (core loop, controls, win/lose, 3 progression steps). [spec approved by Director]
2. **Skeleton**: engine boots a scene, input works, asset loader, `npm run dev` serves. [page loads, 0 console errors]
3. **Vertical slice**: one complete playable loop with placeholder art. [QA plays start to game over]
4. **Content**: levels/enemies/items, difficulty curve, real art and audio. [all content reachable]
5. **Polish**: juice (screen shake, particles), menus, pause, mute, persistence, responsive canvas. [QA full pass]
6. **Ship**: production build, README with controls. [`npm run build` works, build served and played]

## Typical acceptance criteria
- Loads at `http://localhost:<port>` with zero console errors or 404s.
- Start, play, die/win, restart all work without reload.
- Keyboard and (if promised) touch/gamepad controls respond within one frame.
- Stable ~60 fps on a mid laptop at default size; canvas resizes without distortion.
- Audio starts only after first user gesture; mute toggle persists.
- High score/progress persists via localStorage.
- Production build runs from a static server.

## Pitfalls
- Browser autoplay policy blocks audio until a click or key press.
- Use delta time, never frame count, for movement and timers.
- Pixel art: disable smoothing (`pixelArt: true` in Phaser) and use integer scaling.
- Generated assets: record source and license; prefer procedural drawing to avoid copyright risk.
- Headless Chromium may lack WebGL; run the Playwright MCP headed for Three.js.
- Do not let two departments edit `index.html` or the scene registry; engine owns registration, others export modules.
- Keep game state serializable (needed for save and for QA to assert state via `window.__game`, expose a debug handle in dev only).
- Asset paths: use Vite `public/` for static files and relative base for deployment.

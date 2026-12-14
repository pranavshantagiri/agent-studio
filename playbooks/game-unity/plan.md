# Template: Unity game

Environment: `game-unity` (MCP for Unity by CoplayDev; shipped disabled, enable after starting the server in Unity: Window > MCP for Unity > Start Server). Requires Unity 2021.3 LTS to 6.x, Python 3.10+, uv.

## Departments and owned folders
| Department | Owns | Notes |
|---|---|---|
| gameplay | `Assets/Scripts/Gameplay/`, `Assets/Prefabs/Gameplay/` | player, enemies, rules, ScriptableObject data |
| systems | `Assets/Scripts/Core/`, `Packages/manifest.json`, `ProjectSettings/` | input system, save, audio mixer, scene loading |
| level-design | `Assets/Scenes/`, `Assets/Prefabs/Levels/` | scenes are merge-hostile: one owner per scene |
| art-audio | `Assets/Art/`, `Assets/Audio/` | import settings, atlases, licenses |
| ui | `Assets/UI/`, `Assets/Scripts/UI/` | UI Toolkit or uGUI, one choice only |
| qa | `Assets/Tests/` | EditMode and PlayMode tests |

## Phases (gate in brackets)
1. **Design**: GDD, target platform, render pipeline (URP default), input system. [approved]
2. **Project setup**: Unity project created by the user or detected, packages, folder layout, `.gitignore` for Library/. [project opens, compiles clean]
3. **Prototype**: player controller and one test scene. [PlayMode test passes]
4. **Vertical slice**: one polished level with placeholder art. [QA plays through]
5. **Content and polish**: levels, UI, audio, settings. [all scenes in Build Settings, zero compile warnings of note]
6. **Build**: Windows standalone build. [build launches, 60 fps target]

## Typical acceptance criteria
- Console has no errors on entering Play mode; compile is clean.
- EditMode and PlayMode tests pass (`Unity -runTests` or Test Runner via MCP).
- Scenes listed in Build Settings; start scene loads; a built player runs.
- Inputs work through the New Input System with rebindable actions (if promised).
- Frame time within budget on target hardware.

## Pitfalls
- `.unity` and `.prefab` files are YAML but conflict-prone: force text serialization, one owner per scene/prefab.
- Keep `.meta` files with their assets; never delete them separately.
- Script compile triggers domain reload; wait for it before issuing further MCP calls.
- Only one Unity Editor instance can open a project; batch-mode builds need the editor closed.
- The Unity project must exist before agents can drive it; creating it needs Unity Hub (user action).
- Asset Store purchases and license activation are the user's actions.
- The MCP HTTP URL and Start Server step come from secondary sources; confirm in the editor window.

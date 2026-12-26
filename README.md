# CS2 Jailbreak ports

CS:GO Jailbreak maps in CS2, made with care, and everything learned on the way.

**To start:** open this folder in Claude Code. It reads `CLAUDE.md` by itself. Then say, for example:

> I want to port MAP_NAME. The .bsp is in Downloads. Read the docs and start.

| Map | Way | State (2026-12-26) |
|---|---|---|
| `projects/electric_revamp/` | Valve's importer | finished, private |
| `projects/arcade/` | Valve's importer | finished |
| `projects/undertale/` | by hand from the .bsp | finished, on the Workshop for friends only |
| `projects/sky_islands/` | our own map, not a port | plan and first gray test map |

| Guide | About |
|---|---|
| `docs/9-next-port.md` | **starting a new map: read this first** |
| `docs/1-port-pipeline.md` | port with Valve's importer |
| `docs/2-problems-and-fixes.md` | something is wrong: find it by what you see |
| `docs/3-vmap-editing.md` | change map files with code |
| `docs/4-scripting.md` | map scripts, sounds, menus |
| `docs/5-lighting-and-builds.md` | light, reflections, builds, publishing |
| `docs/6-hand-conversion.md` | port by hand from the .bsp, without the importer |
| `docs/7-surf-and-movement.md` | surf ramps, bhop, gravity, push |
| `docs/8-minigames.md` | how each kind of minigame was made |

| Folder | What is inside |
|---|---|
| `tools/` | programs that read original maps and make, edit and check CS2 maps |
| `templates/` | starting files for a new map |
| `sim/` | tests a map script without opening the game |

The playable maps stay in the CS2 addon folders. Original maps and songs are not included here.

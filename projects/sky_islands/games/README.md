# Start here: the games of our own map (2026-12-26, moved from joao-victor to the other PC)

**This branch, `chess`, has everything:** all of `main` (a5689bc) plus the board games, `docs/10-own-assets-and-games.md` and the 2 GB limit. `main` does not have these three. Get it with `git fetch origin`, `git status` (nothing of this PC uncommitted?), `git switch chess`, `git pull`. Joining it into `main`: only when João says so, then work on `main` again.

## Once on a PC after `git pull`
1. Steam: be subscribed to **jb_san_palmora** (Workshop 3411227703). Trees and some water are borrowed from it for now, the scripts copy them, they are never in git.
2. Python 3 with `numpy` and `pillow`, and Node.
3. CS2 closed, then `bash projects/sky_islands/games/build_games.sh`. It makes all six test maps (`jail_sky_games`, and the board games in `jail_sky_chess`). One alone: `build_games.sh wipeout`.

## Where every game stands
| Game | Load | State |
|---|---|---|
| Colors | `map_workshop jail_sky_games colors` | done |
| Timer deathrace 4 | `map_workshop jail_sky_games deathrace` | look approved from pictures, João has to play it |
| Arenas 1 | `map_workshop jail_sky_games arenas` | João has to play it |
| Hub | `map_workshop jail_sky_games hub` | look of map and HUD approved, the HUD shows example texts, João adds ideas for the prisoners |
| Wipeout 1 | `map_workshop jail_sky_games wipeout` | João has to play it. Questions: throws, camera, river on normal, time to jump and duck |
| Chess, checkers, reversi, four in a row | `map_workshop jail_sky_chess chess` | João has to play it. What to look at: end of `chess/NOTES.md`. After a build once `buildcubemaps` |

Next: what João says after playing. Without that, do not start a new game on your own, propose one first (`../TODO.md`, `../PLAN.md`).

## Files
Every game: `GAME/NOTES.md` (read it first), `build_GAME.py`, `GAME.js`, `GAME.sim.mjs`. Shared: `core.js` (script), `ui.py` (screens), `common.py` (map), `art.py` and `heaven.py` (look). `wipeout/foam.py` = soft inflatable shapes. After a change in a shared file run the simulators of all games.

Pictures from the real game: `bash pictures/pictures.sh GAME OUT_FOLDER`, a running Wipeout game: `python pictures/demo.py OUT_FOLDER`.

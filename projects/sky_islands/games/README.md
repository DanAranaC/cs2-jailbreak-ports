# Start here: the games of our own map (2026-12-27, everything is on `main`)

**Changing the PC:** on the old one commit and push, on the new one `git switch main`, `git pull`, then the steps below. The branch `chess` is old, do not use it. Work on one PC at a time.

**Stopped here (2026-12-27, evening, felipe):** Arenas 2 is built and its simulator is ok (586). Open, in this order:
1. Look at the waiting room once in the game: it was moved between two columns after the first pictures, the new pictures were not looked at. `bash projects/sky_islands/games/pictures/pictures.sh arenas OUT` builds and takes them.
2. **The hub is NOT rebuilt with Arenas 2 yet** and its new test (`hub/hub.sim.mjs`, waiting room) has never run. Build all games on the new PC first, then `build.sh hub fine`. The Workshop version still has Arenas 1.
3. **(J)** plays Arenas 2. Then room and podium for the other games. Also open: hub signs that say "a guard starts it", pictures in the portals.

**Only on felipe, not in git:**
- the song of the climb: copy `climb/song.wav` into the same folder (`song.wav.txt` is in git). Without it the climb builds, but has no music
- the built maps: `build_games.sh` makes them again

## Once on a PC after `git pull`
1. Python 3 with `numpy` and `pillow`, and Node.
2. CS2 closed, then `bash projects/sky_islands/games/build_games.sh`. It makes all eight test maps (`jail_sky_games`, and the board games in `jail_sky_chess`). One alone: `build_games.sh wipeout`.

## Where every game stands
| Game | Load | State |
|---|---|---|
| Colors | `map_workshop jail_sky_games colors` | done |
| Timer deathrace 4 | `map_workshop jail_sky_games deathrace` | played 2026-12-27, he likes it. New: walls in the sky climb, no surf speed in the last part. **(J)** play these two |
| Arenas 2 | `map_workshop jail_sky_games arenas` | version 2 (2026-12-27): waiting room, podium, five big arenas, cup, king of the hill, teams, all against all (`arenas/NOTES.md`). **(J)** play it. Then the room and podium for the other games |
| **Hub of the minigames** | `map_workshop jail_sky_games hub` | since 2026-12-27: all games in one map, portals both ways (`hub/HUB.md`). Build a changed game first, then the hub |
| Hub for jailbreak | `map_workshop jail_sky_games hub_jail` (build it first) | kept for later: look of map and HUD approved, the HUD shows example texts |
| Wipeout 1 | `map_workshop jail_sky_games wipeout` | played 2026-12-27, "really cool". New: own eyes, balls and fists without chance, three blades, middle closed, marble and gold instead of toys. **(J)** play it again |
| Slither | `map_workshop jail_sky_games slither` | **played and accepted 2026-12-27** (camera `follow`, mouse steers). Open: sounds for eating, music, names stand on their head when going south (`slither/NOTES.md`) |
| Sky climb 1 | `map_workshop jail_sky_games climb` | version 2 (2026-12-27): THE TOWER, then the harder THE MOON on top of it, race and storm, difficulty up to impossible, shortcuts allowed (`climb/NOTES.md`). **(J)** play it again |
| Hide and run 3 | `map_workshop jail_sky_games hiderun` | seven kinds of moving zones, the angel or guards as snipers. Bullets tested by João 2026-12-27, "it is good". New after that: the organ plays Ode to Joy (`hiderun/NOTES.md`). **(J)** try a whole round with people |
| Chess, checkers, reversi, four in a row | `map_workshop jail_sky_chess chess` | Ready for the Workshop (2026-12-27), upload by João. State: end of `chess/NOTES.md`. After a build once `buildcubemaps` |

Next: what João says after playing. Without that, do not start a new game on your own, propose one first (`../TODO.md`, `../PLAN.md`).

## Upload one game to the Workshop
**Never upload `jail_sky_games`**: it holds all games, every player would download all of them. Build, load the map, `buildcubemaps`, then `python tools/pack_game.py colors` and upload the addon `jail_sky_colors`. Why and how to keep maps small: "Size and frame rate" in `docs/5-lighting-and-builds.md`.

## Files
Every game: `GAME/NOTES.md` (read it first), `build_GAME.py`, `GAME.js`, `GAME.sim.mjs`. Shared: `core.js` (script), `ui.py` (screens), `common.py` (map), `art.py` and `heaven.py` (look). The guard desk with the settings screen is `heaven.desk(g, x, y, floor, look)`, the same in all heavenly games (`look` = the way the player looks who uses it). `wipeout/foam.py` = soft inflatable shapes. After a change in a shared file run the simulators of all games.

Pictures from the real game: `bash pictures/pictures.sh GAME OUT_FOLDER`, a running Wipeout game: `python pictures/demo.py OUT_FOLDER`.

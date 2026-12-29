# Start here: the games of our own map (2026-12-27, everything is on `main`)

**Changing the PC:** on the old one commit and push, on the new one `git switch main`, `git pull`, then the steps below. The branch `chess` is old, do not use it. Work on one PC at a time.

**State (2026-12-28, joao-victor):** every game has its own models (table at the end of `models/PLAN.md`), all games and the hub are built with them, simulator of the hub ok (87). Not played yet with the models. **(J)** look at them, and play Arenas 2.
**Now:** new minigames before the jailbreak map, list in `../TODO.md`. All five are made (Jump rope, Lasers, Dodge course, Crystal workshop, Kart race), none was played by a person yet. They are not in the hub yet: it has eight portals, new ones need a place.
Also open: room and podium for the other games, hub signs that say "a guard starts it", pictures in the portals.

**Only on felipe, not in git:**
- the song of the climb: copy `climb/song.wav` into the same folder (`song.wav.txt` is in git). Without it the climb builds, but has no music
- the built maps: `build_games.sh` makes them again

## Once on a PC after `git pull`
1. Python 3 with `numpy` and `pillow`, and Node.
2. CS2 closed, then `bash projects/sky_islands/games/build_games.sh`. It makes all test maps (`jail_sky_games`, and the board games in `jail_sky_chess`). One alone: `build_games.sh wipeout`. It makes our own models first (needs Blender, `docs/11-blender-models.md`).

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
| Jump rope | `map_workshop jail_sky_games rope` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`rope/NOTES.md`) |
| Lasers | `map_workshop jail_sky_games lasers` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`lasers/NOTES.md`) |
| Dodge course | `map_workshop jail_sky_games dodge` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`dodge/NOTES.md`) |
| **Puzzle tower** (climb, teams) | `map_workshop jail_sky_games tower` | new (2026-12-28), simulator ok, **(J)** play it (`tower/NOTES.md`) |
| Crystal workshop (**João did not like it**, not built any more) | `map_workshop jail_sky_games puzzle` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`puzzle/NOTES.md`) |
| Kart race | `map_workshop jail_sky_games kart` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`kart/NOTES.md`) |
| Chess, checkers, reversi, four in a row | `map_workshop jail_sky_chess chess` | Ready for the Workshop (2026-12-27), upload by João. State: end of `chess/NOTES.md`. After a build once `buildcubemaps` |

Next: what João says after playing. Without that, do not start a new game on your own, propose one first (`../TODO.md`, `../PLAN.md`).

## Upload one game to the Workshop
**Never upload `jail_sky_games`**: it holds all games, every player would download all of them. Build, load the map, `buildcubemaps`, then `python tools/pack_game.py colors` and upload the addon `jail_sky_colors`. Why and how to keep maps small: "Size and frame rate" in `docs/5-lighting-and-builds.md`.

## Files
Every game: `GAME/NOTES.md` (read it first), `build_GAME.py`, `GAME.js`, `GAME.sim.mjs`. Shared: `core.js` (script), `ui.py` (screens), `common.py` (map), `art.py` and `heaven.py` (look). The guard desk with the settings screen is `heaven.desk(g, x, y, floor, look)`, the same in all heavenly games (`look` = the way the player looks who uses it). `wipeout/foam.py` = soft inflatable shapes. After a change in a shared file run the simulators of all games.

Pictures from the real game: `bash pictures/pictures.sh GAME OUT_FOLDER`, a running Wipeout game: `python pictures/demo.py OUT_FOLDER`, a running new game (rope, lasers, dodge, tower, kart): `python pictures/show.py GAME OUT_FOLDER`.

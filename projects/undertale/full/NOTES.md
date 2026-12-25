# The whole map: jb_undertale (addon `jail_undertale`)

**Status 2026-12-25: first complete version. Tested only in the simulator, nobody has played it in the game yet.**
Load: `map_workshop jail_undertale jb_undertale`. Only on PC felipe. Original map by thorgot, CC BY-NC-ND 4.0: **do not publish without permission**.

## How it is made
No Valve importer. The map is rebuilt from the original .bsp, and the original entity logic runs inside the script.

| File | Does |
|---|---|
| `extract.py` | .bsp -> `C:\Joao\undertale_import\map.pkl` (brushes with texture positions, all entities) |
| `assets.py`, then `compile_assets.sh` | textures, 12 models, 50 sounds into the addon |
| `build_full.py` | writes the .vmap, sound events, `script_data.json` and the finished script. **Overwrites the .vmap: never after editing it in Hammer** |
| `build_full.py --script` | only script and sounds: no build needed, `mp_restartgame 1` in the game |
| `undertale.js` | the script. Relays, counters, cases, timers, filters, triggers, buttons ... work like in the old engine, with the original names |
| `dump_world.py` | walls of the map for the simulator (after a new extract) |
| `all_sims.sh` | plays all games in the simulator, a few seconds. `node games.sim.mjs "spleef"` = one of them |
| `places.mjs` | are the `!go` places free? |

Build: `templates\BUILD_MAP.bat jail_undertale jb_undertale good` (with light) or `nolight`.
Something in the map does the wrong thing: look up the original entity by its number. Pieces in the map are called `e<number>`, the same number as in `script_data.json`.

## Chat commands (only while just one team has players)
`!go NAME` (cells armory simon colors dodge dodgetrain surf surfstart strafe backwards spleef arena square volley paint rope piano climb decathlon basket disco credits secretdodge), `!open` breaks the cell doors, `!press BUTTON`, `!fire NAME INPUT VALUE`, `!where`, `!check`. Always: `!drop` takes off a worn item.
**The cells must be open** before strafe and some secrets work, that is original.

## Different from the original
- Simon buttons work as soon as the last color shows (João). Smash sound = metal door, on impact (João).
- Auto bhop: hold jump, like in Arcade. Surf ramps 545 and 3909 joined, like in the accepted surf test.
- Ladders are 7 thick instead of 1, because CS2 drops very flat hulls. The floor of backwards course 4 has a visible underside: with nodraw there the compiler makes no collision.
- Crowns and the character items were renamed bombs. Now: walk over one as T to wear it, `!drop` takes it off.
- Speed effects push the player, because the script can not raise the maximum speed.
- Left out: small glow sprites, dust, the tactical grenade, the item that only the author could get.
- Alone in the server: no round end, and a new life after death.

## Not certain until played
Look of textures and light, balls of volleyball (hitting them), Roulette sparks, special guns, worn items, moving guns with a model on top, frame rate, feeling of the climbs.

## Paint and "Draw and guess" (2026-12-25)
- E on a canvas = painter. Hold E (or left click) to draw, R = menu (18 colors, 4 brushes, eraser, fill, undo, clear, start the game). Walking away stops. The buttons on the wall still work.
- The game: everybody in the paint room plays, on the left canvas. The painter picks 1 of 3 words, 80 seconds, guesses go in the normal chat, English and Portuguese both count, accents do not matter. Guesser 5-10 points (faster = more), painter 5. First to 50 wins. A free letter after half and three quarters of the time. Needs 2 players, alone it can be tested (then the painter may guess).
- A line is two model pieces of the same length (`ink0`-`ink8`, `ink9` = paper), one from each end, so it is exact with few entities. At most 1500 pieces per canvas.
- `paint_ui.py` writes the screens and pieces, the words are in `undertale.js`.
## Armory
- Frames with the gun, its name and one size rule (`display`, `armory` in `build_full.py`). Sizes in `GUN_BOX` were read from the CS2 model files.

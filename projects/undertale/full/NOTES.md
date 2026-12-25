# The whole map: jb_undertale (addon `jail_undertale`)

**Status 2026-12-25: first complete version. Tested only in the simulator, nobody has played it in the game yet.**
Load: `map_workshop jail_undertale jb_undertale`. Only on PC felipe. Original map by thorgot, CC BY-NC-ND 4.0: **do not publish without permission**.

## START HERE: open points after play test of build 9 (2026-12-25)
Nothing below is fixed yet. João had to leave and turned the PC off. State: commit c57a04f = build 9, map and script in the addon are the same. João's screenshots: `C:\Joao\undertale_import\playtest_build9\32-41` (PC felipe, not in the repo), next to them the light measuring scripts `spots.py`, `vols.py`, `flip.py`, `kv3.py`. "Seen" = in the screenshots, "Guess" = not checked.

1. **Armory: João wants it like the OLD MAP** (his words). So take out the frames, plates and name labels from `armory()` in `build_full.py`.
   - Next step: read position, angles, model and sequence of the 13 gun props from the original .bsp (`shelf()` finds them, they are first person `v_` models) and copy how they stood there. If it is still unclear, ask João for a picture of the old armory. The version before the frames is `C:\Joao\undertale_import\build_full_before8.py`, but he did not like that one either (small, not under the buttons).
   - Seen (32, 33): SSG 08, AK-47 and M4A1-S sit in their frames. M4A4 and P90 are about half a frame too far right, M4A4 also too high, AUG a little. All pistols sit too high and to the right. Dual Berettas are broken: a very large cut-off piece, and a thin part goes through the button above.
   - The sizes come out as calculated, the positions do not. Guess: `GUN_BOX` does not fit the pose that the game shows. Do not use it again without checking.
2. **Metal is magenta** (33, 34): pistols in the hand and on the wall in the armory, purple in the red corridor. The same pistols are normal grey at 9 Colors (35). Guess: wrong or missing reflections (cubemaps) in these rooms. João confirmed: `buildcubemaps` was run correctly and it stays the same, so running it again is not the fix. Look at the `env_cubemap` / combined volume of these rooms: position, size, and which one the armory really uses.
3. **Paint** (40, 41):
   - The lines and the text bar work, the face he drew is clean, only a bit angular. Curves could follow the hand more closely (`offLine` limit in `penTo`).
   - João: "really cool, just the texture bugs sometimes when I draw just a little". Seen in 40: dark holes in a small scribble. Guess: flicker between surfaces that are too close. The first pieces are only 0.005 units in front of the paper (`PAPER + l.order * .005` in `drawLine`), later ones are further away, so it hits small drawings most. Try a larger first gap (about 0.3) and larger steps.
   - **The paper is not visible.** The canvas stays black, although the color chip says the paper is brown. Guess: `ink9` faces the wrong way or is behind the canvas.
   - He drew with the eraser (the bar says "Hold E: erase"), so he got the paper color. With a visible paper this explains itself. Still make it clearer, for example go back to the brush after "fill".
   - Colors on the canvas are much darker than the chip: brown 128 64 24 looks like about 65 18 0. Guess: the color in the `.vmat` is taken as linear. Compare with the wall buttons, those look right.
   - The frame on the wall buttons stays on red, it does not follow the R menu.
   - The menu gave him brown, which is only in the R menu, so the menu and the cursor work. Draw and guess: no report yet, ask.
4. **Surf** (36, 37): the hard surf is too dark (37, hands and walls almost black). On the ramp of 36 there is a hard diamond-shaped shadow and thin dark lines where ramp pieces meet. The world copies for ramp light were new in build 9. The measured ramp light of build 8 was half of the original at the bright end (0.28 against 0.54), build 9 was not measured per spot.
5. **9 Colors** (35): still too bright in the middle of the tiles: white, yellow and green are fully burnt out. The sign "9 Colors" is dull grey with dark text.
6. **Lava rooms** (38 stepping stones, 39 lava columns): 39 is very dark, the hands are black. 38 looks fine to me. Compare both with the original light. I do not know the exact places, find them by the pictures.
7. **Red corridor** (34): darker than before, but a very strong pure red. Measured equal to the original (0.46 against 0.45). Ask João if it is okay now.
8. No report yet: revolver at spleef (in the armory picture 33 no loose part is visible), cell lamps, end of the backwards race, volleyball sign, wall of the old screenshot 7, end of the dodge course.

Order for next time: read the original armory, fix paper and paint colors, reflections, then light of surf and 9 Colors, and one `fine` build for all of it (`build_all.sh 10 fine`, CS2 closed).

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

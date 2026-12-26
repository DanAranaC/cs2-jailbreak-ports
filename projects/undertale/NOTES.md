# jb_undertale (addon `jail_undertale`)

**Finished 2026-12-26 and on the Workshop, friends-only.** João: "all good and perfect", and after the last build "everything works". 19 builds in 3 days (24 to 26 December).
The published map is **build 19 with visibility**, the script with `DEBUG = false`, and `buildcubemaps`. Load: `map_workshop jail_undertale jb_undertale`. Only on PC felipe.
Original map by thorgot, CC BY-NC-ND 4.0. thorgot gave permission for the port (João, 2026-12-26). Text and steps for the Workshop: `WORKSHOP.md`. Games and logic: `MINIGAMES.md`.
General lessons are in `docs/` (start with `9-next-port.md`). This page is only about this map.

He accepted the map as a whole. Never mentioned one by one: hitting the volleyball, Roulette sparks, Draw and guess with several players, moving guns with a model on top.

## To change something
1. Script only: edit `undertale.js`, `bash all_sims.sh`, `python build_full.py --script`, `mp_restartgame 1`. For testing set `DEBUG = true`, and back to `false` before the upload.
2. Map: CS2 closed, `build_all.sh N fine`, João plays, then `build_final.sh N`, `buildcubemaps`, upload to the same Workshop item.
3. Never edit the map in Hammer: `build_full.py` overwrites it.

## How it is made
No Valve importer. The map is rebuilt from the original .bsp, and the original entity logic runs inside the script.

| File | Does |
|---|---|
| `tools/bsp_extract.py BSP WORK` | .bsp -> `C:\Joao\undertale_import\map.pkl` (brushes with texture positions, all entities) |
| `assets.py` (with `tools/source1_assets.py`), then `compile_assets.sh` | textures, 12 models, 50 sounds into the addon |
| `build_full.py` | writes the .vmap, sound events, `script_data.json` and the finished script. **Overwrites the .vmap: never after editing it in Hammer** |
| `build_full.py --script` | only script and sounds: no build needed, `mp_restartgame 1` in the game |
| `undertale.js` | the script. Relays, counters, cases, timers, filters, triggers, buttons ... work like in the old engine, with the original names |
| `secrets.sim.mjs` | plays every secret from its `!go` place to the reward |
| `dump_world.py` | walls of the map for the simulator (after a new extract) |
| `all_sims.sh` | plays all games in the simulator, a few seconds. `node games.sim.mjs "spleef"` = one of them |
| `places.mjs` | are the `!go` places free? |
| `build_all.sh N fine` | everything: generate, compile, all checks. N = number of the build, the next one is **20**. Without vis |
| `build_final.sh N` | after `build_all.sh`: the final build with vis, and installs it. 14.5 minutes |
| `make_radar.py`, `sign_ui.py`, `paint_ui.py` | minimap from the .bsp, signs in the style of the map, screens and pieces of the paint games |
| `ramp_light.py`, `ramp_check.py` | one smooth light for all surf ramps, and the measurement of their joints |
| `fit_lamps.py` | corrects the lamps after a lit build, writes `lamps.json`. Only once per build |
| `tests/` | the small test maps from before (`ramp_test`, `surf_course`, `three_games`). `build_full.py` still uses `tests/surf_course/ramps.py` |

Only the compile step: `templates\BUILD_MAP.bat jail_undertale jb_undertale good` (with light) or `nolight`.
Something in the map does the wrong thing: look up the original entity by its number. Pieces in the map are called `e<number>`, the same number as in `script_data.json`.

## Chat commands (only with `DEBUG = true`, and while just one team has players)
`!go NAME` (cells armory simon colors dodge dodgetrain surf surfstart strafe backwards spleef arena square volley paint rope piano climb decathlon basket disco credits secretdodge), `!open` breaks the cell doors, `!press BUTTON`, `!fire NAME INPUT VALUE`, `!where`, `!check`. Secrets have `!go` names too (list `SECRETS` in `undertale.js`, `!go` alone writes them all). These places keep the name of the player, because the two buttons of the CZ75 need it. Always: `!drop` takes off a worn item.
**The cells must be open** before strafe and some secrets work, that is original.

## Different from the original
- Simon buttons work as soon as the last color shows (João). Smash sound = metal door, on impact (João).
- Auto bhop: hold jump, like in Arcade. Surf ramps 545 and 3909 joined, like in the accepted surf test.
- Ladders are 7 thick instead of 1, because CS2 drops very flat hulls. The floor of backwards course 4 has a visible underside: with nodraw there the compiler makes no collision.
- Crowns and character items were renamed bombs. Now: walk over one as T to wear it, `!drop` takes it off. One worn item per player: a new one replaces the old, which stays on the floor.
- Speed effects push the player, because the script can not raise the maximum speed.
- The Mettaton item stays in its invisible cage until disco button 4 is pressed after he talked (`CAGES`), because items do not touch player clip.
- 9 Colors has a panel left of the start button: damage of a wrong tile 0, 25, 50 or IK, and the game stops when N prisoners are alive. IK and OFF = the original, back to them every round. One order hurts once. If several die in the same order, fewer than N can be left.
- Spleef and dropper: no legs and no knife. The knife is taken after the gun is given, both come back on every way out.
- Cells: no fall damage (`CELLS` box), they open by themselves 60 s after the freeze time, every winner gets a prize (below).
- Nothing is written in the chat. `notice()` shows a line on the screen, to one player or to all. `say` is only for test commands.
- Left out: small glow sprites, dust, the tactical grenade, the item that only the author could get.
- Alone in the server: no round end, and a new life after death.

## Cells
- **Prizes:** the original draws 0 to 2 vents, places and guns per round, so the first winner got nothing in 4% of the rounds and the second in 30%. In cells 2, 2b and 6 the crown zone sticks out and could eat the prize, and most of the finish in cell 6 has no crown. `wonCell()` gives a health shot when nothing else came. 0 missing in 560 simulated wins.
- **No fall damage:** the zones of the original did not work in the game for players who spawn inside them. In the simulator they did.
- **Lasers:** round body, radius 14, 4 units less at feet and head (`BODY`). Smaller than 13.5 would fit between lines that are 27 apart and open a short cut.

## Armory and guns
- Like the old map (João): no frames or names. Rifles upright with the barrel up (`-90 90 0`), pistols flat with the barrel to the left (`0 90 0`), `display()` in `build_full.py`. Sizes 1.1 and 1.4 are the AI's choice.
- Gun models are moved by the bone `weapon_offset`: `GUN_AT`. Dual Berettas and revolver need the pose `dropped`, or holster and speed loader show.

## Light
- `fit_lamps.py` compares every lamp with the light stored in the original and writes `lamps.json`. On purpose different: deep surf rooms (z -5000 to -600) 1.5 times brighter, the nine lamps of 9 Colors hang higher. Quick build `build_all.sh N fast`, `fit_lamps.py`, then `fine`. Only once per build.
- The light grid needs points below the lamps: 96 units measured (and lit hands and guns) wrongly in the area of 9 Colors, surf start and Simon. Now 48 there (`voxel()`).
- About 90 `env_cubemap_box`, one per room or passage (`reflections()`). One picture per light volume had made the armory guns pink.
- The original has no HDR light and no tonemap entity, so it never changed its exposure.
- Crazy shadow under the finish of the backwards race (-3090 6010 -110): brush 840 had no underside. Now closed, with three weak lamps below. About 88 other places are much brighter than the original, a third of them see such a missing face. Left alone, João did not mind.

## Surf ramps
- `ramp_light.py` paints one smooth light for all ramps: unlit material, ground texture x light of the original. Pictures are BC7 (`rampN.vtex`): DXT1 gave reddish and greenish patches that João saw at once, although the mean error was 0.6 of 255.
- Hard diamond-shaped shadow: the real ramp stuck out through its light copy. Fixed with `lifted()`.
- Hard surf, dead stop at -744 5446 -2453: one step before the joint of two equal straight pieces (4114, 4118). `surf_ramps()` makes such neighbours one piece.
- `ramp_check.py`: joints middle 0.0%, biggest 3.9%.

## Visibility
`build_final.sh`: 436 blockers from `tools/bsp_solid_boxes.mjs`, 32 unit cells, 5 GB of memory. 0 of 125,833 sight lines wrongly hidden, from standing places 2 of 355,205 (over 5000 units long). 4.3% of the map drawn on average. The source in the addon stays without blockers.
Without the shell the same cells hid 0.2 to 0.5%, 16 unit cells were not better, and 8 unit cells needed over 9.6 GB. The log says "160 meshes with no vis membership" (2 without vis), 514 triangles: João saw nothing wrong.

## Paint and "Draw and guess"
- E on a canvas = painter. Hold E or left click: draw. **Short click on E** (under 0.25 s, pen not moved): camera on or off. R = menu (18 colors, 4 brushes, eraser, fill, undo, clear, start the game). Inspect: brush or eraser. Walking away stops. The buttons on the wall still work.
- The camera stands in front of the middle of the paper, `CONTROLLED_POSITION` leaves the aim to the mouse. The player is moved behind it, or the own body would be in the picture. `freePawn()` ends it after a script restart, death, new life and noclip.
- The game: everybody in the paint room plays, on the left canvas. The painter picks 1 of 3 words, 80 seconds, guesses go in the chat, English and Portuguese both count, accents do not matter. Guesser 5-10 points (faster = more), painter 5. First to 50 wins. A free letter after half and three quarters of the time. Needs 2 players (alone only for testing).
- A line is two model pieces of the same length (`ink0`-`ink8`, `ink9` = paper), one from each end. At most 1500 pieces per canvas. Layers: `docs/8-minigames.md`.

## Buttons, signs, minimap
- **Buttons that move:** a `func_button` without spawnflag 1 slides (movedir, size minus lip, speed), waits, comes back. `flat_sign()` must not make a world copy of them, or a second cord hangs still.
- **Sounds:** `soundOf()` picks start, off, pick, click, gun, cord or refuse (locked). Piano, Simon and mouse hole only play their own sound. The original used `button14.wav` for 86 buttons, CS2 does not have it.
- **Signs must look like the map:** `sign_ui.py` makes grey plates with lilac edges out of the original "Paint" sign, with pixel letters. Settings: a plate per choice, the round grey button under it, yellow letters (`colors_on_*`) for the choice of now.
- **Minimap:** the original picture by thorgot was in the .bsp (`resource/overviews`), `make_radar.py` installs it. A drawn one for maps without a picture is in commit 55ab2c4.

## Secrets
- **Cheese:** the grenade is inside the solid `cheese_brush`, and in CS2 a solid brush hides an item. That brush is not solid now, touching the table brings the grenade.
- **Pacifist heals only others:** `pacifist_c4_healer` is a ring from about 90 to 256 units, the wearer stands in the hole. Original.
- **Genocide:** Mettaton only takes hits while his picture is on a screen (2.9 s), and standing near him makes him talk, which counts for neutral. The screen says who is left (`alive()`). The neutral ghost disappears when the genocide or pacifist item comes. The bomb of a route (`bomb_<item>`, `showBombs()`) is visible while nobody wears it. Neutral = ghost costume and alpha 50.
- **Vent panels (disco, strafe):** the breakable is 2 units behind the locked door, and CS2 reports a bullet only at the door, so the script continues the line 16 units. The knife works too (added for João).

## Extras: NOT in the map, kept for a future one (decision of João, 2026-12-25)
João keeps Undertale as it was. The new modes below are finished in the simulator but were never seen in the game. He may use them in a map of his own.
- `build_full.py` and `build_all.sh` leave `extras/` out. With `EXTRAS=1` before the command they go in (also the signs and screens).
- Signs of the base map: `base.signs.json`.

Tutorial, modes, options and records for every minigame. Guide for the code: `extras/README.md`. The first mode of a game is always the original.
| File in `extras/` | Games | New modes |
|---|---|---|
| `runs.js` | surf, strafe jump, decathlon | time trial, coin run, last man out, relay, backwards surf, streak, cup, all events, three lives |
| `climbs.js` | backwards race, climbs, cells | moonwalk, crab, three peeks, red light, wall, lava, king, wind, speedrun |
| `mind.js` | Simon, 9 Colors | reverse, blind, copycat, endless, memory, opposite, Simon says, mystery |
| `dodge.js` | dodge course, jumprope | blue and orange, jump and duck, bullet hell, gold rush, skeleton show, crazy rope, duel |
| `shoot.js` | spleef, shootout | shrinking floor, bombs, color floor, power ups, flying ring, horse, knockout |
| `arena.js` | volleyball, roulette | points, hot potato, smash, crazy ball, Russian roulette, truth or dare, wheel, hot seat |
| `art.js` | paint, piano | teams, one line, vanishing ink, copy, contest, falling notes, learn, repeat, duel |
| `party.js` | disco, armory, shop, marathon, guard tools | freeze dance, dance orders, musical chairs, pistol day |
- Players: hold F in a game, `!help`, `!games`, `!shop`, `!gold`, `!marathon`. Guards: `!tools`. Alone: `!mode GAME MODE`.
- Signs need a map build, everything else only the script. Tests: `bash all_sims.sh extras` (about 2 minutes). Without the word it tests the base map (10 seconds).
- Check first in the game: the volleyball ball in the new modes (the script steers a `func_physbox`), blue and orange walls on the moving platform, falling notes on the piano, checkpoints of hard surf.
- Known and left: Simon stopped at the exact end of a row plays one more row of lights, then ends by itself.

## Backups (PC felipe, `C:\Joao\undertale_import`)
| File | What |
|---|---|
| `backup_live/build19_cubemaps.vpk` | the published map |
| `backup_live/build18.vmap` | its source (same as in the addon) |
| `backup_live/build18_cubemaps.vpk` | the version without visibility |
| `backup_live/build16*`, `build17*`, `jb_undertale_build14/15*` | older builds, not needed any more |
| `playtest_build9/` | João's screenshots 32 to 41, of `jb_undertale_build9.vpk` |
| `map.pkl`, `world.json`, `assets.json` | read from the original, needed by `build_full.py` and the simulator |

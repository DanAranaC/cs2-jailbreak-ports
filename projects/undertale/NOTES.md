# The whole map: jb_undertale (addon `jail_undertale`)

**Status 2026-12-25: the whole map with all games is built (build 14).** João played build 9 and said: almost everything worked the first time, only the light caused problems.
**Not tested in the game yet:** the secrets, and everything that changed after build 9 (light, armory, paint fixes, surf shadow). General lessons: `docs/6-hand-conversion.md`, `7-surf-and-movement.md`, `8-minigames.md`, light in `5-lighting-and-builds.md`.
Load: `map_workshop jail_undertale jb_undertale`. Only on PC felipe. Original map by thorgot, CC BY-NC-ND 4.0: thorgot gave permission for the port (João, 2026-12-26), goes on the Workshop as friends-only.

**Status 2026-12-26: finished.** João: "all good and perfect". The published map is build 18 plus the script with `DEBUG = false` (test commands off, set it to `true` for testing). Backup: `backup_live/build18.*`. Text and steps: `WORKSHOP.md`.

**After João's bug test (2026-12-26, script only, no build):**
- No fall damage inside the cells (`CELLS` box). The zones of the original did not hold in the game for players who spawn inside them; in the simulator they do.
- Paint camera: João was stuck in the paint room, most likely because a new script was installed while the camera was on. `freePawn()` now ends it after a script restart, death, new life and noclip.
- Nothing is written in the chat any more (`say` is only for test commands). `notice()` shows a line on the screen, to one player or to all.
- Every cell winner gets a prize (`wonCell`). The original draws 0 to 2 vents, places and guns per round: the first winner got nothing in 4% of the rounds, the second in 30%. Now a health shot. Also: in cells 2, 2b and 6 the crown zone sticks out and could eat the prize, and most of the finish in cell 6 has no crown.

**Visibility works since build 19 (2026-12-26), the Arcade way:** `bash projects/undertale/build_final.sh N` (CS2 closed, 14.5 minutes, 5 GB of memory): 436 blockers from `tools/bsp_solid_boxes.mjs`, 32 unit cells, light 4096. 0 of 125,833 sight lines wrongly hidden, from standing places 2 of 355,205 (over 5000 units long), 4.3% of the map drawn. The source in the addon stays without blockers. Without the shell the same cells hid 0.2 to 0.5% (8 unit cells: over 9.6 GB, stopped). The log says "160 meshes with no vis membership" (2 without vis): 514 triangles, not looked at. Backups: `build18_cubemaps.vpk` (without vis), `build19_vis.vpk`. Not seen in the game yet.

## START HERE: state after the play test of build 9 (2026-12-25)
Fixed in build 14, **not seen in the game yet**. João's screenshots of build 9: `C:\Joao\undertale_import\playtest_build9\32-41` (PC felipe). The map he played: `C:\Joao\undertale_import\jb_undertale_build9.vpk`.
- **Armory like the old map** (his words): no frames or names. Angles from the original: rifles upright with the barrel up (`-90 90 0`), pistols flat with the barrel to the left (`0 90 0`). `display()` in `build_full.py`. Sizes 1.1 and 1.4 are my choice, the old first person models could not be measured.
- The gun models are moved by a bone `weapon_offset`, not by their mesh: `GUN_AT` (read from the model files, agrees with his screenshots). The black piece on the Dual Berettas was their holster, pose `dropped` should hide it, like the speed loader of the revolver.
- **Pink metal:** one reflection picture served a whole light volume (the one of the armory was taken in a pink room). Now `reflections()` makes about 90 `env_cubemap_box`, one per room or passage.
- **Paint:** the paper (y 4090.1) was behind the lightmapped copy of the canvas (4090.2, from `flat_sign`), and so were the first lines. Now 4090.6. Colors were darkened twice (`TextureColor` in a `.vmat` is a normal color, no power of 2.2). After "fill" the brush is a color that can be seen. The frames on the wall buttons follow the R menu.
- **Light:** `fit_lamps.py` compares every lamp with the light stored in the original and writes `lamps.json`. On purpose different from the original: deep surf rooms (z -5000 to -600) 1.5 times brighter, and the nine lamps of 9 Colors hang higher.
- The light grid needs points below the lamps: with 96 units it measured (and lit hands and guns) wrongly in the area with 9 Colors, surf start, Simon. Now 48 there (`voxel()`). After changing lamps: quick build `build_all.sh N fast` (about 1 minute of light), `fit_lamps.py`, then `fine`. Run the fit only once per build.
- The original has no HDR light and no tonemap entity, so it never changed its exposure.
- No report yet: Draw and guess, revolver at spleef, is the red corridor okay. Hard diamond-shaped shadow on a surf ramp (36): the real ramp stuck out through its light copy; fixed with `lifted()` in build 14, only calculated (blocked light paths 1758 -> 8), not seen in the game.

## How it is made
No Valve importer. The map is rebuilt from the original .bsp, and the original entity logic runs inside the script.

| File | Does |
|---|---|
| `tools/bsp_extract.py BSP WORK` | .bsp -> `C:\Joao\undertale_import\map.pkl` (brushes with texture positions, all entities) |
| `assets.py` (with `tools/source1_assets.py`), then `compile_assets.sh` | textures, 12 models, 50 sounds into the addon |
| `build_full.py` | writes the .vmap, sound events, `script_data.json` and the finished script. **Overwrites the .vmap: never after editing it in Hammer** |
| `build_full.py --script` | only script and sounds: no build needed, `mp_restartgame 1` in the game |
| `undertale.js` | the script. Relays, counters, cases, timers, filters, triggers, buttons ... work like in the old engine, with the original names |
| `dump_world.py` | walls of the map for the simulator (after a new extract) |
| `all_sims.sh` | plays all games in the simulator, a few seconds. `node games.sim.mjs "spleef"` = one of them |
| `places.mjs` | are the `!go` places free? |
| `build_all.sh N fine` | everything: generate, compile, all checks. N = number of the build, the next one is **15** |
| `fit_lamps.py` | corrects the lamps after a lit build, writes `lamps.json`. Only once per build |
| `tests/` | the small test maps from before (`ramp_test`, `surf_course`, `three_games`). `build_full.py` still uses `tests/surf_course/ramps.py` |

Only the compile step: `templates\BUILD_MAP.bat jail_undertale jb_undertale good` (with light) or `nolight`.
Something in the map does the wrong thing: look up the original entity by its number. Pieces in the map are called `e<number>`, the same number as in `script_data.json`.

## Chat commands (only while just one team has players)
`!go NAME` (cells armory simon colors dodge dodgetrain surf surfstart strafe backwards spleef arena square volley paint rope piano climb decathlon basket disco credits secretdodge), `!open` breaks the cell doors, `!press BUTTON`, `!fire NAME INPUT VALUE`, `!where`, `!check`. **Secrets have `!go` names too** (list `SECRETS` in `undertale.js`, `!go` alone writes them all). The chat then says what to do. These places keep the name of the player, because the two buttons of the CZ75 need it. Always: `!drop` takes off a worn item.
**The cells must be open** before strafe and some secrets work, that is original.

## Different from the original
- Simon buttons work as soon as the last color shows (João). Smash sound = metal door, on impact (João).
- Auto bhop: hold jump, like in Arcade. Surf ramps 545 and 3909 joined, like in the accepted surf test.
- Ladders are 7 thick instead of 1, because CS2 drops very flat hulls. The floor of backwards course 4 has a visible underside: with nodraw there the compiler makes no collision.
- Crowns and the character items were renamed bombs. Now: walk over one as T to wear it, `!drop` takes it off.
- Speed effects push the player, because the script can not raise the maximum speed.
- The Mettaton item stays in its invisible cage until disco button 4 is pressed after he talked. Before 2026-12-25 it fell to the floor at once, because items do not touch player clip (`CAGES` in the script).
- Left out: small glow sprites, dust, the tactical grenade, the item that only the author could get.
- Alone in the server: no round end, and a new life after death.

## Not certain until played
Look of textures and light, balls of volleyball (hitting them), Roulette sparks, special guns, worn items, moving guns with a model on top, frame rate, feeling of the climbs.

## Paint and "Draw and guess" (2026-12-25)
- E on a canvas = painter. Hold E (or left click) to draw, R = menu (18 colors, 4 brushes, eraser, fill, undo, clear, start the game). Walking away stops. The buttons on the wall still work.
- The game: everybody in the paint room plays, on the left canvas. The painter picks 1 of 3 words, 80 seconds, guesses go in the normal chat, English and Portuguese both count, accents do not matter. Guesser 5-10 points (faster = more), painter 5. First to 50 wins. A free letter after half and three quarters of the time. Needs 2 players, alone it can be tested (then the painter may guess).
- A line is two model pieces of the same length (`ink0`-`ink8`, `ink9` = paper), one from each end, so it is exact with few entities. At most 1500 pieces per canvas.
- `paint_ui.py` writes the screens and pieces, the words are in `undertale.js`.

## Next play test
1. Armory, paint, light and the first surf ramps (list in "START HERE").
2. **Secrets**, one by one: `!open`, then the `!go` names of the secrets. `secrets.sim.mjs` plays every one from start to reward with only these names and hints, but the game must show if the places, jumps and looks are right (models are not in the simulator, `!go dummy`, `sans`, `flowey`, `dog` stand close to one). Look for `not ported:` in the console after each.
3. Draw and guess (alone, the painter may guess) and the revolver at spleef.
4. With more players: volleyball, roulette, shootout, jumprope, winner places.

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

## Paint controls (2026-12-25)
- Hold E or left click: draw. **Short click on E** (under 0.25 s, pen not moved): camera on or off. It stands still in front of the middle of the paper, `CustomCameraMode.CONTROLLED_POSITION` leaves the aim to the mouse. The player is moved behind it, or the own body would be in the picture. The dot of the click is taken away again, dots are made with left click.
- Inspect: brush or eraser. R opens and closes the menu. **To check in the game:** does R reach the script while the menu shows the cursor?
- Two signs over the wall: how guards start and stop Draw and guess, and the painting keys. They need a map build.

## Last wishes before the final build (2026-12-25)
- **Buttons that move:** a `func_button` without spawnflag 1 slides (movedir, size minus lip, speed), waits, comes back. The lamp cords (`armory_vent_climb`, `bhop_button`) go up 6 units, the jumprope buttons go in. `flat_sign()` must not make a world copy of them, or a second cord hangs still: needs the build.
- **Button sounds:** `soundOf()` picks start, off, pick, click, gun, cord or refuse (locked). Piano, Simon and mouse hole only play their own sound, like in the original. New speakers `fx_*` need the build, before it everything plays `click`. The original used `button14.wav` for 86 buttons, CS2 does not have it.
- **Spleef:** alpha 254 hides only the own legs, others see the player as always. The knife is taken after the gun is given. Both come back on the way out, at stop, at death and in a new round.
- **Cell lasers:** round body, radius 14, 4 units less at feet and head (`BODY`). Smaller than 13.5 would fit between lines that are 27 apart and open a short cut.
- **Cells open by themselves** 60 s after the freeze time, with a chat line 10 s before.

- **Dropper (strafe jump):** no legs and no knife below the platform (`DROPPER`), same code as spleef.
- **9 Colors, new panel left of the start button** (not in the original): damage of a wrong tile 0, 25, 50 or IK, and the game stops by itself when N prisoners are alive. Defaults IK and OFF = the original, back to them every round. Buttons `colors_*` are made in `script_data()` (`COLOR_BUTTONS`), the plates and texts in `build()`. One order hurts once. A prisoner who leaves the room still counts until death. If several die in the same order, fewer than N can be left.
- **Minimap:** the original picture by thorgot was packed in the .bsp all the time (`resource/overviews`), `make_radar.py` installs it. A first one, drawn from the walls, was ugly (João). It is in commit 55ab2c4 for a map without a picture.
- **New signs must look like the map:** black plates with Arial were "too ugly" (João). `sign_ui.py` makes grey plates with lilac edges out of the original "Paint" sign, with pixel letters. Settings: a plate per choice, the round grey button under it, and yellow letters (`colors_on_*`, func_brush) for the choice of now. The two paint signs hang left and right of the original one, not on it.

## Play test of the secrets (2026-12-25)
- **Cheese could not be taken:** the grenade is inside the solid `cheese_brush`. In CS2 a solid brush hides an item. Now that brush is not solid, and touching the table brings the grenade to the player.
- **One worn item per player:** hearts, knives, crowns are all a renamed C4 and appear at the same place. CS:GO dropped one with G. Here the new item replaces the old one, which stays on the floor.
- **Pacifist heals only others:** `pacifist_c4_healer` is a ring from about 90 to 256 units. The wearer stands in the hole, like in the original.
- **"Genocide only gives a costume":** that costume was the neutral ghost. With a knife you stand close so long that everybody also talks, and that counts for neutral, so both items lay on the same carpet. Now the ghost disappears when the genocide or pacifist item comes. The bomb of a route (`bomb_<item>`, `showBombs()`) is visible while nobody wears it. Neutral = ghost costume and alpha 50, like in the original.
- **Surf hard, dead stop at -744 5446 -2453:** one step before the joint of two equal straight pieces (4114, 4118). `surf_ramps()` now makes such neighbours of one entity one piece (5 joints gone, same volume). Not proven in the game yet.
- **Light on the ramps:** `ramp_light.py` paints one smooth light for all ramps (unlit material, ground texture x light of the original, also from the lightmaps of the difficulty ramps). `ramp_check.py` measures the joints in the map file: middle 0.0%, biggest 3.9%. In build 17 (2026-12-26), not seen in the game yet.
- **Genocide works in the game** (João, build 17). The missing one was Mettaton: he only takes hits while his picture is on a screen (2.9 s), and standing near him makes him talk (= neutral). The chat now says who is left (`alive()`).
- **Ramp pictures are BC7** (`rampN.vtex`): DXT1 gave reddish and greenish patches that João saw at once, although the mean error was only 0.6 of 255.
- **Crazy shadow under the finish of the backwards race** (-3090 6010 -110): brush 840 had no underside. Now closed, with three weak lamps below. About 88 other places are much brighter than the original, a third of them see such a missing face. Left alone, João did not mind.
- **Vent panels (disco, strafe):** the breakable is 2 units behind the locked door. A bullet impact of CS2 is reported only at the door, so the script continues the line 16 units. The knife works too (added for João, in the original data nothing shows that it did).
- The old tests missed all of this because they called the inputs directly. A test of a secret must do what the player does.


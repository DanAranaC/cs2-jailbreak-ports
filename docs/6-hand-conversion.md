# Hand conversion (CS:GO .bsp to CS2 without Valve's importer)

How jb_undertale was ported on 2026-12-24/26: the whole map with all its games, 19 builds, finished and published for friends. João's verdict: almost everything worked the first time, only the light needed several rounds. **He prefers this way.** Both ways side by side, and the order of work: `9-next-port.md`.

## The idea
1. The compiled .bsp still holds everything: exact shapes, texture positions, all entities with their connections, textures, models, sounds, and even the finished light.
2. A program writes the CS2 map from that. The map only gets things that can be **seen or touched**, called `e<number>`, with the number of the original entity.
3. The **original logic is not translated**. It goes as data into the script, and the script runs it like the old engine did (relays, counters, timers, filters, triggers, buttons).

Why it went well: thorgot's logic was already right, so running it keeps every time, chance and rule. Rebuilding each game by hand means guessing them again.

## Importer or by hand?
| | Importer (`1-port-pipeline.md`) | By hand |
|---|---|---|
| Used for | Electric Revamp, Arcade | Undertale |
| What gets lost | a long list, found one by one while playing | only what our program does not know, and it prints that |
| Changing something everywhere | edit the finished map with scripts | change one rule, make the map again in 30 seconds |
| Editing in Hammer | yes | **no**, the program overwrites the map |
| Needs | CS:GO files (`csgo_legacy`), Hammer | Python, and a map that is mostly brushes and entity logic |
| Weak at | logic, triggers, signs, lamps, surf ramps, round start | terrain, animated models, big VScript games |

Check first with `python tools/bsp_info.py MAP.bsp` and step 1 below. Undertale had 0 displacements, 5 small VScript files and 12 models. Arcade has 74 displacements, but all were flat signs, and `tools/bsp_disp.py` reads them now (`bsp_extract.py` still only counts them). Its 9200 lines of VScript had to be written new on either route.

## Steps
Times are from PC felipe. `WORK` = a folder outside the project without special letters, e.g. `C:\Joao\undertale_import`.

| Step | Command or file | Result |
|---|---|---|
| 0 | `python tools/bsp_info.py MAP.bsp INFO` | `entities.txt` and `pak.zip` (textures, models, sounds, scripts). Write the list of minigames from it: `projects/undertale/MINIGAMES.md` is the example |
| 1 | `python -I tools/bsp_extract.py MAP.bsp WORK` | `map.pkl`: brushes and entities. Compare the printed numbers with the original |
| 2 | own `assets.py` with `tools/source1_assets.py` | textures, models, sounds in the addon. Then compile them (`compile_assets.sh`) |
| 3 | **test maps for the risky parts** | small maps, each played by João, before the whole map is built |
| 4 | own `build_full.py` with `tools/meshgen.py` | the `.vmap`, sound events and the script with its data |
| 5 | `tools/rooms.py` (used in step 4) | light volumes, reflection pictures, lamps away from walls |
| 6 | simulator tests | all games played without CS2, in seconds |
| 7 | `build_all.sh N nolight`, later `fine` | compiled map and all checks |
| 8 | light: `5-lighting-and-builds.md`. New since Undertale: paint the original light onto the walls | |
| 9 | `build_final.sh N` | the same with vis, installed only when it is good. Then `buildcubemaps` |

Step 3 was the best decision of the port. Surf, Simon, 9 Colors and the Dodge course were each accepted alone, so in the full map only the connections could be wrong.

### What `tools/` does for every map, and what is written per map
Shared and proved on Undertale: `bsp_extract`, `source1_assets`, `meshgen`, `rooms`, `original_light`, `check_files`, `check_light`. `bsp_extract` also reads Electric Revamp. It leaves out its 42 area portals, which CS2 does not need, and 2 other pieces nobody has looked at.
Per map: `build_full.py` (special doors, trains, ropes, displays), the script, the tests. **Copy Undertale's files as a start and delete what belongs to its rooms.** They have not been tried on a second map yet.

## How each thing is made
| Original | In the CS2 map |
|---|---|
| world brush | mesh, faces nobody can see become `nodraw` |
| `func_brush`, `func_wall_toggle`, `func_button`, `func_breakable` | `func_brush` named `e<number>`. The script does buttons and breaking itself |
| picture that changes (`env_texturetoggle`) | one `func_brush` per picture, `e<number>_f<n>`, the script shows one |
| `func_door`, `func_movelinear` | `func_movelinear`, drawn closed, `startposition` 0 or 1 |
| moving platform that players ride | `func_tracktrain` on the original `path_track` points. It moves smoothly for the client |
| other trains, spinning things | `func_brush` moved by the script |
| `trigger_*`, `logic_*`, `math_counter`, `filter_*`, `point_template` | **not in the map**, only in the script |
| `env_beam` (crashes CS2) | thin red brush, the script checks who touches it |
| `ambient_generic` | `point_soundevent` with an own sound event |
| weapons of the map | `point_template` for each kind, the script spawns them where needed |
| surf ramp | see `7-surf-and-movement.md` |
| thin flat sign | entity plus a lightmapped copy 0.2 larger (`flat_sign`), or its light is wrong |

### Traps when making geometry
- **Flat pieces lose their collision.** Under about 5 units, add an invisible thicker box (`slab`). Ladders 1 thick became 7 thick.
- **"Failed to create physics hulls" or "ExtrudeReplaceHull failed" in the build log = that shape probably has no collision**, although the build says 0 failed. Found with a probe map (2026-12-26): a `convex_single` block with **two materials** (sides and top) fails, the same block with one material works. Size and number of blocks do not matter. One material per block, and let the build script stop at these lines (`projects/sky_islands/tests/sky_test1/build.sh`).
- **An item inside a solid brush is hidden and can not be taken** (the cheese secret). CS:GO allowed it. Make that brush not solid.
- **A face that was left out because "nobody sees it"** makes strange light: the light builder sees the back of the others. Close brushes that hang free, also underneath.
- **A brush that moves must not get a lightmapped copy** (`flat_sign`), or a second one hangs still.
- **`nodraw` under a wide flat floor of an entity:** no collision at all. Use a visible material there.
- Tiny round shapes do not close as a mesh: rebuild them from their corner points (`ConvexHull`).
- An entity drawn over a wall flickers or hides. Keep a list of what lies in front of what: sign, copy, paper, paint.
- Small textures were drawn with hard pixels. CS2 always smooths, so make every pixel a block (`png(..., crisp)`).
- Weapon models: `prop_dynamic_override`, never `prop_dynamic`, or they disappear silently. The gun is not at the zero point of its model: the bone `weapon_offset` moves it.

## The script that runs the old logic (`projects/undertale/undertale.js`)
General part, to reuse: the entity list, events in order of time, `tell` (inputs), relays, counters, cases, timers, compares, filters, triggers, buttons, breakables, doors, trains, templates, weapons, bullets, movement, rounds.
Only Undertale: Simon's early buttons (`simonLastColor`, called from `counter`), paint, digits, credit room guns, items to wear, chat secrets, `PLACES`.

Details of the old engine that mattered:
- Outputs run **in order of time**, also those with delay 0. Never call the next input directly.
- A `logic_relay` ignores new triggers until its slowest output is done, unless "allow fast retrigger" is set.
- `trigger_hurt` hits every half second with **half** of the number.
- Player names (`targetname`) were used as memory. The script keeps a name per player.
- A `point_template` thing does not exist until it is spawned, unless its flag keeps the original.
- A zone counts on **entering**. Players who spawn inside one were not in it in the game, although the simulator said so: for "no fall damage in the cells" ask the position instead.
- Overlapping zones: the first one touched took the prize of the other. Give the prize from either, once per life.
- A breakable behind a locked door: CS2 reports the bullet only at the door. The script continues the line 16 units.
- After a round start, send all "show / hide" again after 1 and 3 seconds: CS2 loses some changes of the first moment.
- An input nobody ported is printed once in the console: `not ported: CLASS INPUT`. Look for that line after a test.

## Testing without João
1. **Simulator** (`sim_world.mjs`, `games.sim.mjs`): fake players in the real walls of the map. 413 checks in 15 seconds, every game is played to its end. It does not know feel, look or CS2's own physics.
2. **`!check` in the game:** does every piece that the script moves or hides exist? It once found 39 missing pieces.
3. **`!go NAME`, `!press`, `!fire`, `!where`:** let João reach any game in seconds and tell the exact place of a problem. Build them in from the first day.
4. **`!auto` for surf:** hundreds of launches, see `7-surf-and-movement.md`.
5. After changing the generator or a shared tool: make the map into another folder and compare it with the old one (`python tools/fingerprint.py A.vmap B.vmap`). The same input must give the same map.
6. The real engine without a window: `projects/arcade` found out how, see `2-problems-and-fixes.md`.

## Rules that saved time
- One command for everything (`build_all.sh`): make, compile, check files, light and map. Checks that must be remembered are forgotten.
- Never build while CS2 or Hammer is open on the addon.
- Keep the map João played (`.vpk`) and his screenshots, so a report can be compared later.
- Measure against the original instead of judging a screenshot by eye.
- Script-only changes need no build (`build_full.py --script`, then `mp_restartgame 1`).

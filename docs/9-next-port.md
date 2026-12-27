# The next port: what to do from day one

Written 2026-12-26, after Undertale (by hand) and Arcade (Valve's importer) were both finished. This page is the order of work. The details are in the other docs.

## Which way? Both were tried to the end
| | By hand (Undertale) | Importer (Arcade) |
|---|---|---|
| Time from start to accepted | 3 days, 19 builds | 2 days, about 10 play tests, about 10 builds with full light |
| First play test | almost everything worked | about 13 things broken, then about 15 more |
| Most work went into | light | repairing what the importer lost, then light |
| Changing something later | change one rule, make the map again in 30 s, 7 minutes with light | a chain of edit scripts that starts from backups (1 minute) |
| Old logic | runs as data | all games written new (1700 lines), because Arcade had 9200 lines of VScript |

**Choose by hand when** the logic is entities (relays, counters, timers). **The importer only when** the map has much terrain or many animated models. VScript has to be written new either way, so it is no reason for the importer. Displacements are not always terrain: all 74 of Arcade were flat signs and posters, which `tools/bsp_disp.py` can read. Looking back, Arcade could have been made by hand too.

## Order of work
### 1. Before touching anything (an hour)
- [ ] Author and license. Ask for permission **now**, not at the end. Write down music and pictures that belong to somebody else: the map's author can not allow those.
- [ ] A Workshop `.bsp` can be a zip: "not a Source 1 map" = unpack it first.
- [ ] `tools/bsp_info.py`: entities and packed files. Which classes does CS2 not have (fgd files)? After an import `tools/check_io.py` answers that for every connection.
- [ ] Look in the packed files for `resource/overviews` (the radar), `.nut` scripts, `.cfg` (server settings), sky pictures.
- [ ] List every game **and every secret** with its way in. This list is the test plan.
- [ ] Ask João what he remembers and which extras he wants. Wishes that came late cost builds.
- [ ] Which lamps? `_quadratic_attn` or `_linear_attn` (`5-lighting-and-builds.md`).

### 2. Build these in before the first play test
All of them came late in Arcade, and João or the AI lost time without them:
- [ ] Test commands `!go`, `!open`, `!press`, `!fire`, `!where`, `!check`, with a `!go` name and a hint for every secret. Behind one `DEBUG` switch.
- [ ] Simulated matches, and the real engine without a window if the PC can do it.
- [ ] One build command that runs all checks and **stops at the first error** (`projects/arcade/build_all.sh`, `set -o pipefail`).
- [ ] The first build already with quick light (512). João can not judge a map without light, and reported "Light is broken".
- [ ] A `notice()` for messages on the screen of one player. João does not want map messages in the chat.
- [ ] One way out for everything a player can be in (camera, no legs, no knife, speed): death, new life, noclip, new round, script restart. `freePawn()`.
- [ ] Test vis alone now, while the walls are done and nothing else is. It decides early if the shell works.
- [ ] Radar, sky, sounds, post processing file, `point_nav_walkable` for bots.
- [ ] Everything in "Repairs before the first build" of `1-port-pipeline.md` when the importer was used.

### 3. Play tests
- Builds without vis and nav. João tests himself: no bot tests unless he asks (switch on joao-victor: the file `C:/Joao/arcade_import/no_bots`).
- Several fixes per build. Script fixes need no build at all: collect map fixes, send script fixes at once.
- He sends 5 to 15 screenshots. Find each place **by position** (`!where`, `getpos`), not by looks.
- Keep the map he played and the backup before every edit.
- Do not install a new script while he is in the middle of a game: it starts from zero, and his camera stayed on. Tell him first, and `mp_restartgame 1` after.
- Last round, before the final build: win every game as first **and** second (does everybody get something?), fall in the cells, use noclip and die inside everything that takes the camera or the legs.

### 4. Light, once
1. Lamps, light boxes for every room, hidden parts without shadow, reflections.
2. One build with 2048 light.
3. **Paint the light of the original onto the walls** (`tools/paint_light.py`, 17 seconds).
4. Compare pictures: original, build, painted. Then João looks.

Arcade needed about ten lit builds because lamps were tuned instead. See `5-lighting-and-builds.md`.

### 5. Finish
Final build with vis and nav (Undertale: one command, `projects/undertale/build_final.sh`, 14.5 minutes), paint, checks, install, `buildcubemaps`, upload: the list is in "Publishing" of `5-lighting-and-builds.md`.

## What cost the most time in Arcade
| What | Lost (roughly) | Do this |
|---|---|---|
| Light tuned by lamp factors, averages looked fine, the walls did not | most of the lit builds, 10 to 90 minutes each | paint the original light, look at pictures and not only at averages |
| Vis "hangs" | hours | it runs out of memory. Shell of `visblocker` boxes and 32 unit cells |
| `check_io.py` had flagged `env_beam`, it was built anyway | a crash and a round | everything it marks as excluded goes out before the first load |
| Buttons that never changed picture, two wrong explanations first | 2 rounds | look at the compiled model, not at Hammer |
| Secrets "tested" by putting a bot at the end of the way | 2 rounds | the test must walk and jump the way a player does |
| Black knife explained wrongly twice (another room, missing light boxes) | several rounds | `python tools/vpk.py ls MAP.vpk cubemap`: is there a picture at all? |
| 4096 light: the graphics card hung | a failed build | 2048 is enough |

## What cost the most time in Undertale
| What | Lost (roughly) | Do this |
|---|---|---|
| Light tuned lamp by lamp until it matched the original | until build 14 | read the light stored in the .bsp from the first lit build (`original_light.py`), or paint it |
| Surf ramps: a shadow, then steps, then color patches, then a dead stop | builds 14 to 18 | one unlit picture for all ramps from the start (`ramp_light.py`, BC7), and one piece where two equal ones meet |
| One reflection picture per light volume | pink guns | one `env_cubemap_box` per room |
| The AI made things "nicer": armory with frames, black sign plates, a drawn minimap | 3 rounds | look like the original. The real minimap was in the .bsp all the time |
| Secrets tested by calling their inputs | 2 rounds: cheese, vents, routes | the test does what the player does, and somebody plays each route |
| Rewards: the first winner sometimes got nothing | found by João at the end | simulate some hundred wins and count empty ones |
| Vis without a shell, given up, then tried again the Arcade way | four tests and an extra final build | shell and 32 unit cells at once. It passed the first time |

## Rules for the AI
- **João is right about the old map** until the files prove otherwise. He was right about the rope damage, the door sounds and the way to the secret.
- A cause is found when it explains **all** places that are wrong and none that are right. Otherwise write "not proven".
- An average can look good while single spots are terrible (light match 0.86 with 624 lamp circles). Always look at the worst places and at a picture too.
- A bot test proves positions, damage and speed. It never proves how something looks or feels.
- **Do not start CS2 with window options** (`-windowed -w -h`): that overwrote João's video settings. Let him start the Workshop Tools himself.
- Builds, light tools and the game share one PC: one heavy job at a time, and stop only processes you started.
- `git pull` before work and before a push: the other PC works in the same repo.

## Ready to copy
| Need | Take it from |
|---|---|
| script skeleton | `templates/map_script.template.js` |
| message on the screen of one player | `notice`, `pop` in `undertale.js` |
| camera of one player with a safe end | `cameraOn`, `cameraOff`, `freePawn` |
| paint with colors, Draw and guess, word lists in two languages | paint part of `undertale.js`, `paint_ui.py` |
| signs in the style of the map | `projects/undertale/sign_ui.py` |
| minimap | `make_radar.py` of both maps |
| one light for all surf ramps, joints measured | `projects/undertale/ramp_light.py`, `ramp_check.py` |
| final build with vis | `tools/bsp_solid_boxes.mjs`, `vis_shell.py`, `vis_game.py`, example `projects/undertale/build_final.sh` |
| engine for old entity logic | `projects/undertale/undertale.js`, `build_full.py` |
| help cards, HUD line, tutorial pages | `HELP`, `updateHelp`, `setStatus` in `projects/arcade/jail_arcade.js` |
| damage and winner panels, podium | `PANELS`, `toStep` |
| records that stay | `RECORDS` |
| auto bhop, low gravity, swimming, fast player | `updateBhop`, `updateLowGravity`, `swim`, `CAR_SPEED` |
| weapons and bombs with powers | `SECRETS`, `POWER`, `weaponNames` |
| pictures and pieces the script moves | `piece`, `projects/arcade/make_pieces.py` |
| new buttons in the style of the map | `button()` in `projects/arcade/make_pictures4.py` |
| new game modes that were never used | `projects/undertale/extras/README.md` |
| own models, materials, sounds, animations, click on the world, computer player | `10-own-assets-and-games.md` |
| simulator that compares the map with the rules and clicks at random | `projects/sky_islands/games/chess/chess.sim.mjs`, `fake.js` |
| text for the Workshop page | `projects/arcade/WORKSHOP.md` |

Arcade's scripts have its paths and room numbers inside. Copy and change them, they do not run on another map as they are.

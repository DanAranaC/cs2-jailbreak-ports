# Timer deathrace (addon `jail_sky_games`, map `deathrace`, both PCs)

Second game of our own map. Race over a pit, green and blue blocks take turns. Plan accepted by João 2026-12-26.
**State 2026-12-26:** version 1: "the beat is right, but too simple". Version 2: "I like it", best parts LAUNCH and MACHINES, but the machines did not make you fall, the beeps got annoying, and he wanted much more: very hard parts, ladders, surf, a track that is not only straight and turn. **Version 3: two tracks, 33 parts, own music**, built and partly played: cables "soo cool" but hard to get on, CRUMBLE had no reason to wait, GLASS could be hopped over, GAUNTLET models ugly. **Version 3.1 answers these four**, simulator 282 ok with three seeds, built on joao-victor without errors, waiting for the play test. Not played yet: ladders, surf, the sky climb. Only the mode Race.

Load: `map_workshop jail_sky_games deathrace`

| Do | Command |
|---|---|
| everything | `bash projects/sky_islands/games/build.sh deathrace` (CS2 closed) |
| only script and screens | `python projects/sky_islands/games/deathrace/build_deathrace.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/games/deathrace/deathrace.sim.mjs [PART]` (14 s). `trace3 1 LAUNCH` = level 3 (extreme), track 1 (sky climb): where players fall in this part. `SHOW=1 ... runc1` = where everybody stands at the end |

| File | What |
|---|---|
| `build_deathrace.py` | the map: `Frame` = a stage (start, direction, length, height), `Piece` = a part in it, the lists behind `stage(...)` = which part is in which stage |
| `machines.py` | the shapes of rams and arms with painted light. `python machines.py` makes a preview picture in TEMP |
| `music.py` | makes the music and all effects (own, calculated, nobody's copyright). Runs with the map build, the wav files are not in git |
| `deathrace.js` | beat, course, glass, machines, pads, power-ups, race, screens |
| `scenery.py` | the island with the lagoon, the small islands of the sky climb, plants, waterfalls, far islands. Only to look at |
| `../art.py` | **the look, shared with all next games:** painted rock, grass, limestone, clouds, sky, `island()`, `far_island()`, `plant()`, `beveled()`. |
| `../core.js` | **shared with all next games:** helpers, menu, screens, keys, camera, bhop, events. The game gives `GAME`, `PLAY`, `ADV`, `MODS`, `game_` |
| `../ui.py` | shared screens for `core.js` |

## The look (version 4, 2026-12-26, João: "make it as pretty as cs2 permits, use 3d models", he left the design to me)
Floating islands in the sun above a sea of clouds. Nothing of the game moved, the simulator is unchanged. New for players: the grass around the platforms of the sky climb is solid (14 lower), invisible walls behind the outer walls of the classic track, no walls between the lanes under water.
- **BORROWED, REPLACE BEFORE ANYTHING IS PUBLISHED:** 4 plants (`BORROWED` in `art.py`: tall, tall2, sago, banana) and the water of the lagoon (`WATER`) are from **jb_san_palmora** (Workshop 3411227703, its authors). João wants them as a demo for now. They are not in git: `build.sh` copies them from the installed Workshop map with `tools/borrow.py`, so the PC must be subscribed to it. Everything else is from CS2 or made by our scripts. Nothing of jb_electric is used.
- Blocks: `cell` and `side` get sun and shadow, `rims()` = lines of light in the color of the block. Without the rims the colors and the white warning were hard to see in the shade.
- Sun from +x +y, so there are only low plants on that side: the shadows of tall palms made the lanes hard to read.
- Found out: one long body with cut edges (1240 x 224) gets NO collision, so long floors are made of parts (`panels`). `build.sh` stops when that happens.
- Pictures: `tools/cs2_shots.py`. 103 to 125 fps on joao-victor in 1920 x 1200 with the tools open (three views, nobody else on the map).

## João played version 4 (2026-12-27): "works pretty well, I like it, the beeps are awesome", sky climb "is fun"
- **Invisible walls in the sky climb** (`WALLS2` in `build_deathrace.py`): from one part to the next only over the platform between them. The part `walls` of the simulator fills the air around every part and looks for a way around. Run it after moving anything.
- **After the surf** the platform before the last part slows everybody to 250 (`calm` in `deathrace.js`), also with bhop. Before, the speed of the surf went through the last part.
- He calls it **the race** now. "Cool as it is, just add the vibes of our theme": platforms and walls in marble with a golden line, golden frames, halos over the platforms of the sky climb, wings, columns, some clouds. Blocks, machines and places did not change.
- State: tested in the simulator, not played again yet.

## The course
Every stage has several parts, the script takes one of them for every race, never the same course twice after each other. A fall = back to the start of the stage. Menu > Track, Course (new every race, keep this one).

| CLASSIC: 5 lanes of 1240 over a pit | Parts (h = hard: only from level hard on, on insane always) |
|---|---|
| 1 | STAIRS, SNAKE, NEEDLES h |
| 2 | THREE COLORS, TWO WAYS, LASERS |
| 3 | GLASS BRIDGE, CRUMBLE, CABLE |
| 4 | SLIDERS, MACHINES, GAUNTLET h |
| 5 | SPRINT, LAUNCH, BOUNCE |

| SKY CLIMB: at x = 2600, winds up to 512, crosses over itself, surfs down | Parts |
|---|---|
| 1 | MAZE, LASERS, MACHINES |
| 2 (up to 256) | SPIRAL, BARRELS |
| 3 | GLASS BRIDGE, CRUMBLE, BOUNCE |
| 4 (up to 512) | LADDERS, CABLE |
| 5 (over stage 1) | LAUNCH, BOUNCE, NEEDLES h |
| 6 (down to 160) | SURF (easy, medium: one ramp, from hard on: two with a change), CABLE |
| 7 | ZIGZAG, SPRINT, GAUNTLET h |

New parts: NEEDLES = small posts. CRUMBLE = two orange blocks per row, one of them is red and breaks at once, a new choice with every color, it blinks 0.8 s before. LASERS = red curtains with the beat, low beams to jump over, a touch = back. CABLE = it carries you, A and D change the cable, red walls. BOUNCE = every block throws you on, steer to the right color. MAZE = 5 x 5, three colors, dead ends. BARRELS = roll down a ramp. LADDERS = green and blue ladders take turns. ZIGZAG = pink pads from side to side.
Colors: green, blue, red take turns | gold = safe | light blue = glass | orange = breaks | pink = launch | purple = machines and power-ups.
Power-ups: double jump (3 times), save (the pit throws you up once). The good glass shines every 4 / 8 / 14 s, on extreme and insane never.
One color lasts 3 / 2.4 / 1.9 / 1.5 / 1.3 s (easy to insane. **João: the beat is right, keep it**).
Ideas came from looking at entity names of installed maps (Moonjail, Oasis, Umbrella, Summer Jail). Nothing was copied.

## How it works
- All blocks of one part, size, beat and color are **one** `func_brush` (`b_PART SIZE_BEAT_COLOR`, PART = track, stage, letter, for example `b_01a0_4_2`): a switch is one input. `g_` = the ghost, `q_..._0..3` = the white fields of the clock.
- The beat comes from the game time, so nothing can drift apart. **Music:** one sound per color (`m LEVEL _ TURN`, 8 turns = the song), started at the switch, the last three notes run up to the next switch. With another "Time per color" the nearest tempo is taken, so it does not fit exactly. Advanced > Sound of the beat: music, soft ticks, off.
- Stages are only `Frame`s: a new part is one function plus one entry in a list, a new track one more list of frames.
- Sliding blocks are `func_tracktrain` (`Game.train`), because a `func_brush` moved by the script does not carry people. The script reads their place and turns them around, 0.9 s stop at each end.
- Arm and moving walls are only pictures that the script moves (`Move`), who touches one is thrown to the side. So nobody gets stuck in them. **The floor there is only 72 wide to each side:** in version 2 it was 112, the light walls at 130 caught everybody and nobody fell (João).
- The pads always make the same arc (speed is calculated from the place where you stand). In the air the script adds 170 to the side for A or D, because Source alone gives only about 30. Player clip above the light walls, so nobody flies into another lane.
- Who is inside a block when it appears is lifted if he was only a little too low, else he falls on.
- Best times stay until the map changes. They are saved for ever only with `DEBUG` off.
- **Sounds:** all games share one sound file. `common.py` keeps the sounds of the others. Names: `Games.` = Colors, `Deathrace.` = this one.

## Found by the simulator
- Waiting for a sliding block on a block that vanishes: on medium the slider came back after exactly two colors (4.8 s), with bad luck never. Now gold ledges, always solid, before and after.
- Same between the parts of the sprint, their beats do not fit together: gold ledges.
- Two small blocks per color (first idea for the short way) can not be done on extreme. Now five long jumps.
- The switch in the extreme sprint left 0.29 s: too little for a reaction of 0.15 s and the step. Now 0.36 s.
- Orange blocks that hold 0.6 s can not be crossed. Now 0.75 s on extreme.
- Who was thrown off the last stage of the sky climb flew out of the area that the script watches and never came back. The area is wider now.

- **Who holds jump touches the floor for less than a tick**, `GetGroundEntity` does not see it, and glass that breaks 0.08 s later is too late. `runTouch`: falls in one tick, goes up in the next = landed. `breaks` pulls him down for 0.4 s. Glass panes are now 40 apart (a player is 32 wide), before you could walk on both.
- The cable took only who was less than 45 over or under the edge: a jump is 57 high, so jumping missed it. Now -110 to 100, up to 170 after the edge.

## Only the game can show
The simulator **can not surf** (it skips the ramp after 5 s) and climbs ladders in a simple way: both must be tried. Does the music fit the switch, and is it still nice after ten minutes? Does the cable pull smoothly?
Do arm, walls and boxes move smoothly? Do the pads feel good, or does the engine brake you? Can you see through the glass and still understand it? Is it clear what each color does? Too easy with bhop?

## Later
Modes Survival (a wall of light chases) and One life.

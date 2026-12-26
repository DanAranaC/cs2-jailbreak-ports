# Timer deathrace (addon `jail_sky_games`, map `deathrace`, both PCs)

Second game of our own map. Race over a pit, green and blue blocks take turns. Plan accepted by João 2026-12-26.
**State 2026-12-26:** version 1 played by João: "not bad, the beat is right, but too simple, make the course interesting, more colors". **Version 2: a new course in every race**, simulator 92 ok, built on joao-victor without errors, waiting for the play test. Only the mode Race.

Load: `map_workshop jail_sky_games deathrace`

| Do | Command |
|---|---|
| everything | `bash projects/sky_islands/games/build.sh deathrace` (CS2 closed) |
| only script and screens | `python projects/sky_islands/games/deathrace/build_deathrace.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/games/deathrace/deathrace.sim.mjs [PART]`. `trace3 01101` = where players fall on extreme on the course ABBAB, `trace3 01101 x` = by the risky way |

| File | What |
|---|---|
| `build_deathrace.py` | the map: `Piece(lane, name, tip)` makes the two parts of every lane |
| `deathrace.js` | beat, course, glass, machines, pads, power-ups, race, screens |
| `../core.js` | **shared with all next games:** helpers, menu, screens, keys, camera, bhop, events. The game gives `GAME`, `PLAY`, `ADV`, `MODS`, `game_` |
| `../ui.py` | shared screens for `core.js` |

## The course
5 lanes of 1240, back and forth, walls of light between them. After a fall you start the lane again. **Every lane has two parts, the script takes one of them for every race: 32 courses, never twice the same after each other.** Menu > Course: new every race, keep this one, all A, all B.

| Lane | A | B |
|---|---|---|
| 1 | STAIRS: 6 blocks, 16 to 64 high | SNAKE: left, right |
| 2 | THREE COLORS: grid of 6 x 3, green, blue, red | TWO WAYS: 5 long jumps or 7 blocks without gaps |
| 3 | GLASS BRIDGE: 7 times two panes, one breaks. Broken stays broken in a race | CRUMBLE: breaks 0.75 to 1.15 s after the first step, back after 2.6 s |
| 4 | SLIDERS: gold blocks carry you | MACHINES: arm to jump over, two moving walls |
| 5 | SPRINT: faster and faster | LAUNCH: three pink pads, land on the right color |

Colors: green, blue, red take turns | gold = safe | light blue = glass | orange = breaks | pink = launch | purple = machines and power-ups.
Power-ups: double jump (3 times), save (the pit throws you up once). Easy and medium have big blocks, hard and extreme small ones. The good glass shines every 4 / 8 / 14 s, on extreme never.
One color lasts 3 / 2.4 / 1.9 / 1.5 s (**João: the beat is right, keep it**). Simulated first place: 46 to 90 s.
Ideas came from looking at entity names of installed maps (Moonjail, Oasis, Umbrella, Summer Jail: walls that push, moving trains, wipeouts). Nothing was copied.

## How it works
- All blocks of one part, size, beat and color are **one** `func_brush` (`b_PART SIZE_BEAT_COLOR`, for example `b_1a0_4_2`): a switch is one input. `g_` = the ghost, `q_..._0..3` = the white fields of the clock.
- The beat comes from the game time, so nothing can drift apart.
- Sliding blocks are `func_tracktrain` (`Game.train`), because a `func_brush` moved by the script does not carry people. The script reads their place and turns them around, 0.9 s stop at each end.
- Arm and moving walls are only pictures that the script moves (`Move`), who touches one gets a push. So nobody gets stuck in them.
- The pads always make the same arc (speed is calculated from the place where you stand). Player clip above the light walls, so nobody flies into another lane.
- Who is inside a block when it appears is lifted if he was only a little too low, else he falls on.
- Best times stay until the map changes. They are saved for ever only with `DEBUG` off.
- **Sounds:** all games share one sound file. `common.py` keeps the sounds of the others. Names: `Games.` = Colors, `Deathrace.` = this one.

## Found by the simulator
- Waiting for a sliding block on a block that vanishes: on medium the slider came back after exactly two colors (4.8 s), with bad luck never. Now gold ledges, always solid, before and after.
- Same between the parts of the sprint, their beats do not fit together: gold ledges.
- Two small blocks per color (first idea for the short way) can not be done on extreme. Now five long jumps.
- The switch in the extreme sprint left 0.29 s: too little for a reaction of 0.15 s and the step. Now 0.36 s.
- Orange blocks that hold 0.6 s can not be crossed. Now 0.75 s on extreme.

## Only the game can show
Do arm, walls and boxes move smoothly? Do the pads feel good, or does the engine brake you? Can you see through the glass and still understand it? Is it clear what each color does? Too easy with bhop?

## Later
Modes Survival (a wall of light chases) and One life. More parts per lane (a third `Piece` needs a small change in `course`).

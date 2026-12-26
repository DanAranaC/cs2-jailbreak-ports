# Timer deathrace (addon `jail_sky_games`, map `deathrace`, both PCs)

Second game of our own map. Race over a pit, green and blue blocks take turns. Plan accepted by João 2026-12-26.
**State 2026-12-26:** written, simulator 58 ok (3 seeds). Built on joao-victor without errors, **waiting for the play test.** Only the mode Race.

Load: `map_workshop jail_sky_games deathrace`

| Do | Command |
|---|---|
| everything | `bash projects/sky_islands/games/build.sh deathrace` (CS2 closed) |
| only script and screens | `python projects/sky_islands/games/deathrace/build_deathrace.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/games/deathrace/deathrace.sim.mjs [PART]`. `trace3` = where players fall on extreme, `trace3 x` = by the risky way |

| File | What |
|---|---|
| `build_deathrace.py` | the map: `track(size)` has every block |
| `deathrace.js` | beat, sliding blocks, race, screens |
| `../core.js` | **shared with all next games:** helpers, menu, screens, keys, camera, bhop, events. The game gives `GAME`, `PLAY`, `ADV`, `MODS`, `game_` |
| `../ui.py` | shared screens for `core.js` |

## The track
5 lanes of 1240, back and forth, walls of light between them. After a fall you start the lane again.
1. five big blocks | 2. seven with gaps, left and right | 3. right: seven without gaps, left: five long jumps | 4. two sliding gold blocks | 5. sprint, three parts, each with a faster beat

Easy and medium have big blocks, hard and extreme small ones. One color lasts 3 / 2.4 / 1.9 / 1.5 s, at the switch both are solid for 0.65 to 0.42 s. Simulated first place: about 70 to 95 s.

## How it works
- All blocks of one size, beat and color are **one** `func_brush` (`b_SIZE_BEAT_COLOR`): a switch is one input. `g_` = the ghost, `q_..._0..3` = the white fields of the clock.
- The beat comes from the game time, so nothing can drift apart.
- Sliding blocks are `func_tracktrain` (`Game.train`), because a `func_brush` moved by the script does not carry people. The script reads their place and turns them around, 0.9 s stop at each end.
- Who is inside a block when it appears is lifted if he was only a little too low, else he falls on.
- Best times stay until the map changes. They are saved for ever only with `DEBUG` off.
- **Sounds:** all games share one sound file. `common.py` keeps the sounds of the others. Names: `Games.` = Colors, `Deathrace.` = this one.

## Found by the simulator
- Waiting for a sliding block on a block that vanishes: on medium the slider came back after exactly two colors (4.8 s), with bad luck never. Now gold ledges, always solid, before and after.
- Same between the parts of the sprint, their beats do not fit together: gold ledges.
- Two small blocks per color (first idea for the short way) can not be done on extreme. Now five long jumps.

## Only the game can show
Do the sliding blocks carry people and start at once? Do ghosts look clear enough? Is the clock on the blocks understood? Is the tick annoying? Do 30 people fit at the start? Too easy with bhop (jumping over a whole block)?

## Later
Modes Survival (a wall of light chases) and One life. Modifier: third color. Lift blocks up and down.

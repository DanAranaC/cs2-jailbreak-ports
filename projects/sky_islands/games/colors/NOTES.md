# Advanced colors (addon `jail_sky_games`, map `colors`, PC joao-victor)

First game of our own map, in its own test map. Made around its own middle, fits the box of 1600 x 1600. Only plain blocks, no looks yet.
**State 2026-12-26:** built with light. Simulator 57 ok. **Not seen in the game yet.**

Load: `map_workshop jail_sky_games colors`

| Do | Command |
|---|---|
| everything | `bash projects/sky_islands/games/build.sh colors` (about 1 and a half minutes, CS2 closed) |
| only the script | `python projects/sky_islands/games/colors/build_colors.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/games/colors/colors.sim.mjs [PART]` (13 s) |

Do not save the map in Hammer: the program writes it again.

| File | What |
|---|---|
| `../common.py` | shared by all games: materials, lamps, texts, sounds, HUD, spawns |
| `build_colors.py` | the map | 
| `colors_ui.py` | colors and screens |
| `colors.js` | the game |

## How it works
- Floor: 15 x 15 cells of 60 (`cell_0` is south west), 9 colors of 5 x 5 cells. The script colors them 16 times per second, only cells that change. Every shape is a **list of cells**, so what you see is what counts.
- Around the floor: 60 lights as a clock, green to red.
- 12 orders and 4 levels with the times of Arcade. Orders come from a shuffled pack.
- Ladders became **blocks** that come up where nobody stands. "Look at" uses 4 towers: STAR north, HEART east, MOON south, BOLT west.
- From Hard on, the colors change places every 3 orders. On Extreme the pictures go away after 2 s (after 10 orders).
- Mode **Floor drops**: wrong cells vanish, who falls is out. 330 deep, the script brings people out.
- Everybody gets SAFE or WRONG with the reason.
- Guard desk (green): level, mode, damage 0 / 25 / 50 / deadly, stop when N are left, gets harder. Guards do not play.
- `O` in the script = middle of the island in the final map.

## Test commands
`!bots 8` (they play by themselves) | `!start` `!stop` `!kick` | `!level easy medium hard extreme` | `!mode classic drops` | `!damage 0 25 50 100` | `!order circle` (only this one; without a name: random) | `!win` | `!floor` (hole for 3 s) | `!go desk floor pit` | `!where`
Orders: color side corners line cross circle blocks look jump crouch walk run

## Only the game can show
Do the cells take the color? Is it bright enough? Is the script smooth with 30 people (simulated: about 450 cell colors per second)? Does the third person camera look good? Do cells close cleanly after a fall?

## Next, after João played it
Memory (3 orders in a row), Shrinking (a color goes away each round), Opposite (do not do what it says).

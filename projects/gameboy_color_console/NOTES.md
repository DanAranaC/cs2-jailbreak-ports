# Game Boy Color console: a room with a working Game Boy Color

Addon and map `gameboy_color_console`. Made 2026-12-28 in the cloud from `projects/gameboy_console` (wish of Daniel), without CS2. **Built and played the same day by Daniel (Linux, GTX 1060): "works well", 80 to 90 fps, 50 to 60 while a game scrolls.** The map of the first Game Boy stays as it is. Read its NOTES.md for the keys, the pace of the script and why things are slow in CS2, and the one of `projects/snes_console` for Linux and Proton.

## Build and play
1. `bash projects/gameboy_color_console/build.sh nolight` (graphics card without ray tracing) or without `nolight`. The first time takes some minutes: 2048 small materials.
2. `map_workshop gameboy_color_console gameboy_color_console`. On Linux with the launch options `-addon gameboy_color_console -tools -insecure`.

Own games: `.gbc` and `.gb` files into `roms/` (read `roms/README.md`), then `build.sh script`: no map build. **They are then inside the map. Never upload it like that.** Included is only our own SEED DRIFT, in color and the one of the first Game Boy. **For the Workshop: `WORKSHOP.md`.**

Keys, controller and shop screen are the same as in the Game Boy map. The last button is OLD GAMES: games of the first Game Boy in grey, green or colorful. Color games bring their own colors.

**Grey and green are the light way** (wish of Daniel, 2026-12-28): the front pieces are switched off once, the 1440 back ones show the 1024 patterns in four greys of the Game Boy map, one message per changed cell, no colors. So the screen costs the same as there (`GreyPicture` in `picture.js`, `sendGrey` in `screen.js`). Colorful needs both pieces.

## The screen
40 x 36 cells of 4 x 4 points. Every cell is two flat models: `back_N` has one plain color, `front_N` close in front of it has its own color and one of 1024 patterns (skin). In a pattern every point is see-through, the color, or one of two darker shades of it. So a cell shows two free colors and two shades: ground, figure, dark outline. Cells with three really different colors lose one of them, small things lose some points.
- Nothing is switched on or off while playing, that was slow in the SNES console. One skin and at most two colors per changed cell. Colors were nearly free there, skins are what costs.
- `console/make_patterns.mjs` learns the patterns from random tiles, figures and letters, no pictures of games. `console/picture.js` finds the pattern: table with the 4 best ones, tried with the real colors, the result is kept (the same tiles come again and again).
- 2880 models are drawn instead of 1440 in the Game Boy map (SNES console: 3584 and more). 

**Scrolling** (after Daniel's numbers, 2026-12-28): then most cells change with every picture, and a new skin is what costs. Now a cell keeps its skin when that is nearly as good with other colors (`KEEP` in `picture.js`), and while a lot moves small color differences are not sent (`MOVING` in `screen.js`). A quarter of a second after the movement the best skins and exact colors come. Per picture, worked out in Node:

| | skins before | now | colors before | now | error before | now |
|---|---|---|---|---|---|---|
| SEED DRIFT | 242 | 85 | 280 | 177 | 2.9% | 3.5% |
| Presente Quest, climbing without a stop | 318 | 244 | 512 | 487 | 4.8% | 5.0% |

What that means in fps only CS2 can show. PICTURES also has "60, SCROLLING 30": half the messages while a lot moves. Idea that was not tried: move the models with the scroll of the game. Sprites, bars that stand still and lines with their own scroll make that hard, and nobody knows what moving 2880 models costs.

## The emulator
`emulator/core.js` began as the one of the Game Boy map, `make.mjs` writes the processor into it: `gameboy.js`, never edit that one. New: palettes (may change on every line), tiles from two banks with mirror and priority, 8 banks of work memory, copies by the picture chip (at once and line by line), double speed. Hidden banks change places with the visible ones by copying: that costs a script nothing, a question at every access would.

Milliseconds per picture with `node --jitless` (CS2 most likely runs scripts without compiler):

| | not painted | painted | to pieces |
|---|---|---|---|
| Presente Quest in color (double speed) | 0.6 | 1.4 | 0.2 |
| SEED DRIFT in color | 0.3 | 1.3 | 0.4 |
| Presente Quest, first Game Boy | 0.1 | 0.6 | |

Worst cases for the pieces, made with random tiles: fading the whole screen 5 ms, the first picture 30 ms, once.

`console/pace.js` is stricter than in the Game Boy map: emulator and screen together may use 60% of the real time. Without that the simulated slow PC built up pictures of 0.3 s, because busy ticks follow each other as evenly as on a fast PC. The Game Boy map does not have this limit.

## What does not work
- **No sound** (a script can not make sound). No link cable, no infrared. Special chips (camera, HuC, MBC6, MBC7, MMM01).
- Changes in the middle of a line. The start picture of the real one is left out, so old games do not get the colors the real one chooses for them.

## Tested, without the game
- Test picture cgb-acid2: every point right. Public test programs of blargg: all instructions, their times, memory times, HALT bug, interrupts at double speed.
- Presente Quest in color (own game of Daniel, only for the Color) against the emulator PyBoy for 15 seconds with keys pressed: after the start every picture of the game the same. While it starts, and where START blinks, the two are up to a few pictures apart.
- Three programs for the first Game Boy, 1500 pictures each: the same as in the emulator of the Game Boy map.
- `bash projects/gameboy_color_console/tests/all.sh`: emulator, picture, and the map script with two simulated players, also on a simulated slow PC. The map file: generated with a stand-in for Valve's template map (`tests/stand_in.py`), no broken parts. **No commercial game was tried.**

## Only the game can show
1. Frame rate while a game scrolls, with the changes above, and does the picture still look good while it moves? `!test` in the chat measures it.
2. Thin bright or dark lines at the edges of the cells?

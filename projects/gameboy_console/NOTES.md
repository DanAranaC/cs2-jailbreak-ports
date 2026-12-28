# Game Boy console: a room with a working Game Boy (the first one, four greys)

Addon and map `gameboy_console`. Made 2026-12-28 in the cloud, **without CS2. Built and played on 2026-12-28 (Daniel, Linux, GTX 1060): "runs perfectly".** The process is the one of `projects/snes_console` (read its NOTES.md for Linux, Proton and why things are slow in CS2). Reason: commercial games were unplayable on the SNES console (Daniel, 2026-12-28).

## Build and play
1. The same needs as the SNES console: CS2 with Workshop Tools, Python 3 with `numpy` and `Pillow`, Node. Linux: `bash tools/cs2_linux.sh` says what is missing.
2. `bash projects/gameboy_console/build.sh nolight` (graphics card without ray tracing) or without `nolight`. The first time takes some minutes: 1024 small materials.
3. `map_workshop gameboy_console gameboy_console`. On Linux with the launch options `-addon gameboy_console -tools -insecure`.

Own games: `.gb` files into `roms/` (read `roms/README.md`), then `build.sh script`: no map build. **They are then inside the map. Never upload it like that.** Included is only our own cartridge SEED DRIFT (`cartridge/seed_drift.mjs`).

## In the map
- **Controller on the table:** look at the green button, press E. E again leaves. One player, everybody else sees the big screen.
- **Screen CARTRIDGES on the right wall:** UP, DOWN, INSERT, EJECT, RESET, PICTURES (10 to 60 per second, 60 from the start: Daniel, 2026-12-28, "it runs well", the game itself always runs at full speed), COLOR (green, grey, amber).
- Nobody at the controller: the game waits. Games with a battery are saved when somebody leaves, at a change of the cartridge, and once a minute.

| Game Boy | Key |
|---|---|
| D-pad | W A S D |
| A | right mouse or Space |
| B | left mouse |
| Start / Select | F (inspect) / Tab (scores) |

## The screen
40 x 36 = 1440 flat models (the SNES has up to 7392), each shows 4 x 4 points and is one of 1024 patterns in four greys, learned by `console/make_patterns.mjs`. One change = one message (`Skin`). Pieces are never switched on or off and get no colors, because that was slow or made holes in the SNES console. The best pattern is found with two looks into a table. Small things lose some points.

**Tried and taken out: the picture as text** on the own screen of the player (`custom_hud_layout`, 216 lines of 160 block letters). It compiled and ran, but with 10 fps (Daniel, 2026-12-28), while the pieces ran well. The code is in git, commit 50ea1d7.

## Speed
CS2 most likely runs scripts without compiler: **always measure with `node --jitless`.** Milliseconds per picture:

| | not painted | painted |
|---|---|---|
| Presente Quest | 0.12 | 0.36 |
| SEED DRIFT | 0.09 | 0.39 |
| test program that never rests | 0.87 | 1.27 |

The SNES console needed 1.4 and 2.4 to 2.9 for STAR CATCH on such a measurement. To pieces: under 0.1 ms. **So the emulator is no longer the problem, changing pieces is.** SEED DRIFT, half of it scrolling: about 330 changed cells per picture. A whole detailed picture that scrolls: about 500. On the GTX 1060 100 patterns per tick cost 62 to 43 fps, so scrolling games may still cost frames there: PICTURES 10 or 15 helps. `console/pace.js` lowers the changes per tick by itself.

**Until 2026-12-28 PICTURES 60 really showed only 30** (and 30 about 20): the next picture was asked for half a tick too late, and a wish for a picture could get lost in the emulator. Daniel's "it runs well" was with that. SHOWN on the shop screen tells the true number, the simulator checks it.

**`!test` in the chat**, half a minute, look at the big screen: what costs how much. The answer is in the console of CS2.

How the emulator got fast (`emulator/core.js`): timer, clock and beam are worked out from the time only when somebody asks. The processor is one switch without calls, written by `emulator/make.mjs` into `gameboy.js` (never edit that one). One byte = 4 points, whole bytes are painted. Loops that only wait are skipped to the next event.

## What does not work
- **No sound** (a script can not make sound). The registers answer as if there were some.
- Games only for the Game Boy Color, special chips (camera, HuC, MBC6, MBC7, MMM01), link cable. Color for later: palettes per tile and a second bank of picture memory in `paint`, and the pieces need colors again.
- Changes in the middle of a line. The start picture of the real one (its logo) is left out.

## Tested, without the game
- Public test programs of blargg: all processor instructions, their times, memory times, the HALT bug. Picture test dmg-acid2: every point right.
- Presente Quest (own game of Daniel) for 11 seconds against the emulator PyBoy: 663 of 672 pictures exactly the same. SEED DRIFT title: all the same.
- `bash projects/gameboy_console/tests/all.sh`: emulator, picture, and the map script with two simulated players, also on a simulated slow PC.
- The map file: generated with a stand-in for Valve's template map (`tests/stand_in.py`), no broken parts. **No commercial game was tried.**

## Only the game can show
1. Frame rate of commercial games that scroll the whole screen.
2. Are the keys at both sides of the screen easy to read while playing? The line above the screen was hidden behind the big handheld (seen from the camera), since then START and SELECT stand at the sides.

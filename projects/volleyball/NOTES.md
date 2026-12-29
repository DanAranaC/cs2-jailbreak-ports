# Volleyball: a hall of its own (made 2026-12-29 in the cloud, for Daniel)

Addon `jail_volleyball`, map `volleyball`. Until now volleyball existed only inside the Undertale port (`projects/undertale/extras/arena.js`), and that map needs files that are not in git. This one needs nothing from outside. **Made without CS2: not built with Valve's compiler and not played yet.**

## Build and play
1. CS2 with Workshop Tools, Python 3 with `numpy` and `Pillow`, Node. Linux: the same needs as the consoles, `bash tools/cs2_linux.sh` says what is missing.
2. `bash projects/volleyball/build.sh nolight` (graphics card without ray tracing, like a GTX 1060) or without `nolight`.
3. `map_workshop jail_volleyball volleyball`. On Linux with the launch options `-addon jail_volleyball -tools -insecure`.

Only the script changed: `build.sh script`, no map build.

## How to play
Press E at the green START button, go into a square within 20 seconds. The fence comes up after a countdown. Alone, three ghosts play in the other squares.

| Key | Hit |
|---|---|
| E | pass to the square you look at |
| left mouse | smash, with a jump much faster |
| duck + E, or look straight up | straight up, over your own square |
| jump into the ball | header |
| F | help card |

The ring on the floor shows where the ball lands. You can only hit it over your own square, three touches in a row for one side. E at the desk: modes and settings (guards only, when a human guard is there).

**Modes:** points, knockout (hearts), hot potato (the ball is a bomb), kick ups (all together), power smash (always faster), crazy ball (a new rule every 8 seconds), two against two (red and green against blue and yellow), original.

**Original** is the game of Undertale: the ball stays over the heads and takes 4 health, two times per second, from the side under it. Jump under it to push it. With three or more sides a knife hit brings a second ball. New here: it ends when one side is left, and E pushes too.

## Different from the Undertale version
- The ball is moved by the script, no `func_physbox`. Every flight is planned, so ring and landing always agree, and the curve goes over the net by itself.
- In the new modes it lands on the real floor. In Undertale an invisible floor holds it over the heads.
- A net between the squares, height 88. Players can not pass it at any height.

## Files
| | |
|---|---|
| `volleyball.js` | the game. Uses `core.js` of the sky games (screens, desk, sounds) |
| `build_volleyball.py`, `build.sh` | hall, things that move, materials, own sounds |
| `tests/all.sh` | everything that needs no game, 6 seconds |

`DEBUG = true` in `volleyball.js` gives the tab TEST (bots, two modes at once) and lets dead players come back after 3 seconds. Set it to false before publishing.

## Tested, without the game
All modes with 1, 2, 3, 4 and 8 simulated players until the end, all settings and modifiers, all hits, 4000 random flights over the net, leaving, dying, new round, buttons and desk: 369 checks, 16 random seeds. The build script was run with a stand-in for the compiler: it shows the order of the steps, not that Valve's compiler accepts the files.

## Only the game can show
1. Does the ball fly smoothly (`Move` every tick), and do the hits feel right with ping?
2. Is the hall bright enough with `nolight`? Lamps: the last lines of `build_volleyball.py`.
3. Are the screens there (custom_hud_layout)? Do E on START and the desk react?
4. Is `normal` a good speed? Seconds of a flight: `PACE` in `volleyball.js`.
5. The four own sounds, how loud they are.

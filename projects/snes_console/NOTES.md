# SNES console: a room with a working SNES

Addon and map `snes_console`. Made 2026-12-28 in the cloud, **without CS2. First build on 2026-12-28 (Linux), not seen in the game yet.** The emulator runs in the map script, the TV is made of models.

## Build and play
1. CS2 with Workshop Tools, Python 3 with `numpy` and `Pillow`, Node, Git Bash. Steam somewhere else: `export CS2_PATH="D:/Steam/steamapps/common/Counter-Strike Global Offensive"`.
2. `bash projects/snes_console/build.sh`, the first time some minutes (769 small materials).
3. In the console of CS2: `map_workshop snes_console snes_console`

### On Linux
Valve's map tools exist only for Windows, so they run with Proton. First finished build: 2026-12-28, Gentoo, Steam as Flatpak, GTX 1060, `nolight`, 0 files missing. The line about `scripts/detail_prop_types.vdata_c` did not stop it. **Baked light on Linux is not tried yet.**
1. Steam, CS2, Properties, Compatibility: force **Proton Experimental**. Steam then downloads the Windows version of CS2 (big). Without this the folder `game/bin/win64` is missing.
2. The same window, DLC: tick **Counter-Strike 2 Workshop Tools**.
3. `python3` with `numpy` and `Pillow`, `node`, `psmisc` (for `fuser`).
4. `bash tools/cs2_linux.sh` says what it found and what is missing. By hand: `CS2_PATH`, `PROTON`, `WINDOWS_RUN` (explained in that file).
5. `bash projects/snes_console/build.sh`, the same modes as on Windows. Baking light needs a graphics card with ray tracing (CS2 has no light on the processor any more). Without such a card (GTX 1060): `build.sh nolight`, then the four lamps work without baking. When baking fails, `good` does the same by itself.
6. Play: Steam, CS2, Properties, Launch options `-addon snes_console -tools -insecure`, start CS2, then in its console `map_workshop snes_console snes_console`. Take the options away afterwards.

The compiler gets its own Windows folder in `~/.cache/cs2_map_tools`, the one of the game stays as it is. Proton is started in the container that Steam uses for it. Without it Wine finds no FreeType and the compiler crashes (exit code 5, "accessviolation", 2026-12-28). The script tries a small file first and takes the first way that works. For normal matches switch the compatibility setting off again; the map sources in `content/csgo_addons` have to be made again if Steam removes them.

Own games: put `.sfc` / `.smc` into `roms/` (read `roms/README.md`), then `bash projects/snes_console/build.sh script`: no map build. **They are then inside the map. Never upload it like that.** Included is only our own cartridge STAR CATCH, made from `cartridge/star_catch.mjs`.

## In the map
- **Controllers on the table:** look at the red or the blue button, press E. The camera goes to the TV, E again leaves. Two players at once, everybody else sees the TV too.
- **Screen CARTRIDGES on the right wall:** UP, DOWN, INSERT, EJECT, RESET, PICTURES (10, 15, 20 or 30 per second on the TV, the game itself always runs at full speed).
- When nobody holds a controller the game waits. Games with a battery are saved when somebody leaves, at a change of the cartridge, and once a minute.

| SNES | Key | SNES | Key |
|---|---|---|---|
| D-pad | W A S D | L | Shift (walk) |
| B | Space | R | Ctrl (duck) |
| Y | left mouse | Start | F (inspect) |
| A | right mouse | Select | Tab (scores) |
| X | R (reload) | leave | E |

A script can only read these actions, not letters. They follow the own key settings of the player.

## Files
| | |
|---|---|
| `emulator/` | `cpu.js`, `spc.js`: from [SnesJs](https://github.com/angelo-wf/SnesJs) (c) 2019 angelo_wf, MIT (`LICENSE-SnesJs.txt`), changed to run whole instructions. `snes.js`, `apu.js`, `cart.js`: rebuilt after it, much faster. `ppu.js`: new, paints whole lines |
| `console/picture.js`, `patterns.json` | picture to pieces. `tv.js`: pieces to the game. `saves.js`: saved games |
| `snes_console.js` | seats, keys, shop screen, events |
| `build_snes_console.py`, `build.sh` | room, models, materials, cartridges. Uses `common.py` of the sky games |
| `emulator/fast.js` | the most used instructions of the main processor again, in one loop |
| `tests/all.sh` | all tests without the game |

## How the TV works
CS2 gives a script no picture to draw on. So the TV is 64 x 56 = 3584 flat models, each covers 4 x 4 points of the SNES and gets a color (`SetColor`) and one of 256 grey patterns (`Skin`). That alone makes letters muddy. Where two colors meet, a second model in front gets the other color and one of 512 masks, at most 900 at a time, all others are switched off. Only what changed is sent, 60 to 900 cells per tick, and the next picture is made when the last one is complete.

**Speed (`console/pace.js`, 2026-12-28).** A PC with a GTX 1060 (Linux, Proton): 60 fps in the room, 4 to 6 fps while STAR CATCH ran. Most likely reason, not measured in CS2: a game started on the player's own PC runs all missed ticks before it paints, so limits "per tick" (they were 11 ms and 900 cells) feed themselves: later picture, more ticks, later picture. Now the emulator gets 40% of the real time, and the cells per tick go down when the game gets slow. When that is not enough the SNES runs slower, not CS2. The ground of STAR CATCH stands still since then: moving it changed 1290 cells per picture, now 124. **Games that scroll the whole screen still change most cells: they will look slower on the TV.**
**`!test` in the chat** measures for half a minute what costs how much (emulator, colors, patterns, on/off) and writes it into the console of CS2. Leave the controller first.
**`!draw` in the chat** (stand still, look at the TV, V-sync off): nothing moves and no emulator runs, the TV stands there with 0, 3584, 4184 and 4984 pieces. So it shows what only drawing costs. It can not count above 64 fps. **`!detail 0` to `!detail 1400`**: how many pieces in front (900 without it), 0 is like `--simple` without a new build.
**With the new emulator (2026-12-28):** SPEED 100%, 40 to 50 fps while playing (V-sync off; with V-sync it drops from 60 to 30 at once), 50 to 60 with `!detail 0`. Drawing test there: TV off 62 fps or more, 3584 pieces with 256 patterns 44, with 600 in front 35, with 1400 in front 30. ("All the same pattern" said 7 fps, most likely the moment when all pieces were switched on, not the drawing.) **So drawing the pieces is what is left.**
**After that, 60 to 70 fps while playing STAR CATCH on the same PC (2026-12-28, needs a map build):** 224 wide pieces of 8 x 2 cells (`wide_0` ..., `sortWides` in `tv.js`): 16 cells with the same plain color for a second become one piece. The wide ones lie a little behind, and both stay on for 0.3 s when they change places: a piece that is switched on is not seen at once, without this there were black holes (screenshot of 2026-12-28, the simulator now checks it). A piece in front is always the smaller part of its cell: at its edges a hair of the piece behind shows, which made thin bright corners around the stars. At most 900 pieces in front instead of 1400, unused ones go after half a second. STAR CATCH got a plain ground, fewer stars, and lies exactly on the cells of the TV. In the simulator, while playing: about 2050 pieces to draw instead of about 4200, empty screen 629 instead of 3584. **Games with detailed pictures gain little:** few of their cells are plain.
**Measured on that PC:** the emulator needed 34.5 ms per picture (4 fps), 100 colors per tick were free (62 fps), 100 patterns 43 fps, 100 pieces on or off 29 fps. Node without its compiler (`node --jitless`) needs 25 ms for the same, with it 1 ms: so CS2 most likely runs scripts without compiler. **Always measure with `node --jitless`.** After that the emulator was rebuilt for it (2026-12-28), times in ms with `--jitless` for STAR CATCH:

| | before | now |
|---|---|---|
| picture of the game, not painted | 5.3 | 1.4 |
| painted | 25 | 2.4 to 2.9 |
| painted to pieces of the TV | 5.4 | 0.9 to 1.5 |

How: lines, rows of the backgrounds and cells that did not change are kept (`ppu.js`, `picture.js`), waiting loops of both processors are skipped to the next event (`loop` in `snes.js`, `apu.js`), the most used instructions run in one loop without calls (`fast.js`).
**A mistake found on the way:** `this.h += cpu.step() * 6` forgets what `step` adds to `h` itself. The main processor ran up to 5 times too fast until 2026-12-28.

## What does not work
- **No sound.** A map script can start sound files but not make sound. The sound computer runs (games wait for it), it is just silent.
- Cartridges with extra chips (Super FX, SA-1, DSP, S-DD1 ...). The screen says so. No mouse, no light gun, no multitap.
- Changes in the middle of a line and interlace. Hires screens are shown with half the width. Sharpness of the TV: thin details with three colors in one cell get blurred.

## Tested, without the game
- Processors: 203 200 random instructions like the original SnesJs. Picture chip: random screens of all modes, every pixel like SnesJs after correcting its known errors (`tests/snesjs.mjs` lists them). Mode 6 offsets and mosaic in modes 5 to 7 are not compared: SnesJs is wrong there.
- The whole console with STAR CATCH: NMI, line IRQ, DMA, HDMA, color math, both pads, sound computer, saved memory. **No commercial game was tried, and it was not compared with an exact emulator such as bsnes.** Games with tricky timing can fail.
- `fast.js` against `cpu.js`: 120 000 random instructions. Kept lines of the picture chip against painting everything: thousands of random screens (`tests/keep.test.mjs`).
- Speed: see the table above. In CS2 the shop screen shows it.
- The map script with two simulated players, 43 checks, also on a simulated slow PC. The map file: no broken parts, nothing between the camera and the TV. Generated with a stand-in for Valve's template map.

## Only the game can show
1. **Frame rate while a game runs**, see Speed above: STAR CATCH 60 to 70 fps on a GTX 1060. Other games are not known. Slow: `!test`, and `build.sh nolight --simple` builds the map without the second layer.
2. Do 257 and 513 skins on one model compile and show? The most in this project so far was 34.
3. Are the pieces upright and seamless, are the colors right?
4. Do the mouse buttons and F arrive with the camera on the TV and no weapon in the hands?
5. How big may a script be? A 4 MB game makes it 5.5 MB bigger. Try a small one first.
6. Light of the room, size of the texts.

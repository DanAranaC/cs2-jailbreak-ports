# Colors (addon `jail_sky_games`, map `colors`, both PCs)

First game of our own map, in its own test map. Made around its own middle, fits the box of 1600 x 1600. Only plain blocks, no looks yet.
**State 2026-12-26:** version 2 was played by João. His second report (below, "Made easier") is done in script and screens, no map build. João played it: "all good", only extreme a bit harder. Done, the new extreme is not played yet. Simulator 104 ok.

Load: `map_workshop jail_sky_games colors`

| Do | Command |
|---|---|
| everything | `bash projects/sky_islands/games/build.sh colors` (about 1 and a half minutes, CS2 closed) |
| only script and screens | `python projects/sky_islands/games/colors/build_colors.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/games/colors/colors.sim.mjs [PART]` (10 s) |

Do not save the map in Hammer: the program writes it again.

## Moving to the other PC
Nothing has to be copied: map, materials, sounds and screens are all made from the repo, with sounds that CS2 has. A fresh copy from GitHub was tested on joao-victor (2026-12-26): it generates and the simulator is ok. **Not built on felipe yet.**
1. `git pull`
2. Once: `python -c "import numpy, PIL"`. An error means: `python -m pip install numpy pillow`. Python must be 3.11 or newer (`python -P` in `build.sh`).
3. CS2 closed, then `bash projects/sky_islands/games/build.sh colors` (in Git Bash)
4. In the game: `map_workshop jail_sky_games colors`

Before changing PC: commit and push here, then pull there.

| File | What |
|---|---|
| `../common.py` | shared by all games: materials, lamps, texts, sounds, HUD, spawns. `/*INCLUDE x.js*/` puts files together |
| `build_colors.py` | the map |
| `colors_ui.py` | colors, screens, menu |
| `floor.js` | pictures of the floor: 18 shows while nobody plays (`IDLE`), 10 ways to change the colors (`WIPES`), rings |
| `kinds.js` | the 30 commands (`KINDS`), CS questions (`TRIVIA`) |
| `colors.js` | the game, menu, towers, events |

## How it works
- Floor: 15 x 15 cells of 60 (`cell_0` is south west). 9 colors, **all mixed**, squares of 5 / 3 / 2 / 1 cells (easy to extreme). The script colors only cells that change. Every shape is a **list of cells**, so what you see is what counts.
- Around the floor: 60 lights as a clock. On top of the screen: seconds and a bar.
- **New command** = one entry in `KINDS`: `make` gives the text and fills `safe` (right cells), `tests`, `tick`, `paint`, `press`, `tap`. Then teach `follow()` in the simulator.
- Simple commands (17) can come two at once. Games (13): memory, moving circle, lava, wave, red light, boxes, climb, decoys, Simon, math, spelling, trivia, groups.
- **The chat does not reach the script on servers** (João, from Arcade and Undertale), so nothing may need it. Math and spelling: buttons on each player's own screen (`clicking`, `pad`), everybody has an own question. Test tools are in the menu tab TEST, the `!` commands are only a short way when alone.
- Bhop: hold jump (`hop`), ADVANCED > Bhop. Off = no automatic jump, jumping by hand keeps its speed as on the whole map.
- Simon: the wall is the same for all, progress is per player.
- Waves from different sides come one after the other: two at once can not always be jumped (found by the simulator).
- Blocks, boxes and targets wait under the pit and come up where nobody stands.
- A `func_brush` made without `at=` has its pivot in **its own middle**, not at 0 0 0. `Move` and `Teleport` need the full place (`MAP.signAt`). The tower symbols once lay in a pile in the middle of the floor (João, 2026-12-26).
- Mode **Floor drops**: wrong cells vanish, who falls is out. Commands without cells: a mistake puts you out.
- Guard desk (green), five tabs: PLAY, COMMANDS (each one on or off), ADVANCED (15 settings), MODIFIERS (6, a preview, all off), TEST (only with `DEBUG`).
- `O` in the script = middle of the island in the final map.

## Made easier (João, 2026-12-26)
The simulator now plays these like a person: 0.45 s to react, runs 240, slides when he stops. Part `feel`.
- **Red light:** yellow warning before red (1 to 0.5 s), then 1.3 to 0.86 s to stop (was 0.7 to 0.42, stopping alone takes about 0.35). Who is in the air may land first.
- **Lava, new:** dark stone with white islands, 3 to 1.7 s to go there, then 1.5 s of lava, 3 or 4 times. Everybody gets an island at most 260 away (`LAVA.reach`, 200 on extreme). Lava burns again every 0.55 s, so staying in it kills. Before, one burn ended the order when nobody else was left, and a jump reset the burn.
- **Moving circle:** starts in the middle, waits 2.5 s, at most 70 to 170 fast (was up to 320, players run 250), bigger, more patience, "BACK TO THE CIRCLE".
- **Dark floor:** dim instead of black, 1.5 s bright at the start, then 1.3 s dim and 0.9 s bright, bigger light around players.

## Solved
- **Menu buttons clicked too low** (version 1): there was a black strip of 120 below the picture (1080 high on a screen of 1200). In version 2 the picture fills the screen and João says all works. The reason is not proved. `clicked: NAME` still shows at the bottom while `DEBUG` is on.
- **Time bar was empty at once:** one css transition over the whole order (class with width 0 and its own duration). Now the script sets one of 61 lengths twice per second, the css only slides for half a second.

## Test commands
`!bots 8` (most of them do everything right) | `!start` `!stop` `!kick` | `!level easy medium hard extreme` | `!mode classic drops` | `!damage 0 25 50 100` | `!order simon` (only this one; without a name: random) | `!kinds` (all names) | `!mod dark moon third swap liar blink` (one name, on or off) | `!adv size 1` | `!show snake` (one floor show) | `!win` | `!floor` (hole for 3 s) | `!go desk floor pit` | `!where`

## Only the game can show
First: does the time bar run down and turn red in the last 3 seconds? Do the buttons of math and spelling click right, does the mouse go away after them? How does bhop feel, is it too fast in jump the wave?
Boxes: can you climb in, is 48 wide enough? Climb: is the way up clear? Do blocks and boxes that come up push players well? Do decoys hit the flying boxes? Are the Simon squares easy to aim at from everywhere? Do words fit on the towers? Is it smooth with 30 people (simulated: about 900 cell colors per second)?

## Later
Shrinking (a color goes away each round), Opposite (do not do what it says).

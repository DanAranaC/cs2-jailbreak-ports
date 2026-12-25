# Simon, 9 Colors, Dodge course (map `three_games`, addon `jail_ramp_test`)

**Status 2026-12-25: João played all three and likes them.** Simon OK, also with the buttons working as soon as the last color shows (original: 1.1 s later). Ladders that appear in 9 Colors can be climbed (toggled `func_brush` with `toolsinvisibleladder`). `!check`: door, 9 pistons and color laser exact.

**Finished as a test.** Open:
- Nothing for these three games, except music (see below) and the original textures.

Decided and measured:
- **Smash sound = 1, metal door** (João). The original `doors/door_metal_gate_close1.wav` (every piston, down and up) is not in CS2. Played on impact, from the piston nearest to a player. `!smash 1` to `6` still compares others.
- **Platform height is right:** 228.00 at the start, -343.00 from the climb to the end. Only after the first corner it is 7 units higher (-336) and comes down slowly: `func_tracktrain` rounds corners early. An earlier note "5 units too high" was wrong. The way back and up were not measured (`!check` was ended early, its traps are off now), but João played the whole course.

Script and sound changes: `build_three_games.py --script`, no build.

Load: `map_workshop jail_ramp_test three_games`. Original coordinates, times and speeds, read from the .bsp. Test colors, no original textures.

| Chat | Does |
|---|---|
| `!simon` `!colors` `!dodge` | go to that room (respawn brings you back there) |
| `!start` / `!stop` | start the game of the room you are in / stop everything |
| `!round N` | Simon starting at round N (1 to 15) |
| `!speed 1..3`, `!order NAME` | 9 Colors at that speed / one single order, e.g. `!order ladder` |
| `!smash 1..6` | tries another piston sound |
| `!check` | measures door, pistons, lasers and platform, 2 minutes, stand still |

The buttons on the walls work with E. The script checks where the player looks, there is no button entity.

## How it is made
- Script decides everything (time, who dies). The map only has parts to show, hide or move.
- `func_movelinear` = Simon doors and 9 pistons (authored closed, start open). `func_tracktrain` = platform (was `func_tanktrain`) and color lasers, on the original `path_track` points and speeds.
- 9 Colors pictures, answer walls and kill boxes are the original brushes.
- Sounds: four own tones with the notes of the original (E3 A3 E4 C#4), Valve sounds for the rest. No music (`showtime.mp3` of the original looped every 45 s: João provides it).

## Different from the original
- Simon ignores more presses after a finished sequence, and ends when nobody is left.
- 9 Colors ladders are 5 thick instead of 1 (CS2 drops very flat hulls). They grow away from the tiles.
- Walls were added where doorways led to rooms that are not in this map. Signs are plain texts, the player counter is a text.
- Dodge secret gives only the health shot, not the speed boost (no `player_speedmod` in the fgd).
- Laser and lava fall damage: 50 at once, then every half second.

## Only the game can show
The chosen smash sound. Not mentioned by João so far: light.

## Files
`extract.py` + `original_brushes.json` original pieces | `build_three_games.py` writes map, script, colors, sounds | `three_games.js` | `three_games.sim.mjs` test (felipe only)

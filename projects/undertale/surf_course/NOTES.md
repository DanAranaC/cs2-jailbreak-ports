# Full surf course (map `surf_course2`, addon `jail_ramp_test`)

**Status 2026-12-24: João finished all three difficulties by hand.** "Way better than the current ports." `!auto` is clean (see below). `surf_course2` = same map, better light, script explains speed losses.

All 86 surf ramps, walls and lava of jb_undertale at their original coordinates, read from the .bsp. Test colors, not the Hotland textures.

- Ramps: original pieces, `convex_single` hulls in `func_brush`, one entity per connected group. White = always there, green = super easy, yellow = super easy and easy, red = hard. Switched with `Enable` / `Disable`, `Solidity` 0.
- **Changed from the original:** ramps 545 and 3909 (second ramp, x 928 to 2048) had steps of 8 units down. They now slope 8 units so the surface is connected (João asked for it). Still separate solids.
- Script: difficulty, run timer, 4 winner places, SPEED LOSS messages, `!auto` over all ramp joints of the current difficulty.
- Not included: damage choice, recall and gate buttons, signs, textures, sounds.
- The start room got two new walls (south and east), because the rest of the map is missing.

Compiled file checked: every ramp has its collision hull, every wall and floor is in the world collision. The compiler warning "ExtrudeReplaceHull failed" goes with 1 unit caps on 2776 and 4128, inside the ceiling: harmless.

## Results from João
| Difficulty | Time | Top speed | By hand | `!auto` stops / losses |
|---|---|---|---|---|
| Super easy | 17.8 s | 1656 | 1 loss | **0 real stops**, 0 losses (408 launches, 12 of them invalid) |
| Easy | 18.9 s | 1583 | 3 losses | not run: all its launch points are also in super easy |
| Hard | 21.5 s | 1844 | 3 losses, one in a run that fell | **0 / 0** (636) |

No dead stop. The 7 losses were 26 to 94 units/s at about 1300 to 1500 (2 to 7 percent):
- 3 in the middle of one solid piece (1685 twice, 3914): no joint there, so not a joint bug. Most likely landings.
- 4 were 40 to 56 units after a joint at the end of a curve (1690/1689, 1689/1688 twice, 4143/4142). **Cause unknown.** The new script writes `LANDING` or `SPEED LOSS` plus a `DETAIL` line with the last ticks.

`!auto` on super easy reported 2 stops at ramp 3919, "speed 30 to 0". Test error: 6 launch points were inside the solid wedge 2776 on the turning wall. The generator now leaves them out (the compiled `surf_course2` still has them, so it will still show those 2).

Light: fine, but black smudges on the walls. That was the fast setting (1024, quality 0). `surf_course2` uses `BUILD_MAP.bat ... good` (2048, quality 1).

## Files
`ramps.py` pieces, riding direction, joints | `build_surf_course.py` writes the map | `surf_course.js` script | `surf_course.sim.mjs` its test | `../../../tools/meshgen.py` makes meshes

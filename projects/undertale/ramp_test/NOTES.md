# Surf ramp test (addon `jail_ramp_test`)

**Status 2026-12-24: decided. Build surf ramps like lane 3: the original pieces as `convex_single` hulls inside a `func_brush`.** Never one welded clip mesh.

This is the **second** ramp of the course (super easy version). The course starts one curved ramp earlier (x -800..-416, y 3136..4093).

| Lane | Shape | Collision |
|---|---|---|
| 1 | original 11 pieces, with two 8 unit steps | world mesh, `default` (what an import gives) |
| 2 | one body, steps smoothed, original 5 degree curve | visible ramp `none` + welded `toolsplayerclip` mesh, `physicsType` `mesh` |
| 3 | original 11 pieces | `func_brush`, `convex_single` hulls |
| 4 (round 2) | like 2, curve turns 1 degree at a time | like lane 2 |
| 5 (round 2) | like 4 | `func_brush` hulls |

## Round 1: João, by hand
- Lane 2 felt best at first, then **stopped him dead twice**: 977 to 0 at x 124, and 898 to 0 at x -108.
- No stop seen in lanes 1 and 3, but there were only a few runs in each. Not proof that they are safe.
- Both stops are at a joint of two 5 degree segments, near its lower end (joint lines: x 103..151 and x -136..-50).
- The compiled collision of lane 2 is clean: faces flat within 0.0003 units, no extra vertices. So it is not a modelling error. Why the engine stops the player there is **not known**.

## Round 2: `!auto` in game (800 launches, 14 ticks each, at joints 1 to 8)
| Lane | Stops | Speed losses | Launches |
|---|---|---|---|
| 1 original pieces, world mesh | 0 | 0 | 160 |
| 2 welded clip, 5 degrees | **15** | 0 | 160 |
| 3 original pieces, hulls | **0** | 0 | 160 |
| 4 welded clip, 1 degree | **30** | 1 | 160 |
| 5 fine hulls | 0 | 9 (37 to 58 units/s) | 160 |

- Lane 2 stopped at the places João found by hand, so the test reproduces the bug.
- The welded clip mesh is the problem, and a finer curve makes it worse. This is the opposite of the surf mapping guide.
- Lane 1 was also clean. Lane 3 was chosen because the difficulty ramps must be switched on and off, so they are `func_brush` anyway.
- João by hand: lane 4 horrible, lane 5 ok. Lane 3 good, but its two 8 unit steps look unconnected: joined in `../surf_course`.
- Limits: short launches only. The step at x 1440 was not in the automatic test.

## Facts
- Original ramps: straight prisms 384 wide and 256 high, side slope 49.4 degrees, curved parts in 5 degree steps. Easy to rebuild as one clean body.
- Original `sv_airaccelerate` 300. The script sets it.
- Ramp bugs in CS2 come from tiny slopes at triangle edges, made when the map loads (CS2KZ). Convex hulls on an entity help, ends of ramps can still fail.
- Valve changed surfing on 2025-07-28, 2025-11-04 and 2026-01-21 (internal edges while sliding). The mapping advice may be older than these fixes, so we measure.

## Files
- `build_ramp_test.py` writes the addon from Valve's template, then run `templates\BUILD_MAP.bat jail_ramp_test ramp_test2`
- `ramp_test.js` script, `ramp_test.sim.mjs` its test (run the generator first), `original_ramp_pieces.json` geometry read from the .bsp

The counter calls it a speed loss when more than 25 units/s disappear in one tick after 6 ticks of sliding. That limit is a guess: hitting the ramp hard from an edge may also count.

Sources: https://github.com/Chent-AU/CS2-Surf-Mapping , https://gist.github.com/zer0k-z/2eb0c230c8f2c62b5c46d36353cf8d8d

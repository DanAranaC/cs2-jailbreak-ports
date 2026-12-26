# Test map 1: `sky_test1` in the addon `jail_sky_islands` (PC felipe)

Only plain debug blocks: João wants no modelling yet (2026-12-26). It only answers the questions T1 to T8 of `../../PLAN.md`. Real distances of the plan.

**State 2026-12-26:** built with light, simulator 28 ok, no collision warnings, nothing missing. Not played yet. The first builds had no collision on the islands: blocks with two materials (see `docs/6-hand-conversion.md`).

| Do | Command |
|---|---|
| everything, with light | `bash projects/sky_islands/tests/sky_test1/build.sh good` (CS2 closed, about 1 minute) |
| only the script | `python projects/sky_islands/tests/sky_test1/build_sky_test1.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/tests/sky_test1/sky_test1.sim.mjs` |

Do not save the map in Hammer: the program writes it again.

## Three ways to move an island, side by side
| Islands | How |
|---|---|
| A, B | `func_tracktrain`, the engine moves it (the Dodge course platform) |
| C, D | script, `Move({ position })` every tick |
| E, F | script, `Teleport({ position })` every tick |

The big letter stands on every island. Letters and the yellow button are children of the island.

## What João tests
| Test | Do | Look at |
|---|---|---|
| T1 | `!go a`, `!go c`, `!go e` | walk, shoot, throw a grenade, press the yellow button, go into the hut. Compare the hut with `!go hut` on the island that stands still |
| T2 | `!go cell` or `!go tower`, then `!shuffle` | which letters glide smoothly, which ones shake? Then `!ride a`, `!ride c`, `!ride e`: does the island carry you? |
| T3 | `!go east`, `!go west`, E on the green seed, run. `!speed calm`, `normal`, `fast` | is it fun? too fast, too slow, too narrow? |
| T4 | the same with a friend | does somebody fall through? |
| T5 | `!go mushroom`, `!go wind` | do you land where you expect? Crouch leaves the wind |
| T6 | jump from the main island in the south west (left of the middle road), land on the rock below | possible 1 of 3 times? The blue plate brings you up |
| T7 | `cl_showfps 1` on `!go tower` | only a base number: blocks are cheap. The real test with plants comes with the looks |
| T8 | `!weather clouds`, `storm`, `moon`, `wind` | does the fog change? do you see the tower icons on the radar? |

Also: the sky table (`!go table`), falling rocks (`!go rocks`), `!all` = all six roads, `!check` = are all parts there, `!where` = place for a report.

## Known
- Metal is black until `buildcubemaps` was run once.
- Two players, feel, smoothness, light, FPS and the radar can only be seen in the game.

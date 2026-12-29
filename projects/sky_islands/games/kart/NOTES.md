# Kart race (started 2026-12-28)
`map_workshop jail_sky_games kart`. Simulator: `node kart/kart.sim.mjs` (12 parts side by side).

João: a pure race, no items. W A S D, **SPACE while steering slides**, a long slide gives a boost. W just before GO: perfect start. Modes: race, knockout (the last of every lap is out). Computer drivers fill up to 6, so it can be tried alone.
- **No physics of CS2.** The player stands on the terrace (`MoveType NONE`), the script drives the kart, camera `CONTROLLED` behind it. That is the way of Slither, which João accepted.
- The road is a ring of 375 points (`ROAD`, made from `WAY` in the build file). A kart only looks for its place near its last one: nobody can cut. Nothing of the road is solid.
- Eight kart models, `../models/set_kart.py`. They float, so no wheels have to turn.
- Best laps in the simulator (a program that presses keys, no person): slow 38 s, normal 29, fast 23, insane 20. Computer drivers `normal` need about 20 % more. Values to tune: `TOP`, `TURN`, `SLIDE`, `skill`.

**Only the game can show:** how driving feels (first of all!), is the camera smooth, does anybody get dizzy, are the hands late with ping: the server moves the kart, so every key needs one way there and back.

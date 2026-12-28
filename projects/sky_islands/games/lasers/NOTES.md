# Lasers (started 2026-12-28)
`map_workshop jail_sky_games lasers`. Simulator: `node lasers/lasers.sim.mjs` (13 s, 12 parts side by side).

A square of 10 x 10 glass cells over the sky. Waves of light, always faster, the last one wins. Lives, teams, podium: `../survive.js`, the same as in Jump rope.
| Wave | What to do |
|---|---|
| sweeps, spinning cross | red = jump, violet = duck |
| gates | run to the hole in the wall of light |
| clock hands | run with them, from level 4 on they turn back once |
| burning floor | red cells burn, run to green |
| do not move | yellow = stop, red = who moves is hit |

- A wave is a pure function of time (`WAVES`, `beams(t)`), nothing in it looks at the game. So the simulator searches every wave backwards: **from every place of the floor there must be a way out**, at 200 units per second (a player runs 250). A new kind of wave: add it to `WAVES` and to `KINDS` in the test.
- Beams are moved by the script (`Move`), the hit uses the same numbers. Body 22 wide, 3 units of the feet do not count.
- No `env_beam`: it crashes CS2 (Arcade).

**Only the game can show:** do the beams look good and move smoothly, can everybody tell red from violet, is the hit fair with ping, are 1.3 s warning enough for somebody new.

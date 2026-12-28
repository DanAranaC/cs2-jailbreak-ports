# Dodge course (started 2026-12-28)
`map_workshop jail_sky_games dodge`. Simulator: `node dodge/dodge.sim.mjs` (12 parts side by side).

A flight through the sky. **The platform stands still and the world comes to it**: that looks like a ride, nobody slides off a moving floor, the order is new every time, and it fits on one island. Rings of light and columns fly past, faster when it gets harder.
| Part | What to do |
|---|---|
| walls | rows of columns with a free way, some places are low (jump) or high (duck) |
| logs | jump, violet beams: duck. Harder ones come from behind |
| presses | red stripes: a marble block comes down there |
| blades | golden moons swing across: wait, then pass |
| stones | leave the circles |
| mix | logs and stones together, not before part 4 |

- **Modes:** flight (5, 8 or 12 parts, who is on board at the end has won), last one, teams.
- Parts are pure functions of time (`PARTS`, `things(t)`), like the waves in Lasers. The simulator searches each one backwards for a way out from every place (`ways` in `../survive.sim.mjs`). It found that the presses were not fair: now the next free lane is always beside the last one.
- Nothing is solid, the script checks the hits. So nothing can push or trap a player.

**Only the game can show:** does it feel like flying, does anybody get dizzy, are things seen early enough, is the hit fair with ping.

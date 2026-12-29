# Crystal workshop, the puzzle game (started 2026-12-28)
**João did not like it (2026-12-28). He wants a climbing puzzle: `../TODO.md`, Puzzle tower. Do not work on this one.**
`map_workshop jail_sky_games puzzle`. Simulator: `node puzzle/puzzle.sim.mjs` (12 parts side by side).

João: teams 1 v 1 to 4 v 4, with a difficulty, inspired by the Overcooked map ("COOP OVERCOOKED" by Imania, CS:GO: E takes and drops, E on a block uses it). Only the idea, nothing was copied.
Two mirrored workshops, **the same orders for both teams**. Take a crystal (4 colors), leave it raw, cut it (hold E) or melt it (wait, it burns later), set it into a golden frame, bring that to the altar.
| | easy | normal | hard | insane |
|---|---|---|---|---|
| parts | 2 | 2-3 | 3 | 3-4 |
| gates that close one of the two ways, every 20 s | - | - | yes | yes |
| melted crystal burns after | 25 s | 16 s | 11 s | 8 s |

- Points: 10 for each part, up to half of that as a tip. Too late: -10. A team with one player less gets 25 % more.
- Square = raw, diamond = cut, circle = melted, on the screen and in the world.
- `deed(p, station)` gives the text and the action at once, so what the screen says is what E does.
- A team can have 8 crystals of one color (`LIMIT`), then the crate says no. The map has 16 of every color and shape, so everything is always drawn.
- The simulator has cooks who really walk, aim and press E. Alone on insane they deliver 3 of 6: hard, but possible.

**Only the game can show:** is E right at the first try with ping, is the carried thing smooth, are the orders easy to read, is 5 minutes right.

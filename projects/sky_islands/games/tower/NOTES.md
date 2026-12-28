# Puzzle tower (started 2026-12-28)
João's wish after the Crystal workshop: press buttons that open and move blocks for some time, to reach the top. Co-op with pressure plates where somebody has to stay. More mechanics are free to choose. Teams 1x1 to 4x4 and a difficulty.

Two towers with the same puzzles, the first team at the top wins. A ledge every 160 to 176 units, the way goes to and fro.
| Floor | Puzzle | Mechanic |
|---|---|---|
| 1 STEPS | two buttons, two colors of blocks | timed buttons |
| 2 LEVERS | every lever moves several blocks, all four must be out. Random, always solvable with 2 to 4 pulls, the same for both teams | levers, stays solved |
| 3 THE BALL | carry the ball from the rock to the plate, ride the lift | ball, plate, lift |
| 4 PLATES | somebody stays on the plate. From above another plate helps the last one | co-op plate |
| 5 CHAIN | the first button leads to the second | timed chain |
| 6 THE CODE | the order of the colors is on the back of the stone (3 to 6 colors) | memory, stays solved |
| 7 RELAY | get the ball over timed blocks and come back | ball against the clock |
| 8 THE LOCK | plate, button on a rock, lever at the top opens it for all | everything |

My decisions (João can change them): alone in a team = a ball lies on floors 4 and 8, it presses the plate. Who falls starts his floor again. The whole team must arrive (setting). No weapons, no contact between the teams.
- Time of a button = `NEED` (seconds of a good player, measured by the simulator) x `slack` of the difficulty (easy 2.4, normal 1.8, hard 1.45, insane 1.2).
- Floors: `FLOORS` in `tower.js`, places in `build_tower.py`. Test tab: ONE FLOOR UP, OPEN ALL.
- The simulator climbs every floor alone at every difficulty and proves that no jump reaches the next floor without the blocks. The robot needs 1 minute for the whole tower, people will need much longer.
- Only the game can show: does a block that comes in push people badly, does the lift carry smoothly, is E easy to aim, is the code readable.

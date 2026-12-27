# Wipeout (test map `wipeout`, addon `jail_sky_games`)
Load: `map_workshop jail_sky_games wipeout`. Build: `bash projects/sky_islands/games/build.sh wipeout`. Test: `node projects/sky_islands/games/wipeout/wipeout.sim.mjs`.

**Rule from João (2026-12-26): do not change the models of T or CT, servers have their own skins.** The first plan had a little angel over every player. It was thrown away. The script never touches model, color, size or visibility of a player (the simulator checks it), only the camera goes behind the player.

## The two modes
**Race**, everybody runs at the same time. Water = back to the start of the part.
| Part | What happens |
|---|---|
| 1 Big balls | They throw you up, to where you steer, plus some chaos. S = straight up |
| 2 Punch wall | A fist shakes 0.4 s, then it comes. Safe places are between the fists |
| 3 Doors | Good ones drop into the floor, the others hit back. New in every race. Extreme: they close again |
| 4 River | Crocodiles and rafts are engine trains (they carry people), turtles shake 1 s and dive |
| 5 Windmills | Jump over the arms, then through the mill, then again |
| 6 Hill | Balls fall out of the halo, roll down and jump into the pool |

The last 30 seconds the water rises: who falls then is out. Over when all safe places are taken or the time is up.

**Last one standing**: round floor with 36 pieces. Red arm = jump, yellow arm = duck, blue arm = one more (hard and extreme). Pieces blink, then fall. The water rises. Who is out watches from the course.

Between games the course is open for everybody. The race can not be shortened over the round floor or the islands.

## Guards
Desk (E), 4 levels, who is safe, damage, 8 advanced lines, 6 modifiers. Two cannons on the stand: hold E, the ball flies where you look, only prisoners are thrown.

## How it is made
- `foam.py` soft shapes (pads, tubes, balls, letters), `noises.py` own music and sounds, `build_wipeout.py` the map, `wipeout.js` the game (with `../core.js`).
- Machines are brushes without collision that the script moves. It checks who touches one and throws him (`thrown`). Solid: floors, doors, turtles, rafts, floor pieces.
- In the air you can brake at once but hardly get faster (`sv_airaccelerate 300`). So a ball always gives speed, and never throws back who brakes with S.
- Two arms of the same kind are never closer than 1.1 s, a jump takes 0.75 s.
- The simulator has simple movement, bots run the course on every level. It shows that a part can be done, not how hard it feels.

## Ideas from others
San Palmora has a wipeout with big balls and turning arms. Nothing of it was copied. The water is our own picture. **Only the trees on the far islands are borrowed** (`art.far_island`), they must be replaced before anything is published.

## What the pictures showed (2026-12-26)
- **CS2 translates single words on the screen**: `RIVER` became "Rio" on a Portuguese PC (it is a word in Valve's own texts). Use two words.
- The camera from behind (`follow: [-185, 50]` in `wipeout.js`, read by `core.js`) must fit under every arch and sign, also in a jump. Low signs filled the whole screen on the hill.
- Baked light makes round white shapes patchy. The arches are brushes with live light (`thing`), like the machines.
- Bots did not join in the test map (most likely because it has no navigation mesh), so the bots in the TEST tab do nothing in the test map. The flight, the race, the finish and the second mode were seen in the engine with one player.
- 115 frames per second in three views (PC joao-victor).

## Only a play test can tell
How strong the throws feel, how hard each part is with real movement, the camera in a crowd, the music.

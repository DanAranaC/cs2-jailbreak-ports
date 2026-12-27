# Slither (test map `slither`, addon `jail_sky_games`)
Load: `map_workshop jail_sky_games slither`. Build: `bash projects/sky_islands/games/build.sh slither` (CS2 closed). Test: `node projects/sky_islands/games/slither/slither.sim.mjs`.

State 2026-12-27: written, simulator without problems, map built (result 0, no missing files). João played the first version (2026-12-27): too hard to steer, board too small. Changed the same day (below), **accepted with the sixth version (below).**

## How many pieces (T9 of PLAN.md): answered, 350+ fps on the PC of João
How many snake parts does CS2 move smoothly? Desk, tab TEST, **30 GIANTS**, with `cl_showfps 1`. After 20 seconds a hint says how many pieces are there.
In the simulator that is about 1000 to 1200 body pieces, 4000 `Move` and 300 `Teleport` calls per second, script 0.3 ms per tick. What it costs the engine, the network and the picture, only the game shows. Too heavy: first fewer `PARTS` / `SNAKES` in `build_slither.py`, then Plan B (Snake on squares, code of Tron).

## The game
Everybody is a snake, seen from above. The **mouse** turns the view, the snake goes up the screen (setting `Camera`: `follow`), or **W A S D** (up on the screen is up). **SPACE** or the **left button** = 1.75 times faster and costs length. Dots make you longer and a bit thicker. The head must not touch another snake or the edge, the own body is fine (João tried the other way and took it back). Head against head: both die, who is only hit from the side lives. A dead snake becomes dots.
| Mode | Ends when | Safe |
|---|---|---|
| last snake alive | only the safe number is left. The field shrinks after 35 % of the time | who is left |
| longest snake | time over. Dead: back after 3 s, short | the longest |
| two teams | time over, the sum of all lengths | the longer team. Friends can not crash |

Computer snakes fill up small games (setting). They look along the curve they can really drive, and at where other heads will be. With 11 snakes about 30 deaths per minute on easy, 14 on normal, 5 to 15 on hard. The simulator plays the people with the same thinking, so its round times (last alive: 10 to 70 s) are only a hint.

## How it is made
- **The body does not move.** It lies where the head was. Only head, eyes and name glide, the last piece jumps to the front. That is why it is cheap.
- Pieces are small models (`models/slither`, made in `build_slither.py`), domes and not flat discs: flat ones on the same height would flicker. Shining material, color with `SetColor`.
- The script has its own units, `K` = .45 of the map. Only `at`, `size` and `view` know it. The field fits the 1600 box.
- Players stand frozen on the ring (`MoveType NONE`), camera `CONTROLLED_POSITION`. `release(p)` gives everything back and is called on every way out. Player models are not touched.
- No piece left: a snake uses its own end again and stops growing.
- `preview.py` draws what a player sees, out of the simulator.

## Not known yet, look at it in the game
- Does `SetColor` color these models? (Untested on a model with this shader.) If all snakes are white: one skin per color.
- How aiming feels. Names readable? Dots big enough? Camera height (setting close / normal / far).
- The model compiler warns about double bone names in `eyes` (four domes in one file). Eyes at a wrong place = look there first.
- There is no sound for eating and no music yet.
- A thought that cost time: a `//` comment in the middle of a long line switched off the rest of the line twice. Comments only at the end.

## Second version (2026-12-27, wishes of João)
- **The mouse never worked before the third version.** `CONTROLLED` takes the angles from the camera, so the script sees no mouse (João, twice: only W A S D steers). `CONTROLLED_POSITION` leaves the view to the player (Undertale's paint). So the camera is above and behind the head (`back`, height 470) and the snake goes to the point of the field in the middle of the screen (`aimed`). After a key, a new life or a bounce the mouse steers again when it moves 2 degrees (`s.still`). Own snake 40 degrees off the middle for .35 s: `keepInSight` turns the view back.
- **The ring is low now** (`TOP` 4 instead of 120), or it would hide the snake at the south edge. `preview.py FILE OUT 0 -610` draws that view.
- **Board by number of snakes:** `400 + 187 * sqrt(snakes)`, computer snakes count too. 2: 664, 8: 929, 16: 1148, 30: 1422 (before: 728 for 8, never more than 1067). The ring did not grow, the units got smaller.
- **Hitbox of the head:** .42 of the radius instead of .6 against bodies, .7 instead of .85 head against head, .5 instead of .8 at the edge. The look is the same.
- **"I can't walk any more":** the script was installed while João was playing. A script that loads anew knows nobody, so who it had frozen (`MoveType NONE`) stayed frozen. Now `guard` frees everybody who is not in a game. Better: never install a script while he plays.
- **"The floor is bugged"** (most likely): the platform of the desk and the ring lay at the same height over each other and flickered. The platform is .5 lower now, with the same tiles.
- 30 GIANTS: João had 350+ fps (2026-12-27). The number of pieces is fine, T9 of PLAN.md is answered.
- **Fourth version (2026-12-27).** João: the mouse works now, but it felt bugged, camera on top please, everybody back to his place after the game. His screenshot showed the T leaning forward: `Teleport` with a pitch tilts the whole player. The view is turned with `SetEyeAngles` now, the simulator refuses a tilted `Teleport`. Setting `Camera`: `on top` (.35 of the height behind the head, so that the view hardly turns while aiming), `behind` (.78, the third version), `straight down` (fixed picture, keys only). `p.home` = place and direction before the game, `release` brings him back upright.
- **Fifth version (2026-12-27).** João: aim smooth, back in place works, but the camera was not on top of his snake, and looking far away or below it was confusing. That comes with every free view. `on top` is now a camera that hangs on the head (`view`, `steerLocked`): 78 degrees down, always the own head in the middle, the snake goes where the view turns. Looking up over 60 degrees: `keepDown`. `look around` = the fourth version, `behind` = the third. The names were not set in the countdown (old places of the last game), now in `born`.
- Open: the names lie on the field and do not turn with the view, so they stand on their head when a player goes south. `reorient_mode` 1 of `point_worldtext` could help, needs a map build and a look in the game.
- **Sixth version (2026-12-27).** Straight from above the turning field made João dizzy. `follow` (the old `on top`) starts at 52 degrees (`PITCH`), mouse up and down changes the angle from 45 (`FLAT`) to straight down. The head stays in the middle. `EDGE_CAM`: near the edge the camera comes closer, so that it never stands in a column. `BACK=.78 python preview.py ...` draws the edge with this tilt.
- **Accepted 2026-12-27:** "Everything works". A little dizzy at the start, better later. If it comes back: limit how fast the view turns, or camera further away.

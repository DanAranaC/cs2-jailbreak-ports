# Minigames: how each kind was made

From Undertale (U), Arcade (A) and Electric Revamp (E). "Played" = João played that game and said so. On 2026-12-26 he accepted both maps ("all good and perfect", "map is done"); games marked "not reported" were never mentioned one by one. For script basics see `4-scripting.md`.

## Before writing one
1. Read the entities **and** ask João how it felt. He was right every time he said "the old one did X".
2. Keep the original times, chances and damage. Write down each wanted difference (list in the map's NOTES).
3. The script decides who lives and when. The map only shows, hides and moves things.
4. Reset everything at round start, also when a round ends in the middle of a game.
5. Test with 1 player too: João tests alone. Undertale turns off the round end and gives a new life while only one team has players.

## The games
| Game | How | Watch out |
|---|---|---|
| **Simon** (U, played) | original counters and cases | buttons open as soon as the last color shows (João). The original waited 1.1 s |
| **9 Colors** (U, played) | random order, answer walls switched on, kill box after the time | ladders that appear need 5 or more units of thickness. João likes a visible timer |
| **Colors with commands** (A, played) | plain math on position, view and speed | pick orders like cards from a shuffled pack: with plain random some never came. João found the original too easy: every order on every level, a cross (two lines at once), and Extreme (always two orders, later the pictures go away after 2 s; 1.2 s with less time per order was too hard) |
| **Lightning between players** (A) | small zigzag models of 64 units laid from chest to chest, moved 12 times a second | `env_beam` crashes CS2 |
| **Dodge course** (U, played) | platform = `func_tracktrain`, players ride it smoothly. Pistons = `func_movelinear` | kill just before the piston arrives, or the engine pushes the player away. Smash sound on impact, from the nearest piston only |
| **Jumprope** (U, A) | real `func_rotating`, the script reads its angle | a fast rope turns 8 degrees per tick: check the whole way in steps of 2 degrees. One hit per pass |
| **Spleef** (U, played) | tiles are `func_brush`, life counted in the script, bullets found with the hit point | all tiles back at round start. Low gravity by script |
| **Hide and run** (own map, bullets tested by João) | snipers above a lane of moving cover: wings, gears, falling columns, boats, rolling halos, an organ, lightning rods. 5 of 7 kinds per round | three boxes in a row were "not creative enough", moving things were right. Thin columns were too hard: 8 thick ones, two always stand, the angel aims 1.35 s. Details: `projects/sky_islands/games/hiderun/NOTES.md` |
| **Volleyball** (U) | `func_physbox`, box of the ball follows it for the triggers | not reported by itself, ask how hitting feels |
| **Soccer** (E, played) | physics ball with mass 3, kicks by script | numbers in `4-scripting.md` |
| **Roulette** (U) | original logic | not reported by itself |
| **Grenade shootout** (U) | script watches grenades, damage 99 falling to 0 at 350 units | not reported by itself |
| **Lasers** (U, A) | thin brush, line against the player's box every tick | never keep `env_beam`, it crashes CS2 |
| **Backwards, strafe, climbs, decathlon** (U) | original triggers and winner places | see `7-surf-and-movement.md` |
| **Piano, disco** (U) | original logic, `point_soundevent` | music stays local, never in the repo |
| **Paint, Draw and guess** (U, paint played) | see below | |
| **agar.io** (A) | plain numbers in the script, flat models as cells, players stand still on the glass, camera from above that goes further away with mass. W A S D, Space splits, E feeds | the original (walk and look down) was not what João wanted: he asked for the real agar.io. Order by size a little in height, or cells flicker. With two real players only simulated |
| **Tron** (A) | board of 20 x 20 squares in the script, one small model per trail piece, step every 0.2 s | random order of players per step, or the first one always wins a head-on crash |
| **Tapper, clicker with shop** (A, played) | the script reads what the player looks at when E is pressed | one brush per picture for the shop |
| **Spelling Bee, maths** (A) | word lists in English and Portuguese, aim at a keyboard on the wall or type in the chat | maths small enough for the head (5+12, 8x12, 3+2x5) |
| **Text game on a blackboard** (A, played) | `point_worldtext` lines with a fixed-width font, camera in front | only one player, knife away and back |
| **Cell games with rewards** (A) | first finishers get armory, map, gun or decoy with the odds of the original | everything ends when the cells open, also lasers and boxes |
| **Lasers in a cell** (A, played) | one brush with all bars, line against a slim body | see the hitbox in `4-scripting.md` |
| **Deathrace** (A) | red squares send back after 0.1 s of standing, last room pulls down with 20 times gravity | |
| **Dropper, strafe jump** (U, A) | no legs and no knife in the shaft | give both back on every way out |
| **Water race** (A) | swimming by script | water of the port can not be swum in |
| **Winners and podium** (U, A) | the script counts and moves each player to a step, 4th and later share the last | the original changed the target of a teleport (`SetRemoteDestination`), CS2 can not. Test with a second winner: alone you are always first |
| **Best times** (A) | `SetSaveData`, one per difficulty | version in the name, tests do not save |
| **Chess, checkers, reversi, four in a row** (own map, not played yet) | the rules decide at once, giant hands show it afterwards. Camera from above, invisible buttons over the board, computer that thinks a little every tick | give camera and cursor back at every way out, and cut off scenes cleanly. `10-own-assets-and-games.md` |

## Buttons
- Undertale has no button entity. On E the script checks where the player looks, the distance and whether a wall is between. That also works for buttons on moving things.
- Tell the player that it worked: click sound, light or text.

- Buttons and cords that moved in the original must move again, and a locked one has its own sound (`soundOf` in `undertale.js`). João noticed both.

## Prizes
- Random rewards of the original can be "nothing". João reported it as a bug: give at least a health shot (`wonCell`), and count empty wins in the simulator. Test the second winner too.
- 9 Colors: damage of a wrong tile (0, 25, 50, IK) and "stop when N are left" were wishes of João. The guard sets them with buttons, and every round starts with the original values.

## Signs and pictures
New signs copy the plate, colors and letters of the signs that are there (`sign_ui.py`). Black plates with Arial were "too ugly".
CS2 has no `env_texturetoggle`. One `func_brush` per picture and showing one of them works everywhere (102 toggles in Arcade, all signs of Undertale). For quick animations use one small model with many skins and the input `Skin`.

## Paint: the parts that can be reused
- A line = two model pieces of the same length, one from each end, so any length fits with few entities. Limit 1500 per canvas.
- Take a point every 0.014 s, only if it is far enough from the last one, and leave out points on a straight line.
- Layers need real distance: canvas 0, its lightmapped copy 0.2, paper 0.6, the first line 0.1 in front of it, then each line 0.005 further out.
- Colors in a `.vmat` are normal colors. Do not apply the 2.2 power.
- Menu with cursor: `custom_hud_layout` (`paint_ui.py`). The wall buttons must follow the menu and the other way round.
- Party games work with chat: accept English and Portuguese, ignore accents.

## Armory
- One gun per button with a wait (5 s in Electric Revamp), the old gun of that slot is removed.
- **Show guns like the original map did.** Frames with names looked worse to João than the simple old wall.
- Read the size and the bone `weapon_offset` from the model file, then place the gun by its middle. Revolver and Dual Berettas need the pose `dropped` (`use_animgraph` 0, `StartingAnim` and `IdleAnim`), or loose parts show: speed loader, holster. The Berettas model holds both guns; without a pose they lie on top of each other (seen on Arcade).
- Give the armory its own reflection picture, or the guns have the color of another room.

## Weapons with special powers and secrets
- CS2 **erases the entity name of a weapon when somebody takes it** (found in Arcade). Remember the weapon object, not its name. Undertale does it this way too.
- Secrets hang on chat words, inspecting a weapon, standing in a spot, or hitting things. Give each a direct test (`!press`, `!fire`, `!go`), because nobody finds them by accident.
- Give every secret a `!go` name with a hint, and let a test play it with only these (`projects/undertale/secrets.sim.mjs`). That found places inside walls and one reward that anyone could take. An older test had even picked that reward up and called it good.
- Powers that were made in Arcade (`POWER` in `jail_arcade.js`): lunge, flight, grab a player, compass, teleport and push decoys, lightning, poison, rocket jump, glow, car, parachute, exojump, helmet.
- **Test the way in, not only the reward.** Start where a player starts, with a knife, as the right team. In Arcade most secrets are only for Terrorists, and João once tested as CT.
- One wait and one message per power ("Lunge ready", "no enemy near", the damage number). Without a message João reported "does nothing" for things that worked.
- Lists: `projects/undertale/MINIGAMES.md`, `SECRET_PLACES` in `jail_arcade.js`.

## Survival, puzzle and race (sky islands, 2026-12-28)
- **Climbing puzzle (tower):** blocks that move under players are `func_tracktrain`, the script gives StartForward and StartBackward and says it again when something stopped them. Let the simulator climb with real jumps and measure how long a button must last: the guesses were wrong twice. Carried things are only drawn and only lie on floors that do not move.
- **Let the world come to the player.** Dodge course: the platform stands still, rings, columns and everything dangerous fly past. It looks like a ride, nobody slides off a moving floor.
- **Prove that it can be survived.** Every wave is a pure function of time. The simulator searches backwards from the end which places have a way out (`ways` in `survive.sim.mjs`). It found an unfair press pattern that no one would have seen by reading.
- Nothing solid moves: the script checks the hits between the last and the new place of the player, in three steps. So nobody gets stuck or pushed.
- **Vehicles without physics:** park the player (`MoveType NONE`), move a model with `Move` every tick, camera `CONTROLLED`. The road is a list of points, a vehicle only looks near its last place.
- One function that gives the text and the action of E at once. Then the screen can not lie.
- Computer cooks and drivers who press real keys in the simulator show at once whether a game can be played at every difficulty.

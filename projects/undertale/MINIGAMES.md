# jb_undertale: minigames and logic (test plan)

Read from the entities and packed scripts of `jb_undertale_v1c.bsp`. This is the research from before the port. **State of the port: `NOTES.md`.** Marks: **[?]** = a guess or not fully traced.

## Source
- Author: thorgot. Extra textures and brushes: Prussia. https://gamebanana.com/mods/79520
- License: CC BY-NC-ND 4.0. thorgot gave permission for this port (João, 2026-12-26). Music and models are by other people.
- Map: `C:\Users\joaoc\Downloads\jb_undertale\bsp\jb_undertale_v1c.bsp` (BSP 21 = CS:GO, 102 MB, dated 28 Dec 2017)
- Entities, packed files and original scripts: `C:\Users\joaoc\Downloads\jb_undertale\info`
- The Workshop had a newer v1e (June 2019). Its direct file link is dead. The differences are unknown.
- 2848 entities, 747 packed files, 50 sounds (all the music and piano notes are in the map).
- Map settings: **`sv_airaccelerate 300`**, round time 10, freeze time 3, `mp_solid_teammates 0`.

## Cell games
They end when the cell doors open. 11 finish triggers in 10 crowns: cell 2 has two games (2 and 2b).
The author's list: pixel climb, high gravity climb, strafe climb, strafe jump, lasers, ladder climb, bhop, two mazes, normal climb.

| Finish trigger | Game | Evidence |
|---|---|---|
| 1 | not identified [?] | |
| 2, 2b | not identified, one above the other (mazes?) [?] | |
| 3 | bhop with 3 checkpoints | `cellbhop_*` |
| 4 | not identified [?] | |
| 5 | lasers: 42 beams, touching one sends you to a checkpoint | `celllasers_*` [?] position |
| 6 | strafe jump, with a teleport to the big strafe course | `cellstrafe_*` |
| 7 | not identified [?] | |
| 8 | high gravity climb (gravity 20) | `cellvent8_gravity` |
| 9 | not identified [?] | |

Rewards, in finishing order with some random: armory vent, then a random spot on the map, then a gun. Everyone gets a crown with the gem of that cell (a renamed C4). Each cell also has a random grenade.

## CT-run games
| Game | How it works | Main risk in CS2 |
|---|---|---|
| **Surf** | Super easy, easy, hard. Damage 0 / 10 / 20 in the logic (signs say 0 / 5 / 10). Recall and gate buttons. First 4 winners go to separate places | ramps: test one first |
| **Strafe jump** | Easy, medium, hard, same damage choice, 4 winner places | air movement |
| **Decathlon** | One long course with bhop and ski parts, start gate, stop, recall, damage choice, 4 winner places | bhop and slide parts |
| **Backwards race** | 4 courses, one with a push. Looking forward sends you back to the start | script must check view angle |
| **Climbs** | Super easy, easy/medium, hard. CT buttons for reset and healing stars | jump heights, healing |
| **Dodge course** | Platform on a 7 point path (speed 75), lava, 6 random lasers, pistons, player counter, 126 s song | moving platform with players on it |
| **9 Colors** | Random orders: 9 colors, left/right/front/back/middle/corner, crouch, ladder, triple jump, lasers. Time to react 3 s, then 2 s, then 1.5 s | walls and hurt zones on timers |
| **Jumprope** | 6 rope speeds. Optional 4 colors: go to the shown color in about 4 s. Stops by itself when few players are left [?] | rotating rope hit |
| **Simon** | 4 players, 4 colors, up to 16 rounds, countdown. A wrong or slow answer teleports you out | rebuild in script |
| **Spleef** | 100 floor tiles with 25 health. Revolver, shotgun or scout. Low gravity (0.2). Stops by itself at the end | tiles must return each round |
| **Volleyball** | 4 squares, ball hurts the side it is on. A second ball can appear | ball push (SourceMod setting in CS:GO) |
| **Risky Ralph's Roulette** | Same 4 squares. Picks 1 of 5: four players or **the CT who pressed** | rebuild in script |
| **3 point shootout** | Teams by color, throw HE grenades at two hoops, score up to 8 | grenade must break the hoop target |

## Other rooms
- **Paint:** 2 canvases, 9 colors (red, green, blue, yellow, magenta, cyan, white, 2 grays), 3 sizes, eraser, clear. Draws with sprites, up to 192 per canvas. **New in the CS2 port (João's wish):** smooth lines, 18 colors, undo, fill, a menu on R, and "Draw and guess" like Gartic.
- **Disco:** 6 songs, changing floor, dancing Mettaton.
- **Piano:** 25 keys. Playing the right 10 notes gives a gun.
- **Armory:** 13 gun buttons (7 pistols, 6 rifles / SMG / sniper), armor + HE, 2 drawers, door for CTs.

## Undertale routes (5 characters: Sans, dog, Flowey, dummy, Mettaton)
| Route | How | Reward |
|---|---|---|
| Pacifist | Ts stand near each one until it talks | low gravity, healing 30, hearts |
| Genocide | Hit / use each one 20 times (Sans 30) | speed 1.2, knives that hurt CTs around you |
| Neutral | A mix | you become almost invisible (alpha 50) |

## Secrets
- **Rocket jump shotgun:** the button near Simon 5 times, then more buttons. Or stand at the spot and type a secret phrase.
- **Vampire Deagle:** stand in the armory spot and type a secret phrase. Heals 1/6 of the damage, max 25 per hit.
- **Long jump item:** every jump goes to speed 550. 50 jumps on an energy bar, refilled by doing damage.
- **Grenade halo** (spawns HE every 2 s), **cheese**, **echo flower**, **dog you can hold** (inspect weapon near it 3 times).
- **Dodge course secret:** inspect weapon in a corner: health shot and speed 1.25.
- Health shots behind 4 hidden buttons, Deagle, Five-Seven, P250, trash can smokes (10).
- **Stone path:** walk 6 spots in order, a door opens to a confetti room, then a teleport.
- Vents: armory to disco, armory to strafe jump, armory to climb, armory to roulette. Lasers in the disco vent and damage for camping.
- One item only for the author's Steam account. Leave it out.

## Things the CS2 script must replace
- 5 packed VScript files (`.nut`): do not run in CS2.
- 83 `point_template`, 216 `logic_relay`, 104 `math_counter`, 68 `logic_case`.
- Player state stored by **renaming the player** (`finishedcell`, `4squareactive`, `simonsays_jump1`...): use a Map per player.
- `player_speedmod`, `trigger_gravity`, `r_screenoverlay` (energy bar), `inspect_weapon` event, chat phrases: check each one in `point_script.d.ts`.

## João's choices (2026-12-24)
- Games that matter most: **9 Colors, Dodge course, Surf, Simon**. Do these first.
- Surf and bhop speed settings: servers usually set their own, so the map only needs sensible defaults.

## Progress
- [x] Surf: test map `surf_course2`, played (`tests/surf_course/NOTES.md`)
- [x] Simon, 9 Colors, Dodge course: test map `three_games`, played (`tests/three_games/NOTES.md`)
- [x] all games together in the real map with the original look. João played build 9: works
- [ ] secrets and routes: built, **not tested in the game**

## Suggested order
1. One surf ramp in a small test map, João surfs it.
2. Movement: strafe, bhop, climbs, decathlon.
3. Simple games: Spleef, Jumprope, 9 Colors, Roulette, Simon.
4. Hard ones: Dodge course, Volleyball, Shootout, Paint.
5. Cells, routes, secrets.

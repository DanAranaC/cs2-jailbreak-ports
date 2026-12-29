# What other jailbreak maps do (2026-12-28)

João, 2026-12-28: go through at least 10 maps, take pictures, document everything, before the jailbreak map starts. **Ideas and numbers only, nothing is copied.** The pictures show other people's maps: they stay in this private repo.

**How it was made:** 16 installed maps were read from their files (`tools/source2.py`, `study.py`), 10 of them were loaded in CS2 and photographed (`views.py`, `shoot.py`, `sheets.py`). Nobody played them for this. So numbers, places and connections are measured, but how a map *feels* with people is not in here.
- **Clouds, Moti v2 and Oasis crash CS2 while loading** (with and without the tools, crash files with a memory error). Their pictures are drawn from the files, with the roofs cut off. Renegade, Quake and Spy v Spy did not load for pictures either, they are only in the numbers.
- **Glow is missing:** not installed on this PC, not found in two web searches. Needs a link from João.
- Sizes with "about" are read from the plan. 1000 units = 4 s of running. Red = prisoners, blue = guards, yellow = buttons, purple = where teleports lead, orange = doors.

![plans](pictures/plans.jpg)

## Numbers
| Map | Places T / CT | People per cell | Guard room to cells | Cells open alone | Button places: near (<1500), middle, far (>3500) | Buttons | Teleports |
|---|---|---|---|---|---|---|---|
| Clouds | 34 / 12 | 1 to 6, all different | 2940 | 45 s | 4, 3, 16 | 77 | 87 |
| Peanut | 40 / 21 | 2 to 4, two floors | 1190 | 45 s | 7, 8, 11 | 54 | 34 |
| Moti v2 | 32 / 16 | 3 | 1410 | 50 s, again at 90 s | 9, 14, 21 | 103 | 102 |
| VIP in the Mix | 31 / 32 | 3 | 1810 | not found | 8, 16, 9 | 76 | 84 |
| Electric | 53 / 16 | 4 | 2210 | not found | 5, 17, 13 | 161 | 366 |
| Electric Revamp (ours) | 17 / 25 | 1 to 2 | 2060 | 60 s | 4, 6, 0 | 21 | 6 |
| Undertale (ours) | 37 / 25 | 9 cells in one row | 1760 | script | script | script | script |
| Arcade (ours) | 45 / 36 | 5 (9 cells) | 2790 | script | 10, 16, 19 | 191 | 59 |
| San Palmora | 64 / 16 | 6 (9 cells) | 2740 | not found | 6, 18, 38 | 327 | 41 |
| Oasis | 48 / 23 | 4 to 5 | 1570 | not found | 8, 21, 1 | 147 | 17 |
| Overcooked | 40 / 24 | 2 (20 cells) | 2370 | not found | 4, 19, 4 | 127 | 46 |
| Umbrella | 46 / 24 | 2 (23 pairs) | 1340 | 60 s | 11, 11, 1 | 98 | 11 |
| Renegade | 30 / 24 | 3 | - | not found | 2, 5, 8 | 30 | 19 |
| Quake | 39 / 20 | - | - | 55 to 65 s | 1, 5, 9 | 43 | 89 |
| Minecraft | 31 / 36 | - | - | 120 s | 3, 6, 9 | 33 | 31 |
| Spy v Spy | 44 / 19 | - | - | 60 s | 4, 14, 0 | 42 | 29 |

"Not found" = no timer in the entities. It can still be in a script. A "button place" is a group of buttons closer than 450, so about one game or one control desk.

## Map by map
### Clouds
![clouds](pictures/clouds.jpg)
Two maps in one: a small prison on top (cells, yard, guard room at the end of a path), and far away a second world of rooms and winding paths. You get there by teleport.
- Games: yard spinner, wipeout, jump rope, Simon, tic tac toe, two surf worlds, climb with an extreme part, war room, roulette, box, soccer, obstacles.
- **Secrets are the strongest of all maps:** eight hidden parts (names `secret_master_count1` to `8`), and a last button that starts an escape with a helicopter.
- Every cell is different, some walls can be broken.
- Weak: a guard at the cells can not see any big game.

### Peanut
![peanut](pictures/peanut.jpg)
Yard about 1600 x 1900 with the cells along one side on two floors. ARMORY in big letters at the end of the same yard. Behind it a second hall with the pool (spinner over water), then the big games.
- Games: surf, bhop, slide, easy and hard race, deathrun, wipeout, jump rope, video games, roulette, songs.
- Good: the yard is empty, orders are easy there. **Bright color only where something can be done** (red, blue, yellow), the rest is grey.

### Moti v2
![moti2](pictures/moti2.jpg)
One huge floor, cells and guard room in the middle, games on all sides, no long corridors.
- Games: trivia, co-op climb, 3 man race, slide, longjump, bhop with a path for beginners and one for pros, surf, strafe, course, disco pool, basketball, jump rope, wipeout.
- **WINNERS and LOSERS rooms with a RECALL button** at nearly every course. A button that sends all prisoners to a random place. Warday has its own places for both teams.
- 20 filters "guards only", the most careful map with that.

### VIP in the Mix
![vipinthemix](pictures/vipinthemix.jpg)
Big dark hall with the cells on two floors, a garden outside with wipeout and bhop, rooms behind signs.
- Games: lasers, team aim with levels, colours, prop hunt, skeet, gun toss, low gravity climb, 12408 (jump), dodge, wipeout, football, surf, knife fight, race, high dive.
- **Every game has the same sign: black board, white name.** Prop hunt has its rules on the wall in five lines.
- A secret counter that needs several secrets, vents, vending machine. Weak: very dark.

### Electric
![electric](pictures/electric.jpg)
Realistic prison. Cells on two floors in a hall, long corridor with the name of the game **over every door**, round game hall with podium 1 2 3 and barred doors WINNERS and LOSERS beside it.
- Games: spleef, squid game, labyrinth, climb, dropper in three difficulties, volleyball, dodgeball, colors, death cube, roulette, grenades, bhop, soccer.
- **The others watch through a window along the hall.** Lock picture on the doors that are closed.
- Teleports 366, mostly for people who fall: back to the game, not dead.

### Electric Revamp (ours)
![electric_revamp](pictures/electric_revamp.jpg)
Open yard about 2100 x 3100. Everything is at its edge: cells, armory, medic, kitchen, soccer, pool, disco. Nothing is further than 2600 from the cells. One look over the yard shows all doors. Vent from the kitchen, solitary.

### Undertale (ours)
![undertale](pictures/undertale.jpg)
One long hall, about 4000 x 950, 9 cells on the long side, guards at the end. Side rooms, each with its own color world (purple ruins, orange fire, dark blue water). You know where you are from the color alone.

### Arcade (ours)
![arcade](pictures/arcade.jpg)
Outside a yard with a car, inside an arcade hall on several floors. Game desks have **damage, number of winners and difficulty** on one panel, like ours. Best times on the wall. Vents from the cells and to the armory, many secrets that give powers.

### San Palmora
![san_palmora](pictures/san_palmora.jpg)
The richest one: a prison at the beach. Hall with 9 cells for 6 people, garage for guards, and outside a beach with wipeout in the sea, trivia stage, casino, parachute, spleef, volleyball, death cube, tower climb for three teams by color, balloons, bomb cases, last meal.
- **The theme makes the games:** wipeout belongs in the sea, a landing zone on the beach. It feels like a place, not a list of rooms.
- 127 buttons are locked at the start, others unlock them.

### Oasis
![oasis](pictures/oasis.jpg)
Cells and yard as a block in the middle (yard about 2300 x 1000), **a wide road around it and all games on that road.** Always two ways to every game. Rock paper scissors, 4 man grenades, guess the number, death cube, cage, maze, strafe race, surf, bhop, disco.

### Overcooked
![overcooked](pictures/overcooked.jpg)
Block of 20 cells in the middle, ring corridor, game rooms around, a big field at one end. Everything is food: the waffle is the falling floor, the lime is the spinner, sushi, pizza, blender. Desk with slow, medium, fast at the entrance of the room, pictures on the walls show the way.

### Umbrella
![umbrella](pictures/umbrella.jpg)
Two rows of cells face each other, yard between them about 850 x 1900, corridors around, one room per game. Music room with numbers 1 to 5, light and volume. Vents, keypad door with a secret, medic room.

### Minecraft
![minecraft](pictures/minecraft.jpg)
Small hall for the cells (about 1200 x 1100), big outside field with pool and boxes. Break game, four squares, four corners, colours, Simon, deathrun, dodge, jump rope, wipeout. Easy and hard as two buttons.

### Renegade, Quake, Spy v Spy (numbers and plans only)
Renegade: hall about 3400 wide with the guards in the middle of it, red light green light, big race and climb with their own places 1, 2, 3 for the winners. Quake: weapons as a wall of buttons, chain of rooms. Spy v Spy: roulette, deathrun, surf, wipeout, wall of weapon buttons.

## What nearly all have in common
1. **The first minute is always the same:** cells on two floors facing an open, empty yard, guards close by with the armory. Cells open alone after 45 to 60 s if no guard does it.
2. **A small game in or beside the yard** (spinner, jump rope, Simon). The guard can start something at once, without moving 30 people.
3. **Quick group games near, long ones far.** Surf, climb, bhop and deathrun are behind teleports.
4. **Winners and losers are separated** by doors or teleports, and a recall button brings all back. It is the best idea to take: a guard never has to sort people.
5. **Name over the door, desk at the entrance** with start, stop and difficulty.
6. **Who may press?** Peanut, Electric, San Palmora and Overcooked have no team check on their buttons. Moti, Oasis and Arcade have it. Without it a rebel can start the wipeout.
7. **Prisoners have something of their own:** vents, breakable walls, secrets. The best (Clouds, VIP in the Mix) connect small secrets to one big one.

Three kinds of layout:
| Layout | Maps | Good | Bad |
|---|---|---|---|
| yard in the middle, games at the edge | Electric Revamp, Renegade, Moti | guards see all, short ways | few hiding places |
| block in the middle, ring around it | Overcooked, Umbrella, Oasis | two ways everywhere, nobody gets lost | corridors look the same |
| chain of rooms or worlds | Clouds, Quake, VIP in the Mix | exploring, secrets | guards lose people |

## What it means for our angel
**Already right** (`../games/hub_jail/HUB.md`): the plaza (1600 across) is as big as the yards here, 12 cells for 3 people on two floors are normal, the armory at the plaza is close, the cells open after 60 s.

**Missing, should be added:**
1. WINNERS and LOSERS places and one RECALL for every game (Arenas has a waiting room and podium already).
2. One kind of sign for every game, seen from the plaza. One kind of closed door.
3. A second way behind the games. The feathers around the wings can be it: a ring like Oasis, and the road of the rebels.
4. One big secret made of small ones. Idea: every seed is one feather, all feathers open the way out. To think through with João.
5. Every game button only for guards, also the portals.

**Proposal, which game where (João decides, nothing is built).** Measured: most of our games are about 1760 x 1760. The places of the angel are 1700, so they have to grow to about 1900.
| Where | Games | Why |
|---|---|---|
| near the plaza | Colors, Jump rope, Wipeout, Dodge course | quick, for all, the guard stays close |
| wing tips | Lasers, Slither, Puzzle tower, GUEST | need more time. The tower is 1750 high and is seen from everywhere |
| the robe | Hide and run | 3850 long, the robe is 3050 now: 800 longer |
| through portals, on their own islands | Arenas (4400 x 3600), Timer deathrace (4300 long), Kart race, Sky climb (4100 high), board games | too big, or too long for a normal order |

**Not studied:** how the difficulty of climbs grows, width and cover of lanes like Hide and run (open points in `../TODO.md`, step 2).

## Again, or another map
Add the map to `MAPS` in `study.py`, then (CS2 closed, about 2 minutes a map):
```
python projects/sky_islands/research/study.py OUT NAME      numbers, entities, plans
python projects/sky_islands/research/views.py OUT NAME      finds camera places
python projects/sky_islands/research/shoot.py OUT NAME      starts CS2, takes the pictures, closes it
python projects/sky_islands/research/sheets.py OUT          the pictures in this folder (choice in PICK)
```

# The hub: an angel in the sky (design, approved by João 2026-12-26, with the look of the HUD)

João, 2026-12-26: "heavenly theme (sky things), angel, golden stuff". The rest is my proposal. This map is the drawing of TODO step 3, but you can walk in it: `map_workshop jail_sky_games hub`.
It is a design, not the final map: right sizes, places and look. Doors, armory, sky table and games do not work here.

**The idea: seen from above the whole hub is one angel with open wings.** White marble, gold, feathers, halos, clouds.

| Part of the angel | In the map | Size, place |
|---|---|---|
| chest | the yard: round plaza, sun in the floor, fountain with the angel, two lawns | radius 800, middle (0, 0) |
| choir, around the chest | 12 cells in 2 floors, golden bars, 3 people each (36), stairs in the middle and at the sides | y 380 to 800, second floor over the first |
| head | the terrace of the warden: throne, sky table, two standing wings, the big halo. Here you see everything, and everybody sees you | (0, 1500), 168 high |
| under the head | armory (**planned, not built**) | |
| wings | two arms with arches, on each side 4 game places | arms y 100 to 400, x 740 to 4750 |
| feathers | big feathers to walk on around the wings: the way behind the games, a place for secrets | |
| robe | golden gate, then the lane for Hide and run with clouds as cover, an angel at the end | y -850 to -3900 |
| around everything | the sky race flies around the whole angel | later |

## Which game where (every place 1700 x 1700)
| | near the plaza, north | near the plaza, south | wing tip, north | wing tip, south |
|---|---|---|---|---|
| **west** | COLORS | WIPEOUT | SLITHER | SKY CLIMB |
| **east** | ARENAS | GAME HALL (chess, board games, machines) | GUEST | TIMER DEATHRACE, its second track floats in front of the wing |

At 250 units a second it is about 8 s from the middle to the near places and 16 s to the wing tips.
Every game keeps its own world on its place. The hub is what connects them.

## My answers to the open questions of TODO step 3 (João can change every one)
1. **One big island.** No flying games: riding was buggy, and people want to see where they go.
2. **What still changes every round:** the place GUEST gets another small game or a surprise, and the wild roads, seeds and secrets stay as they were planned.
3. The core games are there in every round.
4. Falling: here you come back to the plaza. In the real map a fall outside a game should cost something (to decide in step 6).

## The HUD of the whole map (only the look, João 2026-12-26: "design only for now, the rest we add later")
**All texts, numbers and orders are examples from `hub.js`. No button does anything.**
| Who | Sees |
|---|---|
| everybody | the order of the warden with a clock, between two small wings. Red in the last 10 s, gone when there is no order |
| guards | a list on the left: warden, prisoners, in the group, missing, running game. "Missing" is only a number, never a name or a place |
| warden | hold F: the **angel map**, a click on a place sends everybody there. Buttons: open cells, free time, horn, stop all games. In the design every guard can open it |
| prisoners | what they have in the hand (seed), and green messages that guards never see |
| dead, or in a game | nothing. A game shows its own screen in the same place |

- **Free for João's prisoner ideas:** the left side under the radar (where guards have the list) and the right side in the middle.
- F short is the help card in the games, F long is the angel map. It closes with a click on CLOSE, not by letting go: whether the script still hears F while the mouse is on is not tested.
- Look: `hub_ui.py`, only panels and css, no pictures. Navy with gold edges, because white text can not be read on white marble.
- Later: who is the warden, real numbers, real orders, the buttons.

## Files
`build_hub.py` = the map, `../heaven.py` = the look (marble, gold, feathers, wings, columns, halos, clouds), also for the games that want it, `hub_ui.py` = the HUD, `hub.js` = brings back who falls, and the examples of the HUD.
Angel statue: CS2's own model (`de_cbble`). The plants and the water of the fountain are borrowed from jb_san_palmora (`../art.py`, `BORROWED` and `WATER`): **replace before publishing**.
Build: `bash projects/sky_islands/games/build.sh hub` (CS2 closed). Test: `node projects/sky_islands/games/hub/hub.sim.mjs`.
**State 2026-12-26:** built with good light, 86 to 132 fps on joao-victor in 1920 x 1200 with the tools open (nobody else on the map). Lowest: looking down a whole wing. No vis yet. The fountain water is dark until `buildcubemaps` is made in a final build.

# Arenas (addon `jail_sky_games`, map `arenas`, both PCs)

Third game of our own map, chosen by the AI (João, 2026-12-26: "you can choose other"). Look: the golden colosseum of the hub (`../heaven.py`).
**State 2026-12-26:** version 1, built with good light, simulator 375 checks ok, 100+ fps in 1920 x 1200 with the tools open (nobody else on the map), **nobody has played it yet**.

Load: `map_workshop jail_sky_games arenas`

| Do | Command |
|---|---|
| everything | `bash projects/sky_islands/games/build.sh arenas` (CS2 closed) |
| only script and screens | `python projects/sky_islands/games/arenas/build_arenas.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/games/arenas/arenas.sim.mjs` (6 s). `SEED=5` repeats a run, `SHOW=1` shows every check |

## The game
- 10 small arenas (300 x 680), side by side, up to 20 fighters at the same time. More players: who waits takes the place of the losers of the lowest arenas in the next round.
- **Ladder:** arena 1 is the top. Win: one up. Lose: one down. After 3, 5, 7, 10 rounds (or until the guard stops it) the ladder is the result.
- **2 against 2:** four of the walls between two arenas go down into the floor. The first and the fourth play against the second and the third. Who is left over plays 1 against 1.
- **Nobody dies in a fight:** the last hit is a knockout, both go to the wall around and watch. Who is not safe at the end gets the damage from the menu (none, 25, 50, deadly).
- Everybody has the same gun, new every round, or fixed in the menu. Cover (4 kinds, the same in all arenas and fair from both sides) comes out of the floor. When nobody plays it changes every 10 s, only as a show.
- Time over: more health wins. Same health: the higher rank stays.
- Screen: name against name, health bars, time. Two boards show all fights live.
- Desk (guards): Mode, Guns, Rounds, Seconds, Who is safe, Damage. Advanced: health, cover, only heads, knife, countdown. Modifiers: moon, one hit, vampire, camera from behind.

## How it works
- `Instance.OnModifyPlayerDamage` decides every hit: only the enemy in the same fight counts, armor is ignored, a hit that would kill is stopped and becomes a knockout. The engine does not even ask the script when friendly fire is off, so `mp_friendlyfire` is on **only while a game runs**, the script stops all other hits between prisoners. After it friendly fire is switched off: a server that wants it on has to change `rules()`.
- `mp_autokick` is switched off, otherwise the server could throw out who hits his "own team".
- Guards keep their normal rights: a guard may shoot a prisoner also in a fight, fighters can not hit guards.
- A clear wall over the arenas (player clip) keeps people out and in, shots go through it. The script makes them harmless.
- A gun that is dropped in a fight disappears.

## Only the game can show
Does a knockout feel right (no death, no lag)? Is the arena too small for the AWP? Are 30 seconds right? Do guns, knife and the hit sounds work between prisoners? Are the bars easy to read?

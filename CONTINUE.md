# Continue on another PC (2026-12-26, from joao-victor)

For João, and for the Claude session there: read this, then `CLAUDE.md`.

## Get it
Branch **`chess`** has everything: `main` up to Wipeout 1, plus the board games, the new docs and the size limit. `main` alone does **not** have the board games.
```
git fetch origin
git status                 first: is something of this PC not committed? Commit it before going on
git switch chess
git pull
bash projects/sky_islands/games/build_all.sh check      says what is missing on this PC
bash projects/sky_islands/games/build_all.sh build      makes all six test maps, CS2 closed
```
The CS2 addon folders are not in git and need no copy: `jail_sky_games` and `jail_sky_chess` are made completely by the scripts. In the game, run `buildcubemaps` once per map.

## What waits for João's play test
| Load | Look at |
|---|---|
| `map_workshop jail_sky_chess chess` | chess, checkers, reversi, four in a row. List at the end of `projects/sky_islands/games/chess/NOTES.md` |
| `map_workshop jail_sky_games deathrace` | version 4 |
| `map_workshop jail_sky_games arenas` | version 1 |
| `map_workshop jail_sky_games wipeout` | version 1, "Only a play test can tell" in its NOTES |
| `map_workshop jail_sky_games hub` | look approved from pictures, walk through it |

Colors is done.

## What Claude can do meanwhile
The order is in `projects/sky_islands/TODO.md`. New games and the look are talked through with João first. Known and open:
- the borrowed plants and water of jb_san_palmora must be replaced by own ones before anything is published (`games/art.py`). `docs/10-own-assets-and-games.md` shows how models are made by script
- the orange frame in the browser preview of chess, before the web page gets the new games

## Take care
- The session "Minigame development" on joao-victor was still working on `main` when this was written. **Two PCs must not change the same game at the same time.** `git fetch` first, and see what is new on `main`.
- Joining `chess` into `main` was not done yet, João decides. It has no conflicts today.
- Only on joao-victor: the two videos of the chess page. `film.mjs` makes them again.

# Chess

Own addon `jail_sky_chess`, map `chess`. Made on branch `chess` while another session worked on the other games, so nothing shared was changed.

    bash projects/sky_islands/games/chess/build.sh            build and check (about 1 minute). CS2 may be open with another addon
    map_workshop jail_sky_chess chess                         play
    buildcubemaps                                             once after a build with light: without it the gold and the polish have no real reflections
    node projects/sky_islands/games/chess/chess.sim.mjs       the script with a fake engine, about 10 s. engine.sim.mjs = only the rules, 23 s
    python preview.py FOLDER page.html                        the whole game in a browser (first GAMES_OUT=FOLDER python build_chess.py)
    node film.mjs page.html film/out.mp4 1080 1350 9          the movie mode of that page as a video with sound (width, height, mbit), about 80 s

The browser page (`preview.html`) has its own title screen, glow, reflections, echo, a movie mode (`SHOTS` = cameras) and a layout for upright phones. Slow devices get a simpler picture by themselves. `film/` and `page/` are not in git.

## What it is
A board of 8 x 96 units floats in a nebula. Two giant hands (white porcelain, black obsidian, 15 parts each, moved by the script) pick up the pieces. The players look from above through an own camera and play with a screen like chess.com. Everybody else watches from the gallery.

Kills: pawn = tips it over, knight = jumps on it, bishop = cuts it in two, rook = is flicked across the board, queen = lifts and crushes it without touching, king = one finger. Also: castling, en passant, a crowned pawn, a shaking king in check, the fallen king, a handshake for a draw. Loser (guard desk): nothing, 25, 50, or the hand of the winner throws them off the island.

## Files
| file | what |
|---|---|
| `chess.js` | seats, clicks, clocks, screens, cameras, tests |
| `anim.js` | hands and all scenes. A scene is a generator, `scene(...)` puts it in the queue. The rules never wait for it |
| `engine.js` | rules and computer. The computer thinks a little in every tick, on a COPY of the board |
| `shapes.py`, `assets.py`, `sounds.py` | own models, materials, icons, sounds, all calculated |
| `chess_ui.py` | screen. `CAM` is the one camera: the invisible buttons over the 3D board are calculated from it |
| `fake.js` | fake engine for the simulator and the preview |

## Learned
- Metal map: `F_METALNESS_TEXTURE` + `TextureMetalness` in csgo_complex ends up in the alpha of the color texture.
- Ids of panels must be unique in the whole layout, also against the shared menu (`mi0` was used twice, three pieces were missing in 2D). The simulator checks it.
- An effect that starts effects while the list is filtered loses them.
- When a scene is cut off, a piece can hang in the air although its field is right: `setScene` looks at the place too.

## Not checked yet, only the game can show it
1. Do the hands move smoothly (30 parts follow the script every tick) and how is the FPS?
2. Do the clicks in 3D hit the right field, also on 4:3?
3. Light: are the board and the black pieces bright enough?
4. Do cursor and camera always come back (leave, death, new round)?

# The twelve monsters of the prisons (2026-12-28, PC joao-victor)
Gallery, not a game, not in the hub: `map_workshop jail_sky_games monsters`. Pictures from the game: `../../design/concepts/monsters_ingame.jpg`. João: "I think it is good, do the others" (after the Dragon). Then: likes almost all, Eye cooler (like the floating eye of Baldur's Gate 3), chains were overlapping, Whale reworked. **Seen in the jails on 2026-12-28: his favorite is the Spider.** Hand made new (five fingers around the cage), rings of Hand, Spider, Serpent, Whale and Wolf made new.

| What | File |
|---|---|
| Tools: clay, skins (scales, hide, fur, horn, shell, flesh, stone, cloth), teeth, eyes, gold, chains | `forge.py` |
| Shapes for 1 / 2 / 4 people | `m_small.py`, `m_pair.py`, `m_big.py`. Dragon: `../../design/concepts/dragon_head.py`, `../dragon/` |
| Light model, textures, collision | `bake.py` |

1. Try a shape: `bash draft.sh OUT_FOLDER wolf ram` (about 15 s each, picture only)
2. Into CS2: `bash models.sh wolf ram` (CS2 closed, 1 to 2.5 min each, three side by side. Then `python size.py`)
3. `python build_monsters.py`, `bash games/build.sh monsters`, in the game `buildcubemaps`

- **Limit of João (2026-12-28): all twelve together at most 50 MB**, else only 4 monsters and the other prisons just the jail. Now 49.2: `python size.py` after compiling. It was 105.
- What was heavy: textures (89 of 105 MB), never the inside (models are only a skin). Now left and right share one picture (not Mask, Hand, Serpent), dark corners at half size, small rings with few sides, collision hulls with 18 instead of 40 directions, small monsters 1024 instead of 2048. CS2 blows sizes like 1536 up to 2048.
- Packing (`unwrap` in `bake.py`): cutting at 50 degrees uses about 48 %, 66 degrees 37, few big pieces 33. Blender must know the shape of the picture (material with an image), else the pieces get stretched.
- Chains: `Hard.chain(start, end, r, out, sag)`. Rings and links always hang in each other. `check` in `forge.py` prints PROBLEM when a chain or collar cuts the skin, a chain or a collar. Ends are in the .json, the map builds the posts.
- **Inside out (2026-12-28):** 720 gold pieces had their faces turned to the inside. CS2 draws only the front of a face, Blender both: in Blender all looked right, in the game rings looked broken and beside the leg. `Hard.solid` turns them now, `python inside_out.py` checks all exported models (6 s, must end with 0), `--fix FILE` turns them in the file.
- **Rings: `H.band(c, at, axis, r)`** measures the clay with 64 rays and forges the ring to it, returns a function for the point where a chain hangs. Do not use round collars on legs, necks and fingers.
- **The game shows `NAME_game.png`, not `NAME_color.png`** (`skins.py`). After a new bake with an old `_game.png` the skin is full of black splinters. `models.sh` makes it now.
- 28000 to 60000 triangles each. About 160 to 195 fps in all views, 0 collision problems in the traces.
- Brightness of one skin: `GAIN` in `skins.py`, no Blender needed.
- Wait some seconds after the round start before taking pictures: the screen is grey first.
- Collision = 22 hulls around groups of points, 14 % bigger (else there were gaps in Hand and Spider). Good enough to look at, make exact ones where players stand.
- **Not made:** the prisons themselves (floor, bars, door, room for 1, 2 or 4), so the chains end on simple posts. No movement, no bones. The Dragon is still only head and neck.
- Known: glow is weak in sunlight, small black specks at the brow of the Serpent.

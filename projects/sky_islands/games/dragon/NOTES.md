# Dragon head: first sculpted model with baked textures in CS2 (2026-12-28, PC joao-victor)
Test map, not a game, not in the hub. `map_workshop jail_sky_games dragon`. Pictures from the game: `../../design/concepts/dragon_ingame.jpg`.

| Step | Command | Time |
|---|---|---|
| Sculpt, light copy, textures | `blender -b --factory-startup --python-exit-code 7 -P design/concepts/dragon_head.py -- OUT.png .55 game CONTENT_FOLDER 4096` (runs `bake_head.py`) | 3 min |
| Map | `python build_dragon.py`, then `bash games/build.sh dragon` (CS2 closed) | 1 min |
| Reflections | in the game: `buildcubemaps`, load the map again | 20 s |

- 1.3 million points become 30000 triangles for the head, 64820 with teeth, collar and chains. 4 textures of 4096: color, normal, roughness, dark corners. 20 collision hulls, checked with traces (0 problems).
- Shader `csgo_vertexlitgeneric`, normal map as Blender makes it (+Y). Nothing to turn around.
- 152 to 176 fps in six views (gpu about 6 ms) in this small map with only one head. **Not measured: twelve monsters.**
- Skin color for the game: `skin()` in `build_dragon.py`, no Blender needed.
- **Trap: grey-blue pictures = CS2's screen of a dead player, not the light.** `noclip 1` after the new round has started, look for `noclip ON`, then take pictures. Colors judged before that were wrong.
- Pure metal is black until `buildcubemaps`. The gold is 60 % metal and shines a little by itself.
- Known: small dark spot above the lip, some flat shapes at the horn tips, chain links with visible corners very near. Only 49 % of the texture is used: the whole Dragon needs two textures or a better layout.
- It does not move: no bones yet.

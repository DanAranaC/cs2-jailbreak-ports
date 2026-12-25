# ba_jail_electric_revamp_f3

**Status 2026-12-24:** finished for private play. João tested it over several rounds and made the final build that night. Not yet tested here with several players.
**Addon:** `jail_electric_revamp`. The installed addon is the truth; this folder holds copies.

## May not be published
GameBanana lists CC BY-NC-ND 4.0 (no modified versions). Credits in the map: "Damon aka Kirby". Uploader: skillerzz. Publishing needs the author's permission **and** removing the four commercial songs João added. This includes Hidden and Friends-only uploads.

## Files here
- `jail_electric.js`: final script, settings at the top. Installed in `maps\scripts\`.
- `soundevents_addon.vsndevts`: final sounds. Installed in `soundevents\`.
- `snapshot\`: final map source files, complete since 2026-12-25 (the main `.vmap` and the nav prefab came from PC felipe). To restore: close Hammer, copy them into the addon's `maps` folder, build. Materials and models are not in here: they are only in the addon on felipe.
- `history\`: the one-time edit scripts in order. **For reading only:** they use old paths and would apply changes twice.

## What the script does
Armory pickups, knife on spawn, random spawns for both teams, football (dribble, E pop-up, shot, long ball, curve, header, stop, goals, scoreboard, ball return), trampolines without fall damage, healing beds, disco lights, pushing players out of three rolling doors, round rules. Coordinates of everything are at the top of each section.

## Main map changes
- 34 stray meshes at the origin removed; 9 walk-through panels turned into world geometry
- brick walls behind the yard hide the top of the football stadium
- 42 disco lights run by the script through buttons `show_button` / `show_button_off`
- DJ buttons left to right: `ljudb1` to `ljudb4` play `song1` to `song4`, with screens `materials\electric_revamp\jbsongN_color.tga`. Songs: `sounds\disco\songN.mp3`
- hinged doors: `metal_door_001` = metal sounds, all others = wooden sounds. Visible wall buttons use `Buttons.snd9`; 8 hidden triggers stay silent on purpose
- display guns stand upright over their pads, four CT spawns moved off the pads
- 28 added room volumes for light and reflections, the map-wide volume corrected
- 20 materials made less shiny (originals in the addon's `_backup_import\vmat_before_gloss`)

## Football size (changed on PC joao-victor, 2026-12-24)
The model was scaled to 75% (about 30 to 22.5 units wide), both the visible mesh and the collision hull; mass 3 and damping unchanged. Source: `content\csgo_addons\jail_electric_revamp\models\forlix\soccer`. Compile with `COMPILE_BALL.bat` in this folder. The old compiled ball is next to the new one as `soccerball_original.vmdl_c.bak`. PC felipe still has the big ball. The original collision hull was lopsided (rested 8.9 to 10.9 from the center), so the ball sank up to 2 units into the grass. It is now a PhysicsShapeSphere, radius 11.1, angular damping 1.0 (was 0.5) because a true sphere rolls further. The script puts the ball at z 75.2 at round start. If the size changes, change sphere radius AND BALL_HOME z (64 + radius + 0.1).

On PC joao-victor start the map with `map_workshop jail_electric_revamp ba_jail_electric_revamp_f3`; plain `map` says invalid.

## Known leftovers
- small brick patch near the infirmary ceiling (top of a wall)
- 10 decorative `point_spotlight` beams missing
- pool door (`pool_door`) opens down into the floor; the map still has dmg 100 + forceclosed from the original, but the script cancels its damage and moves players out (user asked for this, 2026-12-24)
- ideas offered, not built: goalkeeper with E, match mode to 5 goals, penalties, custom loading screen
- packing the map for friends is still to do

## Backups (on PC felipe)
- `C:\Users\joaoc\Downloads\jail_port\addon_backup`: the addon right after the import (about 415 MB)
- the addon's `_backup_import`: originals of changed models, materials and screens

# Lighting, reflections, builds, publishing

## Fix these before the first lighting build
1. **Exposure.** The importer wrote `post_processing_volume` with `maxexposure` 3: dark rooms get brightened three times and everything seen through a doorway is pure white. Set `minexposure` 0.7 and `maxexposure` about **1.1** first, then tune lamps. With a high limit, changing lamps hardly shows. **[confirmed]**
2. **Lamp strength.** Imported `light_omni2` had unusable brightness. With exposure at 1.1, start with **lumens = 14 x the old `_light` brightness**. Jail cells ended at about 10 x and 400 to 520 lumens. (Estimate tuned by eye on one map.)
3. **Lamps near walls** burn white circles. Keep `lumens / distance^2` below about 0.25: `python tools/light_report.py`. Move the light away from the wall or lower it.
4. **Map-wide probe volume.** The importer placed `env_combined_light_probe_volume` (level -2) with world coordinates in boxes that are **relative to the origin**, so half the map had no light data. Symptoms: black knife, sunlight and player shadows on indoor doors. Subtract the origin from `box_mins` / `box_maxs`.
5. **One volume per room** (`add_probe_volume`, voxel 24 small rooms, 48 large, `indoor_outdoor_level` 1, yards 0). The position is also the reflection camera: keep it in open air. Boxes may reach a few units into the walls so doors are included.

## Lights that switch in game
`light_barn` with `directlight` 3 (dynamic), `castshadows` 0, `bouncelight` 0, `clientSideEntity` 0, `enabled` 0, then inputs `Enable` / `Disable`. The disco drives 42 of them this way. **[confirmed]**

## Build presets (F9)
| Situation | Settings |
|---|---|
| testing logic | **Only Entities** if just entities changed. Keeps baked light and reflections |
| testing light | Generate Lightmaps, Quality Standard, Resolution 2048, Noise Removal, **Build cubemaps on load**, visibility off |
| final | **Final** preset + vis + nav + cubemaps, resolution 2048 or more |

- Fast quality at 1024 leaves **black smudges** on dark walls. That is noise, not a map error.
- **Black knife indoors = reflections were not baked.** Check: `python tools/vpk.py ls MAP.vpk cubemap` must list `env_cubemap_array`. Fix: "Build cubemaps on load", or `buildcubemaps` in the console.
- GPU baking needs ray tracing support (the RTX 3060 works).

### Build from the command line (works, 2026-12-24)
Hammer's window can tick **Build vis** and **Build nav** again when Build is clicked, and vis takes very long on Arcade (stuck after "Outside detection"). Claude can build without them. Arcade: 2m39s, 1348 compiled, 0 failed. Same command as Hammer's, minus `-vis -nav`:
```
resourcecompiler.exe -threads 5 -fshallow -maxtextureres 256 -quiet -unbufferedio -i "CS2/content/csgo_addons/ADDON/maps/MAP.vmap" -noassert -world -skipauxfiles -nolightmaps -phys -retail -nop4 -outroot "C:\Joao\arcade_import\build\game"
```
- Then copy `MAP.vpk` from the outroot to `game/csgo_addons/ADDON/maps`. The map must not be loaded in the game during the copy.
- No light, no vis, no nav, no cubemaps: only for testing logic.
- **Light bake from the command line works (2026-12-24):** replace `-nolightmaps` with `-bakelighting -lightmapMaxResolution N -lightmapVRadQuality 0|1|2`. Arcade on the RTX 4050 laptop: 512 / quality 0 = 2.5 minutes, 4096 / quality 2 = 40 minutes. Close CS2 first. Script: `C:\Joao\arcade_import\bake.sh FOLDER RESOLUTION QUALITY`.
- **Measure before the slow bake:** the raw light is left in `game/csgo_addons/ADDON/_vrad3/*.exr`. `python work/arcade/helpers/bake_report.py FOLDER` prints the brightness per light volume. Arcade: middle room 0.57, a few tunnels under 0.1, brightest 2.3.
- **Vis stuck after "Outside detection" = watch the memory in Task Manager.** On Arcade it was not slow, it needed 37 GB. Test vis alone, without light, and with a memory limit (`work/arcade/helpers/vis_test.py`). `visibility_hint` with a fine type (10, 2) on a big box makes it worse. What solved it: a simple `visblocker` shell instead of the detailed walls, and `BaseVoxelSize 32` in an own copy of gameinfo.gi (`-game`). Details: `projects/arcade/NOTES.md`.
- Not tried: `-entities -gridnav`.
- **Nav = bots.** Without a navigation mesh no bot can join, and the game does not say why. `-nav` alone is not enough: the log then says `NAVGEN: Skipped... no walkable seeds present`. Put at least one `point_nav_walkable` on the floor of every separate area (spawns, main rooms).

### Small test maps: `BUILD_MAP.bat` (works, PC felipe, 2026-12-24)
`templates\BUILD_MAP.bat ADDON MAP [good|fine|nolight]`. `fine` = 4096 and quality 1, for shadows without stairs (Undertale 5.5 minutes, `good` 2m40s). `good` = 2048 and quality 1, for fewer black smudges. Tested on `jail_ramp_test` (2026-12-24): 9 s without lighting, 18 s with fast lighting. It leaves out visibility, nav and cubemaps. Not tried yet on a full map, and "Only Entities" was not tried either.
A map that is loaded in the game is locked: build it under a new name or close the map. Other flags seen inside `hammer.dll`: `-vis -nav -gridnav`, `-lightmapVRadQuality 0|1|2`.
A map script is **not** inside the map .vpk: it compiles to its own file `maps/scripts/NAME.vjs_c`.

## Screenshots
`sv_cheats 1; cl_drawhud 0; r_drawviewmodel 0`. The console still opens with the HUD hidden.

## Publishing (own maps, or with the author's permission)
1. Final build. Delete old `.vpk` files in `game\csgo_addons\ADDON\maps`, or the wrong one may be uploaded.
2. Asset Browser > Tools > **Counter-Strike 2 Workshop Manager** > **New Submission**.
3. Choose the addon, title, description, 16:9 preview image, game mode **Custom** for Jailbreak.
4. Upload as **Hidden**, subscribe, test that copy, then make it Public. Updates: open the same item again.

Without the Workshop, friends need the compiled addon files on their own PC. This was planned but **not tried yet**.

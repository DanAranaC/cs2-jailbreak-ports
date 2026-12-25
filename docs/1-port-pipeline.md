# Port pipeline with Valve's importer (CS:GO .bsp to CS2)

**Choose the way first.** There are two:
- **By hand** (`6-hand-conversion.md`): a program writes the CS2 map from the .bsp, the original logic runs in the script. Used for Undertale. **João prefers it**, start here for maps made of brushes and entity logic.
- **With the importer** (this page): used for Electric Revamp and Arcade. Better for maps with terrain (displacements) or many animated models, and when he wants to edit the map in Hammer.

Steps 0, 6 and 7 are the same for both. For surf read `7-surf-and-movement.md`, for games `8-minigames.md`.

Worked end to end for `ba_jail_electric_revamp_f3` on 2026-12-23/24. Times are from João's PC (RTX 3060).

## 0. Before starting
- [ ] Find the author and license. Private play with friends and publishing are different questions.
- [ ] `python tools/bsp_info.py MAP.bsp work/MAP`. Version 21 = CS:GO. CS 1.6 maps are GoldSrc and need another route: this pipeline does not cover them.
- [ ] Read `entities.txt` and write down **every minigame and its logic** before touching anything: buttons, timers, `logic_case`, templates, triggers, `game_player_equip`, `point_servercommand`, ambient sounds. This list becomes the test plan.
- [ ] Ask João what he remembers: which minigames matter, and what felt bad in existing ports.

## 1. Tools
CS2 Workshop Tools (Steam DLC), the `csgo_legacy` beta of CS2 (needed only for the import: the importer reads the old `csgo` folder), BSPSource, Source 2 Viewer. After the import, set the beta back to None.

## 2. Decompile
BSPSource 1.4.8 to `.vmf`, and extract the packed files. Two repairs were needed before the importer accepted the `.vmf`:
- it must start with `versioninfo` and `viewsettings` blocks (import 1 failed without them)
- the importer expected a `<map>_prefab_refs.txt` file (import 2 failed without it, copying the refs file fixed it)

Layout used:
```
SOURCE\maps\MAP.vmf
CS2\csgo\materials, CS2\csgo\models      the map's own packed files (copied without overwriting anything)
```

## 3. Import
1. In Workshop Tools create a new addon, then close CS2 and the tools.
2. `templates\RUN_IMPORT.bat ADDON MAP SOURCE_FOLDER`, press ENTER at the warning. About 5 minutes.
   If it says `import_map_community.exe` is not recognized (exit code 9009): the terminal had `NoDefaultCurrentDirectoryInExePath=1` (the Claude app sets it). `RUN_IMPORT.bat` clears it since 2026-12-24.
   - If it stops at a missing `<map>_prefab_refs.txt`: copy `<map>_refs.txt` to that name, move the new `<map>.vmap` and `prefabs` out of the addon, run it again (only while the addon is unedited).
3. Confirm **vpk.signatures was restored** in `CS2\game\bin\win64`.
4. Copy the whole addon content folder somewhere safe **now**. This is the clean import to go back to.

Result: `maps\MAP.vmap` (text) that references prefabs in `maps\prefabs\MAP\`: gameplay, environment_prefab, lighting_prefab, cubemaps_prefab, audio_prefab, nav_prefab (binary, editable with `tools/vmap.py`).

## 4. Compare
`python tools/compare.py MAP.vmf PREFAB_FOLDER`. What the importer drops or breaks for certain is in `2-problems-and-fixes.md`. Go through that list **before the first build**: most of it can be fixed in one pass.

## 5. First build
F9 in Hammer. The first full build took 12 min, 10 of them visibility. While testing, keep **visibility off**.
Check the log for failed models. Skinned props often need repairs (see the model section of `2-problems-and-fixes.md`).

## 6. Rounds of testing
Order that worked:
1. gameplay: cells, doors, buttons, teleports, armory, minigames
2. solid props, props turned the wrong way, missing models
3. sounds
4. lighting and reflections
5. extras and new ideas

`mat_fullbright 1` helps while there is no lighting, but it hides every light: use `mat_fullbright 0` when testing lamps.

## 7. Finish
Final build (`5-lighting-and-builds.md`), walk the whole map looking for walls that disappear (visibility errors), test with several real players, then pack or publish.

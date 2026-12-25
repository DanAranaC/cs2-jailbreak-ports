# Map scripts (cs_script)

A `point_script` entity named `jail_script` with `cs_script` = `maps/scripts/NAME.vjs`. Source is `content/.../maps/scripts/NAME.js`. Start from `templates/map_script.template.js`. The finished example is `projects/electric_revamp/jail_electric.js`.

Two styles: write each game new (Electric Revamp, Arcade), or run the original entity logic as data (Undertale, `6-hand-conversion.md`). How each game was made: `8-minigames.md`.

**Why a script:** most Jailbreak logic in CS:GO maps leans on entities CS2 no longer has. One tested script was more reliable than rebuilding entity chains.

## Button or trigger to script
Output `OnPressed` / `OnStartTouch` > target `jail_script` > input `RunScriptInput` > parameter `give_ak47`. In the script: `Instance.OnScriptInput("give_ak47", ({ activator }) => ...)`.

## Rules learned
- `SetNextThink` must be the **first line** of the loop, and events (`OnActivate`, `OnRoundStart`, `OnPlayerReset`, `OnPlayerJump`, `OnKnifeAttack`) call `wake()` too. Once, the loop did not start and E, trampoline and goal reset were all dead until the next round.
- Wrap each feature in `safely(...)`. Do the important thing first (reset the ball), extras after (sound, text).
- Use **one handler per event**. The docs do not say whether a second registration replaces the first.
- On `OnPlayerReset`, do the work inside `QueueAfterThinks`.
- Entities created by the script disappear on a round restart: check `IsValid()` and create them again.
- `Teleport({ velocity })` for launches and shots. `Move({ velocity })` for small corrections every tick (ball curve): it keeps the client's smoothing.
- Saving the file reloads the script in the open map, and global variables survive that reload.
- Stop music in `OnBeginRoundRestart`, before the round removes its entities.

## Numbers that felt right (João tested)
| Thing | Value |
|---|---|
| Trampoline launch speed | 955 (1000 was "a tiny bit" too much, 936 too little) |
| E on the ball: height / wait | 400 / 0.28 s |
| Shot, long ball, header | 950 / 560 + 520 up / 700 |
| Weapon pickup wait per player and weapon | 5 s, and the old weapon of that slot is deleted |
| Round / freeze time | 10 min / 0 s |
| Bed healing | 25 health every 0.5 s |

## Sounds
- `soundevents/soundevents_addon.vsndevts`, type `csgo_mega`. Copy the base events from `templates/soundevents_addon.example.vsndevts`.
- Files that ship with CS2: `python tools/vpk.py ls "CS2\game\csgo\pak01_dir.vpk" sounds/doors`. Refer to them as `sounds/doors/x.vsnd` (without `_c`).
- Own files: put `mp3` in `content/.../sounds/FOLDER`, convert, then use a `point_soundevent` with inputs `StartSound` / `StopSound`.
- Level songs to about -14 LUFS with ffmpeg first. Downloads differed by 11 LU.

## Testing without the game
`node sim/run.mjs` runs a simulated match against a small stand-in for the engine. For a new map copy `sim/electric_revamp.test.mjs`. It finds logic errors, not feel.

## Own screens and menus: `custom_hud_layout`
Example by Valve: addon `cs_script_demo` (`welcome.xml`, `welcome.css`, `setup.js`). Ours: `projects/undertale/paint_ui.py` and the paint part of `undertale.js` (menu and drawing work in the game, Draw and guess not reported yet).
- Files: `panorama/layout/custom_game/NAME.xml` and `panorama/styles/custom_game/NAME.css`. The entity points to `panorama/layout/custom_game/NAME.vxml`. Compile both with `resourcecompiler -i`.
- Only Panel, Label, Image and Button. Text: `text="{s:NAME}"` + `SetDialogVariableStringForPlayer`. Show and hide with a css class. `SetInputCaptureEnabled(slot, true)` gives the player a cursor and stops walking, `OnCustomHudClicked` gives the id of the button. The script never learns the mouse position.

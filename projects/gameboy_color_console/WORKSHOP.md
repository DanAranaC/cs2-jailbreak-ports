# Game Boy Color console on the Workshop

Not uploaded yet. Written on 2026-12-28. The steps in the Workshop Manager come from `docs/5-lighting-and-builds.md` (done on Windows). **Uploading from Linux with Proton was never tried here.**

## Before the upload
1. **Only the version made with `--publish` may be uploaded.** Inside are SEED DRIFT, in color and the old one, and the games in `roms/publish/`, never the others in `roms/`. No speed test in the chat. Your own homebrew:
   ```
   mkdir -p projects/gameboy_color_console/roms/publish
   cp MYGAME.gbc projects/gameboy_color_console/roms/publish/
   bash projects/gameboy_color_console/build.sh nolight --publish
   ```
   The name of the file becomes the name in the map. The output lists every cartridge and says `FOR THE WORKSHOP: 3 cartridges` (or how many there are).
   **Put in only games you made yourself, or whose author allows it.** That includes their music, pictures and names: no hacks or copies of commercial games. Players can take the ROM out of the map.
   Later builds without `--publish` put your own games back in: build again before every upload or update.
2. Close CS2 for the build, then load the map: `map_workshop gameboy_color_console gameboy_color_console`. The screen CARTRIDGES must list exactly the two SEED DRIFT and your games from `roms/publish/`. Play all of them, press OLD GAMES until it says GREY.
3. Ask João Victor. The tools that build the room are his, from his private project without a license. Ask if he agrees, and under which name he wants to be credited.

## Upload
1. Start CS2 with the Workshop Tools and the addon `gameboy_color_console`, as you do for playing.
2. Asset Browser > Tools > **Counter-Strike 2 Workshop Manager** > **New Submission**.
3. Choose the addon `gameboy_color_console`. The whole compiled addon folder is packed, so nothing else may lie in it.
4. Title and description from below, the picture `workshop_picture.jpg` (16:9), game mode **Custom**.
5. Visibility **Hidden**, then submit. Accept the Steam Workshop agreement if Steam asks: until then others can not see it.
6. Open the page in Steam. Compare the description with the one below: Valve says that long ones can get cut after an update. Paste it there again if needed.
7. Subscribe, start CS2 normally (without `-tools -insecure`), and play that copy from Play > Workshop Maps. Check the list of cartridges again.
8. Set it to **Public** on the Workshop page.

Updates: build with `--publish`, open the same item in the Workshop Manager, submit again.

If the Workshop Manager does not work with Proton: copy the two folders `content/csgo_addons/gameboy_color_console` and `game/csgo_addons/gameboy_color_console` to a Windows PC with the Workshop Tools and upload there with the same Steam account.

## Picture
`python projects/gameboy_color_console/make_preview.py workshop_picture.jpg` draws it: our own game, worked out as the pieces of the screen show it. It is not a photo from CS2. Add real screenshots of the map on the Workshop page, with SEED DRIFT or your own games on the screen, not with games of others.

## Title
Playable GBC Emulator (Game Boy Color in CS2)

## Description
```
A room with a giant handheld console that really works. The emulator runs inside the map script, and the screen is made of thousands of small models.

[h2]How to play[/h2]
[list]
[*]Walk to the table, look at the green button and press E. Press E again to leave.
[*]D-pad: W A S D
[*]A: right mouse button or Space
[*]B: left mouse button
[*]Start: F
[*]Select: Tab
[*]One player at a time. Everybody else can watch the big screen.
[/list]
These are the default keys of CS2. The map follows your own key settings.

[h2]Games[/h2]
The map comes with SEED DRIFT, a small game made for this project, in color and in a version for the first Game Boy. Hold A to rise, collect the drops and keep away from the thistles. Change the cartridge at the screen on the right wall.

Also inside, homebrew by Daniel:
[list]
[*]NAME OF THE GAME: one line about it
[/list]

No commercial games are included, and games can not be added to this Workshop version. Please do not ask for ROMs.

[h2]Low FPS?[/h2]
[list]
[*]PICTURES changes how many pictures per second the screen shows. Try "60, SCROLLING 30" or 30.
[*]OLD GAMES in GREY or GREEN is much lighter than COLORFUL, but it only works for games of the first Game Boy.
[/list]

[h2]Good to know[/h2]
There is no sound from the games: a map script can not make any. 

[h2]Credits[/h2]
[list]
[*]Map idea and testing: Daniel
[*]Emulator, screen, map and SEED DRIFT: written for this project with Claude, an AI by Anthropic. No code from another emulator was used.
[*]Tools that build the room: João Victor
[*]Map template and menu sound: Valve
[/list]
Used only for testing, nothing of them is in the map:
[list]
[*]Test programs by Shay Green (blargg), [url=https://github.com/retrio/gb-test-roms]collected by retrio[/url]
[*][url=https://github.com/mattcurrie/cgb-acid2]cgb-acid2[/url] and [url=https://github.com/mattcurrie/dmg-acid2]dmg-acid2[/url] by Matt Currie
[*][url=https://github.com/Baekalfen/PyBoy]PyBoy[/url] by Mads Ynddal and contributors, to compare pictures
[/list]

This is a free fan project. It is not made, supported or approved by Nintendo or Valve. Game Boy and Game Boy Color are trademarks of Nintendo.
```

# Your own games

Put `.gbc` or `.gb` files here, then run `bash projects/gameboy_color_console/build.sh script` from the project folder. They appear on the screen "CARTRIDGES" in the map.

- Git ignores this folder. No game is part of this project, only our own SEED DRIFT (`cartridge/seed_drift.mjs`).
- Use only games you may use: free homebrew, or a copy of a cartridge you own where your law allows it.
- **The games are written into the script of the map.** Whoever gets the map gets the games. Do not upload a map with games that are not yours: build it with `--publish` (`WORKSHOP.md`).
- **Games for the Workshop go into the folder `roms/publish/`** (make it yourself): only games you made, or whose author allows it. `--publish` takes only these, a normal build takes both folders.
- Games of the first Game Boy run too, with colors from the button OLD GAMES. Cartridges with special chips (camera, HuC, MBC6, MBC7) do not work. The screen in the map says so.

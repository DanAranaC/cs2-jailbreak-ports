#!/bin/bash
# Puts a finished full build into the addon (CS2 closed), together with the current script.   bash projects/arcade/install.sh FOLDER
cd "$(dirname "$0")/../.." || exit 1; CS="/c/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; V=/c/Joao/arcade_import/$1/game/csgo_addons/jail_arcade/maps/jb_arcade_b6.vpk; D="$CS/game/csgo_addons/jail_arcade/maps/jb_arcade_b6.vpk"; S="$CS/content/csgo_addons/jail_arcade/maps/scripts/jail_arcade.js"
[ -s "$V" ] || { echo "no build in $1"; exit 1; }; python tools/vpk.py ls "$(cygpath -w "$V")" lightmap | grep -q . || { echo "$1 has no light: test build, not installed"; exit 1; }
powershell -NoProfile -ExecutionPolicy Bypass -File tools/map_locked.ps1 | grep -q "map file is free" || { echo "the map is in use: close CS2"; exit 1; }
cp "$V" "$D" && cmp "$V" "$D" && cp projects/arcade/jail_arcade.js "$S" && "$CS/game/bin/win64/resourcecompiler.exe" -nop4 -f -i "$(cygpath -w "$S")" </dev/null 2>&1 | grep -aE "compiled," && echo "installed $1"

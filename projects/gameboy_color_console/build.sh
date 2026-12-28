#!/bin/bash
# The Game Boy Color room: generate, simulate, compile, check. Windows (Git Bash) and Linux (Proton, see NOTES.md). CS2 may be open, but not with this map.
#   bash projects/gameboy_color_console/build.sh [good|fast|nolight|script] [--roms FOLDER] [--publish]
# nolight = lamps without baking, for graphics cards without ray tracing (GTX). script = only the cartridges and the code: no map build, also while the map runs with Workshop Tools.
# --publish = for the Workshop: our own cartridges and the games in roms/publish, not the others in roms (WORKSHOP.md).
# CS2 in another place: export CS2_PATH="D:/Steam/steamapps/common/Counter-Strike Global Offensive"
set -o pipefail; cd "$(dirname "$0")/../.."; H=projects/gameboy_color_console; A=gameboy_color_console; L=$(mktemp -d); touch "$L/start"; MODE=good; case "$1" in good|fast|nolight|script) MODE=$1; shift;; --*|"") ;; *) echo "good, fast, nolight or script?"; exit 1;; esac
LINUX=; [ "$(uname -s)" = Linux ] && LINUX=1; PY=$(command -v python3 || command -v python); [ -n "$LINUX" ] || PY=python
if [ -n "$LINUX" ]; then
  source tools/cs2_linux.sh; check_cs2 || exit 1; CS2_PATH=$(find_cs2); "$PY" -c "import numpy, PIL" 2>/dev/null || { echo "Python needs numpy and Pillow"; exit 1; }
  compiler() { windows_run "$CS2_PATH/game/bin/win64/resourcecompiler.exe" "$@"; }
else
  CS2_PATH="${CS2_PATH:-C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive}"; [ -x "$CS2_PATH/game/bin/win64/resourcecompiler.exe" ] || { echo "CS2 with Workshop Tools not found in $CS2_PATH"; exit 1; }
  winpath() { echo "$1"; }; no_noise() { cat; }; compiler() { "$CS2_PATH/game/bin/win64/resourcecompiler.exe" "$@"; }
fi
export CS2_PATH; U="$CS2_PATH"; C="$U/content/csgo_addons/$A"; O="$U/game/csgo_addons/$A"; V="$O/maps/$A.vpk"
# why it stopped, without the chatter of Proton. $1 = what, $2 = file with the output, $3 = exit code
failed() { echo "== $1 FAILED, exit code $3"; no_noise < "$2" | grep -aiE "error|fail" | head; echo "-- the last lines:"; no_noise < "$2" | tail -15; echo "-- whole output: $2"; }
run() {          # also looks for the result: a program that stops early can still say that all went well
  local code n; compiler -nop4 -i "$(winpath "$C/$1")" > "$L/$2" 2>&1 < /dev/null; code=$?; n=$(missing "$1"); [ $code = 0 ] && [ "$n" = 0 ] && return 0
  failed "$1 ($n files were not made)" "$L/$2" $code; return 1; }
missing() { local f o n=0; while IFS= read -r f; do o="$O/${f#"$C/"}"; case $o in *.js|*.css|*.xml) o="${o%.*}.v${o##*.}_c";; *) o="${o}_c";; esac; [ -f "$o" ] || n=$((n+1)); done < <(compgen -G "${C// /\\ }/$1"); echo $n; }
simulate() { node $H/tests/console.sim.mjs "$C/maps/scripts/$A.js" > $L/sim 2>&1 || { cat $L/sim; return 1; }; echo "simulator: $(tail -1 $L/sim)"; }
if [ "$MODE" = script ]; then "$PY" $H/build_gameboy_color_console.py --script "$@" || exit 1; simulate || exit 1; run "maps/scripts/$A.js" script || exit 1; echo "script ready. In the running map it starts by itself, otherwise: map_workshop $A $A"; exit 0; fi
if [ -n "$LINUX" ]; then command -v fuser > /dev/null && [ -f "$V" ] && fuser -s "$V" 2>/dev/null && { echo "THE MAP IS OPEN IN CS2, not built"; exit 1; }
else [ -f "$V" ] && ! mv "$V" "$V.try" 2>/dev/null && { echo "THE MAP IS OPEN IN CS2, not built"; exit 1; }; [ -f "$V.try" ] && mv "$V.try" "$V"; fi
LIVE=; [ "$MODE" = nolight ] && LIVE=--live; "$PY" $H/build_gameboy_color_console.py "$@" $LIVE || exit 1; simulate || exit 1
if [ -n "$LINUX" ]; then          # one small file first: which way of starting Proton works here?
  RUN_WAY=; one="$C/materials/gameboy_color_console/p0.vmat"; made="$O/materials/gameboy_color_console/p0.vmat_c"; for w in $(run_ways); do RUN_WAY=$w; rm -f "$made"; compiler -nop4 -f -i "$(winpath "$one")" > "$L/try_$w" 2>&1; ok=$?; [ $ok = 0 ] && [ -f "$made" ] && break; failed "first try, way $w" "$L/try_$w" $ok; RUN_WAY=; done
  [ -n "$RUN_WAY" ] || { echo "THE COMPILER DOES NOT RUN HERE"; run_ways | grep -q runtime || echo "The container for Proton is missing. In Steam: Library, Tools, install Steam Linux Runtime 3.0 (sniper)"; exit 1; }; echo "the compiler runs (way: $RUN_WAY)"
fi
echo "materials and models (some minutes the first time)"; bad=0
if [ -n "$LINUX" ]; then for f in "materials/gameboy_color_console/*.vmat" "materials/sky_games/*.vmat" "soundevents/*.vsndevts" "postprocess/*.vpost"; do run "$f" files || { bad=1; break; }; done          # one after the other: they share one Windows folder
else run "materials/gameboy_color_console/*.vmat" m1 & P1=$!; run "materials/sky_games/*.vmat" m2 & P2=$!; run "soundevents/*.vsndevts" m3 & P3=$!; run "postprocess/*.vpost" m4 & P4=$!; for p in $P1 $P2 $P3 $P4; do wait $p || bad=1; done; fi
[ $bad = 0 ] || exit 1; run "models/gameboy_color_console/*.vmdl" models || exit 1        # after the materials: a model compiles its materials too
echo "map and light"
if [ -n "$LINUX" ]; then          # the same as templates/BUILD_MAP.bat
  run "maps/scripts/$A.js" script || exit 1; map() { rm -f "$V"; compiler -threads "$(nproc)" -fshallow -maxtextureres 256 -nop4 -world -entities -phys "$@" -i "$(winpath "$C/maps/$A.vmap")" > "$L/build" 2>&1 < /dev/null; ok=$?; [ $ok = 0 ] && [ ! -f "$V" ] && ok="0, but no map"; [ "$ok" = 0 ]; }
  LIGHT=(-bakelighting -lightmapMaxResolution 1024 -lightmapVRadQuality 0); [ "$MODE" = good ] && LIGHT=(-bakelighting -lightmapMaxResolution 2048 -lightmapVRadQuality 1); [ "$MODE" = nolight ] && LIGHT=(-nolightmaps)
  if ! map "${LIGHT[@]}"; then failed "map" "$L/build" "$ok"; [ "$MODE" = nolight ] && exit 1; cp "$L/build" "$L/build_light"; echo "trying it without light (baking light needs a graphics card with ray tracing)"; "$PY" $H/build_gameboy_color_console.py "$@" --live > "$L/live" || { cat "$L/live"; exit 1; }; map -nolightmaps || { failed "map without light" "$L/build" "$ok"; exit 1; }; echo "THE MAP HAS NO BAKED LIGHT, only simple lamps. The screen and all texts shine by themselves"; fi
else cmd //c "templates\\BUILD_MAP.bat $A $A $MODE" < /dev/null > $L/build 2>&1 || { failed "map" "$L/build" $?; exit 1; }; fi
no_noise < $L/build | grep -aiE "warning|error" | sort | uniq -c | sort -rn | head -12; grep -qE "Failed to create physics|ExtrudeReplaceHull failed" $L/build && { echo "SHAPES WITHOUT COLLISION, do not play this"; exit 1; }
R=0; "$PY" tools/vmap.py check "$C/maps/$A.vmap" || R=1; "$PY" tools/check_files.py $A $A || R=1; ls -la "$V" || R=1; [ $R = 0 ] && echo "BUILD OK. In the console of CS2: map_workshop $A $A" || echo "NOT COMPLETE, see above. The whole output: $L"; exit $R

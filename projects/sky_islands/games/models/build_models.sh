#!/bin/bash
# All own models: materials, Blender, checks, compile, contact sheet.   bash projects/sky_islands/games/models/build_models.sh [NAME or GROUP ...]
# Works while CS2 runs with ANOTHER addon. Needs Blender 5 (own headless one, a Blender window that is open does not matter).
set -o pipefail; cd "$(dirname "$0")" || exit 1; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=jail_sky_games; C="$U/content/csgo_addons/$A"; RC="$U/game/bin/win64/resourcecompiler.exe"
B="${BLENDER:-$(ls -d /c/Program\ Files/Blender\ Foundation/Blender\ 5*/blender.exe 2>/dev/null | sort -V | tail -1)}"; [ -x "$B" ] || { echo "Blender 5 not found: winget install BlenderFoundation.Blender, or set BLENDER"; exit 1; }
[ -n "$DRAFT" ] && C="$(cygpath -m "$TEMP")/sky_models_draft"        # DRAFT=1: only shapes, checks and pictures, nothing in CS2 is touched
P="${PREVIEW:-$(cygpath -m "$TEMP")/sky_models}"; mkdir -p "$P"; L=$(mktemp -d)
python materials.py "$C" || exit 1
"$B" -b --factory-startup --python-exit-code 7 -P make.py -- "$C" "$P" "$@" > "$L/blender" 2>&1; R=$?; grep -E "^MODELS|^PROBLEM" "$L/blender"; [ $R = 0 ] || { grep -vE "OBJ export|^Saved|Time:" "$L/blender" | tail -25; exit 1; }
python sheet.py "$P" "$P/sheet.jpg" || exit 1; [ -n "$DRAFT" ] && exit 0
"$RC" -nop4 -i "$C/materials/sky_models/*.vmat" > "$L/mat" 2>&1 && "$RC" -nop4 -i "$C/models/sky/*.vmdl" > "$L/mdl" 2>&1; R=$?; grep -hE "compiled,|rror:|ERROR|not closed|egenerate|ailed to" "$L/mat" "$L/mdl" 2>/dev/null; [ $R = 0 ] || exit 1
python check_models.py "$U" "$P/models.json"

#!/bin/bash
# Makes, compiles and checks test map 1 (PC felipe, CS2 closed):   bash projects/sky_islands/tests/sky_test1/build.sh [good|fast|nolight]
set -o pipefail; cd "$(dirname "$0")/../../../.."; T=projects/sky_islands/tests/sky_test1; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=jail_sky_islands; L=$(mktemp -d)
tasklist | grep -qi cs2.exe && { echo "CS2 IS OPEN, not built"; exit 1; }
python $T/build_sky_test1.py || exit 1; node $T/sky_test1.sim.mjs > $L/sim || { cat $L/sim; exit 1; }; echo "simulator: $(grep -c '^ok' $L/sim) ok"
for f in "materials/sky_test/*.vmat" "materials/skybox/*.vmat" "sounds/sky_test/*.wav" "soundevents/*.vsndevts" "postprocess/*.vpost"; do "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$U/content/csgo_addons/$A/$f" 2>&1 | grep -iE "compiled,|error"; done
s=$SECONDS; cmd //c "templates\\BUILD_MAP.bat $A sky_test1 ${1:-good}" < /dev/null > $L/build 2>&1 || { grep -iE "error|fail" $L/build | head; tail -15 $L/build; exit 1; }; echo "build seconds $((SECONDS-s))"; grep -E "BUILD OK|compiled,|failed" $L/build | tail -4; grep -iE "warning|error" $L/build | sort | uniq -c | sort -rn | head -12
grep -qE "Failed to create physics|ExtrudeReplaceHull failed" $L/build && { grep -B2 -A2 -E "Failed to create physics|ExtrudeReplaceHull failed" $L/build; echo "SHAPES WITHOUT COLLISION, do not play this"; exit 1; }
python tools/vmap.py check "$U/content/csgo_addons/$A/maps/sky_test1.vmap" && python tools/check_files.py $A sky_test1; R=$?; [ "$1" = nolight ] || python -I tools/check_light.py $A | tail -4 || R=1; ls -la "$U/game/csgo_addons/$A/maps/"*.vpk; exit $R

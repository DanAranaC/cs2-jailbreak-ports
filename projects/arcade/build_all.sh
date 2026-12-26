#!/bin/bash
# Makes the prefabs, builds and checks the whole of Arcade (PC joao-victor, CS2 and Hammer closed). Nothing is installed: the map you play stays as it is until install.sh.
#   bash projects/arcade/build_all.sh FOLDER quick|light|full       quick = no light, about 6 minutes; full = light, vis and a new nav, about 75 minutes. Results in C:\Joao\arcade_import\FOLDER
#   full = the final build, light 2048. FINE=1 before it: light 4096. The graphics card hung in that one (light11, block 13 of 16, 25 December)
#   light = light without vis and nav, for play tests (João: vis and nav only in the final build)
#   KEEP=1 before it: do not make the prefabs again (needed after a change by hand in Hammer)
cd "$(dirname "$0")/../.." || exit 1; F=$1; MODE=${2:-quick}; [ -n "$F" ] || { sed -n 2,4p "$0"; exit 1; }; export PYTHONIOENCODING=utf-8
B=/c/Joao/arcade_import/$F; R=$B/checks; mkdir -p "$R"; T=projects/arcade/tests; BSP=work/arcade/bsp/jb_arcade_b6.bsp; bad=0
PF="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_arcade/maps/prefabs/jb_arcade_b6"
closed() { powershell -NoProfile -ExecutionPolicy Bypass -File tools/cs2_windows.ps1 | grep -q "not running" || { echo "CS2 or Hammer is open: close it first"; exit 1; }; }
run() { local n=$1; shift; "$@" > "$R/$n.txt" 2>&1; echo $? > "$R/$n.exit"; }                       # one check, output and exit code in FOLDER/checks
show() { for n in "$@"; do if [ "$(cat "$R/$n.exit")" = 0 ]; then echo "ok    $n: $(grep -v '^$' "$R/$n.txt" | tail -1 | cut -c1-160)"; else bad=1; echo "FAIL  $n"; grep -v '^ok' "$R/$n.txt" | tail -12 | cut -c1-260; fi; done; }
engine() { bash $T/engine_test.sh "$1" "$2" > "$R/$3.txt" 2>&1; grep -q "ETEST done" "$R/$3.txt" && ! grep -qE "ETEST (FAIL|STOP|ERR)|TypeError|ReferenceError" "$R/$3.txt"; echo $? > "$R/$3.exit"; }
closed; [ -n "$KEEP" ] || bash projects/arcade/build_prefabs.sh > "$R/prefabs.txt" 2>&1 || { echo "PREFABS FAILED"; tail -8 "$R/prefabs.txt"; exit 1; }
sims() { bash sim/all.sh > "$R/sims_all.txt" 2>&1; cat "$R/sims_all.txt"; [ "$(grep -c 'exit 0,' "$R/sims_all.txt")" = 6 ]; }
prefabs_ok() { local r=0; for p in gameplay environment_prefab cubemaps_prefab lighting_prefab audio_prefab; do python tools/vmap.py check "$PF/jb_arcade_b6_$p.vmap" || r=1; done; return $r; }
run sims sims & run vmap prefabs_ok & run files python tools/check_files.py jail_arcade jb_arcade_b6 sprites/arcade_blob_ sprites/undertale_dot & wait; show sims vmap files
[ $bad = 0 ] || exit 1
if [ "$MODE" != quick ]; then [ "$MODE" = light ] && export NOVIS=1; M=/game/csgo_addons/jail_arcade/maps/jb_arcade_b6.vpk; I="/c/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive$M"
    if [ -n "$FINE" ]; then NAV=1 bash projects/arcade/bake_vis.sh "$F" 4096 2 8 > "$R/build.txt" 2>&1; elif [ "$MODE" = full ]; then NAV=1 bash projects/arcade/bake_vis.sh "$F" 2048 1 8 > "$R/build.txt" 2>&1; else bash projects/arcade/bake_vis.sh "$F" 2048 1 8 > "$R/build.txt" 2>&1; python tools/vpk.py add "$(cygpath -w "$B$M")" "$I" .nav; fi; python projects/arcade/paint_arcade.py "$F" > "$R/paint.txt" 2>&1 || { echo "PAINTING THE LIGHT FAILED"; tail -5 "$R/paint.txt"; exit 1; }; bash $T/use_map.sh "$F"; else bash projects/arcade/quick_build.sh "$F" > "$R/build.txt" 2>&1; tail -1 "$R/build.txt"; fi
grep -aqE "OK: [0-9]+ compiled, 0 failed" "$B/log.txt" || { echo "BUILD FAILED"; tail -5 "$B/log.txt"; exit 1; }
python projects/arcade/surf.py test > /dev/null && python $T/engine_games.py > /dev/null || exit 1                    # the engine tests run one after the other: they share a server
engine $T/engine_games_now.js 110 games; engine $T/engine_surf_now.js 85 surf; engine $T/engine_secrets.js 75 secrets; engine $T/engine_path.js 45 path; engine $T/engine_jumps.js 50 jumps; show games surf secrets path jumps
if [ "$MODE" != quick ]; then
    run light python tools/check_light.py jail_arcade & run circles python projects/arcade/light_compare.py painted & [ "$MODE" = light ] || run vis node tools/vis_check.mjs $BSP "$B/game/csgo_addons/jail_arcade/maps/jb_arcade_b6.vpk" & wait
    show light circles; [ "$MODE" = light ] || show vis
fi
[ $bad = 0 ] && echo "ALL CHECKS PASSED: $F" || { echo "SOMETHING FAILED, see $R"; exit 1; }

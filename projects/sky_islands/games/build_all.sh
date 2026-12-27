#!/bin/bash
# All test maps of the games on a PC that only has the repo: checks what is needed, then builds one after the other.
#   bash projects/sky_islands/games/build_all.sh check|build          CS2 closed. Everything in the CS2 addon folders is made new from the scripts
cd "$(dirname "$0")/../../.."; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; bad=0; need() { echo "MISSING: $1"; bad=1; }
python -c "import sys; assert sys.version_info[0] == 3" 2>/dev/null || need "Python 3 as 'python' (not C:/Python27)"
python -c "import numpy, PIL" 2>/dev/null || need "python -m pip install numpy pillow"
command -v node > /dev/null || need "Node.js"
[ -f "$U/game/bin/win64/resourcecompiler.exe" ] || need "CS2 Workshop Tools (Steam > CS2 > Properties > DLC)"
ls "C:/Program Files (x86)/Steam/steamapps/workshop/content/730/3411227703"/*.vpk > /dev/null 2>&1 || need "jb_san_palmora: subscribe to Workshop 3411227703 and wait for the download (plants and water, only for trying out)"
tasklist | grep -qi "^cs2.exe" && need "CS2 is open, close it"
[ $bad = 0 ] && echo "everything is there" || exit 1; [ "$1" = build ] || exit 0
for g in colors deathrace arenas hub wipeout chess; do s=$SECONDS; if [ $g = chess ]; then bash projects/sky_islands/games/chess/build.sh; else bash projects/sky_islands/games/build.sh $g; fi > "${TEMP:-/tmp}/sky_$g.txt" 2>&1 && echo "ok    $g  $((SECONDS-s)) s" || { bad=1; echo "FAIL  $g, see ${TEMP:-/tmp}/sky_$g.txt"; tail -5 "${TEMP:-/tmp}/sky_$g.txt"; }; done; exit $bad

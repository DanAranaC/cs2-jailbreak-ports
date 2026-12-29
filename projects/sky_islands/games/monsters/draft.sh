#!/bin/bash
# Pictures of the sculptures, two at the same time.   bash draft.sh OUT_FOLDER NAME ...      CELL=.6 for finer clay
cd "$(dirname "$0")"; O=$1; shift; mkdir -p "$O"; B="$(ls -d /c/Program\ Files/Blender\ Foundation/Blender\ 5*/blender.exe | sort -V | tail -1)"; F="$(cygpath -m "$PWD")/forge.py"; n=0
for m in "$@"; do timeout 170 "$B" -b --factory-startup --python-exit-code 7 -P "$F" -- $m "$O/$m.png" $CELL > "$O/$m.log" 2>&1 & n=$((n+1)); [ $((n%3)) = 0 ] && wait; done; wait
P=(); for m in "$@"; do P+=("$O/$m.png"); echo "$m: $(grep -E "^clay|^done|PROBLEM|Error|line [0-9]+, in" "$O/$m.log" | grep -v HIP | tail -9 | cut -c1-150 | tr '\n' '|')"; done; python sheet.py "$O/sheet.jpg" "${P[@]}"

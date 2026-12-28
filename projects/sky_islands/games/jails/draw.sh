#!/bin/bash
# Pictures (and models) of several jails side by side, three at a time.   bash draw.sh OUT_FOLDER CONTENT_FOLDER|- front,inside|none eye moth ...
O=$(cygpath -m "$1"); C=$2; V=$3; shift 3; B="$(ls -d /c/Program\ Files/Blender\ Foundation/Blender\ 5*/blender.exe | sort -V | tail -1)"; F="$(cygpath -m "$(cd "$(dirname "$0")" && pwd)")/jail.py"; mkdir -p "$O"
one() { timeout 200 "$B" -b --factory-startup --python-exit-code 7 -P "$F" -- $1 "$O" "$C" $V > "$O/$1.log" 2>&1 || echo "FAILED $1"; grep -hE "^JAIL|Error:|line [0-9]+, in" "$O/$1.log"; }; export -f one; export O C V B F
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'one {}'

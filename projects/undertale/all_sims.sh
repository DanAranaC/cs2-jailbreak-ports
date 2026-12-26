#!/bin/bash
# All tests side by side, at most 10 at a time:   bash all_sims.sh [extras]     without a word: the map as it is built. extras = the new modes of extras/, kept for a future map
cd "$(dirname "$0")"; T=$(mktemp -d); export T; L=(); [ "$1" = extras ] || export BASE=1
for i in 0 1 2 3; do L+=("games.sim.mjs $i" "secrets.sim.mjs $i"); done; L+=("places.mjs" "extras/signs.sim.mjs $([ "$1" = extras ] || echo base)")
if [ "$1" = extras ]; then L+=("kit.sim.mjs" "extras/all.sim.mjs"); for i in 0 1 2 3; do L+=("extras/mind.sim.mjs $i" "extras/party.sim.mjs $i" "extras/dodge.sim.mjs $i" "extras/climbs.sim.mjs $i"); done; for i in "surf o" "surf p" b r l c t strafe decathlon menu; do L+=("extras/runs.sim.mjs $i"); done; fi
one() { f=${1%% *}; a=${1#"$f"}; a=${a# }; o="$T/$(echo "$1" | tr ' /' '__')"; node $f ${a:+"$a"} > "$o" 2>&1; grep -q '^ok' "$o" || echo "FAIL $1 did not run: $(tail -3 "$o" | head -c 300)" >> "$o"; grep -q 'Error' "$o" && ! grep -q '^FAIL' "$o" && echo "FAIL $1 stopped" >> "$o"; }; export -f one
printf '%s\n' "${L[@]}" | xargs -d '\n' -P 10 -I{} bash -c 'one "{}"'
if [ "$1" = extras ]; then for f in shoot arena art; do one "extras/$f.sim.mjs"; done; fi      # these start their own parts side by side
grep -h '^FAIL' "$T"/* ; echo "$(cat "$T"/* | grep -c '^ok') ok, $(cat "$T"/* | grep -c '^FAIL') failed"; cp "$T"/* "${KEEP:-$T}" 2>/dev/null; rm -r "$T"

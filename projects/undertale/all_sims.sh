#!/bin/bash
# All tests of the full map side by side: the games, the secrets and the !go places
cd "$(dirname "$0")"; T=$(mktemp -d); for f in games secrets; do for i in 0 1 2 3; do (node $f.sim.mjs $i > $T/$f$i 2>&1; echo "$f part $i ended" >> $T/$f$i) & done; done; node places.mjs > $T/places 2>&1 & wait
for t in $T/*; do grep -q '^ok' $t || echo "FAIL $(basename $t) did not run" >> $t; grep -q '^FAIL\|Error' $t && ! grep -q '^FAIL' $t && echo "FAIL $(basename $t) stopped" >> $t; done; cat $T/*; echo "$(cat $T/* | grep -c '^ok') ok, $(cat $T/* | grep -c '^FAIL') failed"; rm -r "$T"

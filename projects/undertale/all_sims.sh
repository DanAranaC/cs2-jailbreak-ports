#!/bin/bash
# All tests of the full map side by side
cd "$(dirname "$0")"; T=$(mktemp -d); for i in 0 1 2 3; do (node games.sim.mjs $i > $T/$i 2>&1 && true; echo "part $i ended" >> $T/$i) & done; wait; for i in 0 1 2 3; do grep -q '^ok' $T/$i || { echo "FAIL part $i did not run" >> $T/$i; }; done; cat $T/*; echo "$(cat $T/* | grep -c '^ok') ok, $(cat $T/* | grep -c '^FAIL') failed"; rm -r "$T"

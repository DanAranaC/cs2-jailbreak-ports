#!/bin/bash
# All tests that need no game, a few seconds.      bash projects/gameboy_color_console/tests/all.sh       with GBTESTS=folder of github.com/retrio/gb-test-roms also the public test programs
cd "$(dirname "$0")"; L=$(mktemp -d); R=0; T="emulator picture console"; [ -n "$GBTESTS" ] && T="$T blargg"
for t in $T; do f=$t.test.mjs; [ $t = console ] && f=console.sim.mjs; [ $t = blargg ] && f=blargg.mjs; node $f $([ $t = blargg ] && echo "$GBTESTS") > $L/$t 2>&1 & P="$P $!"; done
set -- $T; for p in $P; do wait $p || { R=1; echo "== $1 WRONG"; grep -v "^ok" $L/$1 | tail -12; }; echo "$1: $(tail -1 $L/$1)"; shift; done; exit $R

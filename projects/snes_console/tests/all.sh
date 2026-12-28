#!/bin/bash
# All tests that need no game, half a minute.      bash projects/snes_console/tests/all.sh       with SNESJS=folder of SnesJs (github.com/angelo-wf/SnesJs) also the comparison with it
cd "$(dirname "$0")"; L=$(mktemp -d); R=0; T="cartridge picture console processors ppu keep"
for t in $T; do f=$t.test.mjs; [ $t = console ] && f=console.sim.mjs; node $f $([ $t = ppu ] && echo 25) > $L/$t 2>&1 & P="$P $!"; done
set -- $T; for p in $P; do wait $p || { R=1; echo "== $1 WRONG"; grep -v "^ok" $L/$1 | tail -12; }; echo "$1: $(tail -1 $L/$1)"; shift; done; exit $R

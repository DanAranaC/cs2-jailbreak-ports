#!/bin/bash
# Everything that needs no game: makes the map with a stand-in for Valve's template, looks for broken parts, plays every mode with simulated players.      bash projects/volleyball/tests/all.sh
cd "$(dirname "$0")/../../.." || exit 1; H=projects/volleyball; L=$(mktemp -d); mkdir "$L/template" "$L/out"; PY=$(command -v python3 || command -v python)
"$PY" projects/gameboy_color_console/tests/stand_in.py "$L/template" && VOLLEYBALL_TEMPLATE="$L/template" VOLLEYBALL_OUT="$L/out" "$PY" $H/build_volleyball.py && "$PY" tools/vmap.py check "$L/out/maps/volleyball.vmap" && GAMES_OUT="$L/out" node $H/tests/volleyball.sim.mjs; R=$?; rm -rf "$L"; exit $R

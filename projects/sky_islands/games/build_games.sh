#!/bin/bash
# All test maps one after the other, for a PC that just pulled. CS2 must be closed.   bash projects/sky_islands/games/build_games.sh [colors deathrace arenas hub wipeout slither climb hiderun chess]
cd "$(dirname "$0")" || exit 1; L=$(mktemp -d); R=0; [ $# = 0 ] && set -- colors deathrace arenas hub wipeout slither climb hiderun chess
for g in "$@"; do s=$SECONDS; B="build.sh $g"; [ "$g" = chess ] && B=chess/build.sh; if bash $B good > "$L/$g" 2>&1; then echo "$g  OK  $((SECONDS-s)) s"; else R=1; echo "$g  FAILED"; tail -8 "$L/$g"; fi; done; exit $R

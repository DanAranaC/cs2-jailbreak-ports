#!/bin/bash
# All test maps one after the other, for a PC that just pulled. CS2 must be closed.   bash projects/sky_islands/games/build_games.sh [colors deathrace arenas hub wipeout slither climb hiderun rope lasers dodge tower kart chess]
cd "$(dirname "$0")" || exit 1; L=$(mktemp -d); R=0; [ $# = 0 ] && set -- colors deathrace arenas wipeout slither climb hiderun rope lasers dodge tower kart chess hub
# our own models first (Blender 5.3), the maps use them
if bash models/build_models.sh > "$L/models" 2>&1; then echo "models  OK"; else echo "models  FAILED, the maps would have holes"; grep -E "PROBLEM|rror" "$L/models" | head; exit 1; fi
for g in "$@"; do s=$SECONDS; B="build.sh $g"; [ "$g" = chess ] && B=chess/build.sh; if bash $B good > "$L/$g" 2>&1; then echo "$g  OK  $((SECONDS-s)) s"; else R=1; echo "$g  FAILED"; tail -8 "$L/$g"; fi; done; exit $R

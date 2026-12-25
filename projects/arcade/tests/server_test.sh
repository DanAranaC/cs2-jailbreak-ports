#!/bin/bash
# Loads the installed map in a hidden CS2 server for N seconds and reports. bash server_test.sh [SECONDS] [extra +commands]
N=${1:-45}; shift; CS="/c/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; O=/c/Joao/arcade_import/server_out.txt
"$CS/game/bin/win64/cs2.exe" -dedicated -insecure -nobreakpad -addon jail_arcade +sv_lan 1 +sv_hibernate_when_empty 0 +bot_quota 4 "$@" +map "${MAP:-jb_arcade_b6}" </dev/null >$O 2>&1 & P=$!
for ((i=0;i<N;i++)); do sleep 1; kill -0 $P 2>/dev/null || break; done
if kill -0 $P 2>/dev/null; then echo "STILL RUNNING after $N s"; kill $P; else wait $P; echo "ENDED after $i s, exit code $?"; fi

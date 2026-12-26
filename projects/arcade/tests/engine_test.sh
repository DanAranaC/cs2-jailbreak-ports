#!/bin/bash
# Runs jail_arcade.js + a test file in the real engine (hidden server with bots), in an own addon "arcade_enginetest" so João's addon is not touched.
# bash engine_test.sh TEST.js [SECONDS] [extra +commands]    prints the lines with ETEST and script errors
[ -e /c/Joao/arcade_import/no_bots ] && { echo "ETEST done: SKIPPED, João tests himself (delete C:/Joao/arcade_import/no_bots to test with bots again)"; exit 0; }
cd "$(dirname "$0")/../../.."; CS="/c/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=arcade_enginetest; S="$CS/content/csgo_addons/$A/maps/scripts/jail_arcade.js"
# key presses go through keyDown / keyJust, so a test can press keys for a bot (testKeys = { pawn, down, just })
{ sed -E 's/Instance\.SetSaveData\(/void (/; s/debug\("map sent " \+ name\);/& globalThis.etestInput?.(name);/; s/([A-Za-z]+(\.[A-Za-z]+)?)\.WasInputJustPressed\(/keyJust(\1, /g; s/([A-Za-z]+(\.[A-Za-z]+)?)\.IsInputPressed\(/keyDown(\1, /g' projects/arcade/jail_arcade.js
echo 'var testKeys = {}; function keyJust(p, k) { return testKeys.pawn && same(p, testKeys.pawn) ? !!(testKeys.just & k) : p.WasInputJustPressed(k); } function keyDown(p, k) { return testKeys.pawn && same(p, testKeys.pawn) ? !!(testKeys.down & k) : p.IsInputPressed(k); }'; cat "$1"; } > "$S"; node --input-type=module --check < "$S" || exit 1; "$CS/game/bin/win64/resourcecompiler.exe" -nop4 -f -i "$(cygpath -w "$S")" 2>&1 </dev/null | grep -aiE 'error|failed' | head -5
N=${2:-45}; shift 2; O=/c/Joao/arcade_import/engine_out.txt
"/c/Joao/arcade_import/srvgame/game/bin/win64/cs2.exe" -dedicated -insecure -nobreakpad -port 27055 +sv_lan 1 +sv_hibernate_when_empty 0 +bot_quota 4 +bot_join_after_player 0 +sv_cheats 1 "$@" +map maps/jb_arcade_b6 </dev/null >$O 2>&1 & P=$!
for ((i=0;i<N;i++)); do sleep 1; kill -0 $P 2>/dev/null || break; grep -aqE "ETEST done|invalid map|SyntaxError|ETEST ERR" $O && break; done; kill $P 2>/dev/null; wait $P 2>/dev/null; echo "ran $i s"
grep -a "ETEST" $O | cut -c1-420 | head -80; grep -aE "(TypeError|ReferenceError|SyntaxError)" $O | grep -v ETEST | cut -c1-260 | sort | uniq -c | head

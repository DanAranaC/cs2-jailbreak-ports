#!/bin/bash
# The final build: light like "fine", and visibility the Arcade way (PC felipe, CS2 closed, 6 GB of free memory, about 15 minutes).   bash projects/undertale/build_final.sh NUMBER
# Takes the map of the last build_all.sh, puts the vis blockers in a copy, builds outside the game folder and installs only a good result. Then buildcubemaps.
cd "C:/Joao/Programação/cs2-jailbreak-ports"; R="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; I=C:/Joao/undertale_import; D=$I/final$1; B=C:/Users/joaoc/Downloads/jb_undertale/bsp/jb_undertale_v1c.bsp; C="$R/content/csgo_addons/jail_undertale/maps/jb_undertale.vmap"
tasklist | grep -qi cs2.exe && { echo "CS2 IS OPEN"; exit 1; }; mkdir -p $D/game $D/tmp; cp "$C" $D/plain.vmap || exit 1
back() { cp $D/plain.vmap "$C"; }; trap back EXIT          # the source without blockers comes back, also after an error
node --max-old-space-size=2500 tools/bsp_solid_boxes.mjs $B $D/boxes.json 32 | tail -3 && python tools/vis_shell.py $D/plain.vmap $D/boxes.json $D/shell.vmap 32 || exit 1; cp $D/shell.vmap "$C"
python projects/undertale/vis_game.py visgame && python - <<'P' || exit 1
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\gameinfo.gi"; g=open(R,encoding="utf8").read(); k='MaxVisClusters "4096"'; assert g.count(k)==1
import os; t=r"C:\Joao\undertale_import\visgame\game\csgo\gameinfo.gi"; assert not os.path.exists(t) or not os.path.samefile(t,R); open(t,"w",encoding="utf8").write(g.replace(k,k+'\n\t\t\tBaseVoxelSize "32"'))
P
s=$SECONDS; W=$(cygpath -w $D); TEMP="$W\\tmp" TMP="$W\\tmp" "$R/game/bin/win64/resourcecompiler.exe" -game 'C:\Joao\undertale_import\visgame\game\csgo' -threads 8 -fshallow -maxtextureres 256 -nop4 -world -entities -phys -vis -bakelighting -lightmapMaxResolution 4096 -lightmapVRadQuality 1 -i 'C:\Joao\undertale_import\visgame\content\csgo_addons\jail_undertale\maps\jb_undertale.vmap' -outroot "$W\\game" > $D/log.txt 2>&1 < /dev/null; x=$?
echo "exit $x, seconds $((SECONDS-s))"; grep -E "compiled,|wrongly|GPU Hang|Merged to 4,096" $D/log.txt | tail -4; V=$(find $D/game -name jb_undertale.vpk | head -1); { [ $x = 0 ] && grep -q ", 0 failed" $D/log.txt && [ -n "$V" ]; } || { echo "NOT INSTALLED"; tail -5 $D/log.txt; exit 1; }
WHOLE=1 node --max-old-space-size=1500 tools/vis_check.mjs $B "$V" 3000 | grep -E "points in|pairs with"; cp "$V" "$R/game/csgo_addons/jail_undertale/maps/jb_undertale.vpk" && echo INSTALLED
(python -I tools/check_light.py jail_undertale 2>&1 | tail -2) ; (python tools/check_files.py jail_undertale jb_undertale 2>&1 | tail -2) ; python tools/original_light.py $B jail_undertale jb_undertale 2>&1 | tail -2; ls -la "$V"

#!/bin/bash
# Generates, compiles and checks the whole map (PC felipe, CS2 closed):   bash projects/undertale/build_all.sh NUMBER fine|good|nolight
cd "C:/Joao/Programação/cs2-jailbreak-ports"; L=/c/Joao/undertale_import/log; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; N=$1
python projects/undertale/build_full.py > $L/gen$N.log 2>&1 || { echo GEN FAILED; tail -5 $L/gen$N.log; exit 1; }
tasklist | grep -qi cs2.exe && { echo "CS2 IS OPEN, not built"; exit 1; }
for f in panorama/layout/custom_game/draw.xml panorama/styles/custom_game/draw.css "materials/undertale_fx/*.vmat" "materials/undertale_signs/*.vmat" "models/undertale/ink*.vmdl"; do "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$U/content/csgo_addons/jail_undertale/$f" 2>&1 | grep -iE "compiled,|error"; done
s=$SECONDS; cmd //c "templates\\BUILD_MAP.bat jail_undertale jb_undertale $2" < /dev/null > $L/build$N.log 2>&1; echo "build seconds $((SECONDS-s))"; grep -E "BUILD OK|compiled,|failed" $L/build$N.log | tail -4
(python -I tools/check_light.py jail_undertale 2>&1 | tail -4 > $L/c1.txt) & (python tools/vmap.py check "$U/content/csgo_addons/jail_undertale/maps/jb_undertale.vmap" 2>&1 | tail -3 > $L/c2.txt) & (python tools/check_files.py jail_undertale jb_undertale 2>&1 | tail -6 > $L/c3.txt) & (python tools/original_light.py C:/Users/joaoc/Downloads/jb_undertale/bsp/jb_undertale_v1c.bsp jail_undertale jb_undertale > $L/c4.txt 2>&1) & wait; cat $L/c1.txt $L/c2.txt $L/c3.txt $L/c4.txt

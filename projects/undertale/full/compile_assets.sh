# compiles materials, models and sounds of jail_undertale: file lists, four runs side by side
CS="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A="$CS/content/csgo_addons/jail_undertale"; RC="$CS/game/bin/win64/resourcecompiler.exe"; O=/c/Joao/undertale_import/log; mkdir -p $O; rm -f $O/part*
cd "$A" || exit 1; find $1 -type f \( -name "*.vmat" -o -name "*.vmdl" -o -name "*.mp3" -o -name "*.wav" \) | sed "s#^#$A/#; s#/#\\\\#g" > $O/all.txt; split -n r/4 $O/all.txt $O/part_
for p in $O/part_a?; do ( "$RC" -nop4 -fshallow -filelist "$(cygpath -w $p)" < /dev/null > "$p.log" 2>&1; echo "$(basename $p): $(grep -aE 'compiled,' "$p.log" | tail -1)"; grep -aiE "error|failed" "$p.log" | grep -v "0 failed" | sort | uniq -c | head -8 ) & done; wait

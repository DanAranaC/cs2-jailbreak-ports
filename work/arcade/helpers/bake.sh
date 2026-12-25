# bash bake.sh FOLDER RESOLUTION QUALITY(0-2)
CS="/c/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; B=/c/Joao/arcade_import/$1; mkdir -p $B/{game,tmp}
TEMP="C:\\Joao\\arcade_import\\$1\\tmp" TMP="C:\\Joao\\arcade_import\\$1\\tmp" "$CS/game/bin/win64/resourcecompiler.exe" -threads ${4:-8} -fshallow -maxtextureres 256 -quiet -unbufferedio -i 'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\jb_arcade_b6.vmap' -noassert -world -skipauxfiles -bakelighting -lightmapMaxResolution $2 -lightmapVRadQuality $3 -phys -retail -nop4 -outroot "C:\\Joao\\arcade_import\\$1\\game" > $B/log.txt 2>&1 </dev/null
echo "exit $?"; tail -4 $B/log.txt

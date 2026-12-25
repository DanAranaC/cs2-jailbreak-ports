# Which compiled map do the engine tests load?  bash projects/arcade/tests/use_map.sh FOLDER   (a build in C:\Joao\arcade_import, for example surf1 or bake_nav)
V=/c/Joao/arcade_import/$1/game/csgo_addons/jail_arcade/maps/jb_arcade_b6.vpk; T="/c/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/game/csgo_addons/arcade_enginetest/maps/jb_arcade_b6.vpk"; L=/c/Joao/arcade_import/srvgame/game/csgo/maps/jb_arcade_b6.vpk
[ -s "$V" ] && cp "$V" "$T.new" && rm -f "$L" && mv -f "$T.new" "$T" && ln "$T" "$L" && cmp "$V" "$L" && echo "engine test uses $1"

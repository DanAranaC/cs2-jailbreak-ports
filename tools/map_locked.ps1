$p='C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo_addons\jail_arcade\maps\jb_arcade_b6.vpk'
try{$f=[IO.File]::Open($p,'Open','ReadWrite','None');$f.Close();'map file is free'}catch{'map file in use: '+$_.Exception.Message}

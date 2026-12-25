@echo off
rem Compiles the smaller football. The old compiled ball is kept as soccerball_original.vmdl_c.bak
setlocal
set "CS2=C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"
set "SRC=%CS2%\content\csgo_addons\jail_electric_revamp\models\forlix\soccer"
set "OUT=%CS2%\game\csgo_addons\jail_electric_revamp\models\forlix\soccer"
if not exist "%OUT%\soccerball_original.vmdl_c.bak" copy "%OUT%\soccerball.vmdl_c" "%OUT%\soccerball_original.vmdl_c.bak" >nul
"%CS2%\game\bin\win64\resourcecompiler.exe" -nop4 -f -i "%SRC%\soccerball.vmdl"
set "BALL=%errorlevel%"
"%CS2%\game\bin\win64\resourcecompiler.exe" -nop4 -f -i "%CS2%\content\csgo_addons\jail_electric_revamp\maps\scripts\jail_electric.js"
set "SCRIPT=%errorlevel%"
echo.
echo Ball: %BALL%   Script: %SCRIPT%   (0 = OK)
dir "%OUT%\soccerball*" "%CS2%\game\csgo_addons\jail_electric_revamp\maps\scripts\*"
pause

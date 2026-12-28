@echo off
rem Builds a map without Hammer. First used for jail_ramp_test on 2026-12-24.
rem Usage:  BUILD_MAP.bat ADDON MAP          with fast lighting, no visibility
rem         BUILD_MAP.bat ADDON MAP good     better light: fewer black smudges, slower
rem         BUILD_MAP.bat ADDON MAP fine     like good, with sharper shadows
rem         BUILD_MAP.bat ADDON MAP final    like fine, with visibility (better FPS). Test vis alone first, it can need too much memory
rem         BUILD_MAP.bat ADDON MAP nolight  geometry, collision and entities only
rem Close the map in Hammer and in the game first. Never nav or cubemaps: run buildcubemaps in the game after it.
setlocal
if "%~2"=="" ( echo Usage: BUILD_MAP.bat ADDON MAP [good^|nolight] & exit /b 1 )
set "CSGO=C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"
rem CS2_PATH: when Steam is not in its usual place
if defined CS2_PATH set "CSGO=%CS2_PATH%"
set "SRC=%CSGO%\content\csgo_addons\%~1\maps"
set "RC=%CSGO%\game\bin\win64\resourcecompiler.exe"
if not exist "%SRC%\%~2.vmap" ( echo Missing "%SRC%\%~2.vmap" & exit /b 1 )
set "LIGHT=-bakelighting -lightmapMaxResolution 1024 -lightmapVRadQuality 0"
if /i "%~3"=="nolight" set "LIGHT="
if /i "%~3"=="good" set "LIGHT=-bakelighting -lightmapMaxResolution 2048 -lightmapVRadQuality 1"
if /i "%~3"=="fine" set "LIGHT=-bakelighting -lightmapMaxResolution 4096 -lightmapVRadQuality 1"
if /i "%~3"=="final" set "LIGHT=-bakelighting -lightmapMaxResolution 4096 -lightmapVRadQuality 1 -vis"
if exist "%SRC%\scripts\%~2.js" "%RC%" -nop4 -fshallow -i "%SRC%\scripts\%~2.js" || exit /b 1
"%RC%" -threads 8 -fshallow -maxtextureres 256 -nop4 -world -entities -phys %LIGHT% -i "%SRC%\%~2.vmap" || exit /b 1
echo BUILD OK: %~1 / %~2

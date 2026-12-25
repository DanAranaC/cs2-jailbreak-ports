@echo off
rem Imports a decompiled CS:GO map into a NEW CS2 addon with Valve's importer. Worked for ba_jail_electric_revamp on 2026-12-23.
rem Usage:  RUN_IMPORT.bat ADDON_NAME MAP_NAME SOURCE_FOLDER      (SOURCE_FOLDER contains maps\MAP_NAME.vmf)
rem Needs:  the addon already created in Workshop Tools, the csgo_legacy beta installed, CS2 and the tools closed.
rem WARNING: it overwrites the addon's content. Never run it again on an addon you have already edited.
setlocal
rem Some terminals (the Claude app) stop cmd from finding programs in the current folder. Undo that here.
set "NoDefaultCurrentDirectoryInExePath="
if "%~3"=="" ( echo Usage: RUN_IMPORT.bat ADDON_NAME MAP_NAME SOURCE_FOLDER & exit /b 1 )
set "CSGO=C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"
set "BIN=%CSGO%\game\bin\win64"
set "PATH=%BIN%;%PATH%"
if exist "%CSGO%\content\csgo_addons\%~1\maps\%~2.vmap" ( echo This addon already has %~2.vmap. Importing again would erase edits. Stopped. & exit /b 1 )
if not exist "%~3\maps\%~2.vmf" ( echo Missing %~3\maps\%~2.vmf & exit /b 1 )
cd /d "%CSGO%\game\csgo\import_scripts" || exit /b 1
rem The launcher set vpk.signatures aside while importing and put it back after. ALWAYS confirm at the end that it was restored.
if exist "%BIN%\vpk.signatures" ren "%BIN%\vpk.signatures" vpk.signatures.bak
echo When the WARNING line appears, press ENTER once.
"%CD%\import_map_community.exe" "%CSGO%\csgo" "%~3" "%CSGO%\game\csgo" %~1 %~2 -usebsp
echo EXIT CODE %errorlevel%
if exist "%BIN%\vpk.signatures.bak" if not exist "%BIN%\vpk.signatures" ren "%BIN%\vpk.signatures.bak" vpk.signatures
if exist "%BIN%\vpk.signatures" ( echo vpk.signatures restored ) else ( echo PROBLEM: vpk.signatures is missing. Rename vpk.signatures.bak back by hand. )

@echo off
rem Converts every mp3 / wav in this folder for CS2. Put this file inside content\csgo_addons\YOUR_ADDON\sounds\ANY_FOLDER and double-click it.
setlocal
set "RC=%~dp0..\..\..\..\..\game\bin\win64\resourcecompiler.exe"
if not exist "%RC%" ( echo Could not find resourcecompiler.exe. This file must be exactly one folder below "sounds". & pause & exit /b 1 )
for %%F in ("%~dp0*.mp3" "%~dp0*.wav") do ( echo === %%~nxF === & "%RC%" -nop4 -f -i "%%~fF" )
pause

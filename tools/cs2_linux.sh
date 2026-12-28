#!/bin/bash
# Valve's map tools on Linux: finds CS2 and Proton, starts the Windows programs. Used by projects/snes_console/build.sh.      source tools/cs2_linux.sh      or, to see what it finds:  bash tools/cs2_linux.sh
# Logs of the last start: ~/.cache/cs2_map_tools/run. Set by hand when it finds the wrong thing:  CS2_PATH = folder "Counter-Strike Global Offensive", PROTON = file "proton" of a Proton version, WINDOWS_RUN = own command that starts an exe (for example wine)
STEAM_ROOTS=("$HOME/.local/share/Steam" "$HOME/.steam/steam" "$HOME/.steam/root" "$HOME/.steam/debian-installation" "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam" "$HOME/snap/steam/common/.local/share/Steam")
CS2_PREFIX="${CS2_PREFIX:-${XDG_CACHE_HOME:-$HOME/.cache}/cs2_map_tools}"          # an own Windows folder for the compiler: the one of the game stays untouched, and both can run at the same time

steam_root() { local s; for s in "${STEAM_ROOTS[@]}"; do [ -d "$s/steamapps" ] && { realpath "$s"; return 0; }; done; return 1; }
# every folder with games, also on other disks
steam_libraries() { local s; for s in "${STEAM_ROOTS[@]}"; do [ -d "$s/steamapps" ] || continue; realpath "$s"; sed -n 's/^[[:space:]]*"path"[[:space:]]*"\(.*\)".*/\1/p' "$s/steamapps/libraryfolders.vdf" 2>/dev/null; done | awk '!seen[$0]++'; }
find_cs2() { local l; [ -n "$CS2_PATH" ] && { realpath "$CS2_PATH"; return; }; while IFS= read -r l; do l="$l/steamapps/common/Counter-Strike Global Offensive"; [ -d "$l/game" ] && { realpath "$l"; return 0; }; done < <(steam_libraries); return 1; }
# Proton Experimental first, then GE-Proton, then the newest numbered one
find_proton() {
  local l p; [ -n "$PROTON" ] && { echo "$PROTON"; return; }
  while IFS= read -r l; do p="$l/steamapps/common/Proton - Experimental/proton"; [ -f "$p" ] && { echo "$p"; return 0; }; done < <(steam_libraries)
  p=$({ while IFS= read -r l; do ls -d "$l"/compatibilitytools.d/GE-Proton*/proton "$l"/steamapps/common/Proton\ [0-9]*/proton 2>/dev/null; done < <(steam_libraries); } | sort -V | tail -1); [ -n "$p" ] && echo "$p"
}
# Linux path -> the same file as Windows programs see it
winpath() { echo "Z:$1"; }
# The container in which Steam starts this Proton (it brings FreeType and other libraries). The Proton says which one it needs, Steam says where that is
find_runtime() {
  local id l d; id=$(sed -n 's/.*"require_tool_appid"[[:space:]]*"\([0-9]*\)".*/\1/p' "$(dirname "$1")/toolmanifest.vdf" 2>/dev/null)
  while IFS= read -r l; do d=; [ -n "$id" ] && d=$(sed -n 's/.*"installdir"[[:space:]]*"\(.*\)".*/\1/p' "$l/steamapps/appmanifest_$id.acf" 2>/dev/null); d="$l/steamapps/common/${d:-SteamLinuxRuntime_sniper}/_v2-entry-point"; [ -x "$d" ] && { echo "$d"; return 0; }; done < <(steam_libraries); return 1
}
# how to start Proton: "runtime" = in the container, "umu" = umu-run does the same, "plain" = without
run_ways() { [ -n "$WINDOWS_RUN" ] && { echo own; return; }; local p; p=$(find_proton) || return 1; find_runtime "$p" > /dev/null && echo runtime; command -v umu-run > /dev/null && echo umu; echo plain; }
# Starts a Windows program: output on the screen, exit code of the program. Way = $RUN_WAY.
# Proton starts it through a stand-in for Steam that loses the output and the exit code, so a small batch file writes both into files
windows_run() {
  local way=${RUN_WAY:-$(run_ways | head -1)} p rt d a line= code; [ "$way" = own ] && { $WINDOWS_RUN "$@"; return; }
  p=$(find_proton) || { echo "No Proton found. In Steam: Library, Tools, install Proton Experimental"; return 1; }; rt=$(find_runtime "$p"); d="$CS2_PREFIX/run"; mkdir -p "$d"; rm -f "$d"/out.txt "$d"/code.txt "$d"/proton.txt
  a=$1; shift; line="\"$(winpath "$a" | tr / '\\')\""; for a in "$@"; do a=${a//%/%%}; case $a in *[!A-Za-z0-9_./:=\\-]*) line="$line \"$a\"";; *) line="$line $a";; esac; done
  # the > stands first: "echo 5> file" would be the output number 5
  printf '@echo off\r\n%s > "%s" 2>&1\r\n> "%s" echo %%ERRORLEVEL%%\r\n' "$line" "$(winpath "$d/out.txt" | tr / '\\')" "$(winpath "$d/code.txt" | tr / '\\')" > "$d/go.bat"
  export STEAM_COMPAT_DATA_PATH="$CS2_PREFIX" STEAM_COMPAT_CLIENT_INSTALL_PATH="$(steam_root)" STEAM_COMPAT_INSTALL_PATH="$(find_cs2)" PRESSURE_VESSEL_FILESYSTEMS_RW="$(find_cs2):$CS2_PREFIX"; set -- run 'C:\windows\system32\cmd.exe' /c "$(winpath "$d/go.bat" | tr / '\\')"
  case $way in
    runtime) (cd "$d" && "$rt" --verb=run -- "$p" "$@");;
    umu) shift; (cd "$d" && GAMEID=umu-default PROTONPATH="$(dirname "$p")" WINEPREFIX="$CS2_PREFIX/pfx" umu-run "$@");;
    *) (cd "$d" && "$p" "$@");;
  esac > "$d/proton.txt" 2>&1 < /dev/null; code=$?
  [ -f "$d/out.txt" ] && tr -d '\r' < "$d/out.txt"; [ -f "$d/code.txt" ] && { a=$(tr -dc '0-9-' < "$d/code.txt"); a=${a:-1}; [ "$a" = 0 ] && return 0; a=$((a & 255)); [ $a = 0 ] && a=1; return $a; }
  echo "The program did not start ($way, Proton said $code):"; no_noise < "$d/proton.txt"; return 1
}
# messages of Proton that say nothing about the program
no_noise() { grep -avE "^Proton: |^(fsync|esync|ntsync|wineserver): |fixme:" || true; }
# explains what is missing. 0 = everything there
check_cs2() {
  local u; u=$(find_cs2) || { echo "CS2 not found. Set CS2_PATH to the folder \"Counter-Strike Global Offensive\""; return 1; }
  [ -f "$u/game/bin/win64/cs2.exe" ] || { echo "$u is the Linux version of CS2. In Steam: CS2, Properties, Compatibility, force Proton Experimental, let it download"; return 1; }
  [ -f "$u/game/bin/win64/resourcecompiler.exe" ] || { echo "The Workshop Tools are missing. In Steam: CS2, Properties, DLC, Counter-Strike 2 Workshop Tools"; return 1; }
  [ -n "$WINDOWS_RUN" ] || find_proton > /dev/null || { echo "No Proton found. In Steam: Library, Tools, install Proton Experimental"; return 1; }
}
if [ "${BASH_SOURCE[0]}" = "$0" ]; then echo "CS2:      $(find_cs2 || echo no)"; echo "Proton:   $(find_proton || echo no)"; echo "ways:     $(run_ways | tr "\n" " ")"; check_cs2 && echo "ready"; fi

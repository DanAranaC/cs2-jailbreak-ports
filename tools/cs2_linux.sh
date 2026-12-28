#!/bin/bash
# Valve's map tools on Linux: finds CS2 and Proton, starts the Windows programs. Used by projects/snes_console/build.sh.      source tools/cs2_linux.sh      or, to see what it finds:  bash tools/cs2_linux.sh
# Set by hand when it finds the wrong thing:  CS2_PATH = folder "Counter-Strike Global Offensive", PROTON = file "proton" of a Proton version, WINDOWS_RUN = own command that starts an exe (for example wine)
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
# "run" makes the Windows folder, but it starts programs through a stand-in for Steam that can swallow their output and exit code. So "run" only once, then "runinprefix": the program directly
windows_run() {
  if [ -n "$WINDOWS_RUN" ]; then $WINDOWS_RUN "$@"; return; fi
  mkdir -p "$CS2_PREFIX"; local p; p=$(find_proton) || { echo "No Proton found. In Steam: Library, Tools, install Proton Experimental"; return 1; }
  [ -f "$CS2_PREFIX/pfx/system.reg" ] || proton_do run cmd.exe /c exit > /dev/null 2>&1; proton_do runinprefix "$@"
}
proton_do() {          # uses p of windows_run
  local verb=$1; shift; if command -v umu-run > /dev/null; then PROTON_VERB=$verb GAMEID=umu-default PROTONPATH="$(dirname "$p")" WINEPREFIX="$CS2_PREFIX/pfx" umu-run "$@"; return; fi          # umu starts Proton inside the runtime of Steam, like Steam does
  STEAM_COMPAT_DATA_PATH="$CS2_PREFIX" STEAM_COMPAT_CLIENT_INSTALL_PATH="$(steam_root)" "$p" "$verb" "$@"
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
if [ "${BASH_SOURCE[0]}" = "$0" ]; then echo "CS2:      $(find_cs2 || echo no)"; echo "Proton:   $(find_proton || echo no)"; echo "umu-run:  $(command -v umu-run || echo "no, not needed")"; check_cs2 && echo "ready"; fi

# Makes the edited prefabs of jail_arcade again, always from the same backups (C:\Joao\arcade_import\before_playtest5 and 6). Hammer must be closed: bash projects/arcade/build_prefabs.sh
# OVERWRITES what was changed in Hammer. After a change made by hand: put it into one of these scripts first.
cd "$(dirname "$0")/../.."; export PYTHONIOENCODING=utf-8; set -o pipefail
powershell -NoProfile -ExecutionPolicy Bypass -File tools/cs2_windows.ps1 | grep -q "not running" || { echo "CS2 or Hammer is open: close it first"; exit 1; }
for s in fix_playtest5 fix_lighting fix_playtest6 fix_playtest7; do echo "== $s"; python projects/arcade/$s.py | cut -c1-300 || exit 1; done
P="/c/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_arcade/maps/prefabs/jb_arcade_b6"; mkdir -p /c/Joao/arcade_import/before_surf; cp "$P"/*.vmap /c/Joao/arcade_import/before_surf/ # fix_surf and fix_rounds start from this
for s in fix_surf fix_rounds fix_playtest8 fix_light9 fix_playtest9 fix_playtest10; do echo "== $s"; python projects/arcade/$s.py | cut -c1-600 || exit 1; done

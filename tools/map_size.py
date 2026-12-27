"""How heavy is a map? Adds up the compiled files of one or more addons.   python tools/map_size.py ADDON [ADDON ...] [--limit 2]
Limit of João for the own map: 2 GB (2026-12-26). Exit code 1 when it is over. Left out: what the light build leaves behind (_vrad3, _bakeresourcecache) and screenshots."""
import argparse, collections, os, sys
GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo_addons"; SKIP = {"_vrad3", "_bakeresourcecache", "screenshots"}
p = argparse.ArgumentParser(); p.add_argument("addon", nargs="+"); p.add_argument("--limit", type=float, default=2, help="GB"); a = p.parse_args(); kinds, files, skipped = collections.Counter(), [], 0
for addon in a.addon:
    root = os.path.join(GAME, addon)
    if not os.path.isdir(root): sys.exit(f"no compiled addon {addon} on this PC")
    here = 0
    for d, _, names in os.walk(root):
        top = os.path.relpath(d, root).split(os.sep)[0]
        for n in names:
            size = os.path.getsize(os.path.join(d, n))
            if top in SKIP: skipped += size; continue
            here += size; kinds[top] += size; files.append((size, addon + "/" + os.path.relpath(os.path.join(d, n), root).replace(os.sep, "/")))
    print(f"{here / 1e6:8.1f} MB  {addon}")
total = sum(kinds.values()); print("by folder: " + ", ".join(f"{k} {v / 1e6:.1f}" for k, v in kinds.most_common()) + " MB"); print("biggest:"); [print(f"{s / 1e6:8.1f} MB  {n}") for s, n in sorted(files, reverse=True)[:8]]
print(f"total {total / 1e9:.2f} GB of {a.limit:g} GB = {total / 1e9 / a.limit:.0%}   (not counted: {skipped / 1e6:.0f} MB left over from builds)"); print("OK" if total <= a.limit * 1e9 else "TOO HEAVY"); sys.exit(total > a.limit * 1e9)

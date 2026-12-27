"""One map as its own clean addon for the Workshop.   python tools/pack_game.py MAP [--from jail_sky_games] [--to jail_sky_MAP]
The Workshop upload packs the whole addon folder. In jail_sky_games that is every game, every song and every borrowed plant (Colors: 270 MB instead of about 20).
This copies only what the map uses (tools/map_needs.py) into the addon --to and compiles a sound list with only its sounds. Run buildcubemaps BEFORE packing. Upload the new addon, build and play in the old one.
Files of authors of other maps stop it: they may not be published. --test packs them anyway, only to try the addon."""
import argparse, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from map_needs import *
OTHERS = ("models/new_palm_la/", "materials/new_palm_la/", "models/sago_plant/", "materials/sago_plant/", "models/banana_palm", "materials/banana_palm/", "materials/water/", "materials/default/effects/")       # borrowed from jb_san_palmora, see games/art.py
HEAD = "<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n"
def pack(name, source, to, test=False):
    out, content = os.path.join(GAME, to), os.path.join(CONTENT, to); mark = os.path.join(content, "made_by_pack_game.txt"); assert to != source
    if (os.path.isdir(out) or os.path.isdir(content)) and not os.path.exists(mark): sys.exit(f"{to} exists and was not made by this tool, nothing changed")
    got, miss = needs(source, name); miss = [m for m in miss if not m.startswith("_bakeresourcecache/") and not m.endswith("world_visibility.vvis")]; bad = sorted(f for f in got if f.lower().startswith(OTHERS))
    if bad: print(f"{len(bad)} files belong to other authors, {sum(got[f] for f in bad) / 1e6:.1f} MB:", *bad[:4], "...")
    if bad and not test: sys.exit("NOT PACKED: replace them first (art.BORROWED), or --test only to try it")
    if miss: print("not found anywhere:", *miss)
    if not any("cubemaps/" in n for n, *_ in vpk.read(os.path.join(GAME, source, "maps", name + ".vpk"))): print("NO REFLECTIONS in the map: load it, run buildcubemaps, then pack again")
    os.makedirs(os.path.join(content, "soundevents"), exist_ok=True); open(mark, "w").write(f"{source} {name}\n"); os.makedirs(out, exist_ok=True); keep = {f.lower() for f in got}
    for d, _, fs in os.walk(out):        # what an older pack left
        for f in fs:
            if os.path.relpath(os.path.join(d, f), out).replace("\\", "/").lower() not in keep: os.remove(os.path.join(d, f))
    for f in got: p = os.path.join(out, f); os.makedirs(os.path.dirname(p), exist_ok=True); shutil.copy2(os.path.join(GAME, source, f), p)
    ev = used_events(source, name); src = os.path.join(content, "soundevents", "soundevents_addon.vsndevts"); open(src, "w", encoding="utf8", newline="\n").write(HEAD + "{\n" + "".join(ev.values()) + "}\n")
    r = subprocess.run([os.path.join(CS2, "game", "bin", "win64", "resourcecompiler.exe"), "-nop4", "-f", "-i", src], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode: print(r.stdout[-800:]); sys.exit("sound list not compiled")
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs if not d.endswith(("_vrad3", "_bakeresourcecache"))); print(f"{to}: {size / 1e6:.1f} MB, {len(got)} files, {len(ev)} sound events.   map_workshop {to} {name}"); return size
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("map"); p.add_argument("--from", dest="source", default="jail_sky_games"); p.add_argument("--to"); p.add_argument("--test", action="store_true"); a = p.parse_args()
    pack(a.map, a.source, a.to or "jail_sky_" + a.map, a.test)

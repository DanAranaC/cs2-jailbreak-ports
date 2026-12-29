"""Unpacks an installed Workshop map into the local addon jail_study, ONLY to look at it in the game and take pictures. Never in git, never published, deleted after the study (--clean).
    python projects/sky_islands/research/unpack.py NAME        prints the map name        --clean = empties the addon"""
import glob, os, shutil, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../../../tools")]; import vpk, source2 as s2; from study import MAPS
CS2 = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A = "jail_study"; G, C = f"{CS2}/game/csgo_addons/{A}", f"{CS2}/content/csgo_addons/{A}"
def clean():
    for d in (G, C):
        if os.path.exists(d): assert d.endswith("/jail_study"); shutil.rmtree(d)
def unpack(item):
    clean(); os.makedirs(C + "/maps"); d = f"{s2.WORKSHOP}/{item}"; path = next(iter(glob.glob(d + "/*_dir.vpk")), f"{d}/{item}.vpk"); best = ("", 0)
    with open(path, "rb") as h: _, ver, tree = struct.unpack("<III", h.read(12)); base = tree + (28 if ver == 2 else 12)
    H = {}
    for n, total, pre, arc, off, size in vpk.read(path):
        f = path if arc == 0x7FFF else path.replace("_dir.vpk", f"_{arc:03d}.vpk"); h = H.setdefault(f, open(f, "rb") if f not in H else None); h.seek(off if arc == 0x7FFF else off - base); q = os.path.join(G, *n.split("/")); os.makedirs(os.path.dirname(q), exist_ok=True)
        with open(q, "wb") as o:
            o.write(pre)
            while size > 0: b = h.read(min(size, 1 << 24)); size -= len(b); o.write(b); assert b
        if n.startswith("maps/") and n.count("/") == 1 and n.endswith(".vpk") and "skybox" not in n and total > best[1]: best = (n[5:-4], total)
    return best[0]
if __name__ == "__main__": clean() if sys.argv[1] == "--clean" else print(unpack(MAPS[sys.argv[1]]))

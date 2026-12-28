"""Does every file that a .vmap asks for exist compiled, in the addon or in CS2?
    python tools/check_files.py ADDON MAP [IGNORE...]     exit code 1 = files are missing. IGNORE = starts of names that may be missing"""
import os, re, sys
import vmap, vpk
CS2 = os.environ.get("CS2_PATH") or r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"
FILES = re.compile(r"[\w\-./\\ ]+\.(?:vmat|vmdl|vpost|vpcf|vsnd|vsndevts|vjs|vtex|vdata)\b")

def texts(v):
    if isinstance(v, str): yield v
    elif isinstance(v, (list, tuple, dict)):
        for q in v.values() if isinstance(v, dict) else v: yield from texts(q)

if __name__ == "__main__":
    addon, name = sys.argv[1:3]; game = os.path.join(CS2, "game", "csgo_addons", addon); have = set()
    for part in ("csgo", "core"): have |= {n.lower() for n, *_ in vpk.read(os.path.join(CS2, "game", part, "pak01_dir.vpk"))}
    for d, _, fs in os.walk(game): have |= {os.path.relpath(os.path.join(d, f), game).replace("\\", "/").lower() for f in fs}
    want = {f.replace("\\", "/").strip().lower() for E in vmap.parts(os.path.join(CS2, "content", "csgo_addons", addon, "maps", name + ".vmap")) for x in E if x["t"] != "$prefix_element$" for t in texts(x["a"]) for f in FILES.findall(t)}
    miss = sorted(w for w in want if w + "_c" not in have and not any(w.startswith(i) for i in sys.argv[3:]))
    for m in miss: print("MISSING", m)
    print(len(want), "files used,", len(miss), "missing"); sys.exit(bool(miss))

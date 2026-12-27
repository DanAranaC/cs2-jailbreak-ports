"""Which files of an addon does ONE map really need? Follows the references inside the compiled files.   python tools/map_needs.py ADDON MAP [MAP ...]
The Workshop upload packs the WHOLE addon folder: every other map, song and texture in it is downloaded by every player. tools/pack_game.py makes a clean copy with this list."""
import collections, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vmap, vpk
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; CONTENT, GAME = (os.path.join(CS2, k, "csgo_addons") for k in ("content", "game"))
FILES = re.compile(r"[\w\-./\\ ]+\.(?:vmat|vmdl|vpost|vpcf|vsndevts|vsnd|vjs|vtex|vdata|vxml|vcss|vsvg|png|jpg)\b", re.I); norm = lambda n: n.replace("\\", "/").strip().lower()

def refs(d):
    """the names in the reference table (RERL) of a compiled resource"""
    if len(d) < 16: return []
    off, n = struct.unpack_from("<II", d, 8); out = []
    if n > 64 or 8 + off + 12 * n > len(d): return []
    for i in range(n):
        p = 8 + off + 12 * i
        if d[p:p + 4] == b"RERL":
            at = p + 4 + struct.unpack_from("<I", d, p + 4)[0]; o, c = struct.unpack_from("<II", d, at)
            for j in range(c): q = at + o + 16 * j + 8; s = q + struct.unpack_from("<q", d, q)[0]; out.append(norm(d[s:d.index(b"\0", s)].decode("latin1")))
    return out
def texts(v):
    if isinstance(v, str): yield v
    elif isinstance(v, (list, tuple, dict)):
        for q in v.values() if isinstance(v, dict) else v: yield from texts(q)
def events(text):
    """{name: block} of a .vsndevts source"""
    return {q[1]: q[0] for q in re.finditer(r'^\t"([\w.]+)" = *\r?\n\t\{\r?\n.*?^\t\}\r?\n', text, re.M | re.S)}
def used_events(addon, name):
    """the sound events of this map: named in its script or its entities. {name: block}"""
    base = os.path.join(CONTENT, addon); p = os.path.join(base, "soundevents", "soundevents_addon.vsndevts")
    if not os.path.exists(p): return {}
    all_ = events(open(p, encoding="utf8").read()); text = "\n".join(t for E in vmap.parts(os.path.join(base, "maps", name + ".vmap")) for x in E if x["t"] != "$prefix_element$" for t in texts(x["a"]) if "." in t)
    for n in {name} | set(re.findall(r"maps/scripts/(\w+)\.vjs", text)):        # the hub has one script for each game
        js = os.path.join(base, "maps", "scripts", n + ".js"); text += open(js, encoding="utf8").read() if os.path.exists(js) else ""
    groups = {e.split(".")[0] for e in all_ if e in text}; return {e: b for e, b in all_.items() if e.split(".")[0] in groups}       # whole group: a script may put names together
def needs(addon, name):
    """(files of the addon that the map needs {path: size}, names that are nowhere)"""
    root = os.path.join(GAME, addon); have = {}
    for d, _, fs in os.walk(root):
        for f in fs: r = os.path.relpath(os.path.join(d, f), root).replace("\\", "/"); have[r.lower()] = r
    valve = set()
    for part in ("csgo", "core"): valve |= {n.lower() for n, *_ in vpk.read(os.path.join(CS2, "game", part, "pak01_dir.vpk"))}
    inside = vpk.contents(os.path.join(root, "maps", name + ".vpk")); own = {n.lower() for n in inside}; todo = [r for n, d in inside.items() if n.endswith("_c") for r in refs(d)]
    base = os.path.join(CONTENT, addon); src = [t for E in vmap.parts(os.path.join(base, "maps", name + ".vmap")) for x in E if x["t"] != "$prefix_element$" for t in texts(x["a"])]
    for f in (f"maps/scripts/{name}.js", f"panorama/layout/custom_game/{name}.xml", f"panorama/styles/custom_game/{name}.css"):
        p = os.path.join(base, f)
        if os.path.exists(p): src.append(open(p, encoding="utf8").read()); todo.append(norm(f).replace(".js", ".vjs").replace(".xml", ".vxml").replace(".css", ".vcss"))
    src += used_events(addon, name).values(); todo += [norm(f) for t in src for f in FILES.findall(t)]
    if "soundevents/soundevents_addon.vsndevts_c" in have: todo.append("soundevents/soundevents_addon.vsndevts")
    got, seen, miss = {f"maps/{name}.vpk": 0}, set(), set()
    while todo:
        n = todo.pop()
        if n in seen: continue
        seen.add(n); c = n + "_c"
        q = re.fullmatch(r"panorama/layout/custom_game/(\w+)\.vxml", n)
        if q:        # a screen names its style and pictures only in the source. Without this the hub was packed with eight menus without a look (2026-12-27)
            todo.append(f"panorama/styles/custom_game/{q[1]}.vcss")
            for f in (f"layout/custom_game/{q[1]}.xml", f"styles/custom_game/{q[1]}.css"):
                f = os.path.join(base, "panorama", f)
                if os.path.exists(f): t = open(f, encoding="utf8").read(); todo += [f"panorama/images/{norm(i)}_{e.lower()}.vtex" for i, e in re.findall(r"\{images\}/([\w/]+)\.(png|jpg)", t)] + [f"panorama/styles/{norm(i)}.vcss" for i in re.findall(r"panorama/styles/([\w/]+)\.v?css", t)]
        if c in own: continue
        if c in have:
            got[have[c]] = 0
            if not n.endswith(".vsndevts"): todo += refs(open(os.path.join(root, have[c]), "rb").read())
        elif c not in valve and n not in valve: miss.add(n)
    if "addoninfo.txt" in have: got["addoninfo.txt"] = 0
    return {f: os.path.getsize(os.path.join(root, f)) for f in got}, miss
if __name__ == "__main__":
    addon = sys.argv[1]
    for m in sys.argv[2:]:
        got, miss = needs(addon, m); kinds = collections.Counter()
        for f, s in got.items(): kinds[f.split("/")[0]] += s
        print(f"== {m}: {sum(got.values()) / 1e6:.1f} MB in {len(got)} files   " + ", ".join(f"{k} {v / 1e6:.1f}" for k, v in kinds.most_common()))
        for f, s in sorted(got.items(), key=lambda q: -q[1])[:12]: print(f"   {s / 1e6:6.2f}  {f}")
        if miss: print("   not found:", ", ".join(sorted(miss)[:12]))

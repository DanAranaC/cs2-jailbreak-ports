"""The lamps of fit_arcade.py (data/lamps.json) into the map. Last step of build_prefabs.sh.   python projects/arcade/fix_light9.py [OUT_FOLDER = only a trial]
Old lamps fade with the distance, lamps of CS2 with its square: every lamp gets its own strength, soft fill lamps in open air do the rest. Lamps with strength 0 go away.
Light boxes: flood_fill 0 as in Undertale. 1 skips the space behind closed doors, so doors and signs got their light from the wrong side.
79 fine light boxes around the parts that appear and disappear (make_piece_boxes.py): surf ramps, climbs, Strafe Jump, doors."""
import collections, json, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
from vmap import *
P = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6"; ENV, CUB = (os.path.join(P, f"jb_arcade_b6_{f}_prefab.vmap") for f in ("environment", "cubemaps"))
out = lambda f: os.path.join(sys.argv[1], os.path.basename(f)) if len(sys.argv) > 1 else f
src = lambda f: out(f) if len(sys.argv) > 1 and os.path.exists(out(f)) else f
SCALE = 1.08; did = collections.Counter(); m = load(src(ENV)); E = m["E"]; L = json.load(open(os.path.join(HERE, "data", "lamps.json"))); old = {tuple(round(q) for q in x[8:11]): x for x in L if not x[7]}; gone = set(); proto = None      # x[8:11] = where the original has it, x[:3] = away from the wall
def dress(e, x):
    for k, v in (("brightness_lumens", round(x[3] * SCALE)), ("range", 6000), ("size_params", "16.0 24.0 0.15"), ("color", "%d %d %d" % tuple(x[4:7]))): setp(E, e, k, v)
for i, e in entities(E):
    if cls(E, e) != "light_omni2": continue
    x = old.get(tuple(round(q) for q in origin(e))); assert x, ("lamp not in lamps.json, run fit_arcade.py again", origin(e))
    if x[3] == 0: gone.add(i); did["lamp away"] += 1; continue
    set_origin(e, *x[:3]); dress(e, x); did["lamp"] += 1; proto = proto or i
W = world(E)["a"]["children"][1]; top = max(struct.unpack("<i", e["a"]["nodeID"][1])[0] for e in E if "nodeID" in e["a"])
for x in L:
    if not x[7]: continue
    k = clone(E, proto, top); top += 1 + sum("nodeID" in q["a"] for q in E[k + 1:]); set_origin(E[k], *x[:3]); dress(E[k], x); W.append(k); did["fill lamp"] += 1
drop_nodes(m, gone); compact(m); save_checked(m, out(ENV))
m = load(src(CUB)); E = m["E"]
for i, e in entities(E):
    if cls(E, e) == "env_combined_light_probe_volume": setp(E, e, "flood_fill", "0"); did["light box"] += 1
for lo, hi, v, pos in json.load(open(os.path.join(HERE, "data", "piece_boxes.json"))): e = E[add_probe_volume(E, pos, lo, hi, f"{v}.0", "1")]; setp(E, e, "flood_fill", "0"); did["box for parts"] += 1
save_checked(m, out(CUB)); print(dict(did))

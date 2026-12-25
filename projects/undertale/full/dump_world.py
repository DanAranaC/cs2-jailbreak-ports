"""Writes WORK/world.json for the simulator: every brush as planes, so that walls, floors and closed doors block like in the map.
    python -I dump_world.py"""
import json, os, pickle, re
WORK = r"C:\Joao\undertale_import"; D = pickle.load(open(os.path.join(WORK, "map.pkl"), "rb")); KV = [dict(e) for e in D["ents"]]; out = []
for x in D["brushes"]:
    e = KV[x["ent"]]; c = e["classname"]; mats = {f["m"] for f in x["f"]}
    if c.startswith("trigger_") or c in ("func_buyzone", "func_clip_vphysics") or x["c"] & 0x20000020: continue
    clip = all(re.match("tools/toolsplayerclip|tools/toolsinvisible", m) for m in mats); P = [p for f in x["f"] for p in f["p"]]
    out.append([x["ent"], int(clip) + 2 * int(c == "func_brush" and e.get("Solidity") == "1" or c in ("func_rotating",)), [round(min(p[a] for p in P), 2) for a in range(3)] + [round(max(p[a] for p in P), 2) for a in range(3)], [[round(v, 5) for v in f["n"]] + [round(f["d"], 3)] for f in x["f"]]])
json.dump(out, open(os.path.join(WORK, "world.json"), "w"), separators=(",", ":")); print(len(out), "pieces")

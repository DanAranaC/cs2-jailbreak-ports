"""Light of play test 7: shadows of things that are not there, and rooms without a light box. Last step of build_prefabs.sh.   python projects/arcade/fix_playtest8.py [OUT_FOLDER = only a trial]
1. func_brush: in the original none of them cast a baked shadow (vrad_brush_cast_shadows 0). The importer made all of them lightmapstatic 1, so the hidden Colors ladders, the cell games
   and all three difficulties of the surf ramps at once darkened their rooms (shadow_owner.py shows it). Now 0.
2. Carpets, signs, arrows and rocks that never change were func_brush too. Entities take their light from the light boxes, not from the lightmap: visible edges. Now part of the world.
3. Light boxes for the 47% of the map that had none of their own (make_light_boxes.py), level -1: below the boxes of the rooms, above the map-wide one.
4. Dual Berettas and Revolver in the armory: the pose "dropped". Without a pose both Berettas and their holster (a black box) lie on top of each other, and the speed loader of the Revolver shows."""
import collections, json, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
from vmap import *
P = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6"; ENV, CUB, GAME = (os.path.join(P, f"jb_arcade_b6_{f}.vmap") for f in ("environment_prefab", "cubemaps_prefab", "gameplay"))
out = lambda f: os.path.join(sys.argv[1], os.path.basename(f)) if len(sys.argv) > 1 else f
did = collections.Counter(); m = load(ENV); E = m["E"]; W = world(E); gone = set()
for i, e in entities(E):
    if cls(E, e) != "func_brush": continue
    kids = [k for k in e["a"]["children"][1] if E[k]["t"] == "CMapMesh"]; mats = {x for k in kids for x in mesh_of(E, E[k])["materials"][1]}
    fixed = not name(E, e) and getp(E, e, "Solidity") == "1" and getp(E, e, "StartDisabled") == "0" and not getp(E, e, "parentname") and not connections(E, e) and not any("water" in x for x in mats)
    if fixed:
        assert kids == [k for k in e["a"]["children"][1]] and vec(e["a"]["angles"][1]) == (0, 0, 0), i
        for k in kids: a = E[k]["a"]; a["physicsType"][1] = "none"; a["visexclude"][1] = b"\1"; a["disableShadows"][1] = struct.pack("<i", 1); W["a"]["children"][1].append(k)
        e["a"]["children"][1] = []; gone.add(i); did["now world"] += 1; did["meshes now world"] += len(kids)
    elif getp(E, e, "lightmapstatic") == "1": setp(E, e, "lightmapstatic", "0"); did["no baked shadow"] += 1
drop_nodes(m, gone); compact(m); save_checked(m, out(ENV))
m = load(CUB); E = m["E"]; old = {i for i, e in entities(E) if cls(E, e) == "env_combined_light_probe_volume" and origin(e)[0] > 1152 and origin(e)[0] < 1408 and -1184 < origin(e)[1] < -928 and float(getp(E, e, "box_mins").split()[2]) + origin(e)[2] < -16000}
assert len(old) == 1; drop_nodes(m, old); compact(m); E = m["E"]            # the narrow box in the shaft of Strafe Jump
for lo, hi, v, pos in json.load(open(os.path.join(HERE, "data", "light_boxes.json"))): add_probe_volume(E, pos, lo, hi, f"{v}.0", "0" if lo[2] < -16000 else "-1"); did["light box"] += 1
save_checked(m, out(CUB)); m = load(GAME); E = m["E"]
for i, e in entities(E):
    if cls(E, e).startswith("prop_dynamic") and getp(E, e, "model").endswith(("weapon_pist_elite.vmdl", "weapon_pist_revolver.vmdl")):
        for k, v in (("use_animgraph", "0"), ("StartingAnim", "dropped"), ("IdleAnim", "dropped")): setp(E, e, k, v)
        did["gun with a pose"] += 1
assert did["gun with a pose"] == 2; save_checked(m, out(GAME)); print(dict(did))

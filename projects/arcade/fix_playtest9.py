"""Play test 8 (light10). Last step of build_prefabs.sh.   python projects/arcade/fix_playtest9.py [OUT_FOLDER = only a trial]
1. Signs and posters are "displacements" in the original: thin but solid. The importer made them walk-through, so the way to the Lunge secret was gone (top edge of the Rocket Tron sign, down to the top edge
   of the Simpsons poster, where the original has a "no fall damage" zone, along it to the secret). Solid again, all of them (tools/bsp_disp.py lists them).
2. Surf ramps: the fixed pieces had light from the lightmap, the pieces per difficulty from light points = spots, dark triangles, steps. Now all have one material without light (jb_arcade/ramp_light) whose picture
   holds soft light, calculated from the light of the original ramps with a wide blur. Same place = same brightness, on every piece.
3. Light boxes whose edge cut a door or a sign (box_edges.py): a rectangle on the armory door.
4. Reflections: the armory is pink and red, so metal was pink. One env_cubemap_box over the whole map, its picture taken between grey bricks.
5. The virus of CSG.ari.O."""
import collections, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); sys.path[:0] = [HERE, os.path.join(ROOT, "tools")]; os.chdir(ROOT)
import numpy as np
from PIL import Image
from vmap import *
from vmap import _corner
from dump import D
import bsp_disp, original_light, box_edges
ADDON = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade"; BSP = "work/arcade/bsp/jb_arcade_b6.bsp"
ENV, CUB, GAME = (D + f + ".vmap" for f in ("environment_prefab", "cubemaps_prefab", "gameplay")); out = lambda f: os.path.join(sys.argv[1], os.path.basename(f)) if len(sys.argv) > 1 else f
did = collections.Counter(); m = load(ENV); E = m["E"]; own = {k: e for i, e in entities(E) for k in e["a"]["children"][1]}
# 1. signs
signs = [(x["points"].reshape(-1, 3).min(0), x["points"].reshape(-1, 3).max(0)) for x in bsp_disp.read(BSP)]
for i, e in enumerate(E):
    if e["t"] != "CMapMesh" or i in own or e["a"]["physicsType"][1] != "none": continue
    if not stream(E, mesh_of(E, e), "vertexData", "position"): continue
    lo, hi = map(np.array, bounds(E, e))
    if any(np.all(np.abs(lo - a) < 1.6) and np.all(np.abs(hi - b) < 1.6) for a, b in signs): e["a"]["physicsType"][1] = "default"; did["solid sign"] += 1
assert did["solid sign"] >= 60, did
# 2. light of the ramps
RAMP = "materials/jb_arcade/surf_ramp.vmat"; NEW = "materials/jb_arcade/ramp_light.vmat"; TILE = 16; WIDE = 64; BLUR = 260.
O = original_light.original(BSP); O = O[(O[:, 1] > 3200) & (O[:, 2] < -560) & (O[:, 5] > .5) & (O[:, 5] < .68) & (O[:, 0] > -2600)]; print("light samples on ramps", len(O), "5 50 95 %", np.percentile(O[:, 6], [5, 50, 95]).round(3))
q = np.floor(O[:, :3] / 128).astype(int); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); S = np.stack([np.bincount(inv, O[:, k]) / n for k in range(3)], 1); W = np.bincount(inv, np.clip(O[:, 6], .08, 1.1)) / n
def light(P):
    d = (P ** 2).sum(1)[:, None] + (S ** 2).sum(1)[None] - 2 * P @ S.T; w = 1 / (1 + np.maximum(d, 0) / BLUR ** 2) ** 2; return (w * W).sum(1) / w.sum(1)
def shade(n):       # a little darker on one side, so the shape stays visible
    return .4 if n[2] < -.3 else .7 if abs(n[2]) < .2 else 1 + .09 * np.sign(n[1] + .9 * n[0])
page = np.ones((WIDE * TILE, WIDE * TILE)); at = 0; done = []
for i, e in enumerate(E):
    if e["t"] != "CMapMesh": continue
    who = own.get(i); me = mesh_of(E, e)
    if RAMP not in me["materials"][1] or (who and getp(E, who, "rendermode") == "kRenderNone") or (not who and e["a"]["physicsType"][1] != "none"): continue
    o = np.array(origin(e)); V = [np.array(vec(p)) + o for p in stream(E, me, "vertexData", "position")]; U = stream(E, me, "faceVertexData", "texcoord"); mi = stream(E, me, "faceData", "materialindex"); r = me["materials"][1].index(RAMP)
    for f, L in loops(me):
        if struct.unpack("<i", mi[struct.unpack("<i", me["faceDataIndices"][1][f])[0]])[0] != r: continue
        P = np.array([V[_corner(me, g)[0]] for g in L]); nn = np.array(normal([tuple(p) for p in P])); a = P[1] - P[0] if np.linalg.norm(P[1] - P[0]) > .1 else P[2] - P[0]; a = a / np.linalg.norm(a); b = np.cross(nn, a); s, t = (P - P[0]) @ a, (P - P[0]) @ b
        s0, s1, t0, t1 = s.min(), max(s.max(), s.min() + 1), t.min(), max(t.max(), t.min() + 1); x, y = at % WIDE * TILE, at // WIDE * TILE; at += 1; k = (np.arange(TILE) - 1.5) / (TILE - 4)      # texel 2 .. TILE-2 = the face, a margin around it
        gs, gt = np.meshgrid(s0 + (s1 - s0) * k, t0 + (t1 - t0) * k); page[y:y + TILE, x:x + TILE] = (light(P[0] + gs.reshape(-1, 1) * a + gt.reshape(-1, 1) * b) * shade(nn)).reshape(TILE, TILE)
        for g, u, v in zip(L, s, t): U[_corner(me, g)[1]] = struct.pack("<2f", (x + 2 + (u - s0) / (s1 - s0) * (TILE - 4)) / page.shape[1], (y + 2 + (v - t0) / (t1 - t0) * (TILE - 4)) / page.shape[0])
        done.append(page[y:y + TILE, x:x + TILE].mean()); did["ramp face"] += 1
    me["materials"][1][r] = NEW
assert at <= WIDE * WIDE, at
top = page[:at // WIDE * TILE + TILE][page[:at // WIDE * TILE + TILE] < 1].max(); BASE = (np.array([.149020, .176471, .266667]) ** 2.2 * 2.2 * top ** .6) ** (1 / 2.2); g = np.clip((page / top) ** .6, 0, 1);       # ** .6: less difference between dark and bright. The tint of a material is a screen colour: a linear one was darkened twice = black ramps
 im = np.where(g <= .0031308, g * 12.92, 1.055 * g ** (1 / 2.4) - .055)
T = os.path.join(ADDON, "materials", "jb_arcade") if len(sys.argv) < 2 else sys.argv[1]; Image.fromarray((im * 255).round().astype(np.uint8)).convert("RGB").save(os.path.join(T, "ramp_light.tga"))
open(os.path.join(T, "ramp_light.vmat"), "w", newline="\n").write('"Layer0"\n{\n\t"shader"\t\t"csgo_unlitgeneric.vfx"\n\t"TextureColor"\t\t"materials/jb_arcade/ramp_light.tga"\n\t"g_vColorTint"\t\t"[%.6f %.6f %.6f 0.000000]"\n\t"SystemAttributes"\n\t{\n\t\t"PhysicsSurfaceProperties"\t\t"rock"\n\t}\n}\n' % tuple(BASE))
if len(sys.argv) < 2:       # the map build does not compile new materials by itself
    import subprocess; r = subprocess.run([ADDON.split("\\content\\")[0] + r"\game\bin\win64\resourcecompiler.exe", "-nop4", "-f", "-i", os.path.join(T, "ramp_light.vmat")], capture_output=True, stdin=subprocess.DEVNULL); assert b" 0 failed" in r.stdout, r.stdout[-600:]
print("ramp light 5 50 95 %", np.percentile(done, [5, 50, 95]).round(3)); compact(m); save_checked(m, out(ENV))
# 3. light boxes that cut a part
m = load(CUB); C = m["E"]; skip = lambda c, n: c in ("func_rotating", "func_tanktrain", "func_movelinear", "func_tracktrain") or n.startswith(("by_", "surf_easy", "surf_medium", "surf_hard"))
PT = [(L, H) for c, n, L, H in box_edges.parts() if not skip(c, n)]; PL, PH = (np.array(x) for x in zip(*PT))
vol = [[i, *b] for (i, e), b in zip([(i, e) for i, e in entities(C) if cls(C, e) == "env_combined_light_probe_volume"], box_edges.boxes())]; start = {v[0]: (v[1].copy(), v[2].copy(), v[3]) for v in vol}
import time; clock = time.time(); print('seconds for step 3:', end=' ')
def score(vol):
    lo, hi, lev = np.array([v[1] for v in vol]), np.array([v[2] for v in vol]), np.array([v[3] for v in vol]); hit = np.all(lo[None] < PH[:, None] - 1, -1) & np.all(hi[None] > PL[:, None] + 1, -1); full = hit & np.all(lo[None] <= PL[:, None] + 1, -1) & np.all(hi[None] >= PH[:, None] - 1, -1)
    top = np.where(full, lev[None], -9).max(1); bad = hit & ~full & (lev[None] >= top[:, None]); return bad, full, top
bad, full, top = score(vol); print(len(PT), "parts,", len(vol), "boxes; cut by a light box before", int(bad.any(1).sum())); fresh = []
for turn in range(400):
    bad, full, top = score(vol); cutters = np.flatnonzero(bad.any(1)); now = len(cutters)
    if not now: break
    best = None
    for p in cutters:
        j = int(np.flatnonzero(bad[p])[0]); v = vol[j]; ideas = []
        if v[3] >= 1 and not np.any(full[:, j] & (np.where(np.arange(len(vol))[None] != j, full * (np.array([x[3] for x in vol])[None] >= 1), False).sum(1) == 0)): ideas.append(("box not needed", [x for x in vol if x is not v]))       # every part in it has another fine box
        lo, hi = np.minimum(v[1], PL[p] - 6), np.maximum(v[2], PH[p] + 6)
        if v[3] >= 1 and np.max(np.maximum(v[1] - lo, hi - v[2])) <= 160: ideas.append(("box bigger", [x if x is not v else [v[0], lo, hi, *v[3:]] for x in vol]))
        for t in [x for k, x in enumerate(vol) if full[p, k] and x[3] == top[p] and x[3] >= 1][:2]: ideas.append(("box first", [x if x is not t else [*t[:3], v[3] + 1, *t[4:]] for x in vol]))
        ideas.append(("box of its own", vol + [[None, PL[p] - 6, PH[p] + 6, max(v[3], top[p]) + 1, 24., (PL[p] + PH[p]) / 2]]))
        for cost, (what, new) in enumerate(ideas):
            n = int(score(new)[0].any(1).sum()) + .1 * cost
            if best is None or n < best[0]: best = n, what, new
        if best[0] < now: break
    if best[0] >= now: print("no better step, left", now); break
    vol = best[2]; did[best[1]] += 1
bad, _, _ = score(vol); LEFT = [(n, L.round().astype(int).tolist(), H.round().astype(int).tolist()) for (n, L, H), b in zip([(n, L, H) for c, n, L, H in box_edges.parts() if not skip(c, n)], bad.any(1)) if b]; print(LEFT[:12]); print("after", round(time.time() - clock), "s,", int(bad.any(1).sum())); keep = {v[0] for v in vol if v[0] is not None}; gone = {i for i in start if i not in keep}; r3 = lambda a: " ".join(f"{x:g}" for x in np.round(a, 3))
for v in vol:
    if v[0] is None: continue
    e = C[v[0]]; lo, hi, lev = start[v[0]]; o = np.array(origin(e))
    if np.any(lo != v[1]) or np.any(hi != v[2]): setp(C, e, "box_mins", r3(v[1] - o)); setp(C, e, "box_maxs", r3(v[2] - o))
    if lev != v[3]: setp(C, e, "indoor_outdoor_level", str(int(v[3])))
for v in vol:
    if v[0] is None: add_probe_volume(C, tuple(np.round(v[5], 1)), tuple(v[1]), tuple(v[2]), "24.0", str(int(v[3])))
# 4. grey reflections. The box counts from its own origin, so the picture can be taken anywhere
GREY = np.array([864., 48, -88]); lo, hi = np.array([-4600., -6800, -16110]), np.array([6100., 7300, 16040])
add_point_entity(C, dict(classname="env_cubemap_box", targetname="", StartDisabled="0", bakenearz="2.0", bakefarz="4096.0", moveable="0", box_mins=r3(lo - GREY), box_maxs=r3(hi - GREY), indoor_outdoor_level="9", edge_fade_dists="0 0 0"), tuple(GREY)); did["grey reflection"] += 1
drop_nodes(m, gone); compact(m); save_checked(m, out(CUB))
# 5. virus
m = load(GAME); G = m["E"]; assert not any(name(G, e) == "piece_virus_maker" for i, e in entities(G)); at = (2048 + 40 * 5, -3064, -1100)
add_point_entity(G, {"classname": "prop_dynamic_override", "targetname": "piece_virus", "model": "models/jb_arcade/pieces/virus.vmdl", "solid": "0", "disableshadows": "1", "skin": "0", "fademindist": "-1", "fadescale": "1", "rendercolor": "255 255 255", "renderamt": "255"}, at)
add_point_entity(G, {"classname": "point_template", "targetname": "piece_virus_maker", "Template01": "piece_virus", "spawnflags": "2"}, at); did["virus"] += 1; save_checked(m, out(GAME)); print(dict(did))

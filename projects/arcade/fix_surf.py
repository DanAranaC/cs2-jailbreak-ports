"""Map side of the surf ramps, made like Undertale's (docs/7-surf-and-movement.md). Runs after fix_playtest6.py. Always starts from its own backup.
    python projects/arcade/fix_surf.py
The importer had merged the curves into big meshes: bots at 1000 units per second stopped dead at the joints. Now every original piece is an own convex hull in a func_brush.
The ramps that are always there keep their visible mesh (without collision), so the baked light stays right; their hulls are invisible. The pieces per difficulty are func_brush already."""
import collections, os, shutil, struct, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
from meshgen import *; from surf import pieces, lift, MODES
F = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6\jb_arcade_b6_environment_prefab.vmap"
BD = r"C:\Joao\arcade_import\before_surf"; B = os.path.join(BD, os.path.basename(F)); os.makedirs(BD, exist_ok=True); did = collections.Counter()
if not os.path.exists(B): shutil.copy2(F, B)
b = Builder.__new__(Builder); b.m = load(B); E = b.E = b.m["E"]; b.kids = world(E)["a"]["children"][1]; b._seen = b._top = 0
RAMP = "materials/jb_arcade/surf_ramp.vmat"; ROCK = "materials/jb_arcade/rock.vmat"; original = {p["id"]: p for p in pieces(False) if p["id"] != 9640}; R = pieces(); owner = {}
for i, e in entities(E):
    for k in e["a"]["children"][1]: owner[k] = i
near = lambda a, c, d=.6: all(abs(x - y) < d for x, y in zip(a, c))
brushes = {p["id"]: k for p in original.values() if p["name"] for k in owner if E[k]["t"] == "CMapMesh" and name(E, E[owner[k]]) == p["name"] and all(near(x, p[y]) for x, y in zip(bounds(E, E[k]), ("lo", "hi"))) and RAMP in mesh_of(E, E[k])["materials"][1]}
# 1. pieces per difficulty: hulls, steps closed. Two pieces of a corner have the same box: both get the same correction
todo = {k: i for i, k in brushes.items()}; same = collections.defaultdict(list)
for k in owner:
    if E[k]["t"] == "CMapMesh" and name(E, E[owner[k]]) in MODES and RAMP in mesh_of(E, E[k])["materials"][1]:
        p = next(p for p in original.values() if p["name"] == name(E, E[owner[k]]) and all(near(x, p[y]) for x, y in zip(bounds(E, E[k]), ("lo", "hi"))))
        o = origin(E[k]); V = stream(E, mesh_of(E, E[k]), "vertexData", "position")
        V[:] = [pvec(q[0], q[1], q[2] + lift(p, [q[0] + o[0], q[1] + o[1]])) for q in map(vec, V)]; E[k]["a"]["physicsType"][1] = "convex_single"; did["difficulty piece"] += 1
# 2. ramps that are always there
fixed = [p for p in R if not p["name"]]; hull = [(p["lo"], p["hi"], [(f["n"], sum(x * y for x, y in zip(f["n"], f["p"][0]))) for f in p["faces"]]) for p in fixed]
inside = lambda q: any(all(sum(x * y for x, y in zip(n, q)) < d + 1.5 for n, d in P) for lo, hi, P in hull)
for k in list(b.kids):
    if E[k]["t"] == "CMapMesh" and {RAMP, ROCK} & set(mesh_of(E, E[k])["materials"][1]) and E[k]["a"]["physicsType"][1] != "none":
        o = origin(E[k]); V = [[x + y for x, y in zip(vec(q), o)] for q in stream(E, mesh_of(E, E[k]), "vertexData", "position")]; n = sum(map(inside, V))
        if n == len(V): E[k]["a"]["physicsType"][1] = "none"; did["visible mesh without collision"] += 1
        elif RAMP in mesh_of(E, E[k])["materials"][1]: did[f"left alone: {n} of {len(V)} corners on a ramp, {[round(x) for x in o]}"] += 1
b._mesh = clone(E, next(iter(brushes.values()))); b._ent = clone(E, owner[next(iter(brushes.values()))]); E[b._ent]["a"]["connectionsData"][1] = []; base = {a: v[1] for a, v in props(E, E[b._ent]).items()}
E[b._mesh]["a"]["visexclude"][1] = b"\1"; left = list(fixed); touch = lambda p, q: all(p["hi"][a] >= q["lo"][a] - 1 and p["lo"][a] <= q["hi"][a] + 1 for a in range(3))
while left:
    group = [left.pop(0)]
    for g in group:
        for r in [r for r in left if touch(g, r)]: group.append(r); left.remove(r)
    kv = {**base, "targetname": "surf_ramp_hulls", "rendermode": "kRenderNone", "renderamt": "0", "disableshadows": "1", "lightmapstatic": "0", "vrad_brush_cast_shadows": "0", "StartDisabled": "0"}
    b.link(b.brush_entity(kv, [b.mesh([(f["n"], [tuple(q) for q in f["p"]], 0) for f in p["faces"]], [RAMP], "convex_single") for p in group])); did["func_brush"] += 1; did["hull"] += len(group)
# 3. the curve layers of the difficulty pieces: own invisible func_brush with the same name, so it switches together with them
#    2246 + 2245 are one long piece in surf.py: the two old ones are only to look at
for i in (2246, 2245): E[brushes[i]]["a"]["physicsType"][1] = "none"
for m in MODES:
    P = [p for p in R if p["name"] == m and (p["id"] >= 20000 or p["id"] == 2245) and m]
    if P: b.link(b.brush_entity({**base, "targetname": m, "rendermode": "kRenderNone", "renderamt": "0", "disableshadows": "1", "lightmapstatic": "0", "vrad_brush_cast_shadows": "0"}, [b.mesh([(f["n"], [tuple(q) for q in f["p"]], 0) for f in p["faces"]], [RAMP], "convex_single") for p in P])); did[f"curve layers {m}"] += len(P)
compact(b.m); save_checked(b.m, F); print(dict(did))

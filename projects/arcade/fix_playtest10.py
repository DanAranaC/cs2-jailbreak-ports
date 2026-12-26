"""Play test 9 (light12). Last step of build_prefabs.sh.   python projects/arcade/fix_playtest10.py [OUT_FOLDER = only a trial]
The way to the Lunge secret: the two ledges of the original are 64 units above each other. A perfect crouch jump in CS2 comes 1 unit higher than that (tests/engine_jumps.js), so nobody gets up.
Now five small steps of 32 units, side by side (nothing above the head), to the top edge of the Rocket Tron sign. Invisible edges make the sign (8 deep) and the way along the wall above the Simpsons poster wider;
that one goes from the corner to the secret without a hole. The trigger of the secret is wider too."""
import collections, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
from meshgen import *; from dump import D
out = lambda f: os.path.join(sys.argv[1], os.path.basename(f)) if len(sys.argv) > 1 else f; ENV, GAME = D + "environment_prefab.vmap", D + "gameplay.vmap"; did = collections.Counter()
b = Builder.__new__(Builder); b.m = load(ENV); E = b.E = b.m["E"]; b.kids = world(E)["a"]["children"][1]; b._seen = b._top = 0
old = [i for i in b.kids if E[i]["t"] == "CMapMesh" and stream(E, mesh_of(E, E[i]), "vertexData", "position") and any(all(abs(p - q) < .6 for x, y in zip(bounds(E, E[i]), w) for p, q in zip(x, y)) for w in (((1755, -2351, 24), (1771, -2350, 28)), ((1755, -2351, -40), (1787, -2350, -36))))]
assert len(old) == 2, old; proto = old[0]; b._mesh = proto
steps = old + [b.clone(proto) for _ in range(3)]
for n, i in enumerate(steps):
    e = E[i]; me = mesh_of(E, e); o = origin(e); V = stream(E, me, "vertexData", "position"); lo, hi = bounds(E, e); x, top = 1819 - 16 * n, -68 + 32 * n; new = ((x, -2351, top - 4), (x + 16, -2347, top)); c = [(p + q) / 2 for p, q in zip(*new)]
    V[:] = [pvec(*[(new[1][a] if q[a] + o[a] > (lo[a] + hi[a]) / 2 else new[0][a]) - c[a] for a in range(3)]) for q in map(vec, V)]; set_origin(e, *c); e["a"]["physicsType"][1] = "default"; did["step"] += 1
    if i not in b.kids: b.link(i)
ids = [i for i, e in entities(E) if name(E, e) == "surf_ramp_hulls"]; b._ent = b.clone(ids[0]); b._mesh = b.clone(E[ids[0]]["a"]["children"][1][0]); base = {a: v[1] for a, v in props(E, E[ids[0]]).items()}; MAT = mesh_of(E, E[b._mesh])["materials"][1][0]
for lo, hi in (((1243, -2351, 84), (1755, -2343, 92)), ((1024, -2351, -184), (1032, -1560, -176))):
    b.link(b.brush_entity({**base, "targetname": "secret_edge"}, [b.mesh(box(lo, hi), [MAT], "convex_single")])); did["invisible edge"] += 1
compact(b.m); save_checked(b.m, out(ENV))
m = load(GAME); E = m["E"]
for i, e in entities(E):
    if cls(E, e) != "trigger_once": continue
    for k in e["a"]["children"][1]:
        if E[k]["t"] != "CMapMesh": continue
        lo, hi = bounds(E, E[k])
        if abs(lo[0] - 1021) < 2 and abs(lo[1] + 1601) < 2: V = stream(E, mesh_of(E, E[k]), "vertexData", "position"); mid = (lo[0] + hi[0]) / 2 - origin(E[k])[0]; V[:] = [pvec(q[0] + (12 if q[0] > mid else 0), q[1], q[2]) for q in map(vec, V)]; did["wider trigger"] += 1
assert did["wider trigger"] == 1, did; save_checked(m, out(GAME)); print(dict(did))

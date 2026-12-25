"""Checks vmap.py against real prefabs, writing only to a temporary folder:  python selftest.py PREFAB_FOLDER"""
import glob, os, sys, tempfile
from vmap import *

tmp = tempfile.mkdtemp()
for path in glob.glob(os.path.join(sys.argv[1], "*.vmap")):
    m = load(path); E = m["E"]; label = os.path.basename(path)
    with open(path, "rb") as f: assert dumps(m) == f.read(), label
    kids = world(E)["a"]["children"][1]; done = []
    if any(i in kids and not e["a"]["children"][1] for i, e in entities(E)):
        k = add_point_entity(E, {"classname": "point_script", "targetname": "selftest", "cs_script": "maps/scripts/x.vjs"}, (1, 2, 3)); done.append("entity")
        assert name(E, E[k]) == "selftest" and origin(E[k]) == (1, 2, 3)
    if any(cls(E, e) == "env_combined_light_probe_volume" for _, e in entities(E)):
        k = add_probe_volume(E, (10, 20, 30), (0, 0, 0), (100, 100, 100)); assert getp(E, E[k], "box_maxs") == "90 80 70"; done.append("volume")
    if any(e["t"] == "CMapMesh" and len(stream(E, mesh_of(E, e), "vertexData", "position")) == 8 and len(list(loops(mesh_of(E, e)))) == 6 and i in kids for i, e in enumerate(E)):
        k = add_box(E, (0, 0, 0), (200, 100, 50), "materials/dev/x.vmat", 128, 128); assert bounds(E, E[k]) == ([0, 0, 0], [200, 100, 50])
        fs = [(mat, p) for i, _, mat, p in faces(E) if i == k]; assert len(fs) == 6 and {x[0] for x in fs} == {"materials/dev/x.vmat"}
        for _, p in fs:
            c = [sum(q[j] for q in p) / len(p) - h for j, h in enumerate((100, 50, 25))]; assert sum(a * b for a, b in zip(normal(p), c)) > 0, "face points inwards"
        assert all(abs(x - 128) < .01 for f, L in list(loops(mesh_of(E, E[k])))[:6] for x in measure_uv(E, k, f) if abs(normal(next(p for i, g, _, p in faces(E) if i == k and g == f))[2]) < .5); done.append("box")
    n = len(E); victim = next((i for i in kids if E[i]["t"] == "CMapEntity"), None)
    if victim is not None: drop_nodes(m, {victim}); compact(m); assert len(m["E"]) < n; done.append("delete")
    save_checked(m, os.path.join(tmp, label)); print("OK", label, done)

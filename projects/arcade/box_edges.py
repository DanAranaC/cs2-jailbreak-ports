"""Which doors, signs and other parts are cut by the edge of a light box? The two halves then get different light = a rectangle on the door.   python projects/arcade/box_edges.py [CUBEMAPS.vmap]"""
import collections, json, sys; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
from vmap import *
from dump import D
def boxes(path=D + "cubemaps_prefab.vmap"):
    C = load(path)["E"]; out = []
    for i, e in entities(C):
        if cls(C, e) == "env_combined_light_probe_volume": o = np.array(origin(e)); out.append((o + [float(x) for x in getp(C, e, "box_mins").split()], o + [float(x) for x in getp(C, e, "box_maxs").split()], int(float(getp(C, e, "indoor_outdoor_level") or 0)), float(getp(C, e, "voxel_size")), o))
    return out
def parts():
    for f in ("environment_prefab", "gameplay"):
        E = load(D + f + ".vmap")["E"]
        for i, e in entities(E):
            if not cls(E, e).startswith("func_") or getp(E, e, "rendermode") == "kRenderNone": continue
            K = [k for k in e["a"]["children"][1] if E[k]["t"] == "CMapMesh"]; K = [k for k in K if not all("tools" in m for m in mesh_of(E, E[k])["materials"][1])]
            if K: yield cls(E, e), name(E, e), np.min([bounds(E, E[k])[0] for k in K], 0), np.max([bounds(E, E[k])[1] for k in K], 0)
def cut(B):
    out = []
    for c, n, L, H in parts():
        hit = [(b, bool(np.all(b[0] <= L + 1) and np.all(b[1] >= H - 1))) for b in B if np.all(b[0] < H - 1) and np.all(b[1] > L + 1)]; top = max((b[2] for b, whole in hit if whole), default=-9)
        P = [b for b, whole in hit if not whole and b[2] >= top]
        if P: out.append((c, n, L, H, top, P))
    return out
if __name__ == "__main__":
    B = boxes(*sys.argv[1:2]); X = cut(B); print("light boxes", len(B), "| parts cut by an edge", len(X))
    for c, n, L, H, top, P in X: print(c, n, L.round().astype(int).tolist(), H.round().astype(int).tolist(), "whole at level", top, "| cut by", [(b[0].round().astype(int).tolist(), b[1].round().astype(int).tolist(), b[2]) for b in P][:2])

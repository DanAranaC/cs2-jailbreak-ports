"""Do surf ramps that meet have the same brightness? Reads the map file and the painted pictures.   python projects/undertale/ramp_check.py [ADDON CONTENT FOLDER]"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np
from PIL import Image
from vmap import *
from vmap import _corner
A = sys.argv[1] if len(sys.argv) > 1 else r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_undertale"
E = load(os.path.join(A, "maps", "jb_undertale.vmap"))["E"]; pic = {}; P = []; faces = 0
for e in E:
    if e["t"] != "CMapMesh": continue
    me = mesh_of(E, e); R = {k: x for k, x in enumerate(me["materials"][1]) if "undertale_ramps" in x}
    if not R: continue
    o = np.array(origin(e)); V = stream(E, me, "vertexData", "position"); U = stream(E, me, "faceVertexData", "texcoord"); mi = stream(E, me, "faceData", "materialindex"); fd = me["faceDataIndices"][1]
    for f, L in loops(me):
        m = R.get(struct.unpack("<i", mi[struct.unpack("<i", fd[f])[0]])[0])
        if not m: continue
        p = np.array([np.array(vec(V[_corner(me, g)[0]])) + o for g in L]); n = np.array(normal([tuple(q) for q in p])); uv = np.array([struct.unpack("<2f", U[_corner(me, g)[1]]) for g in L]); assert uv.min() >= 0 and uv.max() <= 1, "outside of the picture"; faces += 1
        if not .3 < n[2] < .95: continue
        if m not in pic: pic[m] = (np.asarray(Image.open(os.path.join(A, m.replace(".vmat", "_color.png"))).convert("L")).astype(float) / 255) ** 2.2
        im = pic[m]; T = uv * im.shape[::-1]; c = T.mean(0)
        for q, t in zip(p, T): x, y = (t + (c - t) / np.linalg.norm(c - t) * 10).astype(int); P.append((*q, *n, im[y - 7:y + 8, x - 7:x + 8].mean()))
P = np.array(P); d = []
for p in P: j = (np.linalg.norm(P[:, :3] - p[:3], axis=1) < 4) & (P[:, 3:6] @ p[3:6] > .95); d.append((np.ptp(P[j, 6]) / p[6], *p[:3].round()))
v = np.array(d)[:, 0]; print("ramp faces", faces, "corners", len(P), "| step between pieces that meet: middle %.1f%%, 95 of 100 below %.1f%%, biggest %.1f%%" % tuple(100 * np.percentile(v, [50, 95, 100])), "at", max(d)[1:]); sys.exit(int(v.max() > .12))

"""Do surf ramp pieces that meet have the same brightness? Reads the painted light (fix_playtest9.py).   python projects/arcade/ramp_steps.py [FOLDER of a trial]"""
import os, sys; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
from PIL import Image
from vmap import *
from vmap import _corner
from dump import D
A = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\materials\jb_arcade"; F, T = (os.path.join(sys.argv[1], "jb_arcade_b6_environment_prefab.vmap"), sys.argv[1]) if len(sys.argv) > 1 else (D + "environment_prefab.vmap", A)
E = load(F)["E"]; im = np.asarray(Image.open(os.path.join(T, "ramp_light.tga")))[..., 0] / 255.; im = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4); P = []
for i, e in enumerate(E):
    if e["t"] != "CMapMesh" or not any("ramp_light" in x for x in mesh_of(E, e)["materials"][1]): continue
    me = mesh_of(E, e); r = next(k for k, x in enumerate(me["materials"][1]) if "ramp_light" in x); o = np.array(origin(e)); V = stream(E, me, "vertexData", "position"); U = stream(E, me, "faceVertexData", "texcoord"); mi = stream(E, me, "faceData", "materialindex"); fd = me["faceDataIndices"][1]
    for f, L in loops(me):
        if struct.unpack("<i", mi[struct.unpack("<i", fd[f])[0]])[0] != r: continue
        p = [np.array(vec(V[_corner(me, g)[0]])) + o for g in L]; n = normal([tuple(q) for q in p])
        if .3 < n[2] < .75:
            for g, q in zip(L, p): u, v = struct.unpack("<2f", U[_corner(me, g)[1]]); assert 0 <= u <= 1 and 0 <= v <= 1; P.append((*q, im[int(v * im.shape[0]), int(u * im.shape[1])], np.sign(n[1] + .9 * n[0])))
P = np.array(P); d = []
for p in P: j = (np.linalg.norm(P[:, :3] - p[:3], axis=1) < 4) & (P[:, 4] == p[4]); d.append(np.ptp(P[j, 3]) / p[3])
print("corners of ramps", len(P), "| step between pieces that meet: middle %.1f%%, 95 of 100 below %.1f%%, biggest %.1f%%" % tuple(100 * np.percentile(d, [50, 95, 100])))

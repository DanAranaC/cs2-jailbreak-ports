"""How close is every lamp to the walls, and is it covered by a light probe volume?  (needs numpy)

    python light_report.py ENVIRONMENT_PREFAB.vmap [CUBEMAPS_PREFAB.vmap]

Columns: position, lumens, distance to the nearest surface in -x +x -y +y -z +z, lumens / nearest distance squared.
More than about 0.25 burns a white circle into the wall. "NO ROOM VOLUME" = only the map-wide volume covers it: add one for that room.
"""
import sys
import numpy as np
from vmap import *

m = load(sys.argv[1]); E = m["E"]; tri = []
for _, _, mat, p in faces(E):
    if any(k in mat for k in ("clip", "trigger", "invisible", "skybox", "nodraw")): continue
    tri += [(p[0], p[k], p[k + 1]) for k in range(1, len(p) - 1)]
T = np.array(tri, float); A = T[:, 0]; e1 = T[:, 1] - A; e2 = T[:, 2] - A

def ray(o, d):
    """Distance from o along d to the first visible world face, inf if none."""
    o = np.array(o, float); d = np.array(d, float); d /= np.linalg.norm(d)
    h = np.cross(d, e2); a = (e1 * h).sum(1); ok = abs(a) > 1e-7; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = o - A; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ d); t = f * (e2 * q).sum(1)
    t = t[ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > .01)]
    return float(t.min()) if len(t) else float("inf")

AXES = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
if __name__ == "__main__":
    vols = []
    if len(sys.argv) > 2:
        V = load(sys.argv[2])["E"]
        for _, e in entities(V):
            if "probe" in cls(V, e) and float(getp(V, e, "indoor_outdoor_level", "0")) >= 0:
                o = origin(e); vols.append([[o[k] + float(getp(V, e, b).split()[k]) for k in range(3)] for b in ("box_mins", "box_maxs")])
    def line(e):
        o = origin(e); r = [ray(o, d) for d in AXES]; lm = float(getp(E, e, "brightness_lumens", "0")); k = lm / min(r) ** 2
        return " ".join(map(str, ([round(x) for x in o], round(lm), [round(x) if x < 1e6 else "-" for x in r], f"{k:.2f}", "TOO CLOSE" if k > .3 else "",
              "NO ROOM VOLUME" if vols and not any(all(a <= x <= b for a, x, b in zip(lo, o, hi)) for lo, hi in vols) else "")))
    from concurrent.futures import ThreadPoolExecutor  # 4 lamps at a time: same answers, sooner
    with ThreadPoolExecutor(4) as pool:
        for text in pool.map(line, [e for _, e in entities(E) if cls(E, e) == "light_omni2"]): print(text)

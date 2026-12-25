"""Which part of the map makes the baked shadow I am looking at?  (needs numpy)

    python projects/arcade/shadow_owner.py "x y z;pitch yaw" ["x y z;pitch yaw" ...]      the numbers of getpos

Shoots rays through the picture, and from every point they hit to the lamps. Says how much light each entity takes away.
"""
import sys, collections, json, os, subprocess; sys.path[:0] = ["projects/arcade", "tools"]
import numpy as np
from dump import D
D = os.environ.get("PREFABS", D)      # other copies: PREFABS=FOLDER/jb_arcade_b6_
from vmap import *

SUN = [-c for c in (np.cos(np.radians(70)) * np.cos(np.radians(33)), np.cos(np.radians(70)) * np.sin(np.radians(33)), -np.sin(np.radians(70)))]   # way to the sun: light_environment, angles 70 33 0
SKIP = ("clip", "trigger", "invisible", "visblocker")   # nodraw does block light in the bake
def scene(files=("environment_prefab", "gameplay"), everything=False):   # everything: also what should take no part in the bake
    tri, own, names, lamps = [], [], [], []
    for f in files:
        E = load(D + f + ".vmap")["E"]; owner = {}
        for i, e in entities(E):
            for k in e["a"]["children"][1]: owner[k] = e
            if cls(E, e).startswith("light_") and getp(E, e, "directlight") == "1" and getp(E, e, "enabled") == "1": lamps.append((*origin(e), float(getp(E, e, "brightness_lumens", "0")), float(getp(E, e, "range", "0"))))
        seen = {}
        for mesh, _, mat, p in faces(E):
            if any(s in mat for s in SKIP): continue
            e = owner.get(mesh)
            if "skybox" in mat: n = -1                     # a ray that reaches the sky is lit
            elif e is None: n = 0
            else:
                static = getp(E, e, "lightmapstatic", "0")
                if static != "1" and not everything: continue                       # takes no part in the bake
                key = (cls(E, e) + ("" if static == "1" else " (not baked)"), name(E, e), getp(E, e, "StartDisabled", "-"), tuple(round(x) for x in origin(e)))
                if key not in seen: seen[key] = len(names) + 1; names.append(key)
                n = seen[key]
            for k in range(1, len(p) - 1): tri.append((p[0], p[k], p[k + 1])); own.append(n)
    return np.array(tri, float), np.array(own), names, np.array(lamps)

def report(grid, names, nx):
    spots, lost, where = collections.Counter(), collections.Counter(), {}; pts = [q for q in grid if q]
    suns = collections.Counter()
    for on, P, free, part, day, shade, tri in pts:
        for w in shade: suns[w] += 1; where.setdefault(w, P)
        for w, x in part.items():
            w = int(w); share = x / (free + x)
            if share > .1: spots[w] += 1; lost[w] += share; where.setdefault(w, P)
    light = sorted(q[2] for q in pts); print("  points", len(pts), " light: darkest %.3f, middle %.3f, brightest %.3f" % (light[0], light[len(light) // 2], light[-1]))
    for w, c in spots.most_common(12): print(f"   {c:4d} points darker, {lost[w] / c:.0%} of their light  ", *names[w - 1], " e.g.", where[w])
    for w, c in suns.most_common(12): print(f"   {c:4d} points lose the SUN  ", *names[w - 1], " e.g.", where[w])
    print("      lamps" + " " * nx + "sun: # = shines, letters = blocked by an entity, . = blocked by the world")
    for j in range(0, len(grid), nx): print("     ", "".join("?" if not q else "0123456789"[min(9, int(3 * q[2] ** .5 * 2))] for q in grid[j:j + nx]), "  ", "".join("?" if not q else " " if q[4] < 0 else "." if q[4] == 0 else "#" if not q[5] else chr(97 + q[5][0] % 26) for q in grid[j:j + nx]))   # the picture, 0 = black

if __name__ == "__main__":
    everything = "--all" in sys.argv; args = [a for a in sys.argv[1:] if a != "--all"]
    T, own, names, lamps = scene(everything=everything); nx, ny = 48, 28
    views = [[float(x) for x in a.replace(";", " ").split()][:5] for a in args]
    r = subprocess.run(["node", "projects/arcade/shadow_owner.mjs"], input=json.dumps({"tris": T.reshape(-1, 9).tolist(), "own": own.tolist(), "lamps": lamps.tolist(), "views": views, "nx": nx, "ny": ny, "sun": SUN}), capture_output=True, text=True, encoding="utf-8")
    if r.returncode: sys.exit(r.stderr)
    for a, g in zip(args, json.loads(r.stdout)): print(a); report(g, names, nx)

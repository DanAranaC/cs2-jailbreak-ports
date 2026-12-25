"""Finds the rooms that have no light box of their own and writes data/light_boxes.json (used by fix_playtest8.py).
The importer copied the env_cubemap boxes of the original, and those left gaps: only 53% of the walls had one. In a gap everything that is not world
(carpets, guns, hands, players) took its light from the map-wide box, which is far too coarse: dark squares and black knives.
    python -I tools/bsp_extract.py work/arcade/bsp/jb_arcade_b6.bsp FOLDER ; python projects/arcade/make_light_boxes.py FOLDER"""
import json, pickle, sys; sys.path[:0] = ["tools", "projects/arcade"]
from concurrent.futures import ProcessPoolExecutor
import numpy as np, rooms, original_light as ol
from dump import D
from vmap import *
REGIONS = [((-2700, 2700, -5600), (2700, 7300, 300)), ((-3300, -1300, -3200), (-600, 1300, -600)), ((-700, -4000, -1100), (6000, 4700, 1500)), ((-4700, -1800, -6900), (-3900, -100, -1800))]
FIXED = [((1008., -1328., -16090.), (1552., -784., -560.), 96)]      # the shaft of Strafe Jump: its old box covered only the middle quarter

def find(a):
    folder, lo, hi, lamps = a; W = [b for b in pickle.load(open(folder + "/map.pkl", "rb"))["brushes"] if b["ent"] == 0]
    X = [b for b in W if all(l < h2 and h > l2 for l, h, l2, h2 in zip(*rooms.bounds([b]), lo, hi))]
    return rooms.rooms(X, [q for q in lamps if all(a < x < b for a, x, b in zip(lo, q, hi))], (lo, hi))

if __name__ == "__main__":
    sys.argv = [sys.argv[0], D + "environment_prefab.vmap", *sys.argv[1:]]
    O = ol.original("work/arcade/bsp/jb_arcade_b6.bsp"); P = O[:, :3] + O[:, 3:6] * 40; E = load(D + "environment_prefab.vmap")["E"]; lamps = [origin(e) for _, e in entities(E) if cls(E, e).startswith("light_")]
    E = load(r"C:\Joao\arcade_import\before_surf\jb_arcade_b6_cubemaps_prefab.vmap")["E"]; have = []
    for _, e in entities(E):
        if cls(E, e) != "env_combined_light_probe_volume": continue
        o = np.array(origin(e)); a, b = (o + [float(x) for x in getp(E, e, k).split()] for k in ("box_mins", "box_maxs"))
        if b[0] - a[0] < 9000: have.append((a, b))
    inside = lambda B: np.any([np.all((P > a) & (P < b), 1) for a, b in B], 0)
    c = inside(have); print("covered before", c.mean().round(3)); out = [list(f) for f in FIXED]
    with ProcessPoolExecutor(4) as pool:
        for r in pool.map(find, [(sys.argv[2], lo, hi, lamps) for lo, hi in REGIONS]):
            for a, b in r:
                q = np.all((P > a) & (P < b), 1); new = (q & ~c).sum()
                if new < 40 or new < .02 * q.sum(): continue
                v = rooms.voxel(a, b); out.append([a, b, min(v, 64)])
    print("boxes", len(out), "points", sum(int(np.prod((np.array(b) - a) / v)) for a, b, v in out)); c |= inside([(np.array(a), np.array(b)) for a, b, _ in out]); print("covered after", c.mean().round(3))
    from light_report import ray, AXES                               # the reflection picture is taken at the place with the most open air
    rng = np.random.default_rng(1)
    for b in out:
        q = P[np.all((P > np.array(b[0]) + 8) & (P < np.array(b[1]) - 8), 1)]; q = q[rng.permutation(len(q))[:30]]; free = [min(min(ray(o, d), 2000) for d in AXES) for o in q]; b.append([round(float(x), 1) for x in q[int(np.argmax(free))]]); b.append(round(max(free)))
    print("open air around the pictures: least", min(b[4] for b in out)); [b.pop() for b in out]
    R = np.floor(P[~c] / 1024).astype(int); k, n = np.unique(R, axis=0, return_counts=True); print("still open", [((k[i] * 1024).tolist(), int(n[i])) for i in np.argsort(-n)[:8]])
    json.dump(out, open("projects/arcade/data/light_boxes.json", "w")); [print(*x) for x in out]

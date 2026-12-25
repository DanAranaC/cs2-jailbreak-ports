"""Light boxes around the parts that can appear and disappear (surf ramps, climbs, Strafe Jump, doors, signs with pictures). They are entities, so they take their light from points in the air.
Before: points 64 to 96 units apart, one ramp split over several boxes, some in the map-wide one = dark bands. Now one box per group, points 32 apart (24 for small ones), level 1 = used before all others.
    python projects/arcade/make_piece_boxes.py      writes data/piece_boxes.json: [low corner, high corner, distance of the points, free place in it]"""
import collections, json, sys; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np, fit_light as F
from vmap import *
from shadow_owner import scene, D
B = []
for f in ("environment_prefab", "gameplay"):
    E = load(D + f + ".vmap")["E"]; own = {k: e for i, e in entities(E) for k in e["a"]["children"][1]}; pts = collections.defaultdict(list)
    for m, _, mat, q in faces(E):
        if m in own and cls(E, own[m]) in ("func_brush", "func_door", "func_movelinear", "func_button") and not any(s in mat for s in ("clip", "trigger", "invisible", "nodraw", "visblocker")): pts[m] += q
    B += [(np.min(p, 0), np.max(p, 0)) for p in pts.values()]
print("parts", len(B)); B = [(l, h) for l, h in {tuple(np.round([*l, *h]).tolist()): (l, h) for l, h in B}.values()]
T, own, _, _ = scene(); k = own <= 0; tr = F.bvh(T[k]); g = np.random.default_rng(0); W = g.normal(size=(60, 3)); W /= np.linalg.norm(W, axis=1)[:, None]
size = lambda l, h: np.prod((h - l) / 32 + 3); BIG = np.array([2700., 2100, 1500]); G = [(l - 24, h + 24) for l, h in B]; change = True
def sees(a, b):      # nothing of the world between the middles: do not put two rooms into one box
    p, q = (a[0] + a[1]) / 2, (b[0] + b[1]) / 2; d = np.linalg.norm(q - p); return d < 1 or F.ray(*tr[:3], *p, *((q - p) / d), d, True)[1] < 0
while change:
    change = False; G.sort(key=lambda b: size(*b))
    for i in range(len(G)):
        best = None
        for j in range(len(G)):
            if j == i: continue
            l, h = np.minimum(G[i][0], G[j][0]), np.maximum(G[i][1], G[j][1])
            if np.any(h - l > BIG): continue
            cost = size(l, h) - size(*G[i]) - size(*G[j])
            if cost < 9000 and (best is None or cost < best[0]) and (cost < 0 or sees(G[i], G[j])): best = cost, j, (l, h)
        if best: G = [b for n, b in enumerate(G) if n not in (i, best[1])] + [best[2]]; change = True; break
out = []
for l, h in G:
    p = l + (h - l) * g.uniform(.05, .95, (400, 3)); r = np.full(400, 1e9)
    for v in W: r = np.minimum(r, F.cast(*tr[:3], p, np.tile(v, (400, 1)), 500.)[0])
    b = int(np.argmax(r)); v = 24 if np.max(h - l) < 500 else 32; out.append([l.round().tolist(), h.round().tolist(), v, p[b].round(1).tolist()])
n = [np.prod(np.ceil((np.subtract(q[1], q[0])) / q[2])) for q in out]; print("boxes", len(out), "points", int(sum(n)), "biggest", int(max(n))); json.dump(out, open("projects/arcade/data/piece_boxes.json", "w", newline="\n"))
for q in sorted(out, key=lambda q: -np.prod(np.subtract(q[1], q[0])))[:12]: print(q)

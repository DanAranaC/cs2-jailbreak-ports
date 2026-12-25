"""Light and rooms for hand made ports: where to put lamps, light probe volumes and reflection pictures. Needs numpy and scipy. Step 5 of docs/6-hand-conversion.md, example: projects/undertale/build_full.py
Brushes are the ones from tools/bsp_extract.py: dict(c = contents, f = [dict(n = normal, d = distance, p = points)])."""
import math
import numpy as np
NOT_SOLID = 0x30020     # contents: water, player clip, monster clip

def bounds(xs): P = [p for x in xs for f in x["f"] for p in f["p"]]; return tuple(min(p[a] for p in P) for a in range(3)), tuple(max(p[a] for p in P) for a in range(3))
def world_box(xs, S=32, more=2): lo, hi = bounds(xs); return tuple(S * (math.floor(v / S) - more) for v in lo), tuple(S * (math.ceil(v / S) + more) for v in hi)
def planes(xs): return [(np.array([f["n"] for f in x["f"]], float), np.array([f["d"] for f in x["f"]], float)) for x in xs if not x["c"] & NOT_SOLID]

def off_wall(o, walls, want=44):
    """A lamp close to a wall burns a spot into it in CS2 (light falls with the square of the distance; the old map stored at most 'white'). Moves it away from the nearest wall, as far as there is room. walls: planes(...)"""
    p = np.array(o, float); gap = lambda q: min(((float((n @ q - d).max()), n[int((n @ q - d).argmax())]) for n, d in walls), key=lambda t: t[0])
    for _ in range(12):
        g, n = gap(p)
        if g >= want or g <= 0: break
        q = p + 4 * n
        if gap(q)[0] <= g + .5: break
        p = q
    return tuple(map(float, p))

def grown(x, r=.2):
    """A box-shaped sign, a little larger on every side. Only for boxes, not for slopes."""
    lo, hi = bounds([x]); c = [(l + h) / 2 for l, h in zip(lo, hi)]; return {**x, "f": [{**f, "p": [tuple(v + math.copysign(r, v - m) for v, m in zip(p, c)) for p in f["p"]], "d": f["d"] + r} for f in x["f"]]}
def lifted(x, others, r=.25):
    """Copy of a surf ramp, every face moved straight out, so the real ramp never sticks through it (that made hard diamond-shaped shadows).
    grown() is wrong for slopes: a corner on the ridge can move into the slope. Faces against the next ramp stay, so no edge sticks out at a joint."""
    inside = lambda y, p: all(np.dot(f["n"], p) <= f["d"] for f in y["f"]); mv = []
    for f in x["f"]:
        P = np.array(f["p"], float); c = P.mean(0); Q = [*(c + (P - c) * .6), c]; mv.append(0. if any(y is not x and any(inside(y, q + np.array(f["n"]) * .5) for q in Q) for y in others) else r)
    N = np.array([f["n"] for f in x["f"]], float); D = np.array([f["d"] for f in x["f"]], float); mv = np.array(mv); out = []
    for f, m in zip(x["f"], mv):
        P = []
        for p in f["p"]: k = np.abs(N @ np.array(p, float) - D) < .05; P.append(tuple(map(float, np.array(p, float) + np.linalg.lstsq(N[k], mv[k], rcond=None)[0])))
        out.append({**f, "p": P, "d": f["d"] + float(m)})
    return {**x, "f": out}
def voxel(lo, hi):
    """Narrow passages need a fine grid: with 64 all points of one were inside its walls, the light became 0/0 (NaN)."""
    d = [h - l for l, h in zip(lo, hi)]
    if d[2] <= 800 and min(d) >= 200: return 48     # rooms with low lamps: with 96 there was no point between the lamps and the floor, so hands and guns got the light from above the lamps
    return 24 if min(d) < 200 and max(d) < 1400 else 48 if min(d) < 200 else 64 if max(d) < 1400 else 96
def air_cells(brushes, lamps, box, S=32):
    """the cells of S units that can be reached from a lamp. box: lowest and highest corner to look at, a bit larger than the map (world_box)"""
    from scipy import ndimage
    lo = np.array(box[0]); size = np.ceil((np.array(box[1]) - lo) / S).astype(int); solid = np.zeros(size, bool)
    for x in brushes:
        if x["c"] & NOT_SOLID: continue
        l, h = (np.array(q) for q in bounds([x])); a, z = np.maximum(0, np.floor((l - lo) / S)).astype(int), np.minimum(size, np.ceil((h - lo) / S)).astype(int); g = np.stack(np.meshgrid(*[lo[q] + S * (np.arange(a[q], z[q]) + .5) for q in range(3)], indexing="ij"), -1); s = np.ones(g.shape[:3], bool)
        for f in x["f"]: s &= g @ np.array(f["n"]) <= f["d"] + S * .5 * np.abs(f["n"]).sum()     # any touch counts, so thin walls stay closed
        solid[a[0]:z[0], a[1]:z[1], a[2]:z[2]] |= s
    lab, _ = ndimage.label(~solid); ids = {lab[tuple(((np.array(o) - lo) // S).astype(int))] for o in lamps} - {0, lab[0, 0, 0]}; air = np.isin(lab, list(ids)); return lo, size, lab, air
def reflections(b, brushes, lamps, box, S=32, big=250, small=16, fill=.3):
    """One reflection picture (env_cubemap_box) per room, taken at a free place inside it. Give the closed doors as brushes too, so that they split the rooms.
    Without this one picture serves all rooms of a big light volume: guns in the blue armory of Undertale looked pink. Returns how many"""
    from scipy import ndimage
    lo, size, _, air = air_cells(brushes, lamps, box, S); wide = ndimage.binary_opening(air, np.ones((3, 3, 3))); free = ndimage.distance_transform_edt(np.pad(air, 1))[1:-1, 1:-1, 1:-1]; count = 0
    for part, least in ((wide, big), (air & ~ndimage.binary_dilation(wide, np.ones((3, 3, 3))), small)):     # rooms, then narrow passages
        lab, _ = ndimage.label(part); todo = [(j + 1, s) for j, s in enumerate(ndimage.find_objects(lab))]
        while todo:
            j, s = todo.pop(); m = lab[s] == j; c = int(m.sum())
            if c < least: continue
            if c / m.size < fill and c > 2 * least or max(m.shape) > 90:     # not a box: cut the longest side
                ax = int(np.argmax(m.shape)); cut = m.shape[ax] // 2
                for part_ in (slice(0, cut), slice(cut, m.shape[ax])):
                    q = m[tuple(part_ if a == ax else slice(None) for a in range(3))]
                    if q.any(): r = [np.flatnonzero(q.any(tuple(a for a in range(3) if a != k))) for k in range(3)]; todo.append((j, tuple(slice(s[k].start + (part_.start if k == ax else 0) + int(r[k][0]), s[k].start + (part_.start if k == ax else 0) + int(r[k][-1]) + 1) for k in range(3))))
                continue
            I = np.argwhere(m); mid = (np.array(m.shape) - 1) / 2; best = I[np.argmax(np.minimum(free[s][m], 5) - .15 * np.linalg.norm(I - mid, axis=1))]; o = lo + S * (np.array([q.start for q in s]) + best + .5)
            l, h = lo + S * np.array([q.start for q in s]) - S, lo + S * np.array([q.stop for q in s]) + S; b.cubemap(o, l, h, 1 if c > 2000 else 2); count += 1
    return count
def rooms(brushes, lamps, box, S=32):
    """Boxes around the rooms for light probe volumes, split until the boxes fit well: [(low corner, high corner)]"""
    lo, size, lab, air = air_cells(brushes, lamps, box, S); out = []
    def shrink(a, z):
        s = air[a[0]:z[0], a[1]:z[1], a[2]:z[2]]
        if not s.any(): return None
        r = [np.flatnonzero(s.any(tuple(q for q in range(3) if q != ax))) for ax in range(3)]; return [a[q] + r[q][0] for q in range(3)], [a[q] + r[q][-1] + 1 for q in range(3)], s.sum()
    todo = [shrink([0] * 3, list(size))]
    while todo:
        a, z, c = max(todo, key=lambda t: np.prod(np.subtract(t[1], t[0])) - t[2]); todo.remove((a, z, c)); vol = np.prod(np.subtract(z, a))
        if c / vol > .6 or len(todo) + len(out) > 70 or vol < 300: out.append((a, z)); continue
        best = None
        for ax in range(3):
            step = max(1, (z[ax] - a[ax]) // 40)
            for cut in range(a[ax] + 2, z[ax] - 1, step):
                m, w = list(z), list(a); m[ax] = w[ax] = cut; p = [q for q in (shrink(a, m), shrink(w, z)) if q]; v = sum(np.prod(np.subtract(q[1], q[0])) for q in p)
                if best is None or v < best[0]: best = v, p
        if best is None or best[0] > vol * .97: out.append((a, z))
        else: todo += best[1]
    print("rooms: lamps outside a room", sum(lab[tuple(((np.array(o) - lo) // S).astype(int))] in (0, lab[0, 0, 0]) for o in lamps), "| boxes", len(out)); return [(tuple(float(v) for v in lo + S * np.array(a) - 24), tuple(float(v) for v in lo + S * np.array(z) + 24)) for a, z in out]

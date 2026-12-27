"""All models of the chess game, calculated here (own work, no foreign parts): pieces, cut pieces, shards, the hand, the sky.
A part = dict(mat, V points, N normals, UV, F faces). A model = list of parts, origin on the ground in the middle, x forward, z up. One field of the board = 96."""
import math
import numpy as np
A = np.array
def part(mat, V, N, F, UV=None):
    V = A(V, float).reshape(-1, 3); N = A(N, float).reshape(-1, 3); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    if UV is None: UV = np.c_[(V[:, 0] + V[:, 1] * .6) / 90, (V[:, 2] + V[:, 1] * .3) / 90]
    return dict(mat=mat, V=V, N=N, UV=A(UV, float), F=[list(map(int, f)) for f in F])
def moved(p, m=None, at=(0, 0, 0)): m = np.eye(3) if m is None else A(m, float); return {**p, "V": p["V"] @ m.T + A(at, float), "N": p["N"] @ m.T}

# ---------------------------------------------------------------- round things
def curve(pts, n=5):
    """soft line through the points (Catmull-Rom)"""
    p = [A(q, float) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(n): t = k / n; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(p[-2])]
def bead(r, z, h, n=6): return [(r + h / 2 * math.sin(math.pi * k / n), z + h / 2 - h / 2 * math.cos(math.pi * k / n)) for k in range(n + 1)]
def ball(r, z, n=8, start=0): return [(max(r * math.sin(t), 0), z - r * math.cos(t)) for t in (start + (math.pi - start) * k / n for k in range(n + 1))]
def lathe(runs, n=36, sharp=50):
    """runs = [(mat, [(radius, height), ...]), ...] from the bottom to the top. Edges with more than `sharp` degrees stay hard"""
    line = [(r, z, m) for m, pts in runs for r, z in pts]; keep = [line[0]]
    segs = []
    for (r0, z0, _), (r1, z1, m) in zip(line, line[1:]):
        if math.hypot(r1 - r0, z1 - z0) > 1e-3: segs.append((r0, z0, r1, z1, m))
    dirs = [A([s[3] - s[1], -(s[2] - s[0])]) / math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs]; same = lambda i, j: 0 <= j < len(segs) and dirs[i] @ dirs[j] > math.cos(math.radians(sharp)); parts = {}
    length = 0
    for i, (r0, z0, r1, z1, m) in enumerate(segs):
        na = dirs[i] + (dirs[i - 1] if same(i, i - 1) else 0); nb = dirs[i] + (dirs[i + 1] if same(i, i + 1) else 0); V, N, U, F = parts.setdefault(m, ([], [], [], [])); o = len(V); l = math.hypot(r1 - r0, z1 - z0)
        for r, z, q, s in ((r0, z0, na, length), (r1, z1, nb, length + l)):
            for k in range(n + 1): t = 2 * math.pi * k / n; V.append((r * math.cos(t), r * math.sin(t), z)); N.append((q[0] * math.cos(t), q[0] * math.sin(t), q[1])); U.append((2 * k / n, s / 90))
        length += l
        for k in range(n):
            a, b, c, d = o + k, o + k + 1, o + n + 2 + k, o + n + 1 + k; F.append([a, b, c, d] if r0 > 1e-3 and r1 > 1e-3 else [a, b, c] if r1 < 1e-3 else [a, c, d])
    return [part(m, V, N, F, U) for m, (V, N, U, F) in parts.items()]
def block(mat, corners):
    """8 corners: 4 below, 4 above, each counter clockwise from above"""
    c = [A(q, float) for q in corners]; mid = sum(c) / 8; V, N, F = [], [], []
    for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): p = [c[i] for i in f]; n = np.cross(p[1] - p[0], p[2] - p[0]); o = len(V); V += p; N += [n] * 4; F.append([o, o + 1, o + 2, o + 3])
    return part(mat, V, N, F)
def box(mat, lo, hi): (a, b, c), (d, e, f) = lo, hi; return block(mat, [(a, b, c), (d, b, c), (d, e, c), (a, e, c), (a, b, f), (d, b, f), (d, e, f), (a, e, f)])

# ---------------------------------------------------------------- soft things: a distance function becomes a surface (surface nets)
def cone(p, a, b, ra, rb):
    """round cone between two points"""
    a, b = A(a, float), A(b, float); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
ball3 = lambda p, c, r: np.linalg.norm(p - A(c, float), axis=-1) - r
def egg(p, c, r): q = (p - A(c, float)) / A(r, float); return (np.linalg.norm(q, axis=-1) - 1) * min(r)
def rbox(p, c, h, r): q = np.abs(p - A(c, float)) - (A(h, float) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def join(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cut(a, b, k): return -join(-a, b, k)
def net(mat, f, lo, hi, h):
    n = [int(math.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi)]; ax = [a + h * np.arange(k) for a, k in zip(lo, n)]; P = np.stack(np.meshgrid(*ax, indexing="ij"), -1); D = f(P); inside = D < 0
    c = [k - 1 for k in n]; S = np.zeros((*c, 3)); W = np.zeros(c); corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; g = lambda M, q: M[q[0]:q[0] + c[0], q[1]:q[1] + c[1], q[2]:q[2] + c[2]]
    for a in range(3):
        for q in corner:
            if q[a]: continue
            r = list(q); r[a] = 1; d0, d1 = g(D, q), g(D, r); on = (d0 < 0) != (d1 < 0); t = np.where(on, d0 / np.where(on, d0 - d1, 1), 0); e = np.zeros((*c, 3)); e[...] = q; e[..., a] += t; S += e * on[..., None]; W += on
    use = W > 0; index = -np.ones(c, int); index[use] = np.arange(use.sum()); base = np.stack(np.meshgrid(*[np.arange(k) for k in c], indexing="ij"), -1); V = (base[use] + S[use] / W[use][:, None]) * h + A(lo); F = []
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3; e = np.argwhere(np.take(inside, range(n[a] - 1), a) != np.take(inside, range(1, n[a]), a))
        for q in e:
            if q[b] < 1 or q[d] < 1 or q[b] >= c[b] or q[d] >= c[d]: continue
            l = []
            for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)): r = q.copy(); r[b] -= x; r[d] -= y; l.append(index[tuple(r)])
            F.append(l if inside[tuple(q)] else l[::-1])
    e = .4; N = np.stack([f(V + A(o)) - f(V - A(o)) for o in ((e, 0, 0), (0, e, 0), (0, 0, e))], -1); assert len(F), mat; return part(mat, V, N, F)

# ---------------------------------------------------------------- the pieces: "main" = stone, "trim" = metal
def foot(r): return [("main", [(0, 0), (r - 2, 0), (r, 2), (r, 7), (r - 2, 9)]), ("trim", bead(r - 4.5, 9, 5)), ("main", [(r - 5, 14)])]
HEIGHT = dict(p=84, n=117, b=126, r=99, q=149, k=167)
GRIP = dict(p=(70, 13), n=(98, 11), b=(98, 14), r=(86, 22), q=(116, 17), k=(120, 16))       # where the fingers hold it: height, radius
def pawn(): return lathe(foot(27) + [("main", curve([(22, 14), (14.5, 27), (10.5, 42), (10, 53)])), ("trim", [(12, 53)] + bead(14, 53, 5) + [(11, 58)]), ("main", ball(14.5, 69.5, 12, .72))])
def rook():
    out = lathe(foot(31) + [("main", curve([(26, 14), (20.5, 30), (18.5, 50), (20, 65)])), ("trim", [(21, 65)] + bead(22, 65, 5) + [(21, 70)]), ("main", [(23, 72), (25, 75), (25, 88), (17.5, 88), (17.5, 84), (0, 84)])]); m = 6
    for k in range(m):
        a = [2 * math.pi * (k + s) / m for s in (.16, .5, .84)]
        for a0, a1 in zip(a, a[1:]): q = [(r * math.cos(t), r * math.sin(t)) for r, t in ((17.5, a0), (25, a0), (25, a1), (17.5, a1))]; out.append(block("main", [(x, y, 87.8) for x, y in q] + [(x, y, 99) for x, y in q]))
    return out
def bishop():
    f = lambda p: cut(join(egg(p, (0, 0, 95), (16.5, 16.5, 17)), cone(p, (0, 0, 98), (0, 0, 117), 11, 2.5), 5), rbox((p - A([15, 0, 104])) @ A([[.77, 0, -.64], [0, 1, 0], [.64, 0, .77]]).T, (0, 0, 0), (14, 30, 2.7), .4), .6)
    return lathe(foot(30) + [("main", curve([(25, 14), (15.5, 32), (11, 56), (10.5, 70)])), ("trim", [(12, 70)] + bead(15.5, 70, 5) + [(12, 75), (11, 76)] + bead(11, 76, 3) + [(10, 79)]), ("main", [(9, 82)])]) + [net("main", f, (-20, -20, 76), (20, 20, 122), 1.6)] + lathe([("trim", ball(4.6, 121.5))], 16)
def crown(balls, r, z, s): return [moved(q, at=(r * math.cos(2 * math.pi * k / balls), r * math.sin(2 * math.pi * k / balls), z)) for k in range(balls) for q in lathe([("trim", ball(s, 0, 6))], 10)]
def queen(): return lathe(foot(32) + [("main", curve([(27, 14), (17.5, 35), (12, 66), (12, 87)])), ("trim", [(14, 87)] + bead(18.5, 87, 5.5) + [(14, 92.5), (12.5, 94)] + bead(12.5, 94, 3.5) + [(12, 97.5)]), ("main", curve([(12, 98), (14, 110), (18, 119), (23, 127)]) + [(20.5, 127), (19, 124)] + curve([(18, 126), (12.5, 133), (5, 137.5)]) + [(0, 137.5)])]) + crown(9, 21.6, 128.6, 3.2) + lathe([("trim", ball(6.2, 142.5))], 18)
def king():
    c = lambda p: join(rbox(p, (0, 0, 155), (2.8, 3.6, 12), 1.2), rbox(p, (0, 0, 157.5), (2.8, 10, 3.4), 1.2), 1.5)
    return lathe(foot(33) + [("main", curve([(28, 14), (18.5, 37), (13.5, 72), (13.5, 95)])), ("trim", [(15, 95)] + bead(20, 95, 5.5) + [(15, 100.5), (13.5, 102)] + bead(13.5, 102, 3.5) + [(13, 105.5)]), ("main", curve([(13, 106), (15, 118), (21.5, 134)])), ("trim", bead(20.5, 134, 3.5)), ("main", curve([(20, 137.5), (13, 142.5), (5.5, 145)]) + [(0, 145)])]) + [net("trim", c, (-6, -14, 141), (6, 14, 169), 1.1)]
def knight():
    thin = A([1, 1.3, 1])
    def f(p):
        q = p * thin; d = cone(q, (-3, 0, 20), (-10, 0, 48), 22, 19); d = join(d, cone(q, (-10, 0, 48), (-6, 0, 74), 19, 15.5), 5); d = join(d, cone(q, (-6, 0, 74), (3, 0, 93), 15.5, 13.5), 5); d = join(d, cone(q, (9, 0, 34), (4, 0, 52), 14, 10), 9)
        d = join(d, cone(q, (4, 0, 93), (31, 0, 77), 13.5, 8), 4); d = join(d, cone(q, (4, 0, 83), (25, 0, 71.5), 11, 6), 3); d = join(d, ball3(q, (31, 0, 76), 8.6), 3); d = join(d, egg(q, (12, 0, 96), (10, 13.5, 6)), 3)
        for s in (-1, 1): d = join(d, cone(p, (-1, s * 6, 102), (-1, s * 8, 116), 4.6, 1), 2.5); d = cut(d, cone(p, (2.5, s * 7, 105), (2, s * 8.2, 112), 1.8, .8), 1); d = cut(d, ball3(p, (36.5, s * 5, 80), 1.9), 1.5); d = cut(d, cone(p, (13, s * 13.2, 88), (22, s * 11, 84), 2.4, 1.6), 3)
        for x, z in ((-30.5, 44), (-29.5, 53.5), (-27.5, 63), (-24, 72.5), (-20, 81.5), (-15.5, 90), (-10, 98), (-4, 105)): d = join(d, cone(p, (x, 0, z + 2), (x + 11, 0, z - 4), 4.3, 6), 1.2)
        d = cut(d, cone(p, (39, -20, 72), (39, 20, 72), 1, 1), .1); return cut(d, rbox(p, (32, 0, 72.5), (9, 20, .9), .4), 1)
    eye = [moved(q, at=(15.5, s * 11.2, 93.5)) for s in (-1, 1) for q in lathe([("trim", ball(2.9, 0, 6))], 12)]
    return lathe(foot(31) + [("main", [(26, 14), (25, 18), (22, 24), (0, 24)])]) + [net("main", f, (-42, -28, 14), (44, 28, 120), 1.9)] + eye
PIECES = dict(p=pawn, n=knight, b=bishop, r=rook, q=queen, k=king)

def sliced(model, z, tilt=22):
    """cuts a model in two along a tilted plane. The cut shines ("hot")"""
    t = math.radians(tilt); n = A([math.sin(t), 0, math.cos(t)]); o = A([0, 0, z]); out = []
    for side in (1, -1):
        parts, edges = [], []
        for p in model:
            d = (p["V"] - o) @ n * side; V, N, U = list(p["V"]), list(p["N"]), list(p["UV"]); F = []
            for f in p["F"]:
                new = []; hit = []
                for a, b in zip(f, f[1:] + f[:1]):
                    if d[a] >= 0: new.append(a)
                    if (d[a] >= 0) != (d[b] >= 0): k = d[a] / (d[a] - d[b]); V.append(p["V"][a] + (p["V"][b] - p["V"][a]) * k); N.append(p["N"][a] + (p["N"][b] - p["N"][a]) * k); U.append(p["UV"][a] + (p["UV"][b] - p["UV"][a]) * k); new.append(len(V) - 1); hit.append(V[-1])
                if len(new) > 2: F.append(new)
                if len(hit) == 2: edges.append(hit)
            if F: used = sorted({i for f in F for i in f}); m = {i: k for k, i in enumerate(used)}; parts.append(part(p["mat"], [V[i] for i in used], [N[i] for i in used], [[m[i] for i in f] for f in F], [U[i] for i in used]))
        c = sum(a + b for a, b in edges) / (2 * len(edges)); V, F = [], []; w = -n * side
        for a, b in edges:
            if np.linalg.norm(a - b) < 1e-4: continue
            k = len(V); V += [c, a, b]; F.append([k, k + 1, k + 2] if np.cross(a - c, b - c) @ w > 0 else [k, k + 2, k + 1])
        out.append(parts + [part("hot", V, [w] * len(V), F)])
    return out        # upper part, lower part
CUT = dict(p=40, n=50, b=52, r=48, q=62)
def shard(seed):
    """a broken piece of stone, flat sides"""
    r = np.random.default_rng(seed); g = (1 + 5 ** .5) / 2; V = A([(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)]) / 1.9; V = V * r.uniform(.55, 1.15, (12, 1)) * A([1, .7, .55]) * 9; out, nn, F = [], [], []; d = lambda i, j: np.linalg.norm(A([(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)])[i] - A([(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)])[j]) < 2.01
    for i in range(12):
        for j in range(i):
            for k in range(j):
                if d(i, j) and d(j, k) and d(i, k): p = [V[i], V[j], V[k]]; n = np.cross(p[1] - p[0], p[2] - p[0]); p, n = (p, n) if n @ (p[0] + p[1] + p[2]) > 0 else (p[::-1], -n); F.append([len(out), len(out) + 1, len(out) + 2]); out += p; nn += [n] * 3
    return [part("main", out, nn, F)]

# ---------------------------------------------------------------- the hand: a right hand, x = to the fingers, y = thumb side, z = back of the hand. Every part turns around its own beginning
FINGERS = [((56, 37, 0), (48, 33, 25), 12.5), ((60, 12.5, 2), (54, 37, 26), 13), ((56, -12, 0), (49, 34, 25), 12.3), ((47, -35, -3), (38, 26, 21), 10.8)]        # where it starts, lengths, radius
THUMB = ((-22, 42, -12), (58, 47), 15)
def ring_x(r, x, h, s=1.0): m = A([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float); return [moved(p, m @ np.eye(3), (x, 0, 0)) for p in lathe([("trim", [(r * .6, -h / 2)] + bead(r, -h / 2, h) + [(r * .6, h / 2)])], 24)]
def bone(l, r0, r1, tip=False):
    f = lambda p: join(join(cone(p * A([1, 1, 1.06]), (3, 0, 0), (l * .5, 0, 0), r0 * .97, (r0 + r1) / 2 * .9), cone(p * A([1, 1, 1.06]), (l * .5, 0, 0), (l - (r1 * .55 if tip else 3), 0, 0), (r0 + r1) / 2 * .9, r1 * .97), 3), egg(p, (l * .5, 0, -r0 * .3), (l * .42, r0 * .72, r0 * .72)), 4)
    g = (lambda p: cut(f(p), egg(p, (l - 1, 0, r1 * 1.06), (r1 * 1.05, r1 * .72, r1 * .22)), .8)) if tip else f
    out = [net("skin", g, (-r0 - 4, -r0 - 4, -r0 - 6), (l + r1 + 4, r0 + 4, r0 + 4), 2)] + ring_x(r0 * .98, 0, 5)
    if tip: out.append(net("trim", lambda p: egg(p, (l - 1, 0, r1 * .87), (r1 * .92, r1 * .62, r1 * .17)), (l - r1 - 4, -r1, r1 * .5), (l + r1 + 2, r1, r1 * 1.3), 1))
    return out
def palm():
    def f(p):
        q = p @ A([[1, 0, .06], [0, 1, 0], [-.06, 0, 1]]); d = rbox(q, (0, 0, -2), (56, 47, 15), 14); d = join(d, cone(p * A([1, .82, 1.15]), (-50, 0, -2), (-98, 0, 0), 31, 25), 14); d = join(d, egg(p, (-22, 31, -13), (38, 22, 17)), 9); d = join(d, egg(p, (-20, -30, -11), (40, 17, 15)), 8)
        for (x, y, z), _, r in FINGERS: d = join(d, ball3(p, (x - 4, y, z), r * 1.12), 5); d = join(d, cone(p, (x - 8, y, z + 9), (-40, y * .45, 11), 4.4, 2.5), 5)
        d = join(d, ball3(p, THUMB[0], THUMB[2] * 1.1), 7); return cut(d, egg(p, (6, 0, -26), (32, 26, 11)), 8)
    cuff = [moved(q, A([[0, 0, 1], [0, 1.22, 0], [-.88, 0, 0]], float), (-98, 0, 0)) for q in lathe([("trim", [(20, -16)] + bead(30, -16, 7) + [(29, -9), (29, 5)] + bead(30, 5, 7) + [(20, 12)]), ("skin", [(20, 12), (0, 12)])], 36)] + [moved(q, A([[0, 0, 1], [0, 1.22, 0], [-.88, 0, 0]], float), (-114, 0, 0)) for q in lathe([("hot", [(0, 0), (20, 0), (20, 2)])], 24)]
    for q in cuff: q["F"] = [f for f in q["F"]]
    return [net("skin", f, (-104, -60, -44), (80, 72, 34), 2.6)] + cuff
# ---------------------------------------------------------------- the other games: coins (origin in the middle), discs with two colors, the standing frame
COIN_R, COIN_H = 38, 16; CELL4 = 84; BASE4 = 20      # a field of the frame, height of its lowest line
def coin(top="main", low="main"):
    return lathe([(low, [(0, -6.2), (22, -6.2)]), ("trim", [(23, -7.6), (27, -7.6)]), (low, [(28, -6.2), (30, -8), (36, -8), (38, -6), (38, -2)]), ("trim", [(39, -1.6), (39, 1.6)]), (top, [(38, 2), (38, 6), (36, 8), (30, 8), (28, 6.2)]), ("trim", [(27, 7.6), (23, 7.6)]), (top, [(22, 6.2), (0, 6.2)])], 40, 35)
def frame4():
    """7 x 6 fields, stands on the board along x. Two plates with round holes, the coins fall between them"""
    V, N, F = [], [], []; n = 32; h = CELL4 / 2; R = 33.5; out = []
    def quad(p, m):       # always seen from the side of its normal
        if np.cross(A(p[1]) - p[0], A(p[2]) - p[0]) @ A(m[0]) < 0: p, m = p[::-1], m[::-1]
        F.append(range(len(V), len(V) + 4)); V.extend(p); N.extend(m)
    for c in range(7):
        for r in range(6):
            x, z = (c - 3) * CELL4, BASE4 + h + r * CELL4
            for k in range(n):
                a, b = (2 * math.pi * (k + i) / n for i in (0, 1)); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); ea, eb = h / max(abs(ca), abs(sa)), h / max(abs(cb), abs(sb)); P = lambda q, co, si, y: (x + q * co, y, z + q * si)
                for s in (-1, 1):
                    for y, d in ((s * 13, s), (s * 9.2, -s)):
                        p = [P(R, ca, sa, y), P(ea, ca, sa, y), P(eb, cb, sb, y), P(R, cb, sb, y)]; quad(p if d < 0 else p[::-1], [(0, d, 0)] * 4)
                    y0, y1 = sorted((s * 9.2, s * 13)); quad([P(R, ca, sa, y0), P(R, ca, sa, y1), P(R, cb, sb, y1), P(R, cb, sb, y0)][::-1], [(-cb, 0, -sb), (-cb, 0, -sb), (-ca, 0, -sa), (-ca, 0, -sa)])
            ring = lathe([("trim", [(37.5, 0), (35.5, 2.2), (33.2, 0)])], 32)[0]
            for s in (-1, 1): m = A([[1, 0, 0], [0, 0, s], [0, -s, 0]], float); out.append(moved(ring, m, (x, s * 13, z)))
    w, t = 3.5 * CELL4, BASE4 + 6 * CELL4; box_ = lambda mat, lo, hi: out.append(box(mat, lo, hi))
    for s in (-1, 1): x0, x1 = sorted((s * w, s * (w + 16))); box_("azure", (x0, -20, 0), (x1, 20, t + 10)); box_("trim", (x0 - 2, -22, t + 10), (x1 + 2, 22, t + 16)); box_("trim", (x0 - 6, -70, 0), (x1 + 6, 70, 8)); box_("azure", (x0, -44, 8), (x1, 44, 26))
    for y0, y1 in ((-14, -9.2), (9.2, 14)): box_("trim", (-w, y0, t), (w, y1, t + 4))
    box_("azure", (-w, -13, 6), (w, 13, BASE4)); box_("trim", (-w, -15, 2), (w, 15, 6)); return [part("azure", V, N, F)] + out
def hand_parts():
    out = dict(palm=palm()); [out.__setitem__(f"f{i}{j}", bone(l, r * (1 - .1 * j), r * (.9 - .1 * j), j == 2)) for i, (_, L, r) in enumerate(FINGERS) for j, l in enumerate(L)]; out["t0"] = bone(THUMB[1][0], THUMB[2], 12.8); out["t1"] = bone(THUMB[1][1], 12.8, 11, True); return out

def dome(r=6000, n=48):
    """the sky, seen from inside"""
    V, N, U, F = [], [], [], []
    for j in range(n // 2 + 1):
        for i in range(n + 1): t, u = math.pi * j / (n // 2), 2 * math.pi * i / n; d = A([math.sin(t) * math.cos(u), math.sin(t) * math.sin(u), math.cos(t)]); V.append(d * r); N.append(-d); U.append((i / n, 1 - j / (n // 2)))
    for j in range(n // 2):
        for i in range(n): a = j * (n + 1) + i; F.append([a, a + 1, a + n + 2, a + n + 1])
    return [part("sky", V, N, F, U)]

def rot(pitch, yaw, roll):
    """like the angles of the game: pitch down, yaw left, roll. Columns = forward, left, up"""
    p, y, r = (math.radians(v) for v in (pitch, yaw, roll)); c, s = math.cos, math.sin
    return A([[c(y), -s(y), 0], [s(y), c(y), 0], [0, 0, 1]]) @ A([[c(p), 0, s(p)], [0, 1, 0], [-s(p), 0, c(p)]]) @ A([[1, 0, 0], [0, c(r), -s(r)], [0, s(r), c(r)]])
# a pose = per finger (side, bend 1, bend 2), thumb (pitch, yaw, roll, bend)
def tip(i, a, back=0):
    if i == 4: at, L = THUMB[0], THUMB[1]; m = rot(*a[:3]); p = A(at, float) + m @ A([L[0], 0, 0]); m = m @ rot(a[3], 0, 0); return p + m @ A([L[1] - 6, 0, -6.])
    (at, L, r) = FINGERS[i]; m = rot(a[1], a[0], 0); p = A(at, float) + m @ A([L[0], 0, 0]); m = m @ rot(a[2], 0, 0); p = p + m @ A([L[1], 0, 0]); m = m @ rot(a[2] * .62, 0, 0); return p + m @ A([L[2] - 4, 0, -r * .62])
def solve(i, goal, start, soft, lo, hi):
    """turns the finger until its tip is at the goal, close to the start pose"""
    f = lambda q: np.r_[tip(i, q) - goal, (q - A(start)) * soft]; rnd = np.random.default_rng(3); best = None; lo, hi = A(lo, float), A(hi, float)
    for go in range(12):
        x = A(start, float) if not go else rnd.uniform(lo, hi); damp = .1; r = f(x)
        for _ in range(60):
            J = np.stack([(f(x + e) - r) / .01 for e in np.eye(len(x)) * .01], 1); y = np.clip(x - np.linalg.solve(J.T @ J + damp * np.eye(len(x)), J.T @ r), lo, hi); s = f(y)
            if s @ s < r @ r: x, r, damp = y, s, damp * .4
            else: damp *= 4
        if best is None or r @ r < best[0]: best = (r @ r, x)
    return best[1], float(np.linalg.norm(tip(i, best[1]) - goal))
LEAN = 38; HOLD = A([50., 26, -74])      # how far the hand is pitched when it holds a piece, and where it holds it (in the hand)
def poses():
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN)); ahead = A([c, 0, s]); side = A([0, 1, 0]); out = {}; worst = 0
    for name, r in (("g8", 8), ("g12", 12), ("g16", 16), ("g22", 22), ("g37", 38.5), ("open", 38), ("wide", 52)):
        fs = []
        for i, a in enumerate((38, -38)): d = ahead * math.cos(math.radians(a)) + side * math.sin(math.radians(a)); q, e = solve(i, HOLD + d * r, (-6 - 6 * i, 45, 50), .02, (-8, -20, 5), (8, 95, 110)); fs.append(q); worst = max(worst, e)
        fs += [A([-3, 38 if r < 30 else 22, 52 if r < 30 else 34]), A([4, 30 if r < 30 else 14, 46 if r < 30 else 28])]; t, e = solve(4, HOLD - ahead * r, (55, 10, 40, 30), .03, (0, -50, -30, 4), (110, 60, 110, 80)); worst = max(worst, e); out[name] = [list(map(float, np.round(q, 2))) for q in fs + [t]]
    out["rest"] = [[3, 14, 22], [0, 18, 26], [-3, 20, 28], [-7, 22, 30], [14, 32, 40, 14]]; out["flat"] = [[6, 2, 4], [1, 0, 3], [-4, 1, 4], [-10, 3, 6], [4, 52, 20, 6]]; out["fist"] = [[2, 78, 92], [0, 80, 94], [-2, 82, 94], [-4, 84, 92], [50, 12, 60, 52]]
    out["point"] = [[0, 4, 6], [0, 76, 92], [-2, 80, 94], [-4, 82, 92], [48, 8, 62, 50]]; out["flick"] = [[2, 62, 98], [0, 24, 34], [-4, 18, 30], [-8, 16, 26], [46, 6, 60, 36]]; out["spread"] = [[14, -8, 6], [4, -10, 5], [-8, -8, 6], [-22, -6, 8], [0, 70, 10, 0]]; return out, worst

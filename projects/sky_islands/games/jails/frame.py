"""What all jails share (runs in Blender): platform, cage, door, bridge, posts for chains, decoration, pictures and models for CS2. One jail = one function in small.py, pair.py or big.py, started by jail.py.
+x = door side. The bridge ends at x = front: there the jail touches the plaza. Floor = z 0, walls 178, door 90 wide, the two wings are the model dragon_door with hinges at (x, +-45)."""
from kit import *
CO = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games"; WALL = 178
v2 = lambda p: np.array(p[:2], float); v3 = lambda p, z=0: np.array((p[0], p[1], z), float)
def ngon(n, ap, c=(0, 0)): r = ap / math.cos(PI / n); return [polar(r, PI / n + 2 * PI * i / n)[:2] + np.array(c) for i in range(n)]          # one side looks to +x
def rect(x0, y0, x1, y1): return [np.array(p, float) for p in ((x1, y1), (x0, y1), (x0, y0), (x1, y0))]          # the first side is the one at +x
def oval(rx, ry, n=36, c=(0, 0)): return [np.array((c[0] + rx * math.cos(2 * PI * (i + .5) / n), c[1] + ry * math.sin(2 * PI * (i + .5) / n))) for i in range(n)]
def miter(pts):
    n = len(pts); N = [unit((pts[(i + 1) % n][1] - pts[i][1], pts[i][0] - pts[(i + 1) % n][0])) for i in range(n)]; return [(N[i - 1] + N[i]) / (1 + N[i - 1] @ N[i]) for i in range(n)]
def sweep(b, pts, prof, m, closed=True, caps=False, skip=()):
    """a profile (distance to the outside, height) goes around a convex polygon"""
    M, k, n = miter(pts), len(prof), len(pts); P = [(*(pts[i] + M[i] * d), z) for i in range(n) for d, z in prof]; b.add(P, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) if (i + 1) % n not in skip for j in range(k if closed else k - 1)] + [tuple(i * k + j for j in range(k)) for i in range(n) if (i in skip) != ((i + 1) % n in skip)] + ([tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))] if caps else []), m)
def bead(b, pts, d, z, r=3, m="gold", skip=()): sweep(b, pts, [(d + r * math.cos(a), z + r * math.sin(a)) for a in 2 * PI * np.arange(8) / 8], m, skip=skip)
def tor(b, at, R, r, m="gold", n=64, k=8, axis=(0, 0, 1)): b.lathe(at, [(R + r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * PI, k + 1)], m, n, axis=axis)
def gem(b, p, n_, t, w, h_, d=3, m="rune"):
    """a flat diamond on a wall. n_ = out of the wall, t = to the side"""
    p, n_, t = np.array(p, float), unit(n_), unit(t); u = np.cross(n_, t); b.add([p + t * x * w + u * y * h_ + n_ * z * d for x, y, z in ((-1, 0, 0), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m)
def edges(pts): n = len(pts); return [(pts[i - 1], pts[i]) for i in range(n)]          # number 0 is the side at +x
def platform(b, pts, deep=200, tip=True, gems=60, beads=True):
    """three steps, a frieze with diamonds, below it gets smaller down to a golden drop"""
    c = np.mean(pts, 0); far = max(np.linalg.norm(p - c) for p in pts); rows = [(-18, 0), (-18, -8), (-8, -8), (-8, -16), (0, -16), (0, -24), (-7, -26), (-7, -56), (0, -58), (0, -66), (-13, -70)]; sweep(b, pts, rows, "marble", False, False); b.add([(*(p + v * -18), 0) for p, v in zip(pts, miter(pts))], [tuple(range(len(pts)))], "marble")
    low = [(p + v * -13) for p, v in zip(pts, miter(pts))]; S = [(1, -70), (.86, -92), (.84, -100), (.62, -100 - deep * .28), (.59, -100 - deep * .30), (.59, -100 - deep * .36), (.33, -100 - deep * .66), (.31, -100 - deep * .68), (.31, -100 - deep * .74), (0.02, -100 - deep)]; n, k = len(pts), len(S); b.add([(*(c + (p - c) * s), z) for p in low for s, z in S], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], "marble")
    if beads: bead(b, pts, .5, -20); bead(b, pts, -.5, -62)
    for s, z in ((.85, -96), (.595, -100 - deep * .33), (.315, -100 - deep * .71)): q = [c + (p - c) * s for p in low]; bead(b, q, 0, z, 3.4)
    if tip: b.lathe((*c, -100 - deep), [(0, -44), (8, -28), (13, -8), (8, 8), (16, 18)], "gold", 16)
    for p, q in edges(pts):
        L = np.linalg.norm(q - p); d = (q - p) / L; o = np.array((d[1], -d[0])); w = max(1, round(L / gems))
        for i in range(w): x = (i + .5) / w; gem(b, v3(p + d * L * x - o * 6.8, -41), v3(o), v3(d), 9, 12, 3, "rune" if i % 3 == 1 else "gold")
    b.hull([(*(p + v * -18), 0) for p, v in zip(pts, miter(pts))] + [(*p, z) for p in pts for z in (-16, -66)])
def inlay(b, pts, *ds):
    for d, w in ds: sweep(b, pts, [(d, 0), (d + w, 0), (d + w, .5), (d, .5)], "gold")
def bridge(b, x0, x1, w=74):
    b.box((x0, -w, -15), (x1, w, .25), "marble", bevel=1); [b.box((x0 + 6, s * (w - 10) - 1.5, .1), (x1 - 3, s * (w - 10) + 1.5, .7), "gold", solid=False, bevel=0) for s in (-1, 1)]; b.box((x1 - 4, -w - 1, -16), (x1 - .5, w + 1, -4), "gold", solid=False)
    q = [(x0 - 20, -60), (x0, -15), (x1 - 8, -15), (x1 - 20, -24), (x0 + 24, -66)]; k = len(q)
    for y in (-w + 18, w - 18): b.add([(x, y + s * 9, z) for s in (-1, 1) for x, z in q], [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], "marble")
    for s in (-1, 1): pedestal(b, (x1 - 16, s * (w - 2)), 26, 11); b.lathe((x1 - 16, s * (w - 2), 26), [(7, 0), (9, 5), (9, 9), (4, 15), (0, 27)], "gold", 12)
def pedestal(b, p, h, r=14, m="marble"):
    b.box((-r, -r, 0), (r, r, 5), m, 0, (*p[:2], p[2] if len(p) > 2 else 0), solid=False); q = (*p[:2], p[2] if len(p) > 2 else 0); b.box((-r * .8, -r * .8, 5), (r * .8, r * .8, h - 5), m, 0, q, solid=False); b.box((-r * .88, -r * .88, 7), (r * .88, r * .88, 9), "gold", 0, q, solid=False, bevel=.5); b.box((-r, -r, h - 5), (r, r, h), m, 0, q, solid=False); b.box((-r * .88, -r * .88, h - 8), (r * .88, r * .88, h - 6), "gold", 0, q, solid=False, bevel=.5); b.hull([np.array(q) + (x * r, y * r, z) for x in (-1, 1) for y in (-1, 1) for z in (0, h)])
def pillar(b, p, h=WALL, r=1., solid=True, n=18):
    p = v3(p, p[2] if len(p) > 2 else 0); b.lathe(p, [(20 * r, 0), (20 * r, 9), (16 * r, 13), (14 * r, 20), (11 * r, 24), (10.4 * r, h * .5), (9.8 * r, h - 25), (12 * r, h - 23), (12 * r, h - 19), (16 * r, h - 9), (18 * r, h - 3), (18 * r, h), (0, h)], "marble", n)
    for z, w in ((h - 21, 12.4 * r), (22, 13 * r)): tor(b, p + (0, 0, z), w, 2.2, "gold", n, 6)
    if solid: b.hull([p + polar(17 * r, 2 * PI * i / 8, z) for i in range(8) for z in (0, h)])
def flame(b, p, s=1.): b.lathe(p, [(8 * s, 0), (10 * s, 4 * s), (6 * s, 9 * s), (8 * s, 15 * s), (4 * s, 26 * s), (0, 46 * s)], "gold", 12)
def bars(b, p, q, h=WALL, style="gothic", gap=17, low=12, solid=True, end=14, m="gold", curb=True):
    """golden bars between two pillars"""
    p, q = v2(p), v2(q); L = np.linalg.norm(q - p); d = (q - p) / L; yaw = math.atan2(d[1], d[0]); mid = v3((p + q) / 2); a, e = end, L - end; W = lambda x, z: v3(p + d * x, z); n = max(2, round((e - a) / gap)); X = np.linspace(a, e, n + 1)
    if curb: b.box((-L / 2, -9, 0), (L / 2, 9, low), "marble", yaw, mid, solid=False); b.box((-L / 2, -7, low), (L / 2, 7, low + 2.4), "gold", yaw, mid, solid=False, bevel=.5)
    rail = lambda z, t=2.6: b.box((-L / 2 + 6, -t, z - t), (L / 2 - 6, t, z + t), m, yaw, mid, solid=False, bevel=.7); ball = lambda x, z, r=6.4: b.lathe(W(x, z), [(2.8, -9), (r, -4), (r, 4), (2.8, 9)], m, 8)
    if style == "gothic":
        rail(68); rail(130)
        for x in X[1:-1]: b.lathe(W(x, 0), [(3, low), (3, h)], m, 8); ball(x, 99)
        for x0, x1 in zip(X, X[1:]): b.tube([W(x0 + (x1 - x0) * w, z) for w, z in ((0, h - 44), (.1, h - 26), (.28, h - 12), (.5, h - 2), (.72, h - 12), (.9, h - 26), (1, h - 44))], 1.9, m, 5)
    elif style == "lattice":
        rail(h - 14); H = h - 16 - low; s = (e - a) / max(2, round((e - a) / 34)); k = round((e - a) / s)
        for i in range(-6, k + 1):
            for f in (1, -1):
                run = H * .62; x0, x1 = a + i * s, a + i * s + run; t0, t1 = max(0, (a - x0) / run), min(1, (e - x0) / run)
                if t1 - t0 > .04: Q = [W(x if f > 0 else a + e - x, low + 2 + H * t) for t in (t0, t1) for x in (x0 + run * t,)]; b.tube(Q, 2.2, m, 6)
    elif style == "spear":
        rail(40); rail(h - 40, 3.4)
        for i, x in enumerate(X[1:-1]): t = h - (8 if i % 2 else 2); b.lathe(W(x, 0), [(2.8, low), (2.8, t - 26), (6.4, t - 20), (0, t)], m, 8); i % 2 and ball(x, 74, 5.6)
    elif style == "wave":
        rail(h - 12)
        for i, x in enumerate(X[1:-1]): b.tube([W(x + 5.5 * math.sin(z / 24 + (i % 2) * PI), z) for z in np.linspace(low, h - 8, 17)], 2.6, m, 6)
    elif style == "ring":
        rail(h - 40)
        for x in X[1:-1]: b.lathe(W(x, 0), [(2.6, low), (2.6, h - 38)], m, 8)
        for x0, x1 in zip(X, X[1:]): r = min(15, (x1 - x0) * .5); tor(b, W((x0 + x1) / 2, h - 19), r, 2, m, 18, 6, (*(-d[1], d[0]), 0))
    elif style == "arch":
        rail(74); b.arch(p + d * 13, q - d * 13, 104, h - 16, 15, "marble", 0, fill=h, n=16); b.arch(p + d * 14, q - d * 14, 104, h - 18, 19, "gold", 0, 3, 16)
        for x in X[1:-1]: t = 104 + (h - 122) * math.sin(math.acos(max(-1, min(1, 1 - 2 * (x - 13) / (L - 26))))); b.lathe(W(x, 0), [(3, low), (3, t)], m, 8); ball(x, 74, 5.4)
    if solid: n_ = np.array((-d[1], d[0])); b.hull([v3(x + n_ * s * 7, z) for x in (p, q) for s in (-1, 1) for z in (0, h)])
def wall(b, p, q, h=WALL, thick=9, m="marble", panel=True):
    """closed wall with a sunken field in a golden frame"""
    p, q = v2(p), v2(q); L = np.linalg.norm(q - p); d = (q - p) / L; yaw = math.atan2(d[1], d[0]); mid = v3((p + q) / 2); b.box((-L / 2, -thick, 0), (L / 2, thick, h), m, yaw, mid); b.box((-L / 2, -thick - 3, 0), (L / 2, thick + 3, 13), "marble", yaw, mid, solid=False)
    if panel:
        for s in (-1, 1):
            y0, y1 = sorted((s * thick, s * (thick + 1.6))); x = L / 2 - 26
            for lo, hi in (((-x, y0, 26), (x, y1, 29)), ((-x, y0, h - 25), (x, y1, h - 22)), ((-x, y0, 26), (-x + 3, y1, h - 22)), ((x - 3, y0, 26), (x, y1, h - 22))): b.box(lo, hi, "gold", yaw, mid, solid=False, bevel=.4)
def door(b, x, Y, h=WALL, style="gothic", back=0):
    """gate in the side at +x between two pillars at y = +-Y: pointed golden arch, a rune eye above it"""
    if Y > 74:
        for s in (-1, 1): b.box((x - 10, s * 52 - 7, 0), (x + 10, s * 52 + 7, 126), "marble"); b.box((x - 12, s * 52 - 9, 0), (x + 12, s * 52 + 9, 9), "gold", solid=False); Y - 59 > 24 and bars(b, (x, s * 56), (x, s * Y), h, style, end=6)
        for s in (-1, 1): b.hull([(x + e, y, z) for e in (-7, 7) for y in (s * 57, s * Y) for z in (0, h)])
    b.arch((x, -53), (x, 53), 126, 168, 18, "gold", 1, 8, 14); b.box((x - 5, -56, 166), (x + 5, 56, h), "marble", solid=False); b.hull([(x + e, y, z) for e in (-9, 9) for y in (-54, 54) for z in (166, h + 10)])
    b.lathe((x + 9, 0, h - 1), [(0, 9), (9, 7), (15, 1), (15, -2), (9, -5)][::-1], "gold", 24, axis=(1, 0, 0)); b.lathe((x + 13, 0, h - 1), [(8, 1), (6.4, 4.5), (0, 6.5)], "rune", 16, axis=(1, 0, 0))
def rim(b, pts, z=WALL, out=16, inn=16, h=20, gems=True, skip=()):
    """marble beam on the pillars with golden edges and small lights. skip = numbers of the edges without a beam: there the monster looks in"""
    sweep(b, pts, [(-inn, z), (out - 4, z), (out, z + 5), (out, z + h - 5), (out + 4, z + h - 3), (out + 4, z + h), (-inn, z + h)], "marble", skip=skip); bead(b, pts, out + 3, z + h + 1, 2.6, skip=skip); bead(b, pts, -inn, z + h, 2.2, skip=skip); bead(b, pts, -inn, z + 2, 1.8, skip=skip)
    M = miter(pts); n = len(pts)
    for i in range(n): i in skip or b.hull([(*(pts[j] + M[j] * d), e) for j in (i - 1, i) for d in (-inn, out) for e in (z, z + h)])
    if gems:
        for e_, (p, q) in enumerate(edges(pts)):
            if e_ in skip: continue
            L = np.linalg.norm(q - p); d = (q - p) / L; o = np.array((d[1], -d[0])); w = max(1, round(L / 24))
            for i in range(w): c = p + d * L * (i + .5) / w + o * (out + .4); b.box((-2.2, -1, z + 6), (2.2, 1, z + h - 7), "rune", math.atan2(d[1], d[0]), v3(c), solid=False, bevel=.3)
def fence(b, p, q, h=56, gap=24, high=WALL):
    """low golden fence where the monster is the wall. The collision goes up to the roof"""
    p, q = v2(p), v2(q); L = np.linalg.norm(q - p); d = (q - p) / L; yaw = math.atan2(d[1], d[0]); mid = v3((p + q) / 2); n = max(2, round((L - 28) / gap)); b.box((-L / 2, -9, 0), (L / 2, 9, 12), "marble", yaw, mid, solid=False); b.box((-L / 2, -7, 12), (L / 2, 7, 14.4), "gold", yaw, mid, solid=False, bevel=.5); b.box((-L / 2 + 6, -3.4, h - 16), (L / 2 - 6, 3.4, h - 10), "gold", yaw, mid, solid=False, bevel=.7)
    for i, x in enumerate(np.linspace(14, L - 14, n + 1)[1:-1]): b.lathe(v3(p + d * x), [(2.6, 13), (2.6, 24), (5, 28), (2.6, 32), (2.6, h - 8), (5.4, h - 3), (0, h + (12 if i % 2 else 5))], "gold", 8)
    n_ = np.array((-d[1], d[0])); b.hull([v3(x + n_ * s * 7, z) for x in (p, q) for s in (-1, 1) for z in (0, high)])
def lid(b, pts, z0, z1):
    """collision for an open roof: nobody jumps through between the bars"""
    b.hull([(*p, z) for p in pts for z in (z0, z1)])
def hook(b, p, r=7): p = np.array(p, float); b.lathe(p + (0, 0, -3), [(r * 1.5, -7), (r * 1.7, -3), (r * 1.2, 1), (r * .6, 3), (0, 3)], "gold", 14)
def arm(b, a, p, r=5, drop=0, m="gold"):
    """curved bracket from a to the hook p"""
    a, p = np.array(a, float), np.array(p, float); L = np.linalg.norm(p - a); T = np.linspace(0, 1, 9); b.tube([a + (p - a) * t + np.array((0, 0, -drop * math.sin(t * PI))) for t in T], [r * (1.35 - .5 * t) for t in T], m, 8); hook(b, p, r + 1)
def post(b, p, r=13, foot=0):
    """marble post on the platform under the end of a chain"""
    x, y, z = p; q = np.array((x, y, foot), float); z -= foot
    if z < 40: b.lathe(q, [(r * 1.5, 0), (r * 1.5, 6), (r * 1.1, 10), (r, max(12, z - 8)), (r * 1.3, max(14, z - 5)), (0, max(14, z - 4))], "marble", 16); hook(b, p, r * .55); b.hull([q + polar(r * 1.3, 2 * PI * i / 8, e) for i in range(8) for e in (0, max(14, z))]); return
    b.box((-r * 1.5, -r * 1.5, 0), (r * 1.5, r * 1.5, 12), "marble", 0, q); b.box((-r * 1.3, -r * 1.3, 12), (r * 1.3, r * 1.3, 15), "gold", 0, q, solid=False); b.box((-r, -r, 15), (r, r, z - 20), "marble", 0, q); b.box((-r * 1.15, -r * 1.15, z - 20), (r * 1.15, r * 1.15, z - 15), "gold", 0, q, solid=False); b.box((-r * 1.35, -r * 1.35, z - 15), (r * 1.35, r * 1.35, z - 5), "marble", 0, q); hook(b, p, r * .6)
    if z > 90:
        for k in range(4): b.box((r - .6, -r * .55, 30), (r + 1.2, r * .55, z - 34), "gold", k * PI / 2, q, solid=False, bevel=.5); b.box((r + .4, -r * .4, 35), (r + 1.9, r * .4, z - 39), "marble", k * PI / 2, q, solid=False, bevel=.5)
def tower(b, q, z):
    """round tower with a gallery, up to the hook of a chain at height z"""
    q = v3(q); b.lathe(q, [(38, 0), (38, 8), (32, 14), (28, 18), (19, 24), (19, 128), (30, 140), (35, 144), (35, 154), (24, 156), (21, 164), (17, 172), (13.5, z - 46), (22, z - 30), (25, z - 26), (25, z - 14), (16, z - 8), (14, z - 5), (0, z - 5)], "marble", 28)
    for h, w, t in ((20, 28, 2.4), (138, 29, 2.2), (155, 27, 2.4), (166, 21, 2.2), (z - 44, 14.4, 2.2), (z - 12, 21, 2.4), ((166 + z) / 2, 16, 2)): tor(b, q + (0, 0, h), w, t, "gold", 28, 6)
    hook(b, q + (0, 0, z), 7)
    for i in range(8):
        a = 2 * PI * i / 8; b.lathe(q + polar(26, a), [(4.6, 16), (3.4, 24), (3.2, 120), (5, 130), (5, 140)], "marble", 8); b.lathe(q + polar(31, a, 154), [(3.2, 0), (4.4, 5), (2.4, 11), (0, 24)], "gold", 8); gem(b, q + polar(19, a, 74), polar(1, a), polar(1, a + PI / 2), 3.6, 15, 2, "rune" if i % 2 else "gold")
    for r0, z0, r1, z1 in ((36, 0, 30, 24), (30, 24, 34, 154), (22, 154, 20, z)): b.hull([q + polar(r_, 2 * PI * i / 8, z_) for i in range(8) for r_, z_ in ((r0, z0), (r1, z1))])
def floating(b, p, r=26):
    """a small rock of marble in the air that holds one chain from below"""
    x, y, z = p; q = np.array((x, y, z - 5), float); b.lathe(q, [(0, -r * 3.4), (r * .3, -r * 2.5), (r * .5, -r * 2.2), (r * .8, -r * 1.2), (r * .95, -r), (r * .95, -r * .4), (r, -r * .3), (r, 0), (0, 0)], "marble", 10); tor(b, q + (0, 0, -r * .7), r * .97, 2.4, "gold", 10, 6); b.lathe(q + (0, 0, -r * 3.4), [(0, -20), (5, -9), (8, 6)], "gold", 10); hook(b, p, 7); b.hull([q + polar(r, 2 * PI * i / 8, e) for i in range(8) for e in (-r, 0)] + [q + (0, 0, -r * 3)])
def chain(b, p, q, r=6, m="gold"):
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; n = max(1, round(L / (r * 2.6))); s = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); s = unit(s); u = np.cross(d, s); l = L / n * .78
    for i in range(n): c = p + d * L * (i + .5) / n; w = s if i % 2 else u; b.tube([c + d * math.cos(a) * l + w * math.sin(a) * r * .72 for a in 2 * PI * np.arange(10) / 10], r * .26, m, 5, closed=True)
def halo(b, at, R, w, d, axis, gems=24, m="marble", n=96):
    """big flat ring of marble with golden edges and lights. w = high, d = thick, both half"""
    b.lathe(at, [(R - w, -d), (R + w, -d), (R + w, d), (R - w, d), (R - w, -d)], m, n, axis=axis); a, u, v = b.frame(axis)
    for r in (R - w, R + w):
        for e in (-d, d): b.lathe(np.array(at, float) + a * e, [(r + 2.2 * math.cos(x), 2.2 * math.sin(x)) for x in np.linspace(0, 2 * PI, 7)], "gold", n, axis=axis)
    for i in range(gems):
        t = 2 * PI * i / gems; o = u * math.cos(t) + v * math.sin(t); s = np.cross(a, o)
        for e in (-1, 1): gem(b, np.array(at) + o * R + a * e * d, a * e, s, w * .34, w * .62, 2.4, "rune" if i % 3 == 0 else "gold")
# ---------------------------------------------------------------- decoration
def candle(b, p, h=14, r=3): p = np.array(p, float); b.lathe(p, [(r * 1.5, 0), (r * 1.1, 1.4), (r, 2), (r * .9, h), (0, h - .8)], "bone", 9); b.lathe(p + (0, 0, h), [(0, -1), (1.5, 1.5), (1, 4), (0, 8)], "amber", 6)
def candles(b, p, R_, n=5, spread=13): [candle(b, np.array(p, float) + (R_.uniform(-spread, spread), R_.uniform(-spread, spread), 0), R_.uniform(7, 22), R_.uniform(2.3, 3.6)) for _ in range(n)]
def cushion(b, p, w=22, m="red", yaw=0., h=7):
    p = np.array(p, float); n = 8; G = np.linspace(-1, 1, n + 1); c, s = math.cos(yaw), math.sin(yaw); f = lambda x, y: h * .5 * (max(0, (1 - x ** 4) * (1 - y ** 4))) ** .5; P, F = [], []
    for e in (1, -1):
        o = len(P); P += [p + (x * w * c - y * w * s, x * w * s + y * w * c, h * .5 + e * f(x, y)) for x in G for y in G]; F += [(o + i * (n + 1) + j, o + (i + 1) * (n + 1) + j, o + (i + 1) * (n + 1) + j + 1, o + i * (n + 1) + j + 1) for i in range(n) for j in range(n)]
    b.add(P, F, m); [b.lathe(p + (x * w * c - y * w * s, x * w * s + y * w * c, h * .5), [(0, -2.4), (2, 0), (0, 2.4)], "gold", 6) for x in (-1, 1) for y in (-1, 1)]
def rug(b, p, w, l, yaw=0., m="red"): b.box((-w, -l, .1), (w, l, 1), m, yaw, p, solid=False, bevel=.3); [b.box((-w + a, -l + a, .9), (w - a, l - a, 1.3 + .1 * i), k, yaw, p, solid=False, bevel=.1) for i, (a, k) in enumerate(((4, "gold"), (6, m), (12, "gold"), (13.5, m)))]
def banner(b, p, n_, w, h, R_, m="red", torn=True):
    """cloth that hangs from a golden rod. p = middle of the rod, n_ = out of the wall"""
    p, n_ = np.array(p, float), unit(n_); t = np.cross((0, 0, 1), n_); k, l = 8, 10; cut = [R_.uniform(.62, 1) if torn else 1 - .16 * abs(i - k / 2) / (k / 2) for i in range(k + 1)]; P = [p + t * w * (2 * i / k - 1) + n_ * (2 + 1.6 * math.sin(i * 1.7 + j * .35)) - np.array((0, 0, h * j / l * cut[i])) for i in range(k + 1) for j in range(l + 1)]; F = [(i * (l + 1) + j, (i + 1) * (l + 1) + j, (i + 1) * (l + 1) + j + 1, i * (l + 1) + j + 1) for i in range(k) for j in range(l)]; o = len(P); b.add(P + [q + n_ * .5 for q in P], F, m); b.add([q - n_ * .4 for q in P], [f[::-1] for f in F], m); b.tube([p - t * (w + 5), p + t * (w + 5)], 1.8, "gold", 8); [b.lathe(p + t * s * (w + 6), [(0, -4), (3.6, 0), (0, 4)], "gold", 8, axis=t) for s in (-1, 1)]
def eyeball(b, p, n_, r=8, m="gold"): b.lathe(p, [(r, -r * .1), (r * .96, r * .25), (r * .75, r * .62), (r * .5, r * .82)], "silk", 16, axis=n_); b.lathe(p, [(r * .5, r * .82), (r * .3, r * .93)], m, 16, axis=n_); b.lathe(p, [(r * .3, r * .93), (0, r)], "dark", 12, axis=n_); b.lathe(p, [(r, -1), (r * 1.22, 0), (r * 1.1, r * .3), (r * .97, r * .24)], "gold", 16, axis=n_)
def bone_(b, p, q, r=2.4): p, q = np.array(p, float), np.array(q, float); d = unit(q - p); s = unit(np.cross(d, (0, 0, 1))) * r * .8; b.tube([p, p + d * r * 2, (p + q) / 2, q - d * r * 2, q], [r * 1.3, r * .8, r * .7, r * .8, r * 1.3], "bone", 7); [b.lathe(e + s * k, [(0, -r), (r * 1.1, -r * .3), (r * 1.1, r * .3), (0, r)], "bone", 7) for e in (p, q) for k in (-1, 1)]
def straw(b, p, r, R_, n=70, h=9): b.lathe(p, [(r, 0), (r * .8, h * .5), (r * .4, h * .9), (0, h)], "straw", 16); [b.tube([c, c + polar(R_.uniform(10, 22), a, R_.uniform(-1, 4))], .55, "straw", 3) for c, a in ((np.array(p, float) + polar(r * math.sqrt(R_.uniform(0, 1.2)), R_.uniform(0, 6.28), R_.uniform(1, h)), R_.uniform(0, 6.28)) for _ in range(n))]
def bowl(b, p, r=15, m="gold", fill=None): b.lathe(p, [(r * .6, 0), (r * .5, 2), (r, r * .55), (r * 1.06, r * .55), (r * .93, r * .5), (r * .5, 3.4), (0, 3)], m, 18); fill and b.lathe(p, [(r * .8, r * .4), (0, r * .46)], fill, 14)
def books(b, p, R_, n=4):
    z = p[2]
    for i in range(n): h = R_.uniform(3, 5); a = R_.uniform(-.4, .4); w = R_.uniform(9, 12); b.box((-w, -7, 0), (w, 7, h), ("red", "wood", "scale", "iron")[i % 4], a, (p[0], p[1], z), solid=False, bevel=.5); b.box((-w + .8, -7.3, .7), (w - .8, 6, h - .7), "bone", a, (p[0], p[1], z), solid=False, bevel=.1); z += h
def claws(b, p, d, n=4, l=34): d = unit(v3(d)); t = np.array((-d[1], d[0], 0)); [b.add([np.array((p[0], p[1], .5)) + t * (k * 11 + w) + d * (e * (1 - .1 * k)) for w, e in ((-2.6, 0), (0, l), (2.6, 0), (0, -l))], [(0, 3, 2, 1)], "burnt") for k in range(n)]
def bed(b, p, yaw=0., m="red"): b.box((-38, -17, 0), (38, 17, 9), "marble", yaw, p); b.box((-37, -16, 9), (37, 16, 14), m, yaw, p, solid=False, bevel=2); c, s = math.cos(yaw), math.sin(yaw); cushion(b, np.array(p, float) + (27 * c, 27 * s, 13), 9, "silk", yaw, 6)
# ---------------------------------------------------------------- one jail: collects parts and what the map and the script have to know
class Jail:
    def __init__(s, name, people): s.name, s.people = name, people; s.R = np.random.default_rng(sum(map(ord, name))); s.parts = {}; s.pieces = []; s.d = dict(name=name, people=people); s.main = s.part(""); s.things = s.part("things", solid=6)
    def part(s, n, off=(0, 0, 0), solid=0, move=None, at=None, place=True):
        """a model of its own. off = its place, at = more places, move = how the script moves it all the time, place=False: only the script or the map puts it somewhere"""
        full = f"{s.name}_{n}" if n else f"{s.name}_jail"; p = s.parts[full] = Part(full); solid = 6 if not n else solid
        if place: [s.pieces.append(dict(model=f"models/jails/{full}.vmdl", off=[float(x) for x in o], yaw=0, size=1, solid=solid, move=move, tag=n or "jail")) for o in (at or [off])]
        return p
    def monster(s, name, off, size=1., yaw=0, move=None, pitch=0):
        """pitch = it bows its head by so many degrees and looks down"""
        s.M = dict(pitch=pitch, model="models/dragon/head.vmdl" if name == "dragon" else f"models/monsters/{name}.vmdl", off=[float(x) for x in off], yaw=yaw, size=size, solid=6, move=move, tag="monster", name=name); s.pieces.append(s.M); return np.array(off, float)
    def ends(s): m = s.M; a = math.radians(m["pitch"]); R = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))); return [np.array(m["off"]) + R @ np.array(e[:3]) * m["size"] for e in json.load(open(f"{CO}/models/monsters/{m['name']}.json"))["ends"]]
    def show_monster(s):
        m = s.M; n = m["name"]; bpy.ops.wm.obj_import(filepath=f"{CO}/models/monsters/{n}.obj", forward_axis="X", up_axis="Y"); o = bpy.context.object; o.scale = (m["size"],) * 3; bpy.context.view_layer.update(); o.matrix_world = __import__("mathutils").Matrix.LocRotScale(Vector(m["off"]), __import__("mathutils").Euler((0, math.radians(m["pitch"]), 0)), None) @ o.matrix_world          # its rotation comes from the import, do not touch it
        for sl in o.material_slots:
            k = sl.material.name.split(".")[0]; q = bpy.data.materials.new("m_" + k); q.use_nodes = True; t = q.node_tree; f = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); sl.material = q
            if k.startswith("skin"):
                for e, to in ((("game", "color"), "Base Color"), (("rough",), "Roughness"), (("normal",), "Normal")):
                    path = next((x for x in (f"{CO}/materials/monsters/{k[5:]}_{y}.png" for y in e) if os.path.exists(x)), None)
                    if not path: continue
                    x = t.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(path); x.image.colorspace_settings.name = "sRGB" if to == "Base Color" else "Non-Color"
                    if to == "Normal": y = t.nodes.new("ShaderNodeNormalMap"); t.links.new(x.outputs[0], y.inputs["Color"]); t.links.new(y.outputs[0], f.inputs[to])
                    else: t.links.new(x.outputs[0], f.inputs[to])
            else: c, g = dict(tooth=((.8, .7, .5), 0), gold=((.86, .50, .13), 0), eye=((1, .45, .04), 1.5), red=((1, .1, .06), 1.5), pupil=((.01, .01, .01), 0), black=((.03, .02, .03), 0), rune=((.35, .78, 1), 4)).get(k, ((.5, .5, .5), 0)); f.inputs["Base Color"].default_value = f.inputs["Emission Color"].default_value = (*c, 1); f.inputs["Emission Strength"].default_value = g; f.inputs["Metallic"].default_value = float(k == "gold"); f.inputs["Roughness"].default_value = .3
    def export(s, folder):
        f = f"{folder}/models/jails"; os.makedirs(f, exist_ok=True); J = {}
        for p in s.parts.values():
            export(p.ob, f"{f}/{p.name}.obj"); phys = ""
            if p.hulls:
                bm = bmesh.new()
                for h in p.hulls: k = bmesh.new(); [k.verts.new(q) for q in h]; bmesh.ops.remove_doubles(k, verts=k.verts, dist=.01); g = bmesh.ops.convex_hull(k, input=k.verts); bmesh.ops.delete(k, geom=list({v for v in g["geom_interior"] + g["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS"); q = bpy.data.meshes.new("h"); k.to_mesh(q); k.free(); bm.from_mesh(q)
                q = bpy.data.meshes.new("phys"); bm.to_mesh(q); o = bpy.data.objects.new("phys", q); bpy.context.scene.collection.objects.link(o); export(o, f"{f}/{p.name}_phys.obj"); bpy.data.objects.remove(o)
                phys = f'   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "concrete" collision_prop = "default" filename = "models/jails/{p.name}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n'
            maps = ", ".join(f'{{ from = "{m}.vmat" to = "materials/jails/{m}.vmat" }}' for m in p.F)
            with open(f"{f}/{p.name}.vmdl", "w", newline="\n") as w: w.write(KV3 + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/jails/{p.name}.obj" import_scale = 1.0 }} ] }},\n{phys}  ]\n }}\n}}\n')
            J[p.name] = dict(tris=p.tris, hulls=len(p.hulls), mats=list(p.F))
        clean = lambda v: v.tolist() if hasattr(v, "tolist") else [clean(x) for x in v] if isinstance(v, (list, tuple)) else {k: clean(x) for k, x in v.items()} if isinstance(v, dict) else v
        s.d.update(parts=J, pieces=s.pieces); json.dump(clean(s.d), open(f"{f}/{s.name}.json", "w"))
    def finish(s, out, content, views):
        for n in [n for n, p in s.parts.items() if not p.P]: del s.parts[n]; s.pieces = [q for q in s.pieces if f"/{n}.vmdl" not in q["model"]]
        [p.make() for p in s.parts.values()]; print(f"JAIL {s.name}: {sum(p.tris for p in s.parts.values())} triangles, " + ", ".join(f"{n[len(s.name) + 1:]} {p.tris}/{len(p.hulls)}" for n, p in s.parts.items()), flush=True)
        if content and content != "-": s.export(content)
        if not views: return
        e = (s.d["door"] * .5, 14, 64); o = s.M["off"]; w = o[2] - 64; far = math.hypot(o[0] - e[0], o[1] - e[1]); s.views["see"] = (e, (o[0], o[1], 64 + min(w, far * .85)), 15)          # what a player sees who looks at the monster
        s.show_monster(); C = bpy.context.scene.collection.objects; used = set()
        for q in s.pieces:
            n = os.path.basename(q["model"])[:-5]
            if n in s.parts:
                o = s.parts[n].ob
                if n in used: o = o.copy(); C.link(o)
                used.add(n); o.location = q["off"]; o.rotation_euler[2] = math.radians(q["yaw"])
        for n, p in s.parts.items():
            if n not in used: p.ob.hide_render = True
        bpy.ops.wm.obj_import(filepath=f"{CO}/models/jails/dragon_door.obj", forward_axis="X", up_axis="Y"); o = bpy.context.object; x = s.d["door"]; [setattr(sl, "material", material(sl.material.name.split(".")[0])) for sl in o.material_slots]; o.location = (x, 45, 0); q = o.copy(); C.link(q); q.location = (x, -45, 0); q.rotation_euler[2] = PI
        m = bpy.data.materials.new("man"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, .25, .02, 1)
        MEN = []
        for x_, y_ in s.d["spawn"][:s.people] + [[s.d["front"] - 50, 40]]: bpy.ops.mesh.primitive_cylinder_add(radius=13, depth=72, location=(x_, y_, 36)); bpy.context.object.data.materials.append(m); MEN.append(bpy.context.object)
        os.makedirs(out, exist_ok=True); [([setattr(o, "hide_render", n != "front") for o in MEN], picture(f"{out}/{s.name}_{n}.png", e, t, (960, 600), l * (1.28 if n == "front" else 1), 28)) for n, (e, t, l) in s.views.items() if n in views]

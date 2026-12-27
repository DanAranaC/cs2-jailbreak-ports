"""Shapes for Wipeout: plates, tubes, balls, letters, in marble and gold (until 2026-12-27 inflatable toys, Joao: too much Fall Guys). The names of the colors stayed: yellow = gold, white and pink = marble, red = wine, blue and dark = night blue. A shape = list of faces (normal, points, material name), made closed. solid(g, faces) turns them into a mesh."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art
COLORS = dict(red=(178, 32, 46), orange=(196, 132, 62), yellow=(226, 170, 68), green=(92, 140, 120), blue=(40, 74, 160), sky=(178, 192, 212), purple=(110, 92, 150), pink=(186, 178, 168), white=(208, 203, 196), dark=(24, 30, 58), tint=(255, 255, 255))
VEINS = ("white", "pink", "sky")        # these are marble
RAINBOW = ["red", "orange", "yellow", "green", "blue", "purple"]
def materials():
    import numpy as np; from PIL import Image
    n = 256; f = .93 + .09 * art.noise(n, 41, 1.6); pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1"))
    m = 1024; warp, soft = art.noise(m, 47, 1.8), art.noise(m, 48, 2); vein = np.exp(-abs(warp - .5) / .010)[..., None]; fine = np.exp(-abs(soft - .5) / .006)[..., None]; big = (.94 + .08 * soft)[..., None]
    for k, c in COLORS.items():
        if k in VEINS: p = np.array(c, float) * big; p = p * (1 - .26 * vein) + np.array((146, 142, 148.)) * .26 * vein; p = p * (1 - .42 * fine) + np.array((214, 158, 58.)) * .42 * fine; art.shiny("w_" + k, pic(p), .3, .3)
        else: art.shiny("w_" + k, pic(np.array(c, float) * f[..., None]), .34 if k == "yellow" else .3, .24)
    for i, k in enumerate(RAINBOW): glow("w_bow" + str(i), tuple(x / 255 * .6 + .4 for x in COLORS[k]), .42)
    glow("w_halo", (1, .86, .42)); n = 1024
    # water: bright lines where a noise crosses its middle, like light on the ground of a pool
    a, b, c = art.noise(n, 42, 1.9), art.noise(n, 43, 1.9), art.noise(n, 44, 1.5); net = lambda q, w: np.exp(-abs(q - .5) / w); l = np.clip(net(a, .02) + .8 * net(b, .016), 0, 1); base = np.array((54, 138, 180.)) * (.9 + .2 * c)[..., None]
    glow("w_water", picture=pic(base + (np.array((190, 255, 250.)) - base) * (l * .55)[..., None]), mask=pic(255 * (.52 + .3 * l))); l2 = np.clip(net(art.noise(n, 45, 1.8), .018) + net(art.noise(n, 46, 2.0), .012), 0, 1); glow("w_foam", picture=pic(np.full((n, n, 3), 250.)), mask=pic(255 * .5 * l2))
    y, x = np.mgrid[:n, :n]; s = np.minimum(np.minimum(x % 64, 63 - x % 64), np.minimum(y % 64, 63 - y % 64)); R = np.random.default_rng(3).uniform(.9, 1.08, (16, 16)); t = np.array((150, 182, 200.)) * (R[y // 64, x // 64] * np.where(s < 2, 1.18, 1))[..., None]; lit("w_pool", None, picture=pic(t * (.8 + .5 * l)[..., None]), rough=.3)
sub = lambda a, b: [x - y for x, y in zip(a, b)]; dot = lambda a, b: sum(x * y for x, y in zip(a, b)); cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def unit(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def face(pts, inside, mat):
    n = normal(pts); mid = [sum(p[k] for p in pts) / len(pts) for k in range(3)]; return ([-x for x in n] if dot(n, sub(mid, inside)) < 0 else n, pts, mat)
def bands(loops, middles, mat, caps=True):
    """loops with the same number of points. mat(i, j) = material of band i, side j. middles = a point inside, one per loop"""
    n = len(loops[0]); f = []
    for i, (p, q) in enumerate(zip(loops, loops[1:])):
        o = [(a + b) / 2 for a, b in zip(middles[i], middles[i + 1])]
        for j in range(n): k = (j + 1) % n; f += [face([p[j], q[j], q[k]], o, mat(i, j)), face([p[j], q[k], p[k]], o, mat(i, j))]
    if caps: a, b = middles[0], middles[-1]; f += [face(loops[0], [(x * 9 + y) / 10 for x, y in zip(a, middles[1])] if a != middles[1] else a, mat(0, 0)), face(loops[-1], [(x * 9 + y) / 10 for x, y in zip(b, middles[-2])], mat(len(loops) - 2, 0))]
    return f
def ball(c, r, mat, n=24, rows=12, size=(1, 1, 1)):
    """mat = name or function of (band, side)"""
    m = mat if callable(mat) else lambda i, j: mat; P = lambda i, j: tuple(c[k] + r * size[k] * v for k, v in enumerate((math.sin(math.pi * i / rows) * math.cos(2 * math.pi * j / n), math.sin(math.pi * i / rows) * math.sin(2 * math.pi * j / n), math.cos(math.pi * i / rows)))); f = []
    for j in range(n):
        k = j + 1; f += [face([P(0, 0), P(1, j), P(1, k % n)], c, m(0, j)), face([P(rows, 0), P(rows - 1, k % n), P(rows - 1, j)], c, m(rows - 1, j))]
        for i in range(1, rows - 1): f += [face([P(i, j), P(i + 1, j), P(i + 1, k % n)], c, m(i, j)), face([P(i, j), P(i + 1, k % n), P(i, k % n)], c, m(i, j))]
    return f
def tube(path, r, axis, mat, n=12, closed=False, close=1):
    """round tube along points that lie in one plane, axis = straight up from this plane. r = number or list. Open ends are round"""
    w = unit(axis); k = len(path); rs = r if isinstance(r, list) else [r] * k; T = [unit(sub(path[(i + 1) % k] if closed or i + 1 < k else path[i], path[i - 1] if closed or i else path[i])) for i in range(k)]; m = mat if callable(mat) else lambda i, j: mat
    path, ids = [list(p) for p in path], list(range(k))
    if not closed:      # round ends
        for end, s in ((0, -1), (-1, 1)):
            p, t, q = path[end], T[end], rs[end]
            for a in (40, 70, 84) if s > 0 else (40, 70, 84):
                x = [p[z] + t[z] * s * q * math.sin(math.radians(a)) * close for z in range(3)]; e = q * math.cos(math.radians(a))
                if s > 0: path.append(x); T.append(t); rs = rs + [e]; ids.append(k - 1)
                else: path.insert(0, x); T.insert(0, t); rs = [e] + rs; ids.insert(0, 0)
    loops = [[tuple(p[z] + q * (math.cos(2 * math.pi * j / n) * s[z] + math.sin(2 * math.pi * j / n) * w[z]) for z in range(3)) for j in range(n)] for p, t, q in zip(path, T, rs) for s in [cross(t, w)]]
    if closed: loops.append(loops[0]); path.append(path[0]); ids.append(0)
    return bands(loops, path, lambda i, j: m(min(ids[i], ids[i + 1]) if not closed else i, j), not closed)
def round_rect(x0, y0, x1, y1, r, k=3): return [(cx + r * math.cos(a), cy + r * math.sin(a)) for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for i in range(k + 1) for a in [math.radians(a0 + 90 * i / k)]]
def circle(c, r, n=24): return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def inset(pts, d):
    """convex outline, every side d further in. Counterclockwise"""
    n = len(pts); L = []
    for i in range(n): (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]; l = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / l, (bx - ax) / l; L.append((nx, ny, nx * ax + ny * ay + d))
    out = []
    for i in range(n): a, b, c = L[i - 1]; e, f, h = L[i]; D = a * f - b * e; out.append(((c * f - b * h) / D, (a * h - c * e) / D) if abs(D) > 1e-9 else (pts[i][0] + e * d, pts[i][1] + f * d))
    return out
def pad(pts, z0, z1, mat, r=9, low=6):
    """soft plate with round edges. pts = outline, counterclockwise. mat = name or [side, top]"""
    side, top = (mat, mat) if isinstance(mat, str) else mat; rows = [(low * (1 - math.cos(math.radians(a))), z0 + low * (1 - math.sin(math.radians(a)))) for a in (90, 45, 0)] + [(r * (1 - math.cos(math.radians(a))), z1 - r * (1 - math.sin(math.radians(a)))) for a in (0, 30, 60, 90)]; cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    loops = [[(x, y, z) for x, y in (inset(pts, i) if i > 1e-6 else pts)] for i, z in rows]; mid = [(cx, cy, (z0 + z1) / 2)] * len(rows); f = []; n = len(pts)
    for i, (p, q) in enumerate(zip(loops, loops[1:])):
        for j in range(n): k = (j + 1) % n; f += [face([p[j], q[j], q[k]], mid[0], top if i > 3 else side), face([p[j], q[k], p[k]], mid[0], top if i > 3 else side)]
    return f + [((0, 0, 1), loops[-1], top), ((0, 0, -1), loops[0], side)]
def core(pts, z0, z1, mat, d=9):
    """the solid inside of a pad: simple, hidden, a little lower"""
    q = inset(pts, d); return [((0, 0, 1), [(*p, z1 - .6) for p in q], mat), ((0, 0, -1), [(*p, z0 + 3) for p in q], mat)] + [(normal(s), s, mat) for i in range(len(q)) for s in [[(*q[i], z0 + 3), (*q[(i + 1) % len(q)], z0 + 3), (*q[(i + 1) % len(q)], z1 - .6), (*q[i], z1 - .6)]]]
def solid(g, faces, physics="none", smooth=.45):
    names = sorted({f[2] for f in faces}); return g.b.mesh([(f[0], f[1], names.index(f[2]), *f[3:]) for f in faces], [n if "/" in n else M("w_" + n) for n in names], physics, smooth=None if physics == "convex_single" else smooth)
def turn(faces, a, axis=2, at=(0, 0, 0)):
    """turned by a degrees around an axis through at"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = [(1, 2), (2, 0), (0, 1)][axis]
    def t(p, o=(0, 0, 0)): q = list(p); x, y = p[u] - o[u], p[v] - o[v]; q[u], q[v] = o[u] + c * x - s * y, o[v] + s * x + c * y; return tuple(q)
    return [(t(n), [t(p, at) for p in pts], m) for n, pts, m in faces]
def shift(faces, d): return [(n, [tuple(a + b for a, b in zip(p, d)) for p in pts], m) for n, pts, m in faces]
LETTERS = dict(W=[[(0, 100), (22, 0), (45, 70), (68, 0), (90, 100)]], I=[[(0, 0), (0, 100)]], P=[[(0, 0), (0, 100), (35, 100), (54, 88), (58, 72), (54, 56), (35, 46), (6, 46)]], E=[[(56, 100), (0, 100), (0, 0), (56, 0)], [(6, 52), (46, 52)]], O=[[(34 + 34 * math.cos(math.radians(a)), 50 + 50 * math.sin(math.radians(a))) for a in range(0, 360, 24)]], U=[[(0, 100), (0, 32), (9, 9), (32, 0), (55, 9), (64, 32), (64, 100)]], T=[[(0, 100), (68, 100)], [(34, 94), (34, 0)]])
WIDE = dict(W=90, I=0, P=58, E=56, O=68, U=64, T=68)
def letter(c, at, size, thick, mat):
    """letter of tubes in the plane of x and z, looks to -y"""
    out = []
    for path in LETTERS[c]:
        P = [(at[0] + x * size, at[1], at[2] + z * size) for x, z in path]; strokes = [[P[0]]]
        for i in range(1, len(P)):      # a sharp corner starts a new tube, the round ends make the corner
            strokes[-1].append(P[i])
            if i + 1 < len(P) and dot(unit(sub(P[i], P[i - 1])), unit(sub(P[i + 1], P[i]))) < .6: strokes.append([P[i]])
        for q in strokes:
            fine = []; loop = c == "O"
            for a, b in zip(q, q[1:] + ([q[0]] if loop else [])): k = max(1, round(math.dist(a, b) / 14)); fine += [tuple(p + (r - p) * i / k for p, r in zip(a, b)) for i in range(k)]
            out.append(tube(fine + ([] if loop else [q[-1]]), thick, (0, 1, 0), mat, 10, loop, .85))
    return out

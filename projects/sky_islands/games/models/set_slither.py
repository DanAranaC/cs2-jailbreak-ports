"""Slither: golden serpents. The long one bites its own tail and turns over the ring, a cobra winds around the board. No feathers here (João, 2026-12-28)."""
from kit import *

def skin(k, path, radius, mat="gold", up=None, n=14, belly="paper", spikes="gem:aqua", every=5):
    """body of a snake: every second point stands out a little, that makes diamond scales. up(i, point) = where its back looks to"""
    P = [Vector(p) for p in path]; m = len(P); R = radius if isinstance(radius, (list, tuple)) else [radius] * m; L = []; U = Vector((0, 0, 1)); F = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); w = Vector(up(i, p)) if up else U; w = (w - t * w.dot(t)).normalized(); U = w; s = t.cross(w); F.append((t, w, s)); r = R[i]
        L.append([p + (w * math.sin(a) + s * math.cos(a)) * r * (1.07 if j % 2 else .97) for j in range(n) for a in [2 * math.pi * (j + .5 * (i % 2)) / n]])
    rings = []       # staggered rings: triangles between them are the scales
    bm = bmesh.new(); V = [[bm.verts.new(q) for q in l] for l in L]
    for i in range(m - 1):
        for j in range(n):
            a, b, c, d = V[i][j], V[i][(j + 1) % n], V[i + 1][j], V[i + 1][(j + 1) % n]
            if i % 2 == 0: bm.faces.new((a, b, c)); bm.faces.new((b, d, c))
            else: bm.faces.new((a, b, d)); bm.faces.new((a, d, c))
    bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); k.add(bm, mat)
    if belly: k.loft([[p - w * r * z + s * r * y for y, z in ((-.62, .84), (-.3, 1.13), (.3, 1.13), (.62, .84), (.3, .7), (-.3, .7))] for p, (t, w, s), r in list(zip(P, F, R))[2:-2:2]], belly)
    if spikes:
        for i in range(every, m - 2, every): t, w, s = F[i]; p, r = P[i], R[i]; k.loft([[p + w * r * .9 + t * r * x + s * r * y for x, y in ((-.55, 0), (0, -.3), (.55, 0), (0, .3))], [p + w * r * 1.75 - t * r * .55]], spikes)
    return F
def head(k, at, way, up, r, mat="gold", eye="gem:aqua", mouth=.32, crest=True, third=True, tongue=True):
    """head of a serpent, r = radius of its neck. It looks to `way`"""
    def make():
        oval = lambda x, w, z0, z1: [(x, w * math.cos(a), (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in [2 * math.pi * i / 22 for i in range(22)]]
        k.loft([oval(-1.6, .9, -.9, .9), oval(-.6, 1.1, -.55, 1.1), oval(.4, 1.62, -.3, 1.32), oval(1.4, 1.5, -.1, 1.2), oval(2.6, 1.0, .02, .86), oval(3.5, .7, .06, .62), oval(3.95, .34, .14, .46)], mat)
        k.loft([oval(-.2, 1.0, -.36, .3), oval(.4, 1.3, -.36, .3), oval(1.4, 1.2, -.17, .3), oval(2.6, .78, -.05, .3), oval(3.4, .46, .0, .3)], "wine"); k.ball((.15, 0, -.5), 1, "wine", 18, 10, size=(1.0, 1.05, .4))        # palate and throat: no hole behind the tongue
        jaw = k.group(lambda: (k.loft([oval(-.7, .95, -.95, -.05), oval(.5, 1.36, -.95, -.2), oval(1.8, 1.16, -.92, -.3), oval(3, .66, -.84, -.42), oval(3.5, .26, -.74, -.5)], mat), k.loft([oval(.2, 1.05, -.34, -.1), oval(1.8, .9, -.4, -.2), oval(3, .45, -.5, -.34)], "wine"), [k.lathe([(.11, 0), (0, .55)], "cream", 6, at=(2.9, s * .42, -.45)) for s in (-1, 1)]))
        [p.move(.6, 0, .1).turn(0, math.degrees(mouth), 0).move(-.6, 0, -.1) for p in jaw]
        for s in (-1, 1):
            k.lathe([(.17, 0), (.12, -.5), (0, -1.15)][::-1], "cream", 8, at=(3.1, s * .48, .2)); k.ball((1.75, s * 1.12, .78), .46, eye, 16, 10); k.ball((1.87, s * 1.4, .84), .26, "ink", 10, 6, size=(.42, 1, 1.25)); k.tube(curve([(.7, s * 1.35, 1.05), (1.6, s * 1.42, 1.35), (2.5, s * .98, 1.02)], 7), [.1, .16, .2, .2, .2, .17, .13, .07], mat, 6); k.ball((3.72, s * .3, .5), .08, "ink", 6, 4)
            k.tube(curve([(-.1, s * 1.1, 1.0), (-1.3, s * 1.9, 1.8), (-2.9, s * 2.1, 1.9), (-4.0, s * 1.7, 2.6)], 10), [.34 - .031 * i for i in range(11)], "cream", 8); k.ring((-.35, s * 1.24, 1.15), .38, .09, "gold", 12, 5, turn=(0, 60, s * 30))
        if third: k.ball((.95, 0, 1.24), .42, "gem:sky", 16, 10, size=(1.25, .8, .6)); k.ball((1.03, 0, 1.47), .17, "ink", 8, 5, size=(1.3, .6, .5)); k.ring((.95, 0, 1.27), .5, .1, "gold", 16, 5, turn=(0, 8, 0))
        if tongue: k.tube(curve([(.6, 0, -.62), (2.4, 0, -.5), (4.3, 0, -.5), (5.2, 0, -.25)], 8), [.24, .23, .21, .19, .17, .15, .13, .12, .11], "red", 6); [k.tube(curve([(5.1, 0, -.28), (5.8, s * .35, -.05), (6.4, s * .8, -.2)], 4), [.1, .1, .08, .05, .02], "red", 5) for s in (-1, 1)]
        if crest: [k.feather((-.5 - .28 * abs(i), .42 * i, .95 - .1 * abs(i)), 4.8 - .5 * abs(i), 1.25, "cloud", "gold", turn=(-9 * i, -58 + 4 * abs(i), 6 * i), fine=1, bend=-.1, sweep=0) for i in (-3, -2, -1, 0, 1, 2, 3)]
    P = k.group(make); x = Vector(way).normalized(); z = Vector(up); z = (z - x * z.dot(x)).normalized(); y = z.cross(x); M = Matrix.Translation(at) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(r, 4)
    for p in P: p.m = M @ p.m
    return P

@model("ouroboros", "part", note="Slither: turns over the ring, bites its tail. Radius 840", budget=30000, sharp=30)
def ouroboros(k):
    R, r = 840, 17; N = 520; A = [-3.4 + 357.4 * i / N for i in range(N + 1)]; P = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), 7 * math.sin(math.radians(a * 9)) - 9 * max(0, 1 - (a + 3.4) / 14)) for a in A]        # the thin end lies in the mouth, between the fangs
    rad = [r * min(1, .06 + .34 * min(1, i / 7) + 2 * (i / N)) if i < N * .31 else r * (1 + .12 * math.sin(math.pi * (i / N - .31) / .69)) for i in range(N + 1)]
    skin(k, P, rad, up=lambda i, p: Vector((p.x, p.y, 0)).normalized() * .25 + Vector((0, 0, 1)), every=6, n=12); e, d = Vector(P[-1]), Vector(P[-1]) - Vector(P[-3]); head(k, e, d, (0, 0, 1), 22, mouth=.12, crest=False, tongue=False)

@model("serpent", "slither", note="winds around the board and looks down at the field. No feathers (João): a cobra hood of skin. Origin at the height of the ring", budget=42000, sharp=30)
def serpent(k):
    path = curve([(-150, 110, -430), (-170, 300, -280), (-120, 335, -80), (-110, 200, 60), (-110, -150, 95), (-110, -335, 190), (-105, -265, 318), (-100, -80, 335), (-88, -4, 400), (-74, 0, 500), (-22, 0, 592), (58, 0, 590)], 250); n = len(path); back = Vector((-1, 0, .25))
    rad = [2 + 38 * min(1, i / 90) - 10 * min(1, max(0, (i - 180) / 50)) for i in range(n)]
    skin(k, path, rad, up=lambda i, p: back, n=18, every=6); head(k, path[-1], (1, 0, -.42), (.42, 0, 1), 31, mouth=.42, crest=False)
    def hood(i0, i1, wide, deep, off, m):        # flat skin on both sides of the neck, its edges bend to the front
        rows = []
        for j in range(15):
            u = j / 14; i = round(i0 + (i1 - i0) * u); t = (path[min(i + 1, n - 1)] - path[i - 1]).normalized(); w = (back - t * back.dot(t)).normalized(); s_ = t.cross(w); W = 16 + wide * math.sin(math.pi * u ** .8) ** .75
            line = lambda q, d: path[i] + s_ * (W * q) + w * (d + 9 - 40 * q * q * W / (wide + 16)) ; Y = [-1, -.8, -.5, -.2, .2, .5, .8, 1]
            rows.append([line(q, off) for q in Y] + [line(q, off - deep * (1 - .75 * abs(q))) for q in Y[::-1]])
        k.loft(rows, m)
    hood(192, 240, 122, 9, 6, "gold"); hood(196, 236, 106, 3.4, -4.4, "paper")
    for i in range(199, 234, 5):        # ribs of gold on the light side
        t = (path[i + 1] - path[i - 1]).normalized(); w = (back - t * back.dot(t)).normalized(); s_ = t.cross(w); u = (i - 192) / 48; W = 16 + 112 * math.sin(math.pi * u ** .8) ** .75
        for q in (-1, 1): k.tube([path[i] + s_ * (q * W * v) + w * (1.2 - 40 * v * v * W / 138) for v in (.3, .5, .7, .86)], [1.2, 2, 1.8, .7], "gold", 6)
    for q in (-1, 1):        # an eye on each side of the hood
        i = 216; t = (path[i + 1] - path[i - 1]).normalized(); w = (back - t * back.dot(t)).normalized(); s_ = t.cross(w); c = path[i] + s_ * (q * 80) + w * -13; k.ball(c, 13, "gem:aqua", 22, 12, size=(.55, 1, 1.3)); k.ball(c - w * 6, 6, "ink", 14, 8, size=(.5, .55, 1.4))
    k.ring((-44, 0, 650), 66, 3.4, "gold", 56, 8, turn=(0, 74, 0)); k.ring((-44, 0, 650), 54, 1.8, "glow:warm", 48, 6, turn=(0, 74, 0))
    for i in range(16):
        a = 22.5 * i; b = math.radians(a); v = rot(0, 74, 0) @ Vector((67 * math.cos(b), 67 * math.sin(b), 0)) + Vector((-44, 0, 650)); p = k.lathe([(3.6, 0), (0, 28 if i % 2 else 16)], "gold", 5, turn=(0, 90, a)); p.turn(0, 74, 0).move(*v)

@model("column_snake", "slither", note="winds around the columns (radius 20) of the ring", budget=7000, sharp=30)
def column_snake(k):
    N = 130; P = [Vector(((23 + 7 * (1 - i / N) ** 2 + (7 if i > 118 else 0) * (i - 118) / 12) * math.cos(b), (23 + 7 * (1 - i / N) ** 2 + (7 if i > 118 else 0) * (i - 118) / 12) * math.sin(b), 30 + 250 * i / N)) for i in range(N + 1) for b in [math.radians(-1080 + 1080 * i / N)]]
    skin(k, P, [6.2 * min(1, .15 + i / 45) for i in range(N + 1)], up=lambda i, p: Vector((p.x, p.y, 0)), n=10, every=6, spikes="gem:leaf"); head(k, P[-1], (.86, .5, .1), (0, 0, 1), 7.4, eye="gem:spring", crest=False, third=False)

@model("apple_tree", "slither", note="floats around the arena on its own rock", budget=26000, sharp=26)
def apple_tree(k):
    R = k.R
    # an upside down mountain: rings of rock, each one smaller and turned a little
    for z, q, r, n in ((-30, 58, 40, 9), (-74, 36, 34, 7), (-112, 19, 27, 5), (-146, 7, 22, 3)):
        for i in range(n): a = 2 * math.pi * (i / n) + z; k.ball((q * math.cos(a), q * math.sin(a), z + R.uniform(-7, 7)), r * R.uniform(.85, 1.15), "marble", 8, 5, turn=(R.uniform(0, 90), R.uniform(0, 90), R.uniform(0, 90)))
    k.lathe([(0, -214), (9, -184), (22, -140), (40, -90), (62, -30), (0, -12)], "marble", 9)
    k.pillow((0, 0, 0), (188, 172, 30), "mint", n=36, rows=8, square=.95)
    trunk = curve([(0, 0, 4), (6, -8, 50), (-8, 8, 96), (0, 0, 140)], 14); k.tube(trunk, [17 - .62 * i for i in range(15)], "gold", 10)
    for i in range(7): a = 51.4 * i; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); k.tube(curve([(6 * c, 6 * s, 26), (20 * c, 20 * s, 14), (46 * c, 46 * s, 8)], 6), [8, 7, 6, 5, 4, 3, 1.5], "gold", 7)
    C = ["gem:mint", "gem:aqua", "gem:spring", "gem:ice"]
    for i in range(9):
        a = 40 * i + R.uniform(-8, 8); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); h = 100 + 52 * (i % 3) / 2; l = 78 - 12 * (i % 3); br = curve([(0, 0, h - 20), (l * .5 * c, l * .5 * s, h + 14), (l * c, l * s, h + 34)], 6); k.tube(br, [5, 4.6, 4, 3.4, 2.8, 2, 1.2], "gold", 7)
        for j in range(8): p = br[3 + j % 4]; k.crystal(tuple(p), R.uniform(3.6, 6), R.uniform(22, 40), C[(i + j) % 4], turn=(0, R.uniform(10, 72), a + R.uniform(-80, 80)))
        q = br[5]; k.tube([q, q - Vector((0, 0, 12))], .6, "gold", 5); k.pillow((q.x, q.y, q.z - 19), (15, 15, 14.4), "gem:sun" if i % 3 else "gem:red", n=14, rows=8, square=.95); k.feather((q.x, q.y, q.z - 12.6), 9, 4.4, "leaf", None, turn=(0, 58, a), fine=0)
    top = Vector((0, 0, 132))
    for i in range(14): a = 137.5 * i; k.crystal(tuple(top), R.uniform(5, 7.5), R.uniform(36, 62), C[i % 4], turn=(0, 6 + 4.6 * i, a))
    N = 70; P = [Vector((q * math.cos(b), q * math.sin(b), 8 + 92 * i / N)) for i in range(N + 1) for b, q in [(math.radians(60 + 760 * i / N), 21 - 5 * i / N + 26 * max(0, 1 - i / 16) + 16 * max(0, (i - 60) / 10))]]
    skin(k, P, [5 * min(1, .15 + i / 30) for i in range(N + 1)], mat="teal", up=lambda i, p: Vector((p.x, p.y, 0)), n=10, every=5, spikes="gem:sun"); head(k, P[-1], (P[-1] - P[-3]) + Vector((P[-1].x, P[-1].y, 0)).normalized() * 2, (0, 0, 1), 6, mat="teal", eye="gem:sun", crest=False, third=False)

@model("snake_eggs", "slither", note="nest on the corners of the south platform", budget=6000)
def snake_eggs(k):
    R = k.R
    for i in range(34): a = R.uniform(0, 360); z = 1 + 5 * R.random(); r = 13 + 3 * z / 6; k.tube([(r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d)), z + R.uniform(-1, 1.6)) for d in (-36, -12, 12, 36)], [.4, .9, .9, .4], "gold" if i % 3 else "honey", 5)
    k.cyl((0, 0, .6), 13, 3, "honey", 18)
    for i, (x, y, h, t) in enumerate(((0, 1, 17, 0), (7, -3, 14, 14), (-7, -4, 14, -14), (1, 8, 13, 0), (-2, -8, 13, 6))): c = ("gem:aqua", "gem:lilac", "gem:mint", "gem:sun", "gem:pink")[i]; k.ball((x, y, 4 + h / 2), h / 2, c, 16, 12, turn=(t, t, 0), size=(.74, .74, 1)); k.ring((x, y, 4 + h * .46), h * .37, .5, "gold", 16, 5, turn=(t, t, 0))

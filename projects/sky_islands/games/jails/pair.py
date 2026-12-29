"""The jails for two: Wolf, Spider, Serpent, Ram. See frame.py"""
from frame import *
def wolf():
    """Kennel without a back wall: the two heads push into the cell from behind, their neck comes out of a stone well"""
    j = Jail("wolf", 2); b, it, R_ = j.main, j.things, j.R; X0, X1, Y = -165, 165, 175; MX, MZ, MS = -238, 208, 1.9; C = [np.array(p, float) for p in ((X1, 68), (X1, Y), (0, Y), (X0, Y), (X0, 0), (X0, -Y), (0, -Y), (X1, -Y), (X1, -68))]; P = rect(-640, -330, 262, 330); platform(b, P, 250); bridge(b, 240, 390); inlay(b, rect(X0, -Y, X1, Y), (-24, 2.5), (-32, 1), (44, 2.5), (52, 1.2)); E = edges(C)
    [pillar(b, p, r=1.05 if i not in (0, 8) else .8) for i, p in enumerate(C) if i != 4]; door(b, X1, 68)
    for i in (1, 8): bars(b, *E[i], style="arch", gap=19)
    for i in (2, 7): wall(b, *E[i])
    for i in (3, 6): bars(b, *E[i], style="spear", gap=19)
    fence(b, C[3], C[5], 46)
    Q = rect(X0, -Y, X1, Y); rim(b, Q, skip=(2,)); lid(b, Q, 188, 198)          # light arches only over the front half, the heads need the sky
    for x in (30, 76, 122): b.tube([(x, y, 198 + 30 * math.cos(y / Y * PI / 2)) for y in np.linspace(-Y, Y, 13)], 3.4, "gold", 8)
    for y in (-88, 0, 88): b.tube([(30, y, 198 + 30 * math.cos(y / Y * PI / 2)), (X1 - 6, y, 198 + 30 * math.cos(y / Y * PI / 2) * .6)], 2.6, "gold", 8)
    c = (X1, 0, 198); b.lathe(c, [(30, 0), (34, 5), (22, 12), (14, 16)], "gold", 20); eyeball(b, (X1 + 4, 0, 236), (1, 0, 0), 17); tor(b, (X1, 0, 236), 25, 4, n=30, axis=(1, 0, 0))
    for s in (-1, 1): b.tube([(X1, s * 20, 210), (X1, s * 52, 236), (X1, s * 66, 292), (X1 - 6, s * 52, 338)], [10, 11, 8, .6], "gold", 8); flame(b, (X1, s * Y, 198), 1.3); flame(b, (X0, s * Y, 198), 1.1)          # ears over the door
    m = j.monster("wolf", (MX, 0, MZ), MS, move="pull"); w = np.array((MX - 128 * MS, 0., 0)); b.lathe(w, [(172, 0), (172, 12), (156, 20), (156, 54), (166, 62), (166, 78), (134, 78), (134, 6), (0, 6)], "marble", 16); [tor(b, w + (0, 0, z), r, 3, n=48, k=6) for z, r in ((14, 171), (56, 158), (78, 165), (78, 135))]
    for i in range(16): a = 2 * PI * (i + .5) / 16; b.hull([w + polar(r, a + e, z) for r in (130, 170) for e in (-.2, .2) for z in (0, 78)]); gem(b, w + polar(153.5, a, 37), polar(1, a), polar(1, a + PI / 2), 12, 13, 4, "rune" if i % 2 else "gold"); flame(b, w + polar(150, a, 78), .7 if i % 2 else 1.1)
    for e in j.ends(): tower(b, e, e[2])
    # inside: rope with a ball between two rings, straw beds, bowls, bones, claw marks
    x = -58; it.tube([(x, y, 46 - 9 * math.cos(y / 116 * PI / 2)) for y in np.linspace(-150, 150, 15)], 2.6, "straw", 7)
    for s, m_ in ((-1, "red"), (1, "scale")): pedestal(it, (x, s * 150), 58, 13); tor(it, (x, s * 137, 46), 9, 2.2, n=20, axis=(0, 1, 0)); it.lathe((x, s * 150, 58), [(9, 0), (13, 7), (10, 14), (0, 18)], m_, 12); rug(it, (x, s * 96, 0), 26, 26, 0, m_)
    B_ = j.part("ball", (x, 0, 38)); B_.lathe((0, 0, 0), [(13 * math.sin(a), -13 * math.cos(a)) for a in np.linspace(0, PI, 9)], "wood", 14); [tor(B_, (0, 0, 0), 13, 1.6, "straw", 18, 5, u) for u in ((0, 0, 1), (1, 0, 0), (0, 1, 0))]; S_ = j.part("beat", (x, 0, 128)); S_.lathe((0, 0, 0), [(0, -20), (13, 0), (0, 20)], "amber", 6); tor(it, (x, 0, 128), 21, 2.4, n=28, axis=(1, 0, 0)); tor(it, (x, 0, 128), 25, 1.4, n=28, axis=(0, 1, 0))
    for p in ((-124, 128), (112, -132), (-122, -132)): straw(it, (*p, 0), 31, R_, 110)
    [bowl(it, (*p, 0), 14, "gold", f) for p, f in (((118, 132), "water"), ((-6, 146), "red"))]; [bone_(it, (x_, y_, 3), (x_ + 26 * math.cos(a), y_ + 26 * math.sin(a), 3 + z)) for x_, y_, a, z in ((84, 128, .4, 0), (96, 148, 2.2, 3), (-118, 104, 1, 9), (122, -104, 2.6, 0), (24, -144, .1, 0))]; claws(it, (92, 66), (1, .5)); claws(it, (30, -84), (.3, 1), 3); candles(it, (142, 148, 0), R_, 5, 8)
    for s in (-1, 1):
        for k in range(4): it.add([(84 + 9 * k + a, s * 163.4, z) for a, z in ((0, 146 - 4 * k), (3, 110), (-7, 62 + 5 * k), (-4, 108))], [(0, 1, 2, 3), (3, 2, 1, 0)], "burnt")
    j.d.update(door=X1, front=390, cell=[X1 - 8, Y - 8], spawn=[[x, 96], [x, -96]], use=dict(red=[x, -150, 50], green=[x, 150, 50]), travel=112, lamp=[0, 0, 160], side=350, check=[["floor", 60, 40, 60, -2, 2], ["bridge", 340, 0, 60, -2, 2]]); j.views = dict(front=((1300, -960, 470), (-160, 0, 150), 34), inside=((150, 60, 70), (-70, -16, 92), 15)); return j
def spider():
    """Low cage with eight sides, its roof is a web of gold. The Spider stands on it, every leg is chained to the edge"""
    j = Jail("spider", 2); b, it, R_ = j.main, j.things, j.R; C = ngon(8, 172); P = ngon(8, 286); platform(b, P, 210); bridge(b, 262, 410); inlay(b, C, (-24, 2.5), (34, 2.5), (44, 1.2), (70, 1.2)); [pillar(b, p, r=1.05) for p in C]; E = edges(C); door(b, 172, 71.2)
    for i, (p, q) in enumerate(E[1:], 1): bars(b, p, q, style="lattice") if i % 2 == 0 else bars(b, p, q, style="gothic", gap=19)
    rim(b, C, out=50); lid(b, C, 188, 198); M = miter(C)
    for i in range(16):          # the web: sixteen threads, five rounds that hang through between them
        a = 2 * PI * i / 16; r = 172 if i % 2 == 0 else 184; b.tube([polar(8, a, 190), polar(r, a, 194)], 2.8, "gold", 7)
        for k, r_ in enumerate((34, 66, 98, 128, 156)): a1 = a + 2 * PI / 16; b.tube([polar(r_ * (1 - .16 * math.sin(t * PI)), a + (a1 - a) * t, 191 + r_ * .015) for t in (0, .25, .5, .75, 1)], 1.8, "gold", 5)
    b.lathe((0, 0, 190), [(12, -5), (16, 0), (12, 5), (0, 8)], "gold", 16); m = j.monster("spider", (-14, 0, 262), 1.06, move="twitch")
    for e in j.ends(): a = math.atan2(e[1], e[0]); r = math.hypot(*e[:2]); q = polar(r, a, 198); hook(b, e, 5.5); b.lathe(q, [(11, 0), (11, 4), (7, 6), (7, max(7, e[2] - 201)), (0, max(7, e[2] - 201))], "gold", 12)
    for i, p in enumerate(C):          # thorn buttresses at the corners
        if i in (0, 7): continue
        o = v3(unit(p)); t = np.array((-o[1], o[0], 0)); q = v3(p); T = np.linspace(0, 1, 9); top = [(14 + 72 * v, 150 - 118 * v ** .5) for v in T]; low = [(14 + 58 * v, 92 * (1 - v) ** 1.6) for v in T]; n = 9; K = [q + o * r_ + np.array((0, 0, z_)) + t * s * 8 for s in (-1, 1) for r_, z_ in top + low]; F = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]; F += [tuple(2 * n + v for v in f)[::-1] for f in F] + [(k, 2 * n + k, 2 * n + k + 1, k + 1) for k in range(n - 1)] + [(n + k, n + k + 1, 3 * n + k + 1, 3 * n + k) for k in range(n - 1)] + [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]; b.add(K, F, "marble"); b.tube([q + o * r_ + np.array((0, 0, z_ + 1)) for r_, z_ in top], 3, "gold", 8); b.hull([q + o * r_ + t * s * 8 + np.array((0, 0, z_)) for r_, z_ in ((14, 0), (14, 150), (86, 0), (86, 32), (50, 70)) for s in (-1, 1)]); b.lathe(q + o * 84, [(12, 0), (12, 30), (8, 36), (0, 62)], "marble", 10); b.lathe(q + o * 84 + (0, 0, 34), [(9, 0), (10, 4), (4, 10), (0, 40)], "gold", 8)
    # inside: the leg that sweeps, a web on the floor, cocoons, purple lamps
    for i in range(12): a = 2 * PI * i / 12; it.tube([polar(24, a, .6), polar(150, a, .6)], 1, "silk", 4); [it.tube([polar(r * (1 - .1 * math.sin(t * PI)), a + 2 * PI / 12 * t, .6) for t in (0, .33, .67, 1)], .9, "silk", 4) for r in (48, 76, 104, 130, 150)]
    it.lathe((0, 0, 0), [(24, 0), (24, 5), (18, 9), (0, 9)], "marble", 20); tor(it, (0, 0, 6), 23, 2.2, n=24, k=6)
    l = j.part("leg", (0, 0, 14)); l.lathe((0, 0, 0), [(0, -6), (15, -4), (19, 6), (15, 18), (8, 26), (0, 28)], "chitin", 14); T = np.linspace(0, 1, 13); path = [(10 + 142 * t, 5 * math.sin(t * PI * 1.5), 5 * math.sin(t * PI)) for t in T]; l.tube(path, [8 - 5.4 * t + 1.6 * math.sin(t * 19) for t in T], "chitin", 9); [l.tube([p, np.array(p) + (3, s * 9, 6)], [1.6, .1], "chitin", 5) for i, p in enumerate(path[2:-1]) for s in ((-1, 1)[i % 2],)]; l.lathe((152, -5, 0), [(3, 0), (2.6, 7), (0, 19)], "gold", 7, axis=(1, .3, -.3)); [tor(l, path[i], 8.4 - 5.4 * T[i] + 1, 1.5, "gold", 12, 5, (1, 0, 0)) for i in (3, 7)]; [l.lathe((11 * math.cos(a), 11 * math.sin(a), 18), [(3, 0), (0, 3)], "ember", 6) for a in (.6, 1.6, 2.9, 4.2, 5.4)]
    for a, z, s in ((1.45, 118, 1.5), (2.5, 126, 1.9), (3.75, 120, 1.6), (4.75, 130, 1.2), (2.05, 140, 1.)): c = polar(142, a, z); it.tube([c + (0, 0, 70), c + (0, 0, 3)], 1, "silk", 4); it.lathe(c, [(0, -38 * s), (7 * s, -31 * s), (10.5 * s, -18 * s), (9 * s, -4 * s), (4 * s, 3), (0, 6)], "silk", 11); [tor(it, c + (0, 0, z_ * s), r_ * s, .8, "straw", 12, 4, unit((R_.normal(0, .2), R_.normal(0, .2), 1))) for z_, r_ in ((-27, 9), (-19, 10.8), (-10, 10.6), (-3, 8.6))]
    for a in (.85, 2.2, 4.08, 5.43): c = polar(128, a, 136); it.tube([c + (0, 0, 56), c + (0, 0, 18)], 1.3, "gold", 6); it.lathe(c, [(0, -20), (8, -9), (10, 4), (5, 14), (0, 18)], "purple", 6); it.lathe(c + (0, 0, 12), [(12, 0), (6, 7), (0, 10)], "gold", 6)
    for i in (2, 4, 6):          # webs in the corners
        p = v3(C[i]) * .93; q0, q1 = v3(C[i - 1]) * .93, v3(C[(i + 1) % 8]) * .93
        for z0, z1 in ((166, 110),): [it.tube([p + (q0 - p) * u + (0, 0, z0), p + (0, 0, z1 + 20 * u), p + (q1 - p) * u + (0, 0, z0)], .6, "silk", 3) for u in (.15, .28, .42, .56)]; [it.tube([p + (0, 0, z1), p + (q - p) * .6 + (0, 0, z0)], .6, "silk", 3) for q in (q0, q1)]
    j.d.update(door=172, front=410, cell=[164, 164], spawn=[[78, 40], [-78, -40]], reach=[30, 160], lamp=[0, 0, 150], purple=1, side=330, check=[["floor", 120, 30, 60, -2, 2], ["bridge", 350, 0, 60, -2, 2]]); j.views = dict(front=((1230, -900, 480), (-10, 0, 120), 32), inside=((158, 40, 72), (-60, -10, 88), 15)); return j
def ivy(b, at, k, R_):
    """ivy on a pillar of size k: stems lie on the stone, follow its shape and twist around it, every leaf sits on its stem"""
    PR = np.array(((0, 20), (9, 20), (13, 16), (20, 14), (24, 11), (89, 10.4), (153, 9.8), (155, 12), (160, 12), (169, 16), (176, 18))); r = lambda z: float(np.interp(z, PR[:, 0], PR[:, 1])) * k; at = v3(at)
    def leaf(p, out, down, s, m):          # five points, folded in the middle like a real leaf, on a short stalk
        side = unit(np.cross(out, down)); q = p + out * 1.7; L = ((0, 0, .1), (.5, -.35, .25), (.95, -.1, .45), (.62, .32, .3), (.6, .85, .35), (.22, .75, .2), (0, 1.35, .0)); mid = [q + down * s * t + out * h for t, h in ((0, .2), (.35, .3), (.8, .3), (1.35, -.2))]
        for e in (1, -1): P = [q + side * e * x * s + down * y * s + out * z * s * .55 for x, y, z in L[1:6]]; b.add(mid + P, [((0, 4, 5, 1), (1, 5, 6), (1, 6, 7, 2), (2, 7, 8), (2, 8, 3))[g] for g in range(5)], m)
    for n in range(2):
        a0, w, top = R_.uniform(0, 2 * PI) + 3 * n, R_.choice((-1, 1)) * R_.uniform(.9, 1.5), R_.uniform(70, 172) if n else 172; T = np.linspace(0, 1, 22); an = [a0 + w * 2.2 * t + .28 * math.sin(t * 13 + n) for t in T]; Z = [2 + (top - 2) * t for t in T]; rad = [1.9 * (1 - .72 * t) for t in T]; P = [at + polar(r(z) + q * .55, a, z) for a, z, q in zip(an, Z, rad)]; b.tube(P, rad, "bark", 5)
        for i in range(1, 22):
            for _ in range(3): a = an[i] + R_.uniform(-.42, .42); z = Z[i] + R_.uniform(-4, 4); o = polar(1, a); b_ = at + polar(r(z), a, z); abs(a - an[i]) > .1 and b.tube([P[i], b_ + o * .3], .42, "bark", 3); leaf(b_, o, unit(np.array((0, 0, -1.)) + np.array((-o[1], o[0], 0)) * R_.uniform(-.8, .8) + o * .15), R_.uniform(4.6, 7.6) * (1.1 - .35 * i / 22), "leaf" if R_.uniform() < .6 else "leaf_")
def serpent():
    """Round temple. The body winds around the columns, the coils and the head lie on the roof"""
    j = Jail("serpent", 2); b, it, R_ = j.main, j.things, j.R; C = ngon(10, 176); P = oval(306, 306, 40); platform(b, P, 220); bridge(b, 285, 430); inlay(b, oval(176, 176, 48), (-26, 2.5), (-34, 1), (30, 2.5), (92, 2.5), (100, 1.2)); [pillar(b, p, r=1.15) for p in C]; E = edges(C); door(b, 176, 57)
    for p, q in E[1:]: bars(b, p, q, style="wave", gap=17)
    rim(b, C, out=26); b.lathe((0, 0, 198), [(196, 0), (196, 6), (176, 14), (176, 22), (150, 30), (110, 34), (96, 34), (96, 26), (150, 20), (160, 0)], "marble", 60); [tor(b, (0, 0, z), r, 3, n=60) for z, r in ((205, 192), (221, 174), (232, 98))]; [b.hull([polar(r, a, z) for a in (t, t + 2 * PI / 10) for r, z in ((196, 198), (196, 206), (110, 232), (96, 198))]) for t in 2 * PI * np.arange(10) / 10]
    for i in range(8): a = 2 * PI * i / 8; b.tube([polar(6, a, 216), polar(100, a, 229)], 3.4, "gold", 8)
    for r in (36, 68): tor(b, (0, 0, 216 + r * .13), r, 2.6, n=40)
    lid(b, ngon(10, 100), 212, 226)
    for i in range(20): a = 2 * PI * (i + .5) / 20; b.lathe(polar(186, a, 208), [(5, 0), (6, 4), (3, 9), (0, 26)], "gold", 8)
    m = j.monster("serpent", (-22, 0, 286), 1.12, move="breathe"); T = np.linspace(0, 1, 70); body = []
    for t in T:          # from the coils on the roof, outside around the columns, down to the floor. It never crosses the door
        a = 1.9 + t * 3.75; r = 108 + 124 * min(1, t / .13) ** .7; z = 246 - 6 * t if t < .13 else 245 - 226 * ((t - .13) / .87) ** .92; body.append((*polar(r + 5 * math.sin(t * 24), a)[:2], z + 4 * math.sin(t * 17)))
    b.tube(body, [23 * (1 - .06 * math.sin(t * 9)) * min(1, (1.02 - t) / .42) ** .62 for t in T], "scale", 14); [b.hull([np.array(p) + (x, y, z) for p in body[i:i + 5:4] for x in (-15, 15) for y in (-15, 15) for z in (-15, 15)]) for i in range(8, 62, 4)]
    for k in (16, 30, 44): d = unit(np.array(body[k + 1]) - body[k - 1]); w = 23 * min(1, (1.02 - T[k]) / .42) ** .62 + 2.4; b.lathe(body[k], [(w, -6), (w + 3, -6), (w + 3, 6), (w, 6), (w, -6)], "gold", 24, axis=d); a = math.atan2(body[k][1], body[k][0]); chain(b, np.array(body[k]) + polar(w, a), polar(292, a, 6), 5)
    for k in range(6, 60, 2): d = unit(np.array(body[k + 1]) - body[k - 1]); w = 23 * min(1, (1.02 - T[k]) / .42) ** .62; o = unit(np.cross(d, np.cross((0, 0, 1), d))); c = np.array(body[k]) + o * w * .92; b.tube([c, c + o * w * .36 - d * w * .1, c + o * w * .62 - d * w * .5], [w * .2, w * .13, .1], "bone", 5)
    for e in j.ends(): a = math.atan2(e[1], e[0]); r = math.hypot(*e[:2]); hook(b, e, 5.5); q = polar(min(r, 190), a, 206); arm(b, q, e, 5, 0)
    # inside: pool in the middle, nest with eggs, shed skin, moss
    it.lathe((0, 0, 0), [(50, 0), (50, 4), (46, 6), (46, 17), (50, 20), (50, 25), (38, 25), (38, 12), (0, 12)], "marble", 40); it.lathe((0, 0, 20), [(38, 0), (0, 0)], "water", 32); tor(it, (0, 0, 25), 44, 2, n=40, k=6); it.hull([polar(50, 2 * PI * i / 12, z) for i in range(12) for z in (0, 25)]); it.lathe((0, 0, 12), [(8, 0), (6, 6), (4, 12), (9, 18), (0, 20)], "gold", 14)
    n_ = np.array((-116., 40, 0)); [it.tube([n_ + polar(26 + R_.uniform(-5, 6), a + t * .9, 3 + R_.uniform(0, 9)) for t in (0, .5, 1)], 1.5, "straw" if i % 3 else "moss", 5) for i, a in enumerate(R_.uniform(0, 6.28, 44))]; [it.lathe(n_ + (x, y, 2), [(9 * math.sin(t * PI) ** .9 * (1.08 - .22 * t), 25 * t) for t in np.linspace(0, 1, 10)], "scale", 14, axis=unit((x * .015, y * .015, 1))) for x, y in ((-11, -6), (10, -9), (2, 11))]; it.hull([n_ + polar(28, k * PI / 4, z) for k in range(8) for z in (0, 14)])
    g = j.part("egg", (0, 0, 60)); g.lathe((0, 0, -13), [(10 * math.sin(t * PI) ** .9 * (1.08 - .22 * t), 28 * t) for t in np.linspace(0, 1, 13)], "scale", 18); [tor(g, (0, 0, z), r, 1.2, "gold", 18, 5) for z, r in ((-5, 9.9), (4, 9))]; [g.lathe(polar(9.6, a, -.5), [(2.4, 0), (0, 2)], "ember", 4, axis=polar(1, a)) for a in 2 * PI * np.arange(5) / 5]
    S = [np.array((118 - 30 * t, -86 - 34 * t + 14 * math.sin(t * 7), 5 + 4 * math.sin(t * 5))) for t in np.linspace(0, 1.6, 22)]; it.tube(S, [11 * (1 - .4 * i / 21) * (1 + .13 * math.sin(i * 2.4)) for i in range(22)], "silk", 9)
    for i in range(1, 10):          # moss climbs on the columns
        c = v3(C[i] * .955); [it.lathe(c + (R_.normal(0, 9), R_.normal(0, 9), R_.uniform(0, 5)), [(R_.uniform(4, 9), 0), (R_.uniform(2, 5), 5), (0, 8)], "moss", 7) for _ in range(5)]; ivy(it, C[i], 1.15, R_)
    candles(it, (-60, -128, 0), R_, 5, 9); bowl(it, (70, 122, 0), 13, "gold", "amber")
    j.d.update(door=176, front=430, cell=[166, 166], spawn=[[30, 92], [30, -92]], lamp=[0, 0, 150], side=330, check=[["floor", 110, 30, 60, -2, 2], ["bridge", 380, 0, 60, -2, 2]]); j.views = dict(front=((1230, -940, 520), (-10, 0, 150), 32), inside=((158, 34, 72), (-60, 0, 84), 15)); return j
def ram():
    """A gate of two huge pylons with a beam. The Ram hangs from it in chains and looks down through the roof"""
    j = Jail("ram", 2); b, it, R_ = j.main, j.things, j.R; H = 170; C = [np.array(p, float) for p in ((H, 68), (H, H), (0, H), (-H, H), (-H, 0), (-H, -H), (0, -H), (H, -H), (H, -68))]; P = rect(-290, -400, 266, 400); platform(b, P, 250); bridge(b, 246, 395); inlay(b, rect(-H, -H, H, H), (-24, 2.5), (-32, 1), (40, 2.5), (48, 1.2)); E = edges(C); [pillar(b, p, r=1.05 if i not in (0, 8) else .8) for i, p in enumerate(C)]; door(b, H, 68)
    for i in (1, 8): bars(b, *E[i], style="spear", gap=16)
    for i in (2, 7): bars(b, *E[i], style="gothic", gap=18)
    for i in (3, 6): wall(b, *E[i])
    for i in (4, 5): bars(b, *E[i], style="spear", gap=18)
    Q = rect(-H, -H, H, H); rim(b, Q); lid(b, Q, 186, 197); [b.box((x - 3, -H, 184), (x + 3, H, 190), "gold", solid=False) for x in (62, 100, 138)]; [b.box((59, y - 4, 189), (H, y + 4, 197), "gold", solid=False) for y in (-85, 0, 85)]; [flame(b, v3(p, 198)) for p in Q]
    m = j.monster("ram", (-72, 0, 312), 1.3, move="ram", pitch=30); e0, e1 = j.ends(); x = e0[0]; top = e0[2]
    for s in (-1, 1):          # pylons: three blocks, gold corners, big runes
        c = np.array((x, s * 322, 0.)); w = (46, 52)
        for z0, z1, k in ((0, 26, 1.28), (26, 34, 1.16), (34, 150, 1), (150, 166, 1.14), (166, top - 34, .9), (top - 34, top - 16, 1.12), (top + 78, top + 96, 1.1)): b.box((-w[0] * k, -w[1] * k, z0), (w[0] * k, w[1] * k, z1), "marble", 0, c, bevel=2.5, solid=k in (1.28, 1, .9))
        for z, k in ((34, 1.1), (150, 1.08), (166, 1.1), (top - 34, 1.06), (top + 78, 1.05)): b.box((-w[0] * k, -w[1] * k, z - 3), (w[0] * k, w[1] * k, z + 3), "gold", 0, c, solid=False)
        for z0, z1, k in ((38, 146, 1), (170, top - 38, .9)): [b.box((sx * w[0] * k - 5, sy * w[1] * k - 5, z0), (sx * w[0] * k + 5, sy * w[1] * k + 5, z1), "gold", 0, c, solid=False, bevel=2) for sx in (-1, 1) for sy in (-1, 1)]
        for f in (-1, 1): gem(b, c + (f * w[0], 0, 92), (f, 0, 0), (0, 1, 0), 22, 44, 5, "rune"); gem(b, c + (f * w[0] * .9, 0, (166 + top - 34) / 2), (f, 0, 0), (0, 1, 0), 18, (top - 210) * .42, 5, "gold"); gem(b, c + (0, f * w[1], 92), (0, f, 0), (1, 0, 0), 18, 40, 4, "gold")
        b.lathe(c + (0, 0, top + 96), [(30, 0), (36, 10), (36, 18), (20, 34), (26, 46), (12, 70), (0, 128)], "gold", 16)
    b.box((x - 30, -412, top + 2), (x + 30, 412, top + 72), "wood", bevel=5); b.hull([(x + a, y, z) for a in (-30, 30) for y in (-412, 412) for z in (top + 2, top + 72)])
    for y in (-396, -250, -160, 0, 160, 250, 396): b.box((x - 33, y - 9, top - 1), (x + 33, y + 9, top + 75), "gold", solid=False); [b.lathe((x + f * 33, y, z), [(5, 0), (5, 3), (0, 6)], "gold", 8, axis=(f, 0, 0)) for f in (-1, 1) for z in (top + 16, top + 58)]
    for y in (-78, 78): [gem(b, (x + f * 30, y, top + 37), (f, 0, 0), (0, 1, 0), 30, 18, 4, "rune") for f in (-1, 1)]
    for e in (e0, e1): b.lathe(e + (0, 0, -8), [(13, 10), (15, 4), (10, -2), (6, -4), (6, 8)], "gold", 14); b.lathe(e + (0, 0, 2), [(12, 0), (15, 4), (15, 9), (0, 9)], "gold", 16)
    # inside: the gong, hay, trough, red signs on the walls
    gx = -104; [it.box((gx - 6, s * 54 - 6, 0), (gx + 6, s * 54 + 6, 128), "wood", solid=False) for s in (-1, 1)]; it.box((gx - 8, -72, 122), (gx + 8, 72, 134), "wood", solid=False); [it.lathe((gx, s * 74, 128), [(9, -5), (12, 0), (9, 5), (0, 9)], "gold", 12, axis=(0, s, 0)) for s in (-1, 1)]; [it.box((gx - 14, s * 54 - 14, 0), (gx + 14, s * 54 + 14, 10), "marble", solid=False) for s in (-1, 1)]; [it.tube([(gx, s * 22, 122), (gx, s * 20, 100)], 1.4, "straw", 6) for s in (-1, 1)]; it.hull([(gx + a, y, z) for a in (-10, 10) for y in (-66, 66) for z in (0, 134)])
    g = j.part("gong", (gx, 0, 66)); g.lathe((0, 0, 0), [(0, -2.6), (30, -2.6), (40, -5), (42, 0), (40, 5), (31, 3), (27, 4.4), (13, 4.2), (10, 8.4), (0, 9.4)], "gold", 40, axis=(1, 0, 0)); tor(g, (4.6, 0, 0), 20, 1, "wood", 32, 6, (1, 0, 0)); [gem(g, (4.4, 35.4 * math.cos(a), 35.4 * math.sin(a)), (1, 0, 0), (0, 1, 0), 2.4, 3.6, 2, "rune") for a in 2 * PI * np.arange(12) / 12]
    S = j.part("signal", (gx + 9, 0, 146)); [S.lathe((0, s * 17, 0), [(0, -8), (12, 0), (0, 8)], "ember", 12, axis=(1, 0, 0)) for s in (-1, 1)]; [S.tube([(4, s * 6, 7), (4, s * 30, 17)], 2, "ember", 6) for s in (-1, 1)]
    straw(it, (118, 122, 0), 34, R_, 130, 14); straw(it, (-132, 130, 0), 28, R_, 90); q = (118, -128, 0); it.box((-38, -15, 0), (38, 15, 8), "marble", 0, q); [it.box((-38, s * 13 - 2, 8), (38, s * 13 + 2, 21), "marble", 0, q, solid=False) for s in (-1, 1)]; [it.box((s * 36 - 2, -15, 8), (s * 36 + 2, 15, 21), "marble", 0, q, solid=False) for s in (-1, 1)]; it.box((-34, -11, 14), (34, 11, 16), "water", 0, q, solid=False, bevel=0)
    SIGN = (((0, 0), (0, 30)), ((0, 30), (12, 18)), ((0, 16), (12, 30)), ((0, 0), (10, 12)), ((0, 30), (0, 0)), ((12, 0), (12, 30)))
    for s in (-1, 1):
        for i in range(5): [it.tube([(-126 + 22 * i + a[0], s * 157.6, 74 + a[1] * 1.3), (-126 + 22 * i + c[0], s * 157.6, 74 + c[1] * 1.3)], 1.6, "red", 5) for k, (a, c) in enumerate(SIGN) if (i * 7 + k * 3 + (s > 0)) % 5 < 3]
    claws(it, (60, 40), (1, .2), 3); [candles(it, (-140, y, 0), R_, 5, 8) for y in (-84, 86)]; rug(it, (gx + 74, 0, 0), 34, 50)
    j.d.update(door=H, front=395, cell=[H - 8, H - 8], spawn=[[0, 60], [0, -60]], use=dict(gong=[gx + 6, 0, 62]), lamp=[0, 0, 150], side=440, check=[["floor", 100, 0, 60, -2, 2], ["bridge", 340, 0, 60, -2, 2]]); j.views = dict(front=((1360, -980, 520), (-40, 0, 190), 32), inside=((156, 40, 72), (-60, 0, 96), 15)); return j

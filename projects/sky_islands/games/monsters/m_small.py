"""The four monsters of the prisons for one person: Eye, Mask, Crown, Lantern moth"""
from forge import *
@monster("eye", lo=(-120, 0, -112), hi=(78, 132, 142), cell=.7, way=(1, -.42, .02))
def eye(c, H):
    """a floating head that is nearly only an eye: big mouth below, small eyes on stalks, bone brows. Every stalk has its own gold ring"""
    R = np.random.default_rng(4); E0 = np.array((29, 0, 14), f4); c.ball((0, 0, 0), (57, 58, 57), "lid"); c.ball((12, 0, -30), (45, 47, 34), "lid", 14); c.ball((-30, 0, 8), (44, 46, 46), "lid", 12); [c.ball((18, 46, 4), (18, 14, 17), "lid", 10)]
    c.field(lambda x, y, z: np.maximum((np.sqrt((y / 34) ** 2 + ((z - 14) / 25) ** 2) - 1) * 25, 10 - x), (0, 0, -30), (78, 50, 60), "ball", 3, cut=True); c.ball(E0, 32, "ball", 1); c.ball(E0 + (9, 0, 0), 25.5, "ball", 4)
    for k, w in ((1.03, 5.5), (1.24, 4)): c.rope([(math.sqrt(max(0, (61 - 7 * (k - 1)) ** 2 - (35 * k * math.cos(a)) ** 2 - (26 * k * math.sin(a) + 14 * .6) ** 2)) + 3, 35 * k * math.cos(a), 26 * k * math.sin(a) + 14, w) for a in np.linspace(-PI / 2, PI / 2, 15)], "lid", 4)
    c.rope([(61, 4, 34, 6), (59, 17, 44, 8.5), (45, 36, 50, 8), (25, 51, 48, 5), (8, 60, 52, 1)], "horn", 5)
    for x, y, z, k in ((60, 9, 42, .8), (54, 23, 53, 1.15), (41, 38, 56, 1), (24, 51, 53, .8)): c.rope([(x, y, z, 5.5 * k), (x - 2, y + 4 * k, z + 13 * k, 3.6 * k), (x - 10 * k, y + 7 * k, z + 25 * k, .5)], "horn", 4)
    # the mouth
    c.rope([(66, 0, -37, 11), (57, 20, -36, 11), (42, 39, -29, 8.5), (24, 54, -14, 2)], "mouth", 3, cut=True); c.ball((22, 0, -37), (36, 36, 14), "mouth", 6, cut=True); up = [(62, 0, -23, 4.6), (55, 20, -22, 5), (41, 39, -17, 4.6), (22, 55, -7, 2.6)]; lo = [(58, 0, -53, 6), (50, 20, -51, 6), (37, 39, -41, 5), (21, 54, -20, 2.6)]; c.rope(up, "lip", 5); c.rope(lo, "lip", 5)
    c.rope([(6, 0, -46, 12), (30, 0, -47, 10), (46, 0, -46, 6)], "mouth", 2)
    A, B = spline(up, 9), spline(lo, 9)
    for s in (-1, 1):
        for i in range(11): t = (i + .35) / 11.6; p = A[int(t * (len(A) - 1))]; l = (17 if i in (2, 5) else 8.5) * R.uniform(.8, 1.2) * (1 - .45 * t); H.tooth((p[0] - 1, s * p[1], p[2] - 3), (.12, s * R.uniform(-.1, .12), -1), l + 3, 1.3 + l * .15); p = B[int(t * (len(B) - 1))]; l = (18 if i in (1, 4) else 8.5) * R.uniform(.8, 1.2) * (1 - .45 * t); H.tooth((p[0] - 1, s * p[1], p[2] + 3), (.18, s * R.uniform(-.1, .12), 1), l + 3, 1.3 + l * .15)
    # stalks with eyes
    for i, (b, m, e, r, l) in enumerate((((-8, 0, 52), (-26, 0, 92), (14, 0, 126), 10, (1, 0, -.1)), ((-16, 24, 46), (-34, 40, 82), (8, 47, 108), 9, (1, .3, -.05)), ((-20, 42, 30), (-34, 82, 52), (14, 92, 72), 10.5, (1, .45, 0)), ((-26, 48, 8), (-46, 92, 6), (-2, 114, 28), 8.5, (1, .6, 0)), ((-30, 44, -16), (-50, 82, -36), (-4, 100, -26), 9.5, (1, .5, .1)))):
        b, m, e, l = (np.array(q, float) for q in (b, m, e, l)); l = unit(l); P = [(*(b * .8), 13), (*(b * 1.12), 9.5), (*m, 6.8), (*((m + e) / 2 + (m - b) * .16 - l * 4), 6), (*(e - l * r * .7), 6.6)]; c.rope(P, "stalk", 6, n=7); c.ball(e, r * 1.25, "stalk", 4); c.ball(e + l * r * .75, r * 1.0, "mouth", 1.5, cut=True); u, v = H.frame(l)[1:]; c.rope([(*(e + l * r * .62 + (u * math.cos(a) * 1.02 + v * math.sin(a) * 1.02) * r), r * .26) for a in np.linspace(0, 2 * PI, 11)], "stalk", 2.5)
        q = spline(P, 7); k = 17; d = q[k + 1][:3] - q[k - 1][:3]
        for s in ((1, -1) if b[1] else (1,)): F = np.array((1, s, 1)); H.eye((e + l * r * .42) * F, r * .98, l * F, "red" if i in (0, 3) else "eye", .14); H.collar(q[k][:3] * F, d * F, q[k][3] + 4.4, 3.4, 6)
    for i in range(7):          # torn roots below and behind
        a = .35 + i * .42; p = np.array((-44 * math.sin(a) + 2, 12 + 20 * abs(math.sin(i * 1.9)), -44)); c.rope([(*p, 9 - .5 * i), (p[0] - 12, p[1] + 5, -68 - 5 * (i % 3), 6), (p[0] - 24 - 4 * i, p[1] + 9 * math.sin(i), -86 - 4 * (i % 3), 3.4), (p[0] - 38 - 4 * i, p[1] + 13 * math.sin(i * 2) + 4, -98 - 4 * (i % 3), .6)], "stalk", 7)
    for i in range(14): a = 2.4 * i; w = unit((-.55 - .3 * math.sin(a), abs(math.cos(a)) * .9 + .1, math.sin(a) * .8)); p = w * 60 + (-12, 0, 2); c.rope([(*p, 5), (*(p + w * 10 + (-3, 0, 2)), 3), (*(p + w * 17 + (-10, 0, 5)), .5)], "horn", 4)
    def ball(q):
        d = q.V - E0; d = d / np.linalg.norm(d, axis=1)[:, None]; r = np.arccos(np.clip(d[:, 0], -1, 1)); a = np.arctan2(d[:, 2], d[:, 1]); ring = np.stack([np.cos(a) * 9, np.sin(a) * 9, r * 5], 1); fib = noise(ring * (2.2, 2.2, .7), 3, 4); iris = step(.62, .59, r); slit = step(1.02, .96, (np.abs(d[:, 1]) / (.075 + .012 * fib)) ** 1.3 + (np.abs(d[:, 2]) / .50) ** 2.2); edge = np.exp(-((r - .60) / .035) ** 2); v = (1 - step(.0, .07, np.abs(noise(q.V / 11 + q.warp * .8, 131, 3)))) * step(.56, .9, r)
        c_ = mix(q.flat((.60, .47, .36)), q.flat((.50, .04, .03)), v * .95 + step(.75, 1.2, r) * .55); i_ = mix(q.flat((1, .66, .05)), q.flat((.80, .06, .01)), step(.16, .56, r) + fib * .8); c_ = mix(c_, i_, iris) * (1 - .85 * edge)[:, None]; c_ = mix(c_, q.flat((.002, .001, .002)), slit * iris); return iris * fib * .8 * (1 - slit) + v * .5 - slit * iris * 1.2, c_, .06, iris * (1 - slit) * np.clip(.38 + .5 * fib, 0, 1)
    H.collar((-6, 0, 0), (1, 0, 0), 64, 6, 16)
    for s in (-1, 1): H.chain((-6, s * 65 * .77, -65 * .64), (-45, s * 165, -135), 7, (0, s * .77, -.64)); H.chain((-6, s * 65 * .42, -65 * .91), (50, s * 66, -160), 7, (0, s * .42, -.91))
    hid = hide((.075, .028, .050), (.30, .13, .13), 2.2, 12, .32, (.22, .015, .06)); st = hide((.12, .03, .05), (.40, .15, .14), .9, 8, .25)
    def stalk(q): h, k, r, g = st(q); w = q.way / 4.6 + q.warp[:, 0] * .12; w = np.abs(w - np.round(w)) * 2; return h + 1.1 * step(0, .6, w), k * (.55 + .45 * step(0, .5, w))[:, None], r, g
    return dict(ball=ball, lid=hid, stalk=stalk, lip=hide((.16, .02, .035), (.42, .09, .10), 1, 6, .16), mouth=flesh((.10, .010, .014), (.32, .05, .055)), horn=horn())
@monster("mask", lo=(-30, 0, -100), hi=(80, 80, 135), cell=.5, way=(1, -.42, .02))
def mask(c, H):
    def face(x, y, z): w = 46 - 13 * step(-15, -80, z) - 6 * step(25, 70, z); return np.maximum(np.abs(np.sqrt((x / 34) ** 2 + (y / w) ** 2 + (z / 76) ** 2) - 1) * 32 - 3.2, -4 - x)
    c.field(face, (-20, 0, -90), (60, 70, 90), "mask", 1)
    for i in range(4): c.rope([(36 - i, 3 + 2 * i, 17 + 6 * i, 4.2 - .6 * i), (36 - 2 * i, 16 + i, 25 + 7 * i, 5 - .6 * i), (28 - 3 * i, 30, 39 + 7 * i, 4 - .6 * i), (14 - 3 * i, 41, 55 + 6 * i, .8)], "mask", 2.4)          # angry brows, one behind the other
    c.rope([(36, 0, 24, 4), (42, 0, 8, 4), (52, 0, -8, 5.6), (45, 0, -15, 4)], "mask", 5); c.rope([(47, 3, -9, 3), (43, 10, -7, 4), (36, 13, 0, 2)], "mask", 3); c.rope([(24, 38, 4, 3), (35, 27, -5, 7), (38, 16, -12, 4)], "mask", 5)
    for i in range(3): c.rope([(38 - i, 13 + 3 * i, -15 + i, 2.4), (32 - 2 * i, 28 + 2 * i, -20 + 2 * i, 2.6), (22 - i, 39 + i, -16 + 5 * i, 2), (11, 45, -2 + 6 * i, .6)], "mask", 2)        # folds of the grin
    c.rope([(41, 0, -17, 3.4), (38, 14, -18, 3.6), (29, 29, -16, 3.4), (18, 40, -4, 1.6)], "mask", 3); c.rope([(34, 0, -55, 4.4), (31, 14, -51, 4.4), (24, 27, -38, 3.6), (17, 39, -8, 1.6)], "mask", 3); c.rope([(28, 0, -64, 9), (30, 0, -78, 7), (38, 0, -90, 1)], "mask", 6)
    c.rope([(44, 7, 7, 2), (41, 17, 10, 7), (31, 29, 19, 5), (20, 39, 29, 1)], "hollow", 1.5, cut=True); c.rope([(42, 0, -36, 15), (38, 13, -34, 14), (29, 26, -26, 9), (20, 37, -9, 1.6)], "hollow", 1.5, cut=True); c.rope([(50, 5, -13, 2.4), (44, 6, -12, 2)], "hollow", 1, cut=True)
    c.rope([(12, 22, 60, 10.5), (15, 34, 80, 9), (22, 52, 97, 7), (40, 60, 113, 4), (60, 54, 124, .5)], "horn", 5); c.rope([(18, 9, 66, 5), (25, 11, 82, 3.6), (40, 12, 93, .4)], "horn", 4); c.rope([(6, 40, 40, 5), (6, 54, 50, 3.4), (14, 64, 63, .5)], "horn", 4); c.rope([(4, 42, -30, 4), (4, 52, -34, 2.6), (12, 60, -30, .4)], "horn", 4)
    c.ball((-8, 0, 0), (12, 40, 64), "flesh", 4); [c.rope([(2, 7 * i, 24 * math.sin(i), 3.4), (18, 7 * i + 3, 18 * math.sin(i + 1), 2.4), (31, 7 * i + 2, 20 * math.sin(i * 1.7), 1.2)], "flesh", 3) for i in range(5)]
    for i in range(7):
        y = 3 + 5.6 * i; x = 38 - .0125 * y * y; up, lo = -20 + .010 * y * y, -51 + .030 * y * y; big = 1.5 if i == 2 else 1
        for s in (-1, 1): H.tooth((x, s * y, up), (.1, 0, -1), (15 - 1.5 * i) * big, 3); H.tooth((x - 2, s * y, lo), (.1, 0, 1), (14 - 1.5 * i) * (1.45 if i == 1 else 1), 2.8)
    nail = lambda p, r: (H.bar((-30, *p[1:]), p, r * .5), H.turned(p, (1, 0, 0), [(.01, 5), (r * .5, 4.4), (r, 0), (r * .8, -2), (.01, -2)], n=8))
    for s in (-1, 1): H.eye((25, s * 19, 12), 7.5, (1, -s * .05, -.05), "red", .13); nail((33, s * 24, 57), 6); nail((23, s * 41, -26), 5); H.chain((40, s * 17, -14), (45, s * 8, -62), 3, (1, 0, 0), -.06, (0, 0, 1)); H.ends.pop()
    nail((36, 0, 46), 7); P = [(-9, -80), (9, -80), (11, -68), (6, -64), (-6, -64), (-11, -68)]; H.solid([(x, y, z) for x in (39, 47) for y, z in P], [(0, 1, 2, 3, 4, 5)[::-1], (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], "gold", False, 1.2); H.stud((47, 0, -72), (1, 0, 0), (0, 0, 1), 5)
    base = stone((.36, .28, .21), (.72, .63, .50), 26, (.95, .10, .03), .38)
    def carved(q):
        h, k, r, g = base(q); y, z = np.abs(q.V[:, 1]), q.V[:, 2]; d = np.hypot(y - 19, (z - 12) * 1.25); w = d / 3.6 + .5 * q.warp[:, 0]; line = step(.30, .06, np.abs(w - np.round(w))) * step(15, 19, d) * step(47, 34, d) * (z > -16); red = step(.05, .2, noise(np.stack([y / 11, z / 40, q.V[:, 0] * 0], 1), 7, 3)) * step(24, 60, np.abs(z - 4)); k = mix(k, q.flat((.30, .025, .02)), np.maximum(red * .85, step(22, 14, d))); return h - line * 1.2 + .35 * q.along(1.2, 30, 9), k * (1 - .6 * line)[:, None], r, g
    return dict(mask=carved, hollow=flesh((.05, .008, .01), (.14, .02, .02)), flesh=flesh(), horn=horn((.05, .03, .035), (.42, .10, .07)))
@monster("crown", lo=(-78, 0, -150), hi=(78, 78, 100), cell=.72, way=(1, -.45, .1))
def crown(c, H):
    R = np.random.default_rng(8)
    def robe(x, y, z):          # empty hood and shoulders
        a = np.arctan2(y, x); r = np.sqrt(x * x + y * y); q = -z; w = 31 + 6 * np.sin(np.clip(q / 60, 0, 1) * PI) + 26 / (1 + np.exp(-(q - 72) / 9)) + 8 * np.clip((q - 60) / 90, 0, 1); w = w + (1.2 + 4.5 * np.clip(q / 130, 0, 1)) * np.sin(a * 11 + .05 * q + 1.5 * np.sin(q / 31)) + 2 * np.sin(a * 5 - q / 23); low = -118 - 20 * np.abs(np.sin(a * 3.5 + 1)) + 13 * np.sin(a * 17); face = (np.abs(a) / .92) ** 2 + ((z + 33) / 36) ** 2 - 1; return np.maximum(np.maximum(np.abs(r - w) - 2.2, low - z), np.maximum(z - 2, -np.where(np.abs(a) < 1.3, face, 9) * 18))
    c.field(robe, (-78, 0, -150), (78, 78, 6), "cloth", 1)
    c.field(lambda x, y, z: np.maximum(np.abs(np.sqrt(x * x + y * y) - 36 - .05 * np.abs(z)) - 3.6, np.abs(z - 8) - 11), (-50, 0, -6), (50, 50, 24), "iron", 2)
    for z in (-2, 19): c.rope([(38 * math.cos(a), 38 * math.sin(a), z, 3.6) for a in np.linspace(0, PI, 13)], "iron", 3)
    for i in range(8):          # crooked prongs like antlers
        a = PI * i / 7; w = np.array((math.cos(a), math.sin(a), 0)); k = (1.25 if i % 2 == 0 else .8) * (1.15 if i == 0 else 1); p = w * 37 + (0, 0, 16); t = np.array((-w[1], w[0], 0)); b = R.uniform(-1, 1); j = lambda o, z, s=0: (p + w * o + t * s) + (0, 0, z)
        c.rope([(*p, 6), (*j(5 * k, 20 * k, 3 * b), 4.6), (*j(3 * k, 42 * k, -4 * b), 3.2), (*j(-5 * k, 62 * k, 2 * b), .5)], "iron", 4)
        for q in (-1, 1): c.rope([(*j(4 * k, 22 * k, 3 * b), 3), (*j(10 * k, 33 * k, 9 * q), 2.2), (*j(9 * k, 46 * k, 12 * q), .4)], "iron", 3)
    for i in range(6): a = -.25 + .36 * i; c.rope([(37 * math.cos(a) - 6, 24 * math.sin(a), -12 - 8 * i, 2.2), (30, 20 * math.sin(a + 1), -34 - 7 * i, 1.4), (26, 9 * math.sin(a * 5), -55 - 8 * i, .5)], "smoke", 2)
    for i in range(9):
        a = 2 * PI * i / 9; w = np.array((math.cos(a), math.sin(a), 0)); H.eye(w * 38 + (0, 0, 8), 6.2 if i else 8.5, w, "eye" if i else "red")
    for s in (-1, 1): H.ball((21, s * 10, -26), (3, 4.4, 2.6), "rune")
    for z, r, tilt in ((-14, 62, .20), (-52, 72, -.14), (-100, 92, .1)): ax = (tilt, tilt * .5, 1); H.turned((0, 0, z), ax, [(r - 2.4, -5), (r + 1.4, -6), (r + 2.4, 0), (r + 1.4, 6), (r - 2.4, 5), (r - 1.2, 0)], n=96); x, u, v = H.frame(ax); [H.stud(np.array((0, 0, z)) + (u * math.cos(q) + v * math.sin(q)) * (r + 1.9), u * math.cos(q) + v * math.sin(q), x, 4) for q in np.arange(14) * PI / 7]
    return dict(cloth=cloth((.025, .006, .012), (.20, .025, .045)), iron=shell((.012, .011, .015), (.085, .07, .075), 3, .3, .8), smoke=lambda q: (0, q.flat((.12, .5, .75)), .5, .5))
@monster("moth", lo=(-26, 0, -112), hi=(66, 172, 128), cell=.72, way=(1, -.35, .15))
def moth(c, H):
    c.rope([(4, 0, 34, 15), (5, 0, 14, 19), (2, 0, -6, 16)], "fur", 8); c.rope([(0, 0, -12, 15), (3, 0, -36, 19), (4, 0, -64, 15), (0, 0, -88, 5)], "lamp", 5); c.ball((12, 0, 50), (14, 15, 13), "fur", 7)
    for i in range(16): a = i * 2.4; w = np.array((math.cos(a) * .7 + .35, abs(math.sin(a)), .1)); p = np.array((4, 0, 34 - i * 2.2)) + w * 14; c.rope([(*p, 4), (*(p + w * 10 + (0, 0, -5)), 2.6), (*(p + w * 15 + (0, 0, -14)), .5)], "fur", 4)
    ant = [(20, 5, 60, 2.2), (28, 17, 74, 1.8), (31, 34, 84, 1.5), (30, 52, 86, .8)]; c.rope(ant, "leg", 2); A = spline(ant, 7)
    for i in range(2, len(A) - 1): p = A[i][:3]; L = 15 * math.sin(PI * i / len(A)) + 2; [c.rope([(*p, 1), (*(p + np.array((4, 3, s * L * .6))), .9), (*(p + np.array((6, 8, s * L))), .4)], "leg", 1) for s in (-1, 1)]
    def wing(cy, cz, A_, ph, x0, bend):
        def f(x, y, z): dy, dz = y - cy, z - cz; r = np.sqrt(dy * dy + dz * dz); a = np.arctan2(dz, dy); R_ = A_(a) + 2.4 * np.sin(a * 23 + ph) + 1.6 * np.sin(a * 9); sheet = np.abs(x - x0 - bend * (r / 100) ** 2 - 2.2 * np.sin(a * 13 + ph) * np.clip(r / 70, 0, 1)) - 1.5; return np.maximum(sheet, (r - R_) * .8)
        return f
    up = lambda a: 40 + 98 * np.exp(-((a - .52) / .42) ** 2) + 48 * np.exp(-((a + .05) / .4) ** 2); down = lambda a: 34 + 76 * np.exp(-((a + .82) / .42) ** 2)
    c.field(wing(8, 24, up, 0, -4, 16), (-26, 6, -60), (66, 172, 128), "wing", 1); c.field(wing(8, 4, down, 2, -10, 9), (-26, 6, -112), (30, 130, 40), "wing2", 1)
    for a, L in ((.80, 80), (.62, 118), (.46, 134), (.28, 108), (.05, 92), (-.2, 66)): c.rope([(-2 + 16 * (L * k / 100) ** 2, 8 + math.cos(a + .1 * k) * L * k, 24 + math.sin(a + .1 * k) * L * k, 3 * (1 - k) + 1.2) for k in (.05, .35, .7, .95)], "leg", 3)
    for i in range(3): c.rope([(12, 8, 24 - 13 * i, 3), (30, 24, 20 - 16 * i, 2.3), (33, 34, 2 - 18 * i, 1.8), (40, 30, -14 - 18 * i, .5)], "leg", 3)
    def wingskin(cy, cz, spots):
        def f(q):
            y, z = np.abs(q.V[:, 1]), q.V[:, 2]; r = np.hypot(y - cy, z - cz); a = np.arctan2(z - cz, y - cy); ray = np.abs(np.sin(a * 13 + .25 * q.warp[:, 0])); dust = noise(np.stack([a * 60, r / 7, r * 0], 1), 8, 3); band = np.sin(r / 8 + 2.2 * np.sin(a * 6) + q.warp[:, 1]); c_ = mix(q.flat((.050, .022, .035)), q.flat((.42, .20, .08)), .42 + .4 * band + .4 * dust); g = np.zeros(q.n, f4); h = .5 * dust - .8 * step(.12, 0, ray)
            for sy, sz, sr in spots:
                d = np.hypot(y - sy, (z - sz) * 1.12) / sr
                for lim, c2, gl in ((1.18, (.02, .012, .02), 0), (1, (.95, .55, .12), .30), (.80, (.03, .012, .03), 0), (.62, (.12, .55, .80), .55), (.30, (.005, .003, .006), 0)): m = step(lim, lim - .07, d); c_ = mix(c_, q.flat(c2), m); g = g * (1 - m) + gl * m
                h = h + 1.4 * step(.7, .3, d)
            return h, c_, .7, g
        return f
    def lamp(q): s = q.way / 11; s = s - np.floor(s); seam = step(.16, 0, s) + step(.86, 1, s); v = noise(q.V / (5, 5, 14), 9, 3); return 2.4 * (np.sin(np.clip(s, 0, 1) * PI) - .5) - seam, mix(q.flat((1, .45, .06)), q.flat((.10, .03, .015)), seam + .25 + v * .8), .25, np.clip(.75 - seam - v, 0, 1) * .8
    for s in (-1, 1):
        H.ball((20, s * 9.5, 52), (7, 7.5, 8.5), "black")
        for y, z in ((112, 82), (96, 12), (74, -66)): x = -4 + 16 * ((y ** 2 + (z - 24) ** 2) ** .5 / 100) ** 2 * (1 if z > 0 else .5); H.bar((x - 16, s * y, z), (x + 11, s * y, z), 1.6); H.ball((x + 12, s * y, z), 4.4, "gold"); H.turned((x + 3, s * y, z), (1, 0, 0), [(1, -1), (7, -1), (7, 1), (1, 1)], n=28, bevel=.4)
    return dict(fur=fur((.05, .03, .028), (.46, .30, .20), 13, 1.2, 2), lamp=lamp, leg=shell((.02, .012, .012), (.13, .06, .04), 2.4, .35, .4), wing=wingskin(8, 24, ((88, 62, 19), (58, 18, 10))), wing2=wingskin(8, 4, ((58, -46, 17),)))

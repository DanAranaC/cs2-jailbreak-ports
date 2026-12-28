"""The four monsters of the prisons for two people: Two headed wolf, Spider, Serpent, Ram"""
from forge import *
def turn(at, yaw=0, pitch=0, size=1):
    """a place for a head: local (x front, y side, z up, radius) -> world"""
    a, b = math.radians(yaw), math.radians(pitch); R = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1))) @ np.array(((math.cos(b), 0, -math.sin(b)), (0, 1, 0), (math.sin(b), 0, math.cos(b)))); at = np.array(at, float)
    def T(*p): q = at + R @ (np.array(p[:3], float) * size); return (*q, p[3] * size) if len(p) > 3 else q
    T.R = R; return T
@monster("wolf", lo=(-150, 0, -140), hi=(105, 118, 88), cell=.72, way=(1, -.38, .1))
def wolf(c, H):
    R = np.random.default_rng(5); T = turn((8, 47, 14), 24, 4); E = lambda P, kind, k=5, **q: c.rope([T(*p) for p in P], kind, k, **q)
    neck = [T(-8, 0, -2, 23), T(-34, 0, -8, 27), (-62, 27, -22, 35), (-96, 12, -52, 46), (-128, 0, -100, 54)]; c.rope(neck, "fur", 9)
    c.ball(T(-2, 0, 8), (24, 21, 18), "fur", 8); E([(14, 0, 9, 13), (36, 0, 3, 10.5), (62, 0, 0, 8)], "short", 7); c.ball(T(69, 0, 2.5), (5.5, 6, 4.6), "nose", 3)
    for s in (-1, 1):
        E([(30, 5 * s, 13, 3), (20, 11 * s, 19, 4.6), (6, 17 * s, 22, 5), (-10, 21 * s, 20, 4)], "short", 4); E([(-4, 20 * s, 0, 10), (14, 17 * s, -1, 9), (32, 11 * s, -2, 6)], "fur", 6)
        E([(66, 4 * s, -5, 3.4), (46, 9.5 * s, -5, 4.4), (26, 13 * s, -6, 4.4), (8, 16.5 * s, -8, 4)], "lip", 3); [E([(58 - 9 * i, 6.5 * s, 7 - i * .3, 1.6), (54 - 9 * i, 10.5 * s, 1, 1.8), (50 - 9 * i, 12 * s, -4, 1)], "short", 1.6) for i in range(4)]       # wrinkles of the snarl
        E([(4, 13 * s, -16, 9), (26, 10 * s, -25, 6.4), (46, 6 * s, -34, 5), (58, 2 * s, -38, 4.6)], "short", 6); E([(-8, 14 * s, 20, 8), (-17, 22 * s, 36, 6), (-29, 27 * s, 52, .6)], "fur", 5); E([(-4, 17 * s, 26, 3), (-13, 23.5 * s, 37, 3.4), (-22, 27 * s, 46, .8)], "lip", 1.5, cut=True); c.ball(T(69 + 4, 2.8 * s, 2.5), 1.5, "mouth", .5, cut=True)
    E([(66, 0, -16, 5.5), (46, 0, -14, 8.5), (22, 0, -11, 10), (-2, 0, -10, 6)], "mouth", 2, cut=True); E([(6, 0, -14, 6), (30, 0, -20, 6.4), (50, 0, -28, 5.4), (64, 5, -33, 4), (69, 9, -42, 2.4)], "mouth", 2)
    [E([(56 - 9 * i, 0, 11 + i * 1.6, 3), (52 - 9 * i, 0, 17 + i * 2, 2.4), (44 - 9 * i, 0, 21 + i * 2.6, .4)], "horn", 3) for i in range(5)]
    for i in range(170):        # long tufts of the mane
        t = .02 + .93 * (i / 170); N = spline(neck, 8); j = min(int(t * (len(N) - 2)), len(N) - 2); p, d = N[j], unit(N[j + 1][:3] - N[j][:3]); a = i * 2.4; u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u); w = u * math.cos(a) + np.cross(u, d) * math.sin(a); b = p[:3] + w * p[3] * .86; k = (.75 + .7 * t) * R.uniform(.8, 1.35)
        if b[1] > -3: c.rope([(*b, 5.6 * k), (*(b + w * 7 * k + d * 11 * k), 4 * k), (*(b + w * 9 * k + d * 27 * k + (0, 0, -4)), .5)], "fur", 4)
    for i in range(7): p = N[4 + 4 * i]; k = .9 + .12 * i; c.rope([(p[0], p[1], p[2] + p[3] * .9, 6 * k), (p[0] - 8 * k, p[1], p[2] + p[3] + 14 * k, 4 * k), (p[0] - 24 * k, p[1], p[2] + p[3] + 22 * k, .5)], "horn", 4)
    for m in (1, -1):
        W = lambda *p: np.array(T(*p)[:3]) * (1, m, 1); D = lambda *d: (T.R @ np.array(d, float)) * (1, m, 1)
        for s in (-1, 1):
            H.eye(W(19, 13.2 * s, 13.5), 4.6, D(.8, .62 * s, .05), "eye", .1)
            for i, l in enumerate((5, 6, 15, 6, 7, 8, 9, 7)): H.tooth(W(66 - 7 * i, (4 + 1.25 * i) * s, -6), D(.05, .04 * s, -1), l, 1.2 + l * .13, D(-1, 0, 0))
            for i, l in enumerate((5, 14, 6, 6, 8, 7)): H.tooth(W(60 - 8 * i, (3.4 + 1.5 * i) * s, -33 + 3.4 * i), D(.25, .05 * s, 1), l, 1.2 + l * .13, D(-1, 0, 0))
    H.collar((-86, 0, -44), (1, 0, .62), 78, 13, 16); [H.chain((-86, y * 81, -44), (-110, y * 190, 40), 7, (0, y, 0)) for y in (-1, 1)]; H.chain((-86 + 81 * .527, 0, -44 - 81 * .85), (20, 0, -205), 7, (.527, 0, -.85), 0)
    return dict(fur=fur((.016, .016, .022), (.17, .16, .175), 20, 1.3, 2.4), short=fur((.02, .019, .025), (.15, .135, .14), 7, .8, .9), nose=hide((.012, .01, .012), (.04, .03, .035), .5, 5, .2), lip=hide((.03, .014, .018), (.12, .04, .05), .8, 6, .25), mouth=flesh(), horn=horn())
@monster("spider", lo=(-112, 0, -62), hi=(150, 172, 82), cell=.75, way=(1, -.5, .38))
def spider(c, H):
    R = np.random.default_rng(6); c.ball((16, 0, 10), (33, 25, 17), "shell", 6); c.ball((34, 0, 14), (17, 17, 13), "shell", 6); c.ball((-54, 0, 26), (48, 38, 35), "back", 6); c.rope([(-14, 0, 10, 9), (-24, 0, 16, 9)], "shell", 5); [c.rope([(-94, 5 * i, 14, 5), (-104, 7 * i, 10, 3.4), (-111, 8 * i, 4, .6)], "shell", 4) for i in (0, 1, 2)]
    for i in range(5): c.rope([(-24 - 14 * i, 0, 56 + 5 * math.sin(i * .8), 6), (-31 - 14 * i, 0, 68 + 5 * math.sin(i * .8), 3.6), (-42 - 13 * i, 0, 74 + 3 * math.sin(i * .8), .5)], "shell", 5); c.rope([(-28 - 13 * i, 20, 53 - i, 5), (-35 - 13 * i, 25, 62 - i, 3), (-44 - 13 * i, 28, 66 - i, .5)], "shell", 5)
    c.rope([(46, 8, 10, 9), (58, 9, 2, 9), (61, 9.5, -12, 6.4)], "shell", 4); c.rope([(61, 9.5, -12, 5), (62, 9, -24, 3.6), (54, 6, -38, .5)], "fang", 2); c.rope([(42, 17, 6, 6), (66, 27, 14, 5), (80, 25, -4, 4.4), (84, 20, -22, 4)], "shell", 3)
    bones = [(.95, 10, 1.08), (.42, 3, 1), (-.22, -5, .95), (-.80, -12, 1.1)]; legs = []
    for a, x, k in bones:
        w = np.array((math.sin(a), math.cos(a), 0)); b = np.array((18 + x, 18, 8)); P = [b, b + w * 20 * k + (0, 0, 6), b + w * 62 * k + (0, 0, 58), b + w * 98 * k + (0, 0, 36), b + w * 122 * k + (0, 0, -18), b + w * 133 * k + (0, 0, -60)]; r = [(8, 7), (7.6, 9.5), (7.4, 6), (6, 5), (4.4, 1.2)]; legs.append((P, r))
        for (p, q), (r0, r1) in zip(zip(P[:-1], P[1:]), r): m = (p + q) / 2 + (0, 0, 2); c.rope([(*p, r0), (*m, (r0 + r1) / 2 * 1.12), (*q, r1 * .8)], "shell", 1.6); c.ball(q, r1 * .95, "shell", 2)
        for i in range(46):      # bristles and thorns of the leg
            j = 1 + int(R.integers(0, 4)); p, q = P[j], P[j + 1]; t = R.uniform(.08, .92); o = R.normal(size=3); d = unit(q - p); o = unit(o - d * (o @ d)); L = R.uniform(5, 12) if i % 5 else 15; s = p + (q - p) * t + o * r[j][0] * .8; c.rope([(*s, 1.5 if i % 5 else 2.6), (*(s + o * L + d * L * .5), .35)], "hair", 1)
    for i in range(130): v = R.normal(size=3); v = unit(v * (1, 1, .9)); v[1] = abs(v[1]); s = np.array((-54, 0, 26)) + v * (47, 37, 34); L = R.uniform(7, 14); c.rope([(*s, 1.4), (*(s + v * L * .7 + (-L * .7, 0, 0)), .35)], "hair", 1)
    for s in (-1, 1): [H.eye((x, s * y, z), r, (1, s * f, .25), "red", .1) for x, y, z, r, f in ((49, 5, 21, 5.4, .1), (46, 13, 20, 4, .5), (41, 7, 27, 3.4, .2), (38, 15, 24, 3, .8))]
    for P, r in legs:
        for s in (-1, 1): F = np.array((1, s, 1)); p, q = P[4] * F, P[5] * F; d = unit(q - p); m = p + (q - p) * .35; H.turned(m, d, [(3.6, -7), (8, -8), (9.6, -6), (8.4, -4), (8.4, 4), (9.6, 6), (8, 8), (3.6, 7)], n=40); out = unit((d[1], -d[0], 0)) if abs(d[2]) < .9 else unit(m * (1, 1, 0)); [H.stud(m + o * 8, o, d, 4) for o in (out, -out)]; w = unit(m * (1, 1, 0)); w = unit(w - d * (w @ d)); H.chain(m + w * 9, m + unit(m * (1, 1, 0)) * 44 + (0, 0, -62 - m[2]), 4.2, w, .04)
    base = shell((.014, .012, .018), (.13, .055, .06), 3, .2, .8)
    def back(q):
        h, k, r, _ = base(q); x, y, z = (q.V - np.array((-54, 0, 26), f4)).T; y = np.abs(y); u = x / 44; mark = step(.05, -.03, np.abs(y / 34 - .34 - .20 * np.cos(u * 6.5)) - .055 - .05 * np.cos(u * 13) + .1 * noise(q.V / 9, 5, 2)) * step(-.3, .25, z / 34) * step(1.0, .8, np.abs(u)); return h + mark * .8 + .8 * q.along(2, 20, 8), mix(k, q.flat((.95, .06, .02)), mark), r, mark * .6
    return dict(shell=base, back=back, hair=horn((.02, .015, .018), (.20, .11, .08), 1, 0, .2), fang=horn((.03, .01, .01), (.45, .05, .03), 1.4, 0, .5))
@monster("serpent", lo=(-125, -125, -62), hi=(185, 125, 222), cell=.85, mirror=False, way=(1, -.55, .2))
def serpent(c, H):
    path = []
    for f in np.arange(.9, 4 * PI - .55, .33): t = (f - .9) / (4 * PI - 1.45); q = 66 + 29 * math.cos(1.5 * f); path.append((q * math.cos(f), q * math.sin(f), 29 * math.sin(1.5 * f), 2.5 + 15.5 * min(1, t * 3.2) ** .8))
    path += [(100, -14, 6, 18.5), (108, 12, 42, 18), (88, 20, 78, 16.5), (64, 8, 108, 15.5), (72, 0, 132, 15), (92, 0, 141, 14)]; c.rope(path, "scale", 1.5, n=4); T = turn((106, 0, 146), 0, 6, 1.2); E = lambda P, kind, k=4, **q: c.rope([T(*p) for p in P], kind, k, **q); ca, sa = math.cos(.80), math.sin(.80); J = lambda L, y, h, r: (-10 + L * ca + h * sa, y, -6 - L * sa + h * ca, r)
    c.ball(T(-2, 0, 4), (24, 24, 13), "head", 6); E([(6, 0, 5, 13), (28, 0, 4, 9.5), (50, 0, 0, 6)], "head", 6); E([(-26, 0, -4, 14), (-6, 0, -8, 12)], "head", 6)
    for s in (-1, 1):
        E([(-14, 23 * s, 0, 10), (8, 19 * s, 0, 8), (30, 11 * s, -1, 5), (50, 4 * s, -3, 4)], "head", 4); E([(36, 6 * s, 11, 2), (23, 13 * s, 14, 4.4), (8, 19 * s, 17, 5), (-10, 24 * s, 18, 3)], "head", 3); E([J(-2, 21 * s, 0, 8), J(22, 14 * s, 0, 5.6), J(48, 5 * s, 1, 4.6)], "head", 5)
        E([(4, 21 * s, -4, 4), (2, 21 * s, -14, 3), J(12, 19 * s, 1, 3.6)], "mouth", 3)
        for q, L, w in ((62, 34, 5), (35, 50, 6), (8, 58, 6.4), (-20, 52, 6), (-48, 38, 5)): e = math.radians(q); E([(-14, 20 * s, 4 + 10 * math.sin(e), w), (-22 - L * .3, (22 + L * .45 * math.cos(e)) * s, 4 + 12 * math.sin(e) + L * .45 * math.sin(e), w * .66), (-26 - L * .75, (22 + L * .8 * math.cos(e)) * s, 4 + 12 * math.sin(e) + L * .8 * math.sin(e), .5)], "horn", 4)
        E([(14, 12 * s, 16, 3.6), (4, 14 * s, 27, 2.6), (-10, 15 * s, 35, .4)], "horn", 3); H.eye(T(20, 14.5 * s, 9), 5.6, (.62, s * .8, .1), "eye", .09); H.tooth(T(43, 6 * s, -4), (-.05, .06 * s, -1), 28, 3); H.tooth(T(33, 10 * s, -5), (-.1, .08 * s, -1), 12, 1.8); [H.tooth(T(24 - 7 * i, (13 + 2 * i) * s, -5), (-.1, .1 * s, -1), 6, 1.2) for i in range(3)]; [H.tooth(T(*J(46 - 8 * i, (5 + 2.6 * i) * s, 3, 0)[:3]), (.55, .06 * s, .8), 11 if i == 0 else 7, 1.5) for i in range(5)]; c.ball(T(54, 3 * s, 2), 1.7, "mouth", 1, cut=True)
    E([J(-4, 0, 0, 12), J(24, 0, -1, 7), J(48, 0, 0, 5)], "head", 5); E([(46, 0, -6, 4), (22, 0, -5, 9), (-4, 0, -6, 10), (-20, 0, -8, 7)], "mouth", 2, cut=True); E([J(44, 0, 7, 3), J(20, 0, 7, 7)], "mouth", 2, cut=True); W = [J(4, 0, 4, 4), J(30, 0, 7, 3), J(50, 0, 16, 2.4), J(60, 0, 20, 2)]; E(W, "mouth", 1.5); [E([W[-1], J(70, 4 * s, 20, 1.4), J(82, 9 * s, 13, .4)], "mouth", 1) for s in (-1, 1)]
    x = T(*J(34, 0, -1, 0)[:3]); d = (ca, 0, -sa); H.collar(x, d, 17, 4, 8); H.chain(x + unit((-sa, 0, -ca)) * 19, (190, 0, -48), 5, (-sa, 0, -ca), .10); n0, n1 = np.array(path[-4][:3]), np.array(path[-3][:3]); H.collar(n0, n1 - n0, 25, 8, 12); [H.chain(n0 + (0, y * 27, 0), (70, y * 185, 60), 6, (0, y, 0)) for y in (-1, 1)]
    for i in (14, 26): p, q = np.array(path[i]), np.array(path[i + 1]); H.collar(p[:3], q[:3] - p[:3], p[3] + 5, 7, 10)
    def snake(q):
        z = np.array((0, 0, 1), f4) - q.axis * q.axis[:, 2:3]; z /= np.linalg.norm(z, axis=1)[:, None] + 1e-6; y = np.cross(q.axis, z); a = np.arctan2((q.off * y).sum(1), (q.off * z).sum(1)) / 6.2832; u, v = q.way / 6.4, a * 26; m, n = u + v / 2, u - v / 2; m1, n1 = m - np.floor(m), n - np.floor(n); e = np.minimum(np.minimum(m1, 1 - m1), np.minimum(n1, 1 - n1)); d = step(.02, .2, e) * (.7 + .5 * (1 - (m1 + n1) / 2)) + .35 * step(.1, 0, np.abs(m1 - n1)) * step(.05, .3, e); w = q.way / 46; w = np.abs(w - np.round(w)) * 2; pat = step(.42, .5, np.abs(np.abs(a) * 3.2 - .15) + w * .7 + .06 * noise(q.V / 3, 4, 2)); edge = step(.09, .02, np.abs(np.abs(np.abs(a) * 3.2 - .15) + w * .7 - .47)); k = mix(q.flat((.02, .16, .10)), q.flat((.012, .03, .035)), pat); k = mix(k, q.flat((.75, .50, .12)), edge * .85); return 1.9 * d - .9, mix(k, q.flat((.45, .38, .22)), step(.36, .44, np.abs(a)) * .8) * (.3 + .75 * d)[:, None], .3, 0
    return dict(scale=snake, head=scales((.012, .04, .04), (.05, .20, .13), 2, .6, 7, (.42, .30, .08)), horn=horn((.03, .05, .04), (.66, .52, .28)), mouth=flesh())
@monster("ram", lo=(-95, 0, -112), hi=(92, 132, 112), cell=.72, way=(1, -.42, .06))
def ram(c, H):
    R = np.random.default_rng(9); c.rope([(-10, 0, 10, 28), (-40, 0, -14, 36), (-72, 0, -52, 46)], "wool", 9); c.ball((0, 0, 24), (25, 21, 23), "face", 7); c.rope([(8, 0, 24, 18), (28, 0, 0, 14.5), (46, 0, -28, 11.5), (54, 0, -44, 9.5)], "face", 7)
    c.rope([(18, 0, 38, 7), (36, 0, 14, 6.5), (54, 0, -14, 6), (62, 0, -36, 5)], "face", 5); c.rope([(4, 12, 2, 12), (22, 9, -24, 8.4), (38, 6, -52, 6.6), (45, 0, -57, 6)], "face", 6); c.rope([(16, 17, 32, 5), (22, 18, 25, 4), (20, 21, 14, 5), (8, 21, 6, 8)], "face", 5); c.rope([(26, 14, 14, 6), (40, 11, -10, 5), (54, 8, -34, 5)], "face", 5)
    c.rope([(57, 0, -52, 4), (45, 7, -44, 3.4), (34, 12, -28, 2.6), (26, 15, -14, 1)], "mouth", 2, cut=True); c.ball((64, 5.5, -40), (4, 3, 5), "mouth", 2, cut=True); c.ball((19.5, 20, 22), (7.5, 7, 5.6), "face", 2, cut=True); c.rope([(2, 20, 14, 5.5), (-8, 36, 6, 6), (-16, 50, -6, 3), (-19, 55, -13, .6)], "face", 4); c.rope([(4, 24, 12, 2), (-5, 37, 6, 3), (-13, 48, -4, 1)], "mouth", 1.5, cut=True)
    P = []
    for i in range(17): t = i / 16; a = math.radians(62 + 470 * t); q = 47 * (1 - t) ** .75 + 13; P.append((-20 + q * math.cos(a) * .98, 13 + 60 * t ** .8 + 16 * math.sin(t * PI), 14 + q * math.sin(a), 18.5 * (1 - t) ** .72 + .8))
    c.rope(P, "horn", 5, n=6); c.rope([(12, 11, 44, 8), (14, 13, 62, 6), (6, 18, 82, 4), (-10, 22, 96, .5)], "horn2", 5); c.rope([(24, 0, 34, 5), (32, 0, 46, 3.6), (32, 0, 60, .5)], "horn2", 4); [c.rope([(36 + 9 * i, 0, 14 - 14 * i, 3.4), (43 + 9 * i, 0, 22 - 14 * i, 2.2), (45 + 8 * i, 0, 31 - 13 * i, .4)], "horn2", 3) for i in range(3)]
    for i in range(16): y = (i % 4) * 3.4; x = 26 + 5 * (i // 4); c.rope([(x, y, -46 - (i // 4) * 4, 3.6), (x - 5, y + R.uniform(-1, 3), -64 - (i // 4) * 5, 2.8), (x - 12, y + R.uniform(-2, 4), -88 - 5 * (i // 4) + 2 * y, .5)], "wool", 4)
    N = spline([(-6, 0, 10, 28), (-40, 0, -14, 36), (-72, 0, -52, 46)], 8)
    for i in range(210): p = N[int(i / 210 * (len(N) - 1))]; a = i * 2.4; w = np.array((.15, math.cos(a), math.sin(a))); b = p[:3] + w * p[3] * .95; k = R.uniform(.7, 1.3); [c.ball(b + w * 3 + R.normal(size=3) * 4, 7.5 * k, "wool", 1.5)] if b[1] > -8 else None
    for s in (-1, 1): H.ball((17.5, s * 17.6, 22), 6.2, "eye"); H.ball((20, s * 20.2, 22), (4.6, 3.75, 1.5), "pupil"); [H.tooth((52 - 6 * i, s * (2.5 + 1.6 * i), -47 + 4.5 * i), (.3, 0, -1), 7, 1.8) for i in range(4)]; [H.tooth((50 - 6 * i, s * (2.5 + 1.6 * i), -56 + 4.5 * i), (.3, 0, 1), 6, 1.7) for i in range(4)]
    e = np.array(P[-1][:3]); y = 112; H.bar((e[0], -y, e[2]), (e[0], y, e[2]), 6)
    for s in (-1, 1): H.ball((e[0], s * y, e[2]), 11, "gold"); H.turned((e[0], s * (y - 12), e[2]), (0, 1, 0), [(5, -3), (15, -4), (17, 0), (15, 4), (5, 3)]); H.chain((e[0], s * (y + 17), e[2]), (e[0] - 10, s * (y + 95), 95), 7, (0, s, 0))
    H.collar((-46, 0, -20), (1, 0, .9), 60, 10, 14); return dict(face=fur((.03, .024, .022), (.20, .15, .12), 6, .9, .8), wool=lambda q: (lambda F, h: (h, mix(q.flat((.05, .04, .038)), q.flat((.34, .28, .22)), .5 + .5 * F + .5 * noise(q.V / 24, 3, 3)) * (.8 + .2 * F)[:, None], .85, 0))(np.sin(noise(q.V / 5, 6, 2) * 17), 1.1 * np.sin(noise(q.V / 5, 6, 2) * 17) + .4 * noise(q.V / 1.5, 7, 2)), mouth=flesh(), horn=horn((.10, .06, .045), (.52, .36, .22), 2, 8.5, 1), horn2=horn())

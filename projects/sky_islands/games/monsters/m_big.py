"""The big monsters of the prisons for four people: Titan hand, Kraken, Whale. (The Dragon is design/concepts/dragon_head.py)"""
from forge import *
@monster("hand", lo=(-222, -222, -290), hi=(128, 222, 292), cell=1.5, mirror=False, way=(1, -.6, .22))
def hand(c, H):
    R = np.random.default_rng(3); fingers = []; c.rope([(0, 0, -215, 64), (0, 0, -150, 58), (0, 0, -95, 70)], "skin", 14); c.ball((0, 0, -58), (112, 112, 40), "skin", 20)
    for a, k, f in ((74, .92, 1), (127, 1.05, .98), (180, 1.1, 1), (233, 1.03, .98), (-74, .8, 1.14)):          # five fingers around the cage, the last one is the thumb. +x stays free for the door
        w = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); at = lambda r, z, q: (*(w * r)[:2], z, q * f); P = [at(134, -34, 33), at(168, 34, 28), at(178, 108 * k, 25), at(150, 180 * k, 20.5), at(100, 222 * k, 13.5)]; fingers.append(P); c.rope([(*(w * 24)[:2], -112, 50), (*(w * 84)[:2], -78, 46), (*(w * 134)[:2], -34, 36 * f)], "skin", 18)
    for P in fingers:
        c.rope(P, "skin", 9, n=6)
        for p in P[1:-1]: c.ball(p[:3], p[3] * 1.16, "skin", 7)
        a, b = np.array(P[-2][:3]), np.array(P[-1][:3]); d = unit(b - a); o = unit(np.cross(np.cross(d, unit(b * (1, 1, 0))), d)); n = b + o * 5; c.rope([(*(n - d * 16), 9.5), (*(n + d * 6), 10), (*(n + d * 27 - o * 3), 4), (*(n + d * 44 - o * 9), .8)], "nail", 1.5)
        for j in range(len(P) - 2):        # tendons on the outside
            p, q = np.array(P[j]), np.array(P[j + 1]); w = unit((p + q)[:3] * (1, 1, 0)); c.rope([(*(p[:3] + w * p[3] * .85), 5), (*((p + q)[:3] / 2 + w * p[3] * .9), 7), (*(q[:3] + w * q[3] * .9), 5)], "skin", 6)
    c.ball((0, 0, 70), (150, 150, 80), "skin", 10, cut=True); [c.rope([(60 * math.cos(a), 60 * math.sin(a), -100, 6), (62 * math.cos(a + .1), 62 * math.sin(a + .1), -150, 8), (66 * math.cos(a), 66 * math.sin(a), -214, 9)], "skin", 9) for a in np.arange(7) * .9]
    for i in range(26): a = i * 2.4; z = -112 - R.uniform(0, 95); w = np.array((math.cos(a), math.sin(a), 0)); k = R.uniform(.8, 1.9); p = w * 58 + (0, 0, z); -196 < z < -138 or c.rope([(*p, 7 * k), (*(p + w * 13 * k + (0, 0, 7 * k)), 5 * k), (*(p + w * 21 * k + (0, 0, 21 * k)), .6)], "rock", 5)
    for P in fingers:
        S = np.array(spline(P, 6)); i = 6 + round(6 * (.30, .55, .34, .55, .40)[fingers.index(P)]); m = S[i]; d = (S[i + 1] - S[i - 1])[:3]; on = H.band(c, m[:3], d, m[3] * 1.15, 8, 14); out = unit(m[:3] * (1, 1, 0)); H.chain(on(out), (*(m[:2] + out[:2] * 34), -262), 7, out, .01)
    on = H.band(c, (0, 0, -168), (0, 0, 1), 72, 17, 18); [H.chain(on((math.cos(a), math.sin(a), 0)), (math.cos(a) * 185, math.sin(a) * 185, -262), 9, (math.cos(a), math.sin(a), 0)) for a in (-.45, .45)]
    s1, s2 = stone((.13, .14, .165), (.36, .37, .40), 40, (1, .42, .08), .7), hide((.13, .14, .165), (.36, .36, .39), 2.6, 20, .7)
    def skin(q):
        h1, k1, r, g = s1(q); h2, k2, _, _ = s2(q); palm = step(128, 152, np.linalg.norm(q.V - np.array((0, 0, 70), f4), axis=1)); lines = 1 - step(0, .09, np.abs(noise(q.V / 60 + q.warp * .15, 19, 2))); h = 1.5 * h1 * palm + h2 - 2.6 * lines * (1 - palm); return h, (k1 * .55 + k2 * .45) * (1 - .5 * lines * (1 - palm))[:, None], r, g * palm
    return dict(skin=skin, nail=horn((.05, .045, .05), (.30, .26, .22), 3, 0, 1.4), rock=stone((.10, .10, .12), (.30, .30, .33), 16, (1, .42, .08)))
@monster("kraken", lo=(-190, 0, -95), hi=(190, 190, 215), cell=1.35, way=(1, -.45, .32))
def kraken(c, H):
    R = np.random.default_rng(7); c.rope([(6, 0, 4, 46), (-8, 0, 50, 56), (-38, 0, 104, 58), (-78, 0, 156, 40), (-108, 0, 196, 6)], "skin", 14)
    for s in (-1, 1):
        c.rope([(-70, 30 * s, 120, 14), (-92, 62 * s, 142, 9), (-116, 74 * s, 172, 2)], "skin", 12); c.ball((37, 37 * s, 34), (17, 16, 16), "skin", 9); c.rope([(48, 20 * s, 40, 5), (52, 34 * s, 55, 8), (38, 51 * s, 57, 7), (14, 58 * s, 47, 4)], "skin", 5); c.rope([(52, 26 * s, 24, 4), (52, 40 * s, 21, 5), (38, 52 * s, 25, 4)], "skin", 5); c.ball((47, 42 * s, 38), 13, "skin", 2, cut=True); H.eye((42, 39 * s, 37), 13.5, (.86, .5 * s, .06), "eye", .3)
        for i in range(5): c.rope([(20 - 16 * i, 40 * s, 78 + 16 * i, 6), (18 - 17 * i, 52 * s, 88 + 17 * i, 4), (6 - 18 * i, 60 * s, 99 + 18 * i, .6)], "horn", 5)
    c.rope([(42, 0, -8, 13), (57, 0, -16, 10), (63, 0, -30, 5), (59, 0, -40, .6)], "beak", 4); c.rope([(40, 0, -32, 11), (52, 0, -36, 7), (56, 0, -30, .8)], "beak", 3)
    for i in range(4):
        th = .39 + PI / 4 * i; tw = R.uniform(-.13, .13); k = R.uniform(.88, 1.1); w = lambda r, a: np.array((math.cos(a) * r, math.sin(a) * r, 0)); up = R.uniform(-10, 45); prof = [(30, -8, 27), (78, -48, 23), (124, -56, 19), (156, -18, 15), (160, 34 + up, 11.5), (137, 66 + up, 8.4), (112, 56 + up, 5.6), (113, 34 + up, 3.4), (127, 34 + up, 1)]
        P = [(*(w(r * (k if r > 100 else 1), th + tw * j) + (0, 0, z)), q) for j, (r, z, q) in enumerate(prof)]; c.rope(P, "skin", 9, n=6); S = spline(P, 7)
        for j in range(5, len(S) - 5):
            p, d = S[j], unit(S[j + 1][:3] - S[j - 1][:3]); t = np.array((-math.sin(th + tw * 4), math.cos(th + tw * 4), 0)); n = unit(np.cross(t, d)); n = n if (np.cross(d, t) @ n) < 0 else -n; n = unit(np.cross(d, t)) * (1 if j < 0 else 1); n = -n if unit(np.cross(S[5][:3] - S[4][:3], t))[2] < 0 else n
            for s in (-1, 1): o = unit(n + t * s * .52); r = p[3] * .36 + .5; e = p[:3] + o * p[3] * .93; c.ball(e, r, "sucker", 1.6); c.ball(e + o * r * .85, r * .62, "pit", .8, cut=True)
        m, n = np.array(P[3]), np.array(P[4]); m = (m + n) / 2; o = w(1, th + tw * 3.5); F = lambda q, s: np.array(q) * (1, s, 1); [(H.collar(F(m[:3], s), F((n - np.array(P[3]))[:3], s), m[3] + 4, 8, 10), H.chain(F(m[:3] + o * (m[3] + 6), s), F(m[:3] + o * 85 + (0, 0, 40), s), 6, F(o, s))) for s in (-1, 1)]
    H.collar((-22, 0, 76), (-.45, 0, 1), 67, 9, 18); base = hide((.055, .012, .055), (.24, .05, .13), 1.7, 17, .16)
    def skin(q):
        h, k, r, _ = base(q); F1, F2, i = cells((q.V + q.warp * 3) / 15, 88); rad = .16 + .22 * i; on = step(.66, .7, i); ring = step(.07, .02, np.abs(F1 - rad)) * on; dot = step(rad * .45, rad * .3, F1) * on; m = np.maximum(ring, dot); return h + 1.3 * step(rad, rad - .15, F1) * on, mix(k, q.flat((.08, .75, .85)), m), r, m * .6
    return dict(skin=skin, sucker=hide((.30, .12, .14), (.56, .30, .27), .5, 7, .2), pit=flesh((.12, .02, .04), (.25, .06, .08)), horn=horn((.10, .03, .07), (.62, .40, .38)), beak=horn((.010, .008, .012), (.10, .07, .06), 2.4, 0, 1))
@monster("whale", lo=(-300, 0, -116), hi=(250, 215, 150), cell=1.35, way=(1, -.8, .06))
def whale(c, H):
    """a dead leviathan that still swims: jaws of a deep sea fish, a hole in each side with the ribs and a burning heart behind them"""
    R = np.random.default_rng(2); c.rope([(228, 0, 24, 13), (196, 0, 32, 29), (146, 0, 36, 46), (84, 0, 30, 58), (10, 0, 22, 62), (-70, 0, 18, 48), (-140, 0, 24, 29), (-200, 0, 36, 14), (-235, 0, 41, 8)], "skin", 8)
    c.rope([(40, 0, -10, 46), (90, 0, -30, 42), (140, 0, -56, 28), (186, 0, -78, 13)], "skin", 14)                  # throat
    c.rope([(66, 48, 2, 17), (104, 47, -22, 15), (150, 38, -50, 13), (188, 22, -74, 12), (208, 0, -84, 12)], "skin", 9)        # lower jaw
    c.rope([(250, 0, -24, 26), (205, 0, -28, 34), (160, 0, -21, 35), (112, 0, -10, 31), (70, 0, 0, 20), (34, 0, 6, 8)], "mouth", 5, cut=True); c.rope([(74, 0, -14, 13), (118, 0, -38, 12), (156, 0, -52, 9), (182, 6, -50, 4)], "mouth", 5)
    c.rope([(238, 0, 20, 8), (218, 17, 16, 8), (180, 34, 12, 8), (132, 47, 6, 7), (84, 53, 2, 5)], "lip", 5)
    def flat(P, z0, slope, squash=3.4):
        S = spline(P, 6)
        def f(x, y, z): q = (z - z0 - slope * y) * squash; d = np.full(np.broadcast_shapes(x.shape, y.shape, z.shape), 99, f4); [np.minimum(d, rope_d(x, y, q, np.array((a[0], a[1], 0, a[2]), f4), np.array((b[0], b[1], 0, b[2]), f4)), out=d) for a, b in zip(S[:-1], S[1:])]; return d * .42
        return f
    c.field(flat([(112, 44, 20), (100, 84, 25), (68, 132, 21), (24, 176, 13), (-14, 206, 2)], 2, -.26), (-40, 34, -75), (150, 214, 24), "fin", 9); c.field(flat([(-222, 0, 13), (-238, 34, 21), (-262, 74, 15), (-294, 112, 1.5)], 40, .10), (-300, 0, 18), (-195, 125, 72), "fin", 7)
    for x, y, z, r in ((72, 86, -20, 8), (52, 112, -27, 10), (22, 142, -35, 9), (2, 172, -42, 7), (-262, 30, 43, 8), (-276, 60, 46, 9), (-290, 88, 49, 6)): c.ball((x, y, z), (r * 1.5, r * .7, 14), "fin", 2, cut=True)        # torn fins
    c.ball((0, 62, 20), (57, 46, 35), "wound", 5, cut=True); c.ball((2, 0, 20), (38, 31, 25), "heart", 5)
    for i in range(6): x = 46 - 18 * i; k = 1 - .035 * i; c.rope([(x + 6, 24, 20 + 58 * k, 5), (x + 2, 48 * k, 20 + 44 * k, 5.4), (x - 3, 63 * k, 20 + 12, 5), (x - 5, 58 * k, 20 - 26 * k, 4.4), (x - 4, 34, 20 - 53 * k, 3.4)] if i != 3 else [(x + 6, 24, 78, 5), (x + 2, 47, 63, 5), (x - 2, 61, 44, 3.4), (x - 3, 64, 36, .8)], "horn", 3)       # one rib is broken
    for i in range(11): x = 122 - 31 * i; z = float(np.interp(-x, (-146, -84, -10, 70, 140, 200), (80, 86, 82, 64, 51, 49))); k = (1, .7, 1.25, .6)[i % 4] * (1 - .035 * i); c.rope([(x + 8, 0, z - 8, 9 * k + 1), (x - 4, 0, z + 14 * k, 6.5 * k), (x - 24 * k, 0, z + 38 * k, .7)], "horn", 7)
    c.rope([(240, 0, 34, 6), (206, 9, 58, 7), (168, 24, 76, 8), (130, 44, 72, 9), (98, 56, 54, 6), (74, 60, 40, 1)], "horn", 6); c.rope([(134, 46, 70, 8), (112, 62, 78, 5), (84, 70, 92, .8)], "horn", 5); c.rope([(100, 58, 50, 6), (76, 70, 54, 4), (50, 76, 64, .7)], "horn", 5)      # brow of bone
    for x, z, r in ((134, 50, 8.5), (112, 40, 6), (152, 48, 4.6)):
        q = float(np.interp(x, (84, 146, 196), (58, 46, 29))); zc = float(np.interp(x, (84, 146), (30, 36))); a = math.asin((z - zc) / q); w = unit((.25, math.cos(a), math.sin(a))); p = np.array((x, math.cos(a) * q, z)) - w * r * .5; c.ball(p + w * r * .7, r * 1.25, "mouth", 2.5, cut=True); [H.eye(p * (1, s, 1), r, unit(w + (.35, 0, 0)) * (1, s, 1), "red", .15) for s in (-1, 1)]
    A, B = spline([(230, 5, 13), (214, 18, 10), (180, 33, 6), (134, 45, 1), (96, 50, -2)], 9), spline([(207, 5, -76), (190, 20, -65), (152, 36, -41), (112, 45, -14)], 9)
    for s in (-1, 1):
        for i in range(15): t = (i + .3) / 15.5; p = A[int(t * (len(A) - 1))]; l = (34 if i in (1, 4, 8) else 17) * R.uniform(.8, 1.2) * (1 - .4 * t); H.tooth((p[0], s * p[1], p[2] + 3), (.10, s * R.uniform(-.05, .14), -1), l + 4, 1.7 + l * .10)
        for i in range(13): t = (i + .3) / 13.5; p = B[int(t * (len(B) - 1))]; l = (38 if i in (0, 3, 7) else 18) * R.uniform(.8, 1.2) * (1 - .45 * t); H.tooth((p[0], s * p[1], p[2] - 3), (.22, s * R.uniform(-.05, .14), 1), l + 4, 1.7 + l * .10)
    A_, B_ = H.band(c, (62, 0, 10), (1, 0, 0), 66, 8, 22, gap=2.6), H.band(c, (-76, 0, 18), (1, 0, 0), 46, 9, 16)
    for s in (-1, 1): o = (0, s * .6, -.8); H.chain(A_(o), (60, s * 92, -176), 7, o, .01); H.chain(B_(o), (-84, s * 66, -176), 7, o, .01)
    o = unit((-.35, 0, -1)); H.turned((206, 0, -94), o, [(.01, -7), (10, -7), (11, 0), (8, 3), (.01, 3)]); H.chain(np.array((206, 0, -94)) + o * 3, (137, 0, -162), 7, o, .01)          # plate under the chin, its chain ends on the ridge of the roof
    for x, y, z, k in ((30, 34, 72, 1), (-112, -16, 46, .9), (-40, -30, 56, 1)):       # harpoons with ropes of light
        o = unit((.25, y / 45, 1.2)); p = np.array((x, y, z), float); H.bar(p - o * 14, p + o * 70 * k, 2.6); H.turned(p + o * 4, o, [(.01, -3), (7, -3), (9, 0), (7, 3), (.01, 3)]); H.ring(p + o * 73 * k, (0, 1, 0), 6, 1.8); H.bar(p + o * 78 * k, p + o * 78 * k + (30, y * 1.4, 120), 1.2, "rune")
    base = hide((.010, .014, .022), (.075, .10, .125), 1.5, 24, .24)
    def skin(q):
        h, k, r, _ = base(q); low = step(6, -26, q.V[:, 2] + .12 * q.V[:, 0] * (q.V[:, 0] > 60)); s = np.abs(np.sin(q.V[:, 1] / 3.4 + q.warp[:, 1] * .25)); g = low * step(-90, -20, q.V[:, 0]); h = h - 2.6 * g * step(.5, 0, s); k = mix(k, q.flat((.30, .30, .27)), g * .75) * (1 - .7 * g * step(.5, 0, s))[:, None]
        F1, F2, i = cells(q.V * (.35, 1, 1) / 26 + q.warp * .03, 15, .95); scar = step(.05, .015, F2 - F1) * step(.45, .6, i); h = h + 1.3 * scar; k = mix(k, q.flat((.42, .38, .36)), scar * .8); P1, _, j = cells(q.V / 8, 19, .95); suck = step(.10, .04, np.abs(P1 - .30)) * step(.72, .8, j) * step(20, 90, q.V[:, 0]); return h + suck, mix(k, q.flat((.45, .40, .36)), suck * .7), r, 0
    def heart(q): v = 1 - step(.03, .16, np.abs(noise(q.V / 12 + q.warp * .3, 131, 2))); return 1.6 * v + .5 * noise(q.V / 4, 95, 3), mix(q.flat((.16, .02, .03)), q.flat((.25, .80, 1)), v), .15, v * .9 + .06
    return dict(skin=skin, fin=skin, lip=hide((.05, .012, .018), (.20, .07, .07), 1.2, 8, .16), heart=heart, wound=flesh((.05, .006, .010), (.24, .04, .045)), horn=horn((.10, .085, .07), (.66, .60, .48)), mouth=flesh((.05, .006, .012), (.26, .05, .06)))

"""Wipeout: water, gold and things from a swimming pool of the gods. No wings."""
from kit import *
C, S = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))

def fish(k, path, r, mat="gold", fin="gem:aqua", eye="gem:sky"):
    """a fish that jumps along a path, nose at the end. r = half of its height. Rows of scales, fins like fans of crystal"""
    P = [Vector(p) for p in path]; n = len(P); prof = lambda u: r * (.16 + .84 * (u / .62) ** 1.25 if u < .62 else .22 + .78 * math.sqrt(max(0, 1 - ((u - .62) / .385) ** 2.3))); F = []; rows = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s = Vector((1, 0, 0)); s = (s - t * s.dot(t)).normalized(); w = s.cross(t); w = w if w.dot(Vector((0, -t.z if False else .0, 1)) + Vector((0, p.y * .02, 0))) > 0 else -w; F.append((t, w, s)); q = prof(i / (n - 1)); m = 1.05 if i % 2 else .97
        rows.append([p + w * q * m * math.sin(a) + s * q * .62 * m * math.cos(a) for j in range(16) for a in [2 * math.pi * (j + .5 * (i % 2)) / 16]])
    k.loft(rows, mat)
    def fan(i, dirs, long, spread, count):
        t, w, s = F[i]; base = P[i] + dirs * prof(i / (n - 1)) * .72; back = -t
        for j in range(count):
            f = j / (count - 1); d = (dirs * (1 - .72 * f) + back * (.25 + spread * f)).normalized(); h = long * (1 - .35 * f); o = back * (j * long * .1); side = d.cross(dirs.cross(back).normalized()).normalized() if dirs.cross(back).length > .01 else w
            k.loft([[base + o - side * long * .05, base + o + s * long * .025, base + o + side * long * .05, base + o - s * long * .025], [base + o + d * h * .6 - side * long * .1, base + o + d * h * .6 + s * long * .03, base + o + d * h * .6 + side * long * .1, base + o + d * h * .6 - s * long * .03], [base + o + d * h]], fin if j % 2 == 0 else mat)
    fan(round(n * .62), F[round(n * .62)][1], r * 1.5, 1.0, 7); fan(round(n * .5), -F[round(n * .5)][1], r * 1.0, 1.1, 5)
    for q in (-1, 1): i = round(n * .68); fan(i, (F[i][2] * q * .75 - F[i][1] * .5).normalized() * .85, r * 1.15, 1.2, 5)
    t, w, s = F[0]
    for j in range(-5, 6):        # tail: a moon of crystal and gold
        d = (-t + w * j * .27).normalized(); h = r * (1.0 + .16 * abs(j)); side = d.cross(s).normalized(); b = P[0]; k.loft([[b - side * r * .05, b + s * r * .07, b + side * r * .05, b - s * r * .07], [b + d * h * .65 - side * r * .15, b + d * h * .65 + s * r * .05, b + d * h * .65 + side * r * .15, b + d * h * .65 - s * r * .05], [b + d * h]], fin if j % 2 else mat)
    i = round(n * .88); t, w, s = F[i]; q = prof(i / (n - 1))
    for d in (-1, 1): c = P[i] + s * d * q * .5 + w * q * .3; k.ball(c, r * .2, "snow", 18, 10); k.ball(c + s * d * r * .11, r * .14, eye, 16, 8); k.ball(c + s * d * r * .2, r * .07, "ink", 10, 6)
    t, w, s = F[-1]; q = prof(1); k.tube([P[-1] + (w * math.sin(a) * .9 + s * math.cos(a) * .55) * q for a in [2 * math.pi * j / 14 for j in range(14)]], q * .24, "rose", 7, closed=True); k.ball(P[-1] - t * q * .2, q * .8, "wine", 14, 8, size=(.6, 1, 1)) if False else None
    for u in (.76, .8):        # gills
        i = round(n * u); t, w, s = F[i]; q = prof(i / (n - 1)); [k.tube([P[i] + w * q * 1.02 * math.sin(b) + s * d * q * .66 * math.cos(b) + t * q * .12 * math.cos(2 * b) for b in [math.radians(x) for x in range(-40, 41, 16)]], [r * v for v in (.02, .045, .06, .06, .045, .02)], "honey", 6) for d in (-1, 1)]
    return F
@model("fish_fountain", "wipeout", note="showpiece: three golden fish jump around a column of water", budget=42000, sharp=30)
def fish_fountain(k):
    k.lathe([(92, 0), (92, 8), (84, 12), (80, 26), (88, 34), (98, 38), (98, 46), (88, 46), (82, 36), (0, 36)], "marble", 64); k.ring((0, 0, 42), 98.5, 2, "gold", 64, 6); k.ring((0, 0, 12), 84, 1.6, "gold", 64, 6); k.cyl((0, 0, 35.4), 84, 5, "gem:aqua", 56)
    for i in range(16): a = 22.5 * i; k.ball((81 * C(a), 81 * S(a), 20), 5, "gem:sky" if i % 2 else "gem:lilac", 14, 8); [k.scroll((82.5 * C(a + 11) - s * 0, 82.5 * S(a + 11), 13), 12, "gold", turn=(0, 0, a + 11 + 90), side=s, n=16) for s in (-1, 1)]
    k.lathe([(26, 0), (30, 6), (18, 14), (12, 30), (16, 38), (12, 46), (14, 78), (30, 94), (46, 104), (48, 110), (42, 110), (28, 101), (0, 98)], "gold", 40, at=(0, 0, 38)); k.cyl((0, 0, 140), 42, 5, "gem:aqua", 40); k.ring((0, 0, 145), 47, 1.6, "marble", 40, 6)
    for i in range(12):        # water that falls over the edge of the upper bowl
        a = 30 * i; k.tube(curve([(43 * C(a), 43 * S(a), 145), (51 * C(a), 51 * S(a), 145), (58 * C(a), 58 * S(a), 122), (63 * C(a), 63 * S(a), 78), (66 * C(a), 66 * S(a), 41)], 14), [2 + .12 * j for j in range(15)], "gem:ice" if i % 2 else "gem:sky", 7); k.ring((66 * C(a), 66 * S(a), 41), 6, .8, "snow", 18, 5)
    k.tube([(0, 0, 144), (0, 0, 180), (0, 0, 236)], [7, 5, 3.4], "gem:ice", 12)
    for i in range(18): a = 137.5 * i; q = i / 18; k.tube(curve([(2 * C(a), 2 * S(a), 226 + .9 * i), (12 * C(a), 12 * S(a), 256 - 8 * q), (26 * C(a) * (.6 + .5 * q), 26 * S(a) * (.6 + .5 * q), 240 - 12 * q), (34 * C(a) * (.6 + .5 * q), 34 * S(a) * (.6 + .5 * q), 200 - 20 * q)], 10), [2.4 - .16 * j for j in range(11)], "gem:ice", 6)
    for j in range(3):
        P = k.group(lambda: fish(k, curve([(0, -70, 66), (0, -52, 118), (0, -8, 162), (0, 44, 160), (0, 78, 118)], 30), 23, "gold", ("gem:aqua", "gem:pink", "gem:sun")[j])); [p.move(74, 0, 0).turn(0, 0, 120 * j) for p in P]
    k.hull_cyl((0, 0, 0), 98, 46, 14); k.hull_cyl((0, 0, 46), 26, 90, 8, 48)

@model("cannon", "wipeout", note="a cannon of gold and night blue, like in a circus", budget=9000)
def cannon(k):
    for s in (-1, 1):
        k.group(lambda: (k.ring((0, 0, 0), 21, 3, "gold", 40, 8), k.ring((0, 0, 0), 17, 1.4, "wine", 40, 6), k.lathe([(0, -5), (6, -4), (7, 0), (6, 4), (0, 5)], "gold", 18), [k.tube([(5 * C(a), 5 * S(a), 0), (19 * C(a), 19 * S(a), 0)], 1.8, "cream", 8) for a in range(0, 360, 45)], k.ball((0, 0, s * -5), 3.2, "gem:red", 14, 8))); [p.turn(90, 0, 0).move(0, s * 22, 24) for p in k.parts[-12:]]
        k.loft([[(x, s * y, z) for x, z in ((-34, 2), (-26, 2), (16, 22), (14, 34), (-2, 36))] for y in ((13, 17) if s > 0 else (17, 13))], "wine"); k.scroll((-30, s * 15, 5), 10, "gold", turn=(0, 0, 90), n=16)
    k.tube([(0, -26, 24), (0, 26, 24)], 2.6, "gold", 10)
    for p in k.group(lambda: (k.lathe([(0, -36), (6, -35), (7.4, -31), (4, -28), (12, -25), (17, -18), (17, 0), (14.6, 26), (13.8, 44), (17.6, 48), (19, 52), (17.6, 56), (12.4, 56), (11.4, 40), (0, 38)], "night", 40), [k.ring((0, 0, z), r, 1.6, "gold", 40, 7) for z, r in ((-18, 17), (-2, 17), (20, 15.2), (47, 16.6), (55, 17.4))], [k.plate(star(4, 1.7), .8, "gold", at=(15.9 * C(a), 15.9 * S(a), 9), turn=(0, 90 - 3, a)) for a in range(0, 360, 45)], k.crystal((0, 0, -34), 2.6, -9 if False else 1, "gem:red"))): p.turn(0, 52, 0).move(2, 0, 40)
    k.hull_cyl((-2, 0, 0), 30, 48, 8); k.hull([(x, y, z) for y in (-14, 14) for x, z in ((-22, 14), (52, 60), (36, 86), (-30, 36))])

@model("start_bell", "wipeout", note="starting bell between two dolphins of gold", budget=11000)
def start_bell(k):
    k.box((0, 0, 4), (30, 64, 8), "marble", bevel=2); k.box((0, 0, 8.6), (24, 58, 1.6), "gold", bevel=.5)
    for s in (-1, 1): k.tube(curve([(0, s * 24, 8), (0, s * 28, 34), (0, s * 25, 62), (0, s * 12, 82), (0, 0, 88)], 18), [4.4 - .12 * i for i in range(19)], "marble", 12); [k.ring((0, s * y, z), 4.8, 1, "gold", 18, 6, turn=(s * t, 0, 0)) for y, z, t in ((24.4, 14, -6), (27.2, 38, 0), (22.4, 66, 28))]; k.scroll((0, s * 31, 36), 13, "gold", side=s)
    k.ball((0, 0, 89), 5, "gem:sky", 18, 10); k.ring((0, 0, 89), 6.4, 1, "gold", 24, 6, turn=(90, 0, 0)); k.tube([(0, 0, 84), (0, 0, 72)], 1.4, "gold", 8)
    k.lathe([(21, 0), (22, 2), (19, 6), (15, 13), (13, 23), (10, 30), (5, 34), (0, 35)][::1], "gold", 40, at=(0, 0, 39)); k.ring((0, 0, 47), 18, .9, "honey", 40, 6); k.ring((0, 0, 62), 13.6, .8, "honey", 36, 6); k.tube([(0, 0, 41), (0, 0, 34)], 1.2, "honey", 8); k.ball((0, 0, 33), 4.2, "gem:red", 16, 10)
    k.tube(curve([(0, 0, 29), (2, 1, 22), (-1, 0, 16)], 6), .8, "wine", 6); k.ball((-1, 0, 15), 1.8, "wine", 10, 6); k.hull_box((0, 0, 46), (28, 62, 92))

@model("swan", "wipeout", note="a swimming ring like a swan with a crown", budget=9000)
def swan(k):
    k.ring((0, 0, 10), 38, 13, "snow", 48, 14, flat=.8); k.ring((0, 0, 13), 38.2, 11.6, "cloud", 48, 10, flat=.8) if False else None
    k.tube(curve([(34, 0, 14), (52, 0, 26), (54, 0, 50), (40, 0, 70), (46, 0, 90), (62, 0, 92)], 24), [11 - .24 * i for i in range(25)], "snow", 16); k.ball((63, 0, 91), 9, "snow", 20, 12, size=(1.3, .85, .9)); k.lathe([(5.4, 0), (4.6, 5), (3, 11), (0, 15)], "orange", 14, at=(71, 0, 89), turn=(0, 104, 0), squash=.8); k.ball((71.4, 0, 91.4), 3.6, "ink", 12, 8, size=(.8, 1.1, .7))
    for s in (-1, 1): k.ball((67, s * 6.4, 94), 1.9, "ink", 10, 8); k.ball((68, s * 7.4, 95), .6, "snow", 6, 4); [k.pillow((-10 - 13 * i, s * (40 - 3 * i), 24 + 4 * i), (40 - 7 * i, 9, 15 - 2 * i), "cloud" if i % 2 else "snow", turn=(s * 12, -14 - 8 * i, s * -8), n=18, rows=8) for i in range(3)]
    [k.pillow((-46 - 5 * i, 0, 20 + 6 * i), (22, 15 - 3 * i, 7), "snow", turn=(0, 34 + 10 * i, 0), n=16, rows=6) for i in range(3)]
    k.lathe([(5.6, 0), (6, 2), (5, 2.4), (0, 2.4)], "gold", 16, at=(60, 0, 98)); [k.lathe([(1.6, 0), (0, 6)], "gold", 5, at=(60 + 5 * C(a), 5 * S(a), 100)) for a in range(0, 360, 60)]; [k.ball((60 + 5 * C(a), 5 * S(a), 106.4), .9, "gem:red", 8, 5) for a in range(0, 360, 60)]
    k.hull_cyl((0, 0, 0), 50, 22, 10); k.hull_box((54, 0, 58), (30, 18, 84))

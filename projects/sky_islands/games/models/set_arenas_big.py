"""Arenas: one landmark for each of the five big arenas. They float outside the walls, everybody sees at once which arena this is. No wings."""
from kit import *
C, S = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))

@model("balloon", "arenas", note="SKY BRIDGE: a balloon of silk, gold ropes, a fire in it. Origin = floor of the basket", budget=16000)
def balloon(k):
    prof = [(9, 62), (15, 74), (27, 92), (41, 114), (50, 138), (52, 158), (47, 180), (34, 198), (17, 208), (1, 211)]; prof = [(p.x, p.y) for p in curve([(r, z, 0) for r, z in prof], 18)]; N = 12
    for i in range(N):        # twelve strips of silk, each one a little round like a pumpkin
        def ring(r, z): return [((r * (1 + .07 * math.sin(math.pi * j / 4))) * C(30 * i + 7.5 * j), (r * (1 + .07 * math.sin(math.pi * j / 4))) * S(30 * i + 7.5 * j), z) for j in range(5)] + [(0, 0, z)]
        k.loft([ring(max(r, .8), z) for r, z in prof], ("wine", "cream", "night", "cream")[i % 4]); k.tube([(max(r, .8) * C(30 * i), max(r, .8) * S(30 * i), z) for r, z in prof], .8, "gold", 6)
    k.ring((0, 0, 62), 9.6, 1.5, "gold", 32, 8); k.lathe([(4, 0), (5, 2), (2, 5), (3, 9), (0, 13)], "gold", 16, at=(0, 0, 210))
    for i in range(24): a = 15 * i; k.tube(curve([(53 * C(a) * 1.05, 53 * S(a) * 1.05, 150), (54.6 * C(a + 7.5) * 1.05, 54.6 * S(a + 7.5) * 1.05, 143), (53 * C(a + 15) * 1.05, 53 * S(a + 15) * 1.05, 150)], 6), 1.1, "gold", 6)
    for i in range(12): a = 30 * i; k.lathe([(0, -7), (1.9, -3), (1.4, 0), (0, 1)], "gem:red" if i % 2 else "gem:sky", 8, at=(55.4 * C(a), 55.4 * S(a), 149))
    k.lathe([(11, 0), (13, 2), (15, 17), (15, 19), (12.6, 19), (11, 4), (0, 3)], "oak", 24); [k.ring((0, 0, z), r, .8, "wood", 24, 6) for z, r in ((4, 13.4), (8, 13.9), (12, 14.5))]; k.ring((0, 0, 19), 14.4, 1.5, "gold", 28, 8)
    for i in range(8): a = 45 * i; k.tube([(14.4 * C(a), 14.4 * S(a), 19), (9.6 * C(a), 9.6 * S(a), 62)], .45, "honey", 5); k.pillow((16.4 * C(a + 22), 16.4 * S(a + 22), 10), (5, 5, 9), "oak", turn=(0, 0, a), n=12, rows=6)
    k.lathe([(3, 0), (4, 4), (2, 6), (0, 6)], "gold", 16, at=(0, 0, 40)); [k.tube([(3 * C(a), 3 * S(a), 43), (12 * C(a), 12 * S(a), 40.4)], .5, "gold", 5) for a in (22, 142, 262)]
    for i in range(6): a = 60 * i; k.lathe([(.8, 0), (1.9, 4), (1, 9), (0, 14 if i else 19)], "glow:warm" if i % 2 else "gem:ember", 6, at=(1.6 * C(a), 1.6 * S(a), 45.4), turn=(0, 8, a))

@model("moon", "arenas", note="MOON TOWERS: a crescent of marble, a blue planet hangs in it, stars on golden threads. Looks to +x", budget=14000)
def moon(k):
    n = 44; arcs = [(-140 + 280 * i / n) for i in range(n + 1)]; P = [Vector((0, -58 * C(a), 78 + 58 * S(a))) for a in arcs]; R = [1.2 + 23 * math.cos(math.radians(a) * 90 / 142) ** 1.25 for a in arcs]; k.tube(P, R, "marble", 20)
    for a, u, q in ((-58, 20, 6), (-20, -16, 8), (2, 24, 5), (24, -8, 6.6), (55, 12, 5.4), (-88, -10, 4.6), (84, -14, 4), (-38, 42, 3.6), (40, 36, 3.8)):        # craters: rings of gold with a dark stone in them
        i = min(range(n + 1), key=lambda j: abs(arcs[j] - a)); r = R[i]; out = Vector((0, -C(arcs[i]), S(arcs[i]))); d = (Vector((1, 0, 0)) * C(u) + out * S(u)).normalized(); c = P[i] + d * r * .99; e = d.to_track_quat("Z", "Y").to_euler(); turn = [math.degrees(v) for v in e]; k.ring(tuple(c), q, q * .22, "gold", 24, 6, turn=turn); k.lathe([(q * .86, -1), (q * .8, .5), (0, .9)], "gem:lilac", 20, at=tuple(c), turn=turn)
    k.ball((0, 8, 84), 17, "gem:blue", 28, 16); k.ring((0, 8, 84), 24, 1.7, "gold", 48, 6, turn=(16, 14, 0), flat=.4); k.ring((0, 8, 84), 28, .8, "gem:ice", 48, 6, turn=(16, 14, 0)); k.tube([(0, 8, 101), (0, 8, 130)], .5, "gold", 5); k.ball((0, 8, 101.6), 1.8, "gold", 10, 6)
    tip = P[-1]; k.tube(curve([tuple(tip), (0, 26, 131), (0, 8, 129.6)], 8), [1.2 - .06 * i for i in range(9)], "gold", 6)
    for y, z0, z1, q in ((44.4, 115.3, 88, 7), (28, 129.4, 112, 4.6)): k.tube([(0, y, z0), (0, y, z1 + q)], .4, "gold", 5); k.plate(star(q, q * .44), 2.6, "gem:sun", .5, at=(-1.3, y, z1), turn=(90, 0, 90))
    for x, y, z, q in ((8, 40, 44, 3.6), (-8, 58, 66, 3), (6, 30, 26, 2.6)): k.plate(star(q, q * .44), 1.6, "gem:sun", .3, at=(x, y, z), turn=(90, 0, 90))

@model("ice_castle", "arenas", note="ICE HALL: a castle that grew out of ice, golden caps, light in its windows", budget=16000, sharp=24)
def ice_castle(k):
    R = k.R
    for i in range(16): a = 22.5 * i; r = 56 + R.uniform(-5, 5); k.crystal((r * C(a), r * S(a), -6), R.uniform(6, 10), R.uniform(20, 44), ("gem:ice", "gem:sky", "snow")[i % 3], turn=(0, R.uniform(16, 38), a))
    k.lathe([(58, 0), (56, 9), (48, 14), (0, 14)], "snow", 12, at=(0, 0, -4))
    def tower(x, y, r, h, roof, z=8):
        k.lathe([(r * 1.16, 0), (r, h * .12), (r * .9, h * .88), (r * 1.22, h * .95), (r * 1.22, h), (0, h)], "gem:ice", 8, at=(x, y, z)); k.lathe([(r * 1.3, 0), (r * .5, roof * .5), (0, roof)], "gem:sky", 8, at=(x, y, z + h + 1.6)); k.lathe([(r * 1.34, 0), (r * 1.34, 1.6), (0, 1.6)], "gold", 8, at=(x, y, z + h + .2)); k.ball((x, y, z + h + roof + 1.6), r * .17, "gold", 10, 6); k.ring((x, y, z + h * .5), r * .98, .9, "gold", 24, 6)
        for i in range(4):
            a = 90 * i + 22.5; d = r * .9; w = r * .2; P = k.group(lambda: k.plate([(-w, 0), (w, 0), (w, h * .12), (0, h * .19), (-w, h * .12)], 1.6, "glow:warm", 0, turn=(90, 0, 90))); [p.move(d * .94, 0, 0).turn(0, 0, a).move(x, y, z + h * .64) for p in P]
    tower(0, 0, 17, 104, 58); [tower(35 * C(a), 35 * S(a), 8.6, 58 + 9 * (i % 3), 30) for i, a in enumerate(range(18, 378, 72))]
    for i in range(5): a = 18 + 72 * i; b = a + 72; p, q = Vector((35 * C(a), 35 * S(a), 0)), Vector((35 * C(b), 35 * S(b), 0)); m = (p + q) / 2; k.box((m.x, m.y, 25), ((p - q).length - 12, 5, 34), "gem:sky", .8, turn=(0, 0, math.degrees(math.atan2((q - p).y, (q - p).x)))); [k.crystal(tuple(p + (q - p) * t + Vector((0, 0, 41))), 2.4, 11, "gem:ice") for t in (.34, .5, .66)]
    for i in range(3): a = 120 * i + 40; k.tube(curve([(16 * C(a), 16 * S(a), 70), (26 * C(a + 6), 26 * S(a + 6), 78), (35 * C(18 + 72 * round((a - 18) / 72)), 35 * S(18 + 72 * round((a - 18) / 72)), 60)], 8), 2.2, "snow", 8)

@model("windmill", "arenas", note="CLOUD VILLAGE: an old mill of marble with a red roof. Its sails are an own part (mill_sails), axis at x 41, z 122", budget=12000)
def windmill(k):
    k.lathe([(42, 0), (42, 5), (37, 8), (35, 12), (24, 118), (0, 118)], "marble", 32); [k.ring((0, 0, z), r, 1.3, "gold", 40, 6) for z, r in ((7, 38.6), (117, 25))]
    k.lathe([(28, 0), (29, 2), (22, 18), (13, 32), (3, 41), (0, 41)], "wine", 32, at=(0, 0, 118)); k.ring((0, 0, 120), 28.6, 1.5, "gold", 40, 6); k.lathe([(3.6, 0), (4.6, 3), (1.4, 6), (1, 15), (0, 15)], "gold", 14, at=(0, 0, 157)); k.plate([(0, 0), (14, 3), (9, 6), (14, 9), (0, 12)], 1, "sun", at=(0, .5, 162), turn=(90, 0, 0))
    k.lathe([(33, 0), (45, 2), (45, 5), (0, 5)], "oak", 32, at=(0, 0, 44))        # the walk around the mill
    for i in range(16): a = 22.5 * i; k.box((43 * C(a), 43 * S(a), 56), (2, 2, 15), "wood", .4, turn=(0, 0, a)); k.tube([(33 * C(a), 33 * S(a), 32), (42 * C(a), 42 * S(a), 45)], 1.2, "wood", 6)
    k.ring((0, 0, 63.6), 43, 1.2, "gold", 48, 6)
    def hole(z, w, h, mat, a): r = 35.4 - 11 * (z - 12) / 106; o = [(-w, 0), (w, 0), (w, h * .66), (w * .7, h * .88), (0, h), (-w * .7, h * .88), (-w, h * .66)]; P = k.group(lambda: (k.plate(o, 3, mat, turn=(90, 0, 90)), k.tube([(3, y, q) for y, q in o], 1.1, "gold", 6, True))); [p.turn(0, -6, 0).move(r - 1.4, 0, z).turn(0, 0, a) for p in P]
    hole(9.4, 9, 27, "wood", 0); [hole(z, 4.6, 13, "glow:warm", a) for z, a in ((24, 70), (24, -70), (70, 0), (76, 100), (76, -100), (72, 180))]
    k.lathe([(7, 0), (7, 12), (4.4, 15), (4.4, 21), (0, 21)], "wood", 16, at=(18, 0, 122), turn=(0, 90, 0)); k.ring((30, 0, 122), 7, 1, "gold", 24, 6, turn=(0, 90, 0))
@model("mill_sails", "part", note="sails of the windmill, turn around x", budget=9000)
def mill_sails(k):
    k.lathe([(6, 0), (8, 2), (8, 6), (4, 10), (0, 12)], "gold", 24, at=(-4, 0, 0), turn=(0, 90, 0)); k.ball((8, 0, 0), 2.6, "gem:red", 12, 8)
    def sail():
        k.box((1, 0, 46), (3, 3.6, 84), "wood", .6)
        k.loft([[(2 - 1.2 * s, 2 + 22 * u, z) for u, s in ((0, 0), (.35, 1), (.7, 1.4), (1, .6))] + [(1 - 1.2 * s, 2 + 22 * u, z) for u, s in ((1, .6), (.7, 1.4), (.35, 1), (0, 0))] for z in (24, 45, 66, 86)], "cream")        # the cloth, a little full of wind
        for z in (23, 34, 45, 56, 67, 78, 87): k.box((2.8, 13, z), (1.4, 25, 1.4), "oak", .2)
        k.box((2.8, 25.4, 55), (2.2, 1.6, 67), "oak", .2); k.plate([(0, 0), (10, 0), (10, 11), (0, 11)], .7, "wine", at=(3.7, 8, 73), turn=(90, 0, 90)); k.ball((1, 0, 89), 2.6, "gold", 12, 8)
    P = k.group(sail)
    for a in (90, 180, 270):
        for p in P: q = p.copy(); q.turn(a, 0, 0); k.parts.append(q)

@model("bull", "arenas", note="THE MAZE: the head of the minotaur in marble, golden horns, a ring in its nose. Looks to +x", budget=16000)
def bull(k):
    k.lathe([(40, 0), (40, 6), (34, 10), (28, 15), (27, 26), (33, 32), (36, 34), (36, 38), (0, 38)], "marble", 40); [k.ring((0, 0, z), r, 1.3, "gold", 40, 6) for z, r in ((8, 37), (15, 28.4), (36, 36.2))]
    for i in range(10):        # the way of a labyrinth around the foot
        P = k.group(lambda: k.tube([(28.6, y, z) for y, z in ((-7.6, 18), (-7.6, 24.6), (5, 24.6), (5, 19.6), (-2.6, 19.6), (-2.6, 22))], .8, "gold", 5)); [p.turn(0, 0, 36 * i) for p in P]
    def skin(rows, mat, n=24):        # rings along the head: middle (x, z), half width, half height, its lean
        k.loft([[(x + math.sin(math.radians(l)) * h * S(a), w * math.copysign(abs(C(a)) ** .85, C(a)), z + math.cos(math.radians(l)) * h * S(a)) for a in [360 * i / n for i in range(n)]] for x, z, w, h, l in rows], mat)
    skin([(-4, 37, 31, 29, 88), (-7, 50, 28, 28, 80), (-9, 64, 26, 28, 72), (-9, 80, 25, 28, 60), (-6, 94, 22, 25, 48), (-1, 102, 14, 16, 45)], "marble")        # neck
    skin([(-20, 103, 12, 13, 0), (-13, 103, 23, 21, 4), (0, 101, 27, 24, 8), (12, 96, 25, 22, 12), (24, 87, 19, 18.5, 16), (35, 79, 15.6, 15.6, 18), (45, 72, 16.4, 14.6, 18), (53, 67, 16, 12.6, 18), (58, 64, 10, 7.6, 18)], "marble")        # head and muzzle
    for i, (x, z, q) in enumerate([(-13, 122, 11), (-4, 125.4, 12), (5, 123, 11), (13, 116.6, 9)]): [k.scroll((x, s * (3.6 + 3.4 * (i % 2)), z - 6), q, "gold", turn=(0, 0, 90 * s + 40 * (i % 2)), side=s, n=14, r=.15) for s in (-1, 1)]        # locks
    for s in (-1, 1):
        k.tube(curve([(-2, s * 18, 113), (-3, s * 39, 119), (3, s * 57, 126), (12, s * 62, 144), (15, s * 52, 164)], 24), [8.6 * (1 - i / 24) ** .75 + .5 for i in range(25)], "gold", 14); k.ring((-2.6, s * 28, 115.9), 8, 1.7, "marble", 24, 6, turn=(70 * s, 0, 0))
        k.loft([[(-7, s * 22, 103)], [(-12, s * 32, 107), (-3, s * 32, 101), (-11, s * 32, 95)], [(-13, s * 43, 104), (-4, s * 43, 97), (-12, s * 43, 91)], [(-8, s * 56, 92)]], "marble")
        k.ball((20, s * 18.8, 96), 4.8, "gem:ember", 16, 10, size=(1.1, .8, .9)); k.tube(curve([(10, s * 24.6, 102), (19, s * 21.6, 104.4), (30, s * 15, 97)], 8), [1.6, 2.2, 2.6, 2.8, 2.7, 2.4, 2, 1.6, 1.1], "marble", 8)
        k.ball((57, s * 7, 69.4), 3.2, "ink", 12, 8, size=(1, 1.1, .8)); k.tube(curve([(40, s * 16.3, 69), (48, s * 16.6, 63.4), (56, s * 11, 59.6), (59.4, 0, 58.6)], 8), .8, "ink", 6)
    k.ring((61.5, 0, 57), 8, 1.6, "gold", 28, 8, turn=(0, 74, 0)); k.lathe([(0, 0), (4, 3), (4, 7), (0, 10)], "gem:sun", 6, at=(20, 0, 107), turn=(0, 58, 0)); k.ring((-9, 0, 66), 30.4, 2.6, "gold", 48, 8, turn=(0, 14, 0))

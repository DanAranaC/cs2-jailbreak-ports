"""Things that every game can use."""
from kit import *

@model("telescope", note="look at the islands")
def telescope(k):
    k.lathe([(17, 0), (17, 2.5), (14, 4), (6, 6), (4.2, 10), (3.6, 34), (5.4, 37), (5.4, 39), (3, 41)], "marble", 20); k.ring((0, 0, 4), 14.6, 1, "gold", 20, 5); k.ring((0, 0, 11), 4.3, .9, "gold", 14, 5); k.ring((0, 0, 35.5), 4.6, 1, "gold", 14, 5)
    for s in (-1, 1): k.box((0, s * 5.2, 47), (4.5, 1.4, 15), "gold", .6); k.cyl((0, s * 5.6, 52), 2.2, 2 * s if s > 0 else 2, "gold", 12, .4, turn=(-90 * s, 0, 0))
    k.box((0, 0, 40.4), (5.6, 10.6, 2.4), "gold", .6)
    def tube():          # along +x, the big lens in front
        q = dict(turn=(0, 90, 0)); k.lathe([(2.4, -26), (2.4, -20), (3.4, -19.5), (3.4, 2), (4.4, 2.5), (4.4, 25), (5.4, 26), (5.4, 31), (4.6, 31), (4.6, 29.5)], "night", 18, **q)
        for x, r in ((-19.6, 3.6), (2, 4.6), (25.6, 5.4)): k.lathe([(r - 1, x - 1.2), (r + .4, x - 1), (r + .4, x + 1), (r - 1, x + 1.2)], "gold", 18, **q)
        k.lathe([(1.8, -28.5), (3.2, -28), (3.2, -25.6), (2, -25)], "gold", 16, **q); k.lathe([(0, 29), (4.5, 29.2), (3.6, 30.2), (0, 30.8)], "glow:ice", 16, **q)
        k.tube([(-14, 0, 5.4), (6, 0, 6.6)], .9, "gold", 8); [k.cyl((x, 0, 3), .5, 3, "gold", 6) for x in (-10, 3)]
    for p in k.group(tube): p.turn(0, -14, 0).move(0, 0, 53)
    k.hull_cyl((0, 0, 0), 16, 5); k.hull_cyl((0, 0, 5), 5, 36); k.hull_box((3, 0, 54), (56, 11, 11), (0, -14, 0))

@model("lantern", note="light beside paths and doors")
def lantern(k):
    k.lathe([(12, 0), (12, 2), (9, 4), (5, 6), (3, 10), (2.4, 58), (3.6, 60), (3.6, 62), (2, 64)], "marble", 14); [k.ring((0, 0, z), r, .8, "gold", 14, 5) for z, r in ((4, 9.4), (10, 3.2), (59, 3.6))]
    k.tube(curve([(0, 0, 63), (0, 0, 75), (3, 0, 83), (10, 0, 87), (17, 0, 85), (19, 0, 80)], 10), [1.5 - .06 * i for i in range(11)], "gold", 8); k.tube(curve([(0, 0, 74), (-5, 0, 79), (-8, 0, 75), (-5.5, 0, 71.5), (-3.6, 0, 74)], 10), [1.1 - .06 * i for i in range(11)], "gold", 6); k.ball((-3.6, 0, 74), .9, "gold", 6, 4); k.ring((19, 0, 78.6), 1.6, .45, "gold", 10, 5, turn=(90, 0, 0))
    k.lathe([(0, 77.5), (2, 76.5), (3, 74), (8, 71), (8, 70), (0, 69.8)][::-1], "gold", 6, at=(19, 0, 0)); k.lathe([(4.2, 55), (6, 56), (6.6, 70), (5, 70.4)], "glow:warm", 6, at=(19, 0, 0)); k.lathe([(0, 50.5), (2, 52), (7.6, 54.5), (7.6, 56), (5, 56.4)], "gold", 6, at=(19, 0, 0))
    for a in range(0, 360, 60): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); k.tube([(19 + 6.4 * c, 6.4 * s, 55), (19 + 7.1 * c, 7.1 * s, 70.5)], .55, "gold", 5)
    k.hull_cyl((0, 0, 0), 11, 4); k.hull_cyl((0, 0, 4), 4, 70)

@model("sheep", note="a small joke, sleeps on clouds and lawns", budget=4400)
def sheep(k):
    k.cloud((0, 0, 0), [(-9, 0, 15, 10), (1, -4, 16, 9.5), (1, 5, 15.5, 9.5), (9, 0, 16.5, 9), (-14, 3, 17, 6), (-4, 0, 21, 8.5), (6, 1, 22, 7)], "cloud", .13, 800)
    k.pillow((21, 0, 19), (12, 9.5, 10), "peach", turn=(0, 18, 0), n=12, rows=6, square=.8); k.cloud((0, 0, 0), [(17, 0, 25, 4.5), (19, 3, 25, 3.4), (19, -3, 25, 3.4)], "cloud", .2, 140)
    for s in (-1, 1):
        k.pillow((17, s * 7, 20), (5, 7, 2.4), "peach", turn=(s * 30, 0, s * 15), n=10, rows=5, square=.8); k.tube([(24.6, s * 1.6, 21.6), (25.6, s * 2.9, 20.8), (24.6, s * 4.3, 21.4)], .4, "ink", 5)
        for x in (-8, 9): k.cyl((x, s * 5, .8), 2.1, 8.2, "peach", 10, .5, r2=2.6); k.cyl((x + .4, s * 5, 0), 2.5, 2.2, "ink", 10, .5)
        k.wing((-3, s * 9, 21), 17, "cream", s, turn=(s * 24, 0, 78 * s), count=6)
    k.pillow((27, 0, 18.4), (1.6, 2.6, 1.5), "rose", n=8, rows=5, square=.8); k.ring((18, 0, 35), 5, .7, "glow:warm", 20, 6, turn=(0, 14, 0)); k.hull_box((3, 0, 15), (44, 20, 26))

@model("harp", note="plays when you walk past, later", budget=3600)
def harp(k):
    """the pillar in front, the sound box leans back, the neck joins both. The strings start and end exactly on the two curves"""
    k.box((-2, 0, 3), (44, 18, 6), "marble", 1.4); k.box((-2, 0, 6.5), (39, 13, 1.4), "gold", .5); X = 15
    k.lathe([(4.8, 7), (4.8, 9.4), (3, 11.5), (2.6, 58), (3.4, 60), (4.6, 64), (4.6, 66), (2.8, 68), (2.2, 70), (0, 71.5)], "marble", 14, at=(X, 0, 0)); [k.ring((X, 0, z), r, .7, "gold", 14, 5) for z, r in ((11, 3.5), (59, 3.1), (65, 4.7))]
    box = curve([(9, 0, 8), (2, 0, 18), (-8, 0, 36), (-17, 0, 57)], 9); neck = curve([(-17, 0, 58), (-12, 0, 60.5), (-5, 0, 56.5), (3, 0, 57), (9, 0, 62), (X, 0, 64)], 14)
    k.tube(box, [5.2 - 2.6 * i / 9 for i in range(10)], "wine", 10); k.tube([p + Vector((2.6 - .9 * i / 9, 0, 2.6 - 1.3 * i / 9)) for i, p in enumerate(box)], [2.7 - 1.4 * i / 9 for i in range(10)], "gold", 6)
    k.tube(neck, [2.9 - .5 * i / 14 for i in range(15)], "gold", 8); k.ball((-17, 0, 58), 3.9, "gold", 14, 8); [k.lathe([(2.6, 0), (2.2, .8), (0, 1.2)], "marble", 12, at=(-17, s * 3.3, 58), turn=(-90 * s, 0, 0)) for s in (-1, 1)]
    def height(line, x): a, b = next((a, b) for a, b in zip(line, line[1:]) if min(a.x, b.x) <= x <= max(a.x, b.x)); return a.z + (b.z - a.z) * (x - a.x) / (b.x - a.x)
    for i in range(10): x = 7.5 - 2.15 * i; lo, hi = height(box, x), height(neck, x); k.cyl((x, 0, lo), .24, hi - lo, "glow:warm", 4); k.cyl((x, -3, hi), .45, 6, "marble", 6, turn=(-90, 0, 0))
    k.wing((X + 2.4, 0, 40), 21, "cream", 1, turn=(0, 0, -90), count=7); k.hull_box((-2, 0, 3.6), (44, 18, 7.2)); k.hull_box((0, 0, 36), (34, 7, 58))

@model("feather", note="hero feather: signs, prizes, quill, floating decoration")
def feather(k): k.feather((0, 0, 0), 40, 12, "cloud", "gold", fine=2, bend=.16, sweep=.2)
@model("wings", note="a pair of open wings: over doors, on statues, on portals", budget=4500)
def wings(k): [k.wing((0, s * 3, 0), 44, "cloud", s, count=10) for s in (-1, 1)]

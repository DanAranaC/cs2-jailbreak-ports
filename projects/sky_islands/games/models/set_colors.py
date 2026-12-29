"""Colors: light that falls apart into colors, and what a painter needs."""
from kit import *
from set_show import pedestal
C, S = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))
RAINBOW = ["gem:red", "gem:orange", "gem:sun", "gem:spring", "gem:aqua", "gem:sky", "gem:violet", "gem:pink"]

@model("prism", "colors", note="showpiece: a tall crystal over a lotus of gold. Two rings of colored crystals turn around it (prism_a, prism_b), middle at z 150", budget=16000, sharp=24)
def prism(k):
    pedestal(k, 40, 24)
    for row, (n, r, l, w, a, m) in enumerate(((12, 24, 44, 17, 66, "gold"), (12, 18, 40, 15, 44, "marble"), (8, 10, 34, 12, 24, "gold"))):
        for i in range(n):
            b = 360 / n * (i + .5 * (row % 2)); t = math.radians(a); rows = []
            for j in range(8): u = j / 7; q = r * .5 + l * u * math.sin(t) * (1 - .25 * u); z = 24 + 2 * row + l * u * math.cos(t) * (.5 + .9 * u); h = w / 2 * math.sin(math.pi * min(.985, .16 + .84 * u)) ** .7; rows.append([(q * C(b) - s * h * S(b) - d * C(b) * 2, q * S(b) + s * h * C(b) - d * S(b) * 2, z + abs(s) * h * .3 + d * -.6) for s, d in ((-1, 0), (0, 0), (1, 0), (0, 1))])
            k.loft(rows, m)
    body = [(0, 62), (15, 92), (21, 150), (17, 206), (0, 246)]; k.lathe(body, "gem:ice", 8, at=(0, 0, 0))
    for i in range(8): a = 45 * i; k.tube([(q * C(a), q * S(a), z) for q, z in ((.6, 61), (15.4, 92), (21.5, 150), (17.4, 206), (.6, 247))], .55, "gold", 5)
    for z, r in ((92, 16.4), (206, 18.4)): k.ring((0, 0, z), r, 1.3, "gold", 8, 6)
    k.crystal((0, 0, 40), 5, 24, "glow:warm", n=8)
    for i in range(8): a = 45 * i + 22.5; k.crystal((13 * C(a), 13 * S(a), 34), 4, 30 + 8 * (i % 2), RAINBOW[i], turn=(0, 24, a))
    k.hull_cyl((0, 0, 0), 50, 24, 12); k.hull_cyl((0, 0, 24), 24, 220, 8)
def orbit(k, r, n, big, tilt):
    k.ring((0, 0, 0), r, 1.6, "gold", 72, 8); k.ring((0, 0, 0), r - 5, .7, "gold", 72, 6)
    for i in range(n):
        a = 360 * i / n; c = RAINBOW[i * len(RAINBOW) // n]; k.group(lambda: (k.lathe([(0, -big * 1.7), (big * .52, -big * .5), (big * .52, big * .5), (0, big * 1.7)], c, 6), k.ring((0, 0, 0), big * .56, big * .09, "gold", 6, 6)))
        for p in k.parts[-2:]: p.turn(0, tilt, 0).move(r, 0, 0).turn(0, 0, a)
        k.tube([((r - 5) * C(a + 180 / n), (r - 5) * S(a + 180 / n), 0), (r * C(a + 180 / n), r * S(a + 180 / n), 0)], .8, "gold", 5)
@model("prism_a", "part", note="outer ring of the prism, turns around z", budget=8000, sharp=24)
def prism_a(k): orbit(k, 78, 16, 11, 0)
@model("prism_b", "part", note="inner ring of the prism, leaned, turns the other way", budget=8000, sharp=24)
def prism_b(k): orbit(k, 50, 8, 9, 20)

@model("paint_pots", "colors", note="open pots, the paint runs over the edge", budget=11000)
def paint_pots(k):
    R = k.R
    for i, (x, y, r, h, c) in enumerate(((0, 0, 14, 26, "red"), (27, 9, 11, 18, "sun"), (8, 29, 12, 21, "blue"), (-25, 14, 10, 16, "leaf"), (24, -18, 10, 15, "violet"))):
        k.lathe([(r * .82, 0), (r * .95, h * .1), (r * 1.06, h * .45), (r, h * .82), (r * 1.08, h * .92), (r * 1.08, h), (r * .9, h), (r * .88, h * .84), (0, h * .84)], "marble" if i % 2 == 0 else "cream", 28, at=(x, y, 0)); k.ring((x, y, h * .9), r * 1.09, r * .06, "gold", 28, 6); k.ring((x, y, h * .12), r * .97, r * .06, "gold", 28, 6); k.cyl((x, y, h * .82), r * .93, h * .11, "gem:" + c, 28)
        for j in range(4): a = 95 * j + R.uniform(0, 50); l = h * R.uniform(.25, .6); k.tube(curve([(x + r * .8 * C(a), y + r * .8 * S(a), h * .94), (x + r * 1.04 * C(a), y + r * 1.04 * S(a), h * 1.02), (x + r * 1.14 * C(a), y + r * 1.14 * S(a), h * .9), (x + r * 1.13 * C(a), y + r * 1.13 * S(a), h * .95 - l)], 9), [r * v for v in (.13, .14, .14, .13, .11, .1, .1, .12, .15, .13)], "gem:" + c, 8)
    for x, y, tx, ty, c in ((2, -3, 16, 10, "red"), (7, 31, -14, -12, "blue")): [p.turn(tx, ty, 0).move(x, y, 14) for p in k.group(lambda: (k.tube([(0, 0, 0), (0, 0, 30), (0, 0, 46)], [1.3, 1.7, .8], "wood", 8), k.lathe([(1.8, 44), (2.4, 46), (2.2, 52), (1.7, 53)], "gold", 12), k.lathe([(1.9, 53), (3, 57), (2.3, 62), (0, 68)], c, 12)))]
    k.hull_cyl((0, 0, 0), 15, 27); k.hull_cyl((27, 9, 0), 12, 18); k.hull_cyl((8, 29, 0), 13, 21); k.hull_cyl((-25, 14, 0), 11, 16); k.hull_cyl((24, -18, 0), 11, 15)

@model("easel", "colors", note="a painter's stand with a picture of the islands", budget=9000)
def easel(k):
    for s in (-1, 1): k.tube([(12, s * 26, 0), (-3, s * 7, 96)], [2, 1.6], "wood", 8); k.ball((12, s * 26, 1.4), 2.4, "gold", 10, 6)
    k.tube([(-34, 0, 0), (-5, 0, 92)], [2, 1.6], "wood", 8); k.ball((-34, 0, 1.4), 2.4, "gold", 10, 6); k.lathe([(3, 0), (4, 3), (2.4, 6), (0, 13)], "gold", 14, at=(-3.6, 0, 94))
    def picture():
        k.box((0, 0, 0), (2, 62, 46), "sky"); [k.tube([(0, -32, z), (0, 32, z)], 2.2, "gold", 8) for z in (-24, 24)]; [k.tube([(0, y, -24), (0, y, 24)], 2.2, "gold", 8) for y in (-32, 32)]
        for y in (-1, 1): [(k.ball((.4, y * 32, z * 24), 3.6, "gold", 14, 8), k.ball((3.2, y * 32, z * 24), 1.5, "gem:red", 10, 6)) for z in (-1, 1)]
        k.ball((1, 15, 12), 5.4, "sun", 20, 8, size=(.16, 1, 1)); [k.box((1.2, 15 + 8 * C(a), 12 + 8 * S(a)), (.7, 3.2, .8), "sun", turn=(a, 0, 0)) for a in range(0, 360, 45)]
        for y, z, w, x in ((-9, -4, 15, 1.0), (15, -12, 9, 1.2)): k.loft([[(x + d, y + w * u, z + w * v) for u, v in ((-1, .1), (-.7, .25), (0, .32), (.7, .25), (1, .1), (.35, -.5), (0, -1), (-.4, -.55))] for d in (0, .8)], "bark"); k.loft([[(x + .5 + d, y + w * u, z + w * v) for u, v in ((-1.06, .08), (-.6, .36), (0, .44), (.6, .36), (1.06, .08), (0, .16))] for d in (0, .7)], "leaf")
        k.loft([[(1.5 + d, -9 + u, -1 + v) for u, v in ((-3, 2), (-3, 13), (0, 18), (3, 13), (3, 2))] for d in (0, .8)], "cream"); [k.ball((1, y, z), r, "snow", 14, 6, size=(.2, 1.3, .7)) for y, z, r in ((-21, 14, 5), (-15, 15.6, 4.4), (24, -3, 4), (-24, -15, 5))]
    for p in k.group(picture): p.turn(0, -8.8, 0).move(7.4, 0, 62)
    k.box((9.6, 0, 35), (8, 60, 2.4), "wood", bevel=.6, turn=(0, -8.8, 0)); k.ball((13, 20, 36.4), 1.6, "gem:sun", 10, 6)
    k.hull([(16, s * 28, 0) for s in (-1, 1)] + [(-36, 0, 0), (-6, 0, 108)] + [(12, s * 35, 38) for s in (-1, 1)] + [(2, s * 35, 90) for s in (-1, 1)])

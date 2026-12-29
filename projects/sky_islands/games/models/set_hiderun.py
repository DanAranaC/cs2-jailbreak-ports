"""Hide and run: a theatre of the gods. Masks that watch, light on long stems. No wings: the angel has them."""
from kit import *
C, S = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))

def mask(k, laugh=True, face="marble", gem="gem:sun"):
    """a theatre mask that looks to +x, about 40 high, middle at 0"""
    def pt(u, v):        # u = across -1..1, v = -1..1 up. A shell like the front of a head
        w = 15.5 * (1 - .16 * max(0, -v) ** 2 * 2.2 - .05 * v) * math.sqrt(max(0, 1 - abs(v) ** 4 * .75)); x = 11 * math.sqrt(max(0, 1 - .93 * u * u)) * (1 - .32 * v * v); return Vector((x, w * u, 20 * v))
    U = [i / 8 - 1 for i in range(17)]; V = [-1, -.94, -.8, -.6, -.4, -.2, 0, .2, .4, .6, .8, .94, 1]; k.loft([[pt(u, v) for u in U] + [pt(u * .93, v * .95) * .86 + Vector((-3, 0, 0)) for u in U[::-1]] for v in V], face)
    on = lambda u, v, d=.6: pt(u, v) + Vector((d, 0, 0)); m = 1 if laugh else -1
    for s in (-1, 1):
        e = [(.24, .12), (.42, .27 if laugh else .2), (.68, .12)]; k.loft([[on(s * (.24 + .46 * i / 8), .15 + m * .1 * math.sin(math.pi * i / 8) + q * .065 * math.sin(math.pi * min(.96, max(.04, i / 8))) , d) for q, d in ((-1, .2), (1, .2), (1, 1.1), (-1, 1.1))] for i in range(9)], "ink")
        k.tube(curve([on(s * .14, .42 if laugh else .52), on(s * .42, .56 if laugh else .48), on(s * .8, .4 if laugh else .3)], 9), [.8, 1.1, 1.4, 1.5, 1.4, 1.2, 1.0, .8, .6, .4], "gold", 8); k.scroll(tuple(on(s * .62, -.16, .3)), 5.6, "gold", side=s, n=16)
        k.tube(curve([Vector((2, s * 15, 4)), Vector((-2, s * 21, 0)), Vector((0, s * 22, -14)), Vector((3, s * 19, -30)), Vector((-1, s * 23, -42))], 16), [1.1 + 1.6 * math.sin(math.pi * i / 16) for i in range(17)], "wine", 8)
    k.loft([[on(0, .3, -.6), on(-.08, .28, -.6), on(.08, .28, -.6)], [on(0, .0, 2.6), on(-.1, .0, 0), on(.1, .0, 0)], [on(0, -.18, 5), on(-.19, -.2, 0), on(.19, -.2, 0)], [on(0, -.25, .8), on(-.1, -.26, 0), on(.1, -.26, 0)]], face)
    k.loft([[on(-.56 + 1.12 * i / 12, -.5 - m * .16 * math.sin(math.pi * i / 12) + (.06 if laugh else -.02) + q * (.15 * math.sin(math.pi * min(.97, max(.03, i / 12)))), d) for q, d in ((-1, .2), (1, .2), (1, 1.2), (-1, 1.2))] for i in range(13)], "wine"); k.tube([on(-.6 + 1.2 * i / 12, -.5 - m * .16 * math.sin(math.pi * i / 12) + (.06 if laugh else -.02) + .17 * math.sin(math.pi * i / 12), .7) for i in range(13)], .8, "gold", 6)
    for i in range(9): a = 90 + 22 * (i - 4); y, z = 15.6 * C(a), 19.6 * S(a) - .6; k.crystal((1.4, y * .98, z), 2.1, 11 - abs(i - 4), gem if i % 2 == 0 else "gold", turn=(a - 90, 0, 0))
    k.ball(on(0, .66, .2), 2.4, gem, 14, 8, size=(.6, 1, 1.3))
def bust(k, laugh, face, gem):
    k.lathe([(17, 0), (17, 4), (13, 7), (9, 12), (8, 46), (12, 52), (15, 54), (15, 58), (0, 58)], "marble", 32); [k.ring((0, 0, z), r, .9, "gold", 32, 6) for z, r in ((5.4, 15), (12, 9.2), (50, 10.8), (56, 15.2))]; [k.ball((8.4 * C(a), 8.4 * S(a), 30), 2, gem, 12, 6) for a in range(0, 360, 60)]
    k.lathe([(5, 0), (3.4, 3), (2.6, 9), (0, 9)], "gold", 16, at=(-3, 0, 58)); [p.move(-3, 0, 88) for p in k.group(lambda: mask(k, laugh, face, gem))]; k.hull_cyl((0, 0, 0), 16, 58, 8); k.hull_box((0, 0, 88), (22, 36, 46))
@model("mask_laugh", "hiderun", note="the laughing mask on a column", budget=9000)
def mask_laugh(k): bust(k, True, "marble", "gem:sun")
@model("mask_cry", "hiderun", note="the crying mask on a column", budget=9000)
def mask_cry(k):
    bust(k, False, "gold", "gem:sky"); [k.lathe([(0, -2), (1.7, 0), (1.4, 1.6), (0, 6)], "gem:sky", 10, at=(8.6 - .9 * i, s * 7.4, 84 - 7 * i)) for s in (-1, 1) for i in range(2)]

@model("candle_tree", "hiderun", note="seven lights on a stem of gold, as high as two players", budget=11000)
def candle_tree(k):
    k.lathe([(18, 0), (18, 3), (13, 6), (7, 9), (4, 14), (3.4, 40), (6, 44), (6, 48), (3, 52), (2.6, 92), (6, 97), (4, 102), (0, 102)], "gold", 28); k.ring((0, 0, 4), 16.4, 1, "marble", 32, 6); k.ball((0, 0, 46), 6.6, "gem:violet", 18, 10); k.ring((0, 0, 46), 7, 1, "gold", 24, 6)
    for i in range(3): a = 120 * i; k.tube(curve([(10 * C(a), 10 * S(a), 5), (20 * C(a), 20 * S(a), 9), (28 * C(a), 28 * S(a), 3)], 8), [2.4, 2.5, 2.5, 2.4, 2.3, 2.2, 2.1, 2, 1.9], "gold", 8); k.ball((28 * C(a), 28 * S(a), 3), 3.2, "gold", 12, 8)
    def light(x, y, z, h): k.lathe([(2, 0), (6, 3), (7, 5), (4, 5), (0, 5)], "gold", 18, at=(x, y, z)); k.cyl((x, y, z + 4.6), 3, h, "cream", 14); k.lathe([(1.2, 0), (1.9, 2.6), (1, 6), (0, 9)], "glow:warm", 8, at=(x, y, z + 4.6 + h)); k.tube([(x + 2.6, y, z + 4 + h), (x + 3.1, y, z + 1 + h * .6)], [1, .9], "cream", 6)
    light(0, 0, 101, 16)
    for i in range(6):
        a = 60 * i; r, z, zz = (27, 60, 90) if i % 2 else (20, 74, 104); k.tube(curve([(2 * C(a), 2 * S(a), z), (r * .6 * C(a), r * .6 * S(a), z - 7), (r * C(a), r * S(a), z + 6), (r * C(a), r * S(a), zz - 2)], 14), [1.8 - .04 * j for j in range(15)], "gold", 8); k.scroll((r * .55 * C(a), r * .55 * S(a), z - 5), 8, "gold", turn=(0, 0, a + 90), n=14); light(r * C(a), r * S(a), zz - 4, 13); k.crystal((r * C(a), r * S(a), z - 8), 1.5, 8, "gem:lilac"); k.tube([(r * C(a), r * S(a), z + 6), (r * C(a), r * S(a), z - 1)], .4, "gold", 5)
    k.hull_cyl((0, 0, 0), 19, 10); k.hull_cyl((0, 0, 10), 8, 100, 8)

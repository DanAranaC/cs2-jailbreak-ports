"""The karts of the kart race: a gliding chariot of marble and gold with a crystal in front. Eight colors, the same shape. Front = +x, it floats, 0 = its lowest place."""
import math
from kit import *
C = lambda a: math.cos(math.radians(a)); S = lambda a: math.sin(math.radians(a))
def kart(color, gem):
    def f(k):
        shell = [(-36, 9, 7, 15), (-30, 15, 5, 20), (-14, 18, 3.5, 21), (6, 17, 3, 18), (22, 12, 3.5, 14), (36, 6, 5, 10.5), (44, 1.5, 6.5, 8.5)]        # x, half width, floor, top
        k.loft([[(x, w * C(a) * (1 if abs(C(a)) < .8 else .97), (z0 + z1) / 2 + (z1 - z0) / 2 * S(a)) for a in range(0, 360, 20)] for x, w, z0, z1 in shell], color)
        k.loft([[(x, w * C(a), z + 2.2 * S(a)) for a in range(0, 360, 30)] for x, w, z in ((-37, 12, 6), (-14, 21, 5), (10, 20, 5), (30, 11, 6), (47, 2, 7.4))], "gold")        # a golden keel all around
        k.ring((-15.6, 0, 20.4), 9.5, 1.3, "gold", 24, 6); k.tube([(-15.6 + 13 * C(a) * .5 - 5, 15 * S(a), 21 + 15 * max(0, -C(a))) for a in range(80, 281, 20)], [.5, .9, 1.2, 1.5, 1.7, 1.8, 1.7, 1.5, 1.2, .9, .5], "gold", 8)        # a ring, behind it an open bow: nothing hides the driver
        k.crystal((-14, 0, 20), 6.8, 27, gem); k.crystal((-14, 5, 19.5), 3.4, 15, gem, turn=(-20, 0, 0)); k.crystal((-14, -5, 19.5), 3.4, 15, gem, turn=(20, 0, 0)); k.crystal((-19, 0, 19.5), 2.8, 12, gem, turn=(0, -20, 0))        # the driver: a living crystal
        k.crystal((36, 0, 9.4), 3.4, 13, gem, turn=(0, 78, 0)); k.ring((35, 0, 8.4), 5.4, 1.1, "gold", 20, 6, turn=(0, 90, 0))
        for s in (-1, 1):
            k.lathe([(0, 0), (4.6, 0), (6.6, 3), (7, 12), (6, 24), (3.4, 32), (0, 35)], "marble", 18, at=(-40, s * 13, 9), turn=(0, 90, 0)); [k.ring((x, s * 13, 9), r, 1, "gold", 20, 6, turn=(0, 90, 0)) for x, r in ((-39.5, 5.4), (-28, 7.2), (-16, 6.2))]; k.cyl((-40.6, s * 13, 9), 3.8, 1.2, "glow:sky", 16, turn=(0, 90, 0))        # jets
            k.plate([(-34, 0), (-12, 0), (-22, 17), (-41, 23)], 1.6, color, bevel=.4, at=(0, s * 18, 10), turn=(s * 24, 0, 0)) if s > 0 else k.plate([(-34, 0), (-41, -23), (-22, -17), (-12, 0)], 1.6, color, bevel=.4, at=(0, s * 18, 10), turn=(s * 24, 0, 0)); k.tube([(-12, s * 18, 11), (-22, s * 33.6, 18.5), (-41, s * 39.6, 20.6)], [1.3, 1.1, .5], "gold", 8)        # fins
        k.hull_box((0, 0, 14), (80, 40, 20))
    return f
for i, (c, q) in enumerate((("red", "red"), ("blue", "sky"), ("leaf", "mint"), ("sun", "orange"), ("violet", "lilac"), ("night", "aqua"), ("snow", "rose"), ("teal", "sun"))): model(f"kart_{i}", "kart", note=f"kart of the race, {c}", budget=9000)(kart(c, "gem:" + q))

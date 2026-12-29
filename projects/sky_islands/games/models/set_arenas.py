"""Arenas: a place where people train."""
from kit import *

def sword(k, long=40, grip="wine", gem="ice", at=(0, 0, 0), turn=(0, 0, 0)):
    """stands on its tip, blade in the x - z plane: groove, bent guard with a gem, wrapped grip, heavy pommel"""
    def make():
        top = long - 13; ring = lambda w, z, d=.32: [(x * w, y, z) for x, y in ((-1, 0), (-.5, -.75), (-.24, -d), (.24, -d), (.5, -.75), (1, 0), (.5, .75), (.24, d), (-.24, d), (-.5, .75))]
        k.loft([[(0, 0, 0)], ring(1.7, 4.5, .7), ring(2.2, 8), ring(2.7, top - 3), ring(2.4, top)], "snow")                       # narrow groove from the guard almost to the tip
        k.tube(curve([(-7, 0, top - 1.8), (-4, 0, top + .5), (0, 0, top + .9), (4, 0, top + .5), (7, 0, top - 1.8)], 8), [.7, .9, 1.05, 1.2, 1.3, 1.2, 1.05, .9, .7], "gold", 6)
        for s in (-1, 1): k.ball((s * 7, 0, top - 2), 1.25, "gold", 8, 5); k.ball((0, s * 1.3, top + .8), 1, gem, 8, 4, size=(1, .6, 1))
        k.lathe([(1.5, 0), (1.5, 2.6), (1.1, 3.2)], "gold", 8, at=(0, 0, top - .8)); k.lathe([(1, 0), (1.25, 3.4), (.95, 7)], grip, 8, at=(0, 0, top + 2)); [k.ring((0, 0, top + 3.4 + 1.5 * i), 1.15, .28, "gold", 8, 4, turn=(14, 0, 0)) for i in range(4)]
        k.lathe([(.9, 0), (1.3, .5), (2, 1.6), (2, 2.4), (1.2, 3.4), (0, 3.7)], "gold", 8, at=(0, 0, long - 3.8))
    P = k.group(make); [p.turn(*turn).move(*at) for p in P]; return P
def shield(k, r=11, color="wine", at=(0, 0, 0), turn=(0, 0, 0)):
    """round shield, looks to +x"""
    def make(): k.lathe([(r, 0), (r, 1), (r * .8, 2.4), (r * .4, 3.4), (0, 3.7)], color, 20, turn=(0, 90, 0)); k.ring((.9, 0, 0), r, 1, "gold", 20, 5, turn=(0, 90, 0)); k.lathe([(r * .3, 2.8), (r * .28, 4.4), (0, 5.6)], "gold", 14, turn=(0, 90, 0)); k.plate(star(r * .78, r * .3, 6), .7, "gold", 0, at=(2.4, 0, 0), turn=(0, 90, 0))
    P = k.group(make); [p.turn(*turn).move(*at) for p in P]; return P

@model("weapon_rack", "arenas", note="at the walls of the waiting room", budget=5200)
def weapon_rack(k):
    for s in (-1, 1): k.box((0, s * 38, 2), (18, 5, 4), "bark", .8); k.box((-3, s * 38, 28), (4, 4, 50), "wood", .8, turn=(0, -6, 0)); k.ball((-5.8, s * 38, 55), 2.6, "gold", 12, 6)
    k.box((-2, 0, 13), (6, 78, 3), "wood", .7); k.box((-4.6, 0, 42), (4, 78, 3), "wood", .7)
    for i, (y, c, l) in enumerate(((-30, "wine", 42), (-15.5, "night", 47), (15.5, "night", 47), (30, "wine", 42))): sword(k, l, c, "ice" if c == "night" else "ember", (1.2, y, 14.6), (0, 0, 90)); k.box((-.6, y, 42), (6, 3, 1.6), "gold", .4)
    shield(k, 10.5, "night", (0, 0, 29)); k.hull_box((-1, 0, 27), (14, 82, 54))

# ---------------------------------------------------------------- second round: no wings, every piece has a shape of its own
_C, _S = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))
def flame(k, at, size, n=7):
    """fire made of crystal: long tongues in the middle, short ones outside"""
    for i in range(n * 2 + 1):
        a, t = 137.5 * i, i / (2 * n); h = size * (1 - .62 * t) * k.R.uniform(.85, 1.1); r = size * .26 * t ** .7
        k.lathe([(size * .05, 0), (size * .105, h * .28), (size * .06, h * .66), (0, h)], ("glow:warm", "gem:sun", "gem:orange", "gem:ember")[min(3, int(t * 4))], 6, at=(at[0] + r * _C(a), at[1] + r * _S(a), at[2]), turn=(0, 26 * t, a))
@model("champion_cup", "arenas", note="showpiece: a cup on a column of swords, a crystal flame in it", budget=30000, sharp=30)
def champion_cup(k):
    k.lathe([(44, 0), (44, 5), (38, 8), (36, 16), (39, 19), (39, 24), (30, 28), (0, 28)], "marble", 48); k.ring((0, 0, 7), 40, 1.2, "gold", 48, 6); k.ring((0, 0, 25.5), 36, 1.3, "gold", 48, 6)
    for i in range(12): a = 30 * i; k.ball((37 * _C(a), 37 * _S(a), 12.5), 2.8, "gem:red" if i % 2 else "gem:sky", 12, 8)
    k.fluted((0, 0, 28), 13, 74, grooves=16)
    for i in range(8):        # eight swords lean on the column, their points in the stone
        a = 45 * i; P = k.group(lambda: (k.loft([[(0, -3.4, z), (1.1, 0, z), (0, 3.4, z), (-1.1, 0, z)] for z in (12, 60)] + [[(0, 0, 0)]][::-1], "snow") if False else k.loft([[(0, 0, 0)], [(0, -3.4, 12), (1.1, 0, 12), (0, 3.4, 12), (-1.1, 0, 12)], [(0, -3.8, 60), (1.3, 0, 60), (0, 3.8, 60), (-1.3, 0, 60)]], "snow"),
            k.tube(curve([(0, -13, 64), (0, -7, 60.5), (0, 0, 60), (0, 7, 60.5), (0, 13, 64)], 8), 1.7, "gold", 8), k.ball((0, 13, 64.6), 2.4, "gold", 10, 6), k.ball((0, -13, 64.6), 2.4, "gold", 10, 6), k.ball((1.6, 0, 61), 2.4, "gem:red" if i % 2 else "gem:aqua", 12, 8), k.tube([(0, 0, 61), (0, 0, 78)], 1.6, "wine", 8), k.ball((0, 0, 80), 2.9, "gold", 12, 8)))
        [p.turn(0, 9 if False else -11, 0).move(29, 0, 27).turn(0, 0, a) for p in P]
    k.lathe([(15, 0), (20, 4), (20, 8), (11, 13), (7, 20), (10, 25), (6.5, 30), (9, 36), (22, 44), (34, 58), (39, 76), (41, 92), (45, 98), (45, 102), (40, 102), (37, 90), (34, 74), (28, 60), (0, 54)], "gold", 56, at=(0, 0, 102))
    for i in range(16): a = 22.5 * i; k.tube(curve([(23 * _C(a), 23 * _S(a), 145.6), (34.6 * _C(a), 34.6 * _S(a), 159.6), (39.8 * _C(a), 39.8 * _S(a), 177)], 6), [1.1, 1.8, 2, 1.9, 1.7, 1.3, .7], "gold", 6)
    k.ring((0, 0, 190), 41.6, 1.6, "marble", 56, 6)
    for i in range(24): a = 15 * i; k.crystal((43.2 * _C(a), 43.2 * _S(a), 197), 1.7, 6, "gem:red" if i % 2 else "gem:sun", turn=(0, 90, a))
    for s in (-1, 1):        # handles: two snakes of gold that roll up
        k.tube(curve([(0, s * 37, 186), (0, s * 58, 194), (0, s * 71, 180), (0, s * 64, 158), (0, s * 44, 146), (0, s * 28, 149)], 26), [2 + 1.7 * math.sin(math.pi * i / 26) for i in range(27)], "gold", 10); k.scroll((0, s * 66, 191), 17, "gold", side=s); k.ball((0, s * 71, 178), 4.4, "gem:sky", 14, 8)
    k.lathe([(12, 0), (17, 2), (14, 6), (0, 6)], "gold", 24, at=(0, 0, 156)); flame(k, (0, 0, 160), 84, 9)
    k.hull_cyl((0, 0, 0), 44, 28, 12); k.hull_cyl((0, 0, 28), 26, 74, 8); k.hull_cyl((0, 0, 102), 14, 40, 8, 40); k.hull_cyl((0, 0, 142), 44, 62, 12)

@model("brazier", "arenas", note="three lion feet, a crystal fire", budget=6500)
def brazier(k):
    k.lathe([(5, 0), (9, 5), (18, 11), (23, 19), (25, 22), (25, 25), (21, 25), (17, 17), (0, 14)], "gold", 32, at=(0, 0, 46)); k.ring((0, 0, 64.5), 23.4, .9, "marble", 32, 6); k.lathe([(0, 0), (12, 0), (16, 3), (9, 6), (0, 6)], "ink", 16, at=(0, 0, 60.4))
    for i in range(3):
        a = 120 * i; q = lambda r, z: (r * _C(a), r * _S(a), z); k.tube(curve([q(15, 56), q(21, 44), q(13, 26), q(12, 12), q(20, 3)], 14), [2.6 - .08 * j for j in range(15)], "gold", 8); k.ball(q(21, 3.4), 3.8, "gold", 12, 8, size=(1.2, 1, .85), turn=(0, 0, a)); k.ball(q(20.4, 45), 2.6, "gem:red", 12, 8)
        b = a + 60; [k.scroll((19 * _C(b) - s * 4 * _S(b), 19 * _S(b) + s * 4 * _C(b), 60), 6, "gold", turn=(0, 0, b), side=s, n=14) for s in (-1, 1)]
    k.ring((0, 0, 21), 11.6, 1.2, "gold", 28, 6); k.ball((0, 0, 21), 4, "gem:sun", 14, 8); [k.tube([(0, 0, 21), (11.6 * _C(60 * i), 11.6 * _S(60 * i), 21)], .7, "gold", 6) for i in range(6)]
    flame(k, (0, 0, 65), 46, 7); k.hull_cyl((0, 0, 0), 24, 46, 8, 20); k.hull_cyl((0, 0, 46), 16, 25, 8, 27)

@model("gong", "arenas", note="a golden sun in a marble gate, on the wall of the waiting room", budget=12000)
def gong(k):
    for s in (-1, 1):
        k.box((0, s * 47, 4), (30, 18, 8), "marble", bevel=1.5); k.fluted((0, s * 47, 8), 5.6, 104, grooves=12); k.lathe([(6, 0), (9, 3), (9, 6), (5, 9), (3, 14), (0, 18)], "gold", 20, at=(0, s * 47, 112)); k.ring((0, s * 47, 12), 6.4, 1.3, "gold", 24, 6); k.tube([(0, s * 22, 104.8), (0, s * 22, 88)], .6, "gold", 5); k.ball((0, s * 22, 105), 1.6, "gold", 8, 6)
        for q in (-1, 1): k.scroll((q * 9, s * 47, 9), 8, "gold", turn=(0, 0, 90), side=q, n=14)
    k.tube(curve([(0, -56, 104), (0, -40, 109), (0, 0, 111), (0, 40, 109), (0, 56, 104)], 16), 3.6, "gold", 10); k.crystal((0, 0, 113), 4, 15, "gem:sun")
    for p in k.group(lambda: (k.lathe([(0, -2.4), (31, -2.4), (35, -1), (36, 1.4), (33, 2.6), (30, 1.4), (17, 2.4), (15, 3.8), (9, 6), (0, 6.6)], "gold", 56), k.ring((0, 0, 2.6), 24, .7, "honey", 48, 6), [k.loft([[(17.6 * _C(a - 5), 17.6 * _S(a - 5), 2.1), (17.6 * _C(a + 5), 17.6 * _S(a + 5), 2.1), (29 * _C(a), 29 * _S(a), 1.2)], [(17.6 * _C(a - 5), 17.6 * _S(a - 5), 3.2), (17.6 * _C(a + 5), 17.6 * _S(a + 5), 3.2), (29 * _C(a), 29 * _S(a), 2.1)]], "sun") for a in range(0, 360, 20)], k.ball((0, 0, 6), 5, "gem:red", 18, 10, size=(1, 1, .5)))): p.turn(0, 90, 0).move(0, 0, 60)
    k.tube([(20, 34, 9), (13, 40, 46)], 1.3, "wood", 8); k.ball((12.6, 40.4, 50), 5.4, "wine", 16, 10); k.ring((12.8, 40.2, 47), 3.4, .8, "gold", 16, 6)
    k.hull_box((0, 0, 58), (18, 78, 90)); [k.hull_box((0, s * 47, 56), (28, 18, 112)) for s in (-1, 1)]

@model("armor", "arenas", note="a champion's armor of gold and night blue on a stand", budget=12000)
def armor(k):
    k.lathe([(17, 0), (17, 3), (14, 5), (12, 8), (3, 10), (0, 10)], "marble", 32); k.ring((0, 0, 4.4), 15, .8, "gold", 32, 6); k.tube([(0, 0, 9), (0, 0, 62)], 1.8, "gold", 10)
    oval = lambda z, rx, ry, dx=0: [(dx + rx * math.copysign(abs(_C(a)) ** .85, _C(a)), ry * math.copysign(abs(_S(a)) ** .85, _S(a)), z) for a in range(0, 360, 12)]
    k.loft([oval(36, 6.6, 9.6), oval(41, 7.6, 11, .3), oval(49, 9.4, 13.4, .8), oval(55, 8.6, 14.4, .4), oval(59, 5.8, 10.6), oval(61.5, 4.2, 5.4)], "night"); k.loft([oval(33.4, 8.6, 11.6), oval(37.2, 7.9, 10.8), oval(38.4, 7.4, 10.4)], "gold")
    for i in range(7): y = -9 + 3 * i; x = 8.6 * math.sqrt(max(.1, 1 - (y / 12.4) ** 2)); k.loft([[(x - .8, y - 1.25, 35), (x + .5, y, 35), (x - .8, y + 1.25, 35), (x - 1.8, y, 35)], [(x + 1.2, y - 1.3, 25), (x + 2.6, y, 24), (x + 1.2, y + 1.3, 25), (x + .2, y, 25)]], "wine" if i % 2 else "gold")
    k.ball((10, 0, 50), 2.8, "gem:sky", 16, 10, size=(.7, 1, 1)); k.ring((9.7, 0, 50), 3.4, .7, "gold", 20, 6, turn=(0, 86, 0))
    for s in (-1, 1): k.tube(curve([(9.7, s * 3.4, 50), (8.7, s * 7.6, 53), (5.6, s * 11, 57.4)], 8), .7, "gold", 6); k.tube(curve([(9.7, s * 2.6, 48), (8.4, s * 6.6, 43), (6.6, s * 8, 38.6)], 8), .7, "gold", 6); [k.ball((0, s * (13.6 + 2.6 * j), 58.6 - 3.4 * j), 7.2 - .9 * j, "gold" if j % 2 == 0 else "night", 18, 10, size=(1.05, .92, .74), turn=(s * -24, 0, 0)) for j in range(3)]; k.crystal((0, s * 16, 63), 1.8, 8, "gem:sky", turn=(-s * 28, 0, 0))
    k.lathe([(4.4, 0), (6.2, 2), (7, 7), (6.8, 12), (4.8, 16.6), (0, 18.6)], "gold", 28, at=(.4, 0, 62), squash=.88); k.loft([[(6.4, -4.4, 68.6), (7.6, 0, 68.2), (6.4, 4.4, 68.6), (5, 0, 68.6)], [(6.2, -4.6, 70.8), (7.5, 0, 70.4), (6.2, 4.6, 70.8), (5, 0, 70.8)]], "black"); k.box((7.2, 0, 65.6), (.9, .9, 6), "black")
    k.loft([[(9 * _C(a) * f - 1, w, 71 + 11 * _S(a) * f) for f, w in ((.72, -.9), (1.34 + .1 * (i % 2), 0), (.72, .9))] for i, a in enumerate(range(20, 201, 12))], "red")
    k.hull_cyl((0, 0, 0), 17, 10); k.hull_box((1, 0, 48), (20, 40, 30)); k.hull_cyl((0, 0, 62), 9, 22)

"""Hide and run, own test map: a lane of 1200 x 3000 over the open sky. Prisoners start in the north (+y), the angel and the balcony of the snipers are in the south.
Five zones of 600, each with its own moving cover, five of the seven kinds, a new order every round. Before the finish two big wings open and close. The script moves everything, here are only the shapes. Look: heaven.py.
    python build_hiderun.py [--script]      then build.sh hiderun"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, SOFT, P2
g = Game("hiderun"); R = random.Random(9); CLIP = "materials/tools/toolsplayerclip.vmat"; WHITE = M("white")
W, L, YARD, REST, WALL, SIDE = 600, 1500, 1820, -1800, 160, 780        # half width and half length of the lane, end of the start yard, end of the safe place, height of the side walls = floor of who watches, outer edge
BALCONY, BACK = 200, -2020        # height and end of the balcony
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k       # shapes for a moving thing instead of the world
def gold(lo, hi): g.b.link(g.cubes([(lo, hi)], GOLD))
def ball(x, y, z, rx, ry, rz, n=14, m=8): art.loft(g, (x, y, z + rz), [[(x + rx * math.sin(math.pi * k / m) * math.cos(2 * math.pi * j / n), y + ry * math.sin(math.pi * k / m) * math.sin(2 * math.pi * j / n), z + rz * math.cos(math.pi * k / m)) for j in range(n)] for k in range(1, m)], (x, y, z - rz), [SOFT] * m)
# ---------------------------------------------------------------- floor, side walls with the way on top, yard, safe place, balcony
for y0, y1 in ((L, YARD + 40), (BACK, -L)): g.block((-W, y0, -40), (W, y1, 0), PAVE)        # the lane between them is made of slabs that can fall
for s in (-1, 1):
    x0, x1 = sorted((s * W, s * SIDE)); g.block((x0, BACK, -70), (x1, YARD + 40, WALL), MARBLE); gold((x0 - 3, -L, -76), (x1 + 3, L, -66)); gold(*[(min(s * (W - 4), s * (W + 6)), REST + 4, WALL - .5), (max(s * (W - 4), s * (W + 6)), YARD, WALL + 3)]); gold((min(s * W, s * (W - 3)), -L, 40), (max(s * W, s * (W - 3)), L, 46))
    x0, x1 = sorted((s * (SIDE - 14), s * SIDE)); g.block((x0, BACK, WALL), (x1, YARD + 40, WALL + 36), MARBLE); gold((x0 - 3, BACK, WALL + 36), (x1 + 3, YARD + 40, WALL + 42)); g.block((x0, BACK, WALL + 42), (x1, YARD + 40, 640), CLIP)
    x0, x1 = sorted((s * (W + 6), s * (W + 14))); g.block((x0, BACK, WALL), (x1, YARD + 40, 640), CLIP)       # nobody drops in or climbs out, bullets and eyes go through
g.block((-W, YARD, 0), (W, YARD + 40, 330), MARBLE); gold((-W, YARD - 4, 330), (W, YARD + 44, 342)); g.block((-W, YARD, 342), (W, YARD + 40, 640), CLIP)
g.block((-W, BACK, 0), (W, REST, BALCONY), MARBLE); gold((-W, REST - 2, BALCONY - 8), (W, REST + 6, BALCONY + 2))
for x in range(-560, 561, 112): h.lathe(g, (x, REST - 12, BALCONY), [(7, 32), (4, 26), (7, 12), (5, 0)], GOLD, 10)
gold((-W, REST - 18, BALCONY + 32), (W, REST - 6, BALCONY + 37)); g.block((-W, REST - 16, BALCONY), (W, REST - 8, 640), CLIP); g.block((-W, BACK - 20, 0), (W, BACK, BALCONY + 60), MARBLE); g.block((-W, BACK - 20, BALCONY + 60), (W, BACK, 640), CLIP)
for y in (L + 7, -L - 7): gold((-W, y - 7, -.5), (W, y + 7, 1))
h.disc(g, (0, -1650), 140, -.5, 1.6, PLAZA, GOLD, 40, True)
for x in (-490, -330, 330, 490): h.torus(g, (x, REST + 5, 100), 60, 5, (0, 1, 0), SHINE, 32, 8)
g.brush("gate", [g.cube((-W + 1, L + 12, 0), (W - 1, L + 28, 132), MARBLE), g.cubes([((-W + 1, L + 10, z), (W - 1, L + 30, z + 6)) for z in (50, 126)], GOLD)], at=(0, 0, 0))
# ---------------------------------------------------------------- the lane: 5 zones, 4 slabs each. They fall one zone after the other
BLOCK = "materials/tools/toolsblockbullets_cs.vmat"; ZONE, ZONES = 2 * L / 5, 5; LIGHT, SPOT = M("hr_beam"), M("hr_spot")
def solid(name, lo, hi):
    for m in (CLIP, BLOCK): g.brush("solid_" + name, [g.cube(lo, hi, m)], at=(0, 0, 0))        # two entities with one name: CS2 warns when one func_brush has both. One stops people, one stops bullets. It must be blockbullets_cs: the plain one is like concrete, an AWP shoots through 24 units. It never shakes. What you see is a second entity
for z in range(ZONES):
    for j in range(4):
        x, y = (-W / 2, W / 2)[j % 2], L - ZONE * z - ZONE * (.25 + .5 * (j // 2)); w, d = W / 2, ZONE / 4; g.brush(f"floor_{z}_{j}", [g.cube((x - w, y - d, -40), (x + w, y + d, 0), PAVE), g.cubes([((x - w + 6, y - d + 6, -52), (x + w - 6, y + d - 6, -40.1))], GOLD)], at=(x, y, 0))
# every kind of zone once, the middle of the zone is (0, 0). The script puts them into the lane
def fan(s):
    """one wing, its root is (0, 0, 0). Closed it hangs to the side and down to the floor like a shield"""
    for count, long, front, wide in ((8, 176, 0, 52), (6, 118, 7, 40)):
        for i in range(count): a = math.radians(6 - 92 * i / (count - 1)); h.blade(g, (s * 6, front, 0), (s * math.cos(a), 0, math.sin(a)), (s * math.sin(a), 0, -math.cos(a)), long * (1 - .24 * i / (count - 1)), wide, 5, 7, n=6)
POSTS = [(-330, 150), (330, 150), (-330, -150), (330, -150)]; ROOT, WING = 128, [-126, -9, 126, 9, 128]
GEARS, RADIUS, ORBIT, HANDS, HAND = [(-300, 0), (300, 0)], 280, 178, 3, [-70, -12, 70, 12, 124]
COLS = [(-410, 185, 1), (410, 185, -1), (0, 185, 0), (-225, 0, -1), (225, 0, 1), (-410, -185, 1), (410, -185, -1), (0, -185, 0)]; THICK, HIGH = 38, 230        # x, y, to which side it falls (0 = it always stands)
for i in range(1):
    for j in range(4):
        post = own(lambda: h.lathe(g, (0, 0, 0), [(6, 176), (12, 170), (15, 156), (12, 142), (17, 134), (20, 118), (13, 108), (11, 30), (20, 22), (24, 0)], [IVORY, IVORY, IVORY, GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD], 14)); g.brush(f"post_{i}_{j}", post, solid=False, at=(0, 0, 0)); h.torus(g, (0, 0, 0), 19, 2.5, (0, .3, 1), SHINE, 28, 6, f"nimbus_{i}_{j}")
        solid(f"post_{i}_{j}", (-15, -15, 0), (15, 15, 176)); solid(f"wing_{i}_{j}", WING[:2] + [0], WING[2:])
        for k, s in enumerate((-1, 1)): g.brush(f"wing_{i}_{j}_{k}", own(lambda: fan(s)), solid=False, at=(0, 0, 0))
    for j in range(2):
        T_ = 24; gear = own(lambda: (h.poly(g, [P2(RADIUS, 7.5 * k) for k in range(48)], -6, 1.2, PAVE, GOLD, physics="none"), h.disc(g, (0, 0), 60, -5, 2.6, PLAZA, GOLD, 32, True, physics="none")))
        for r0, r1, z1 in ((RADIUS - 20, RADIUS, 2.4), (ORBIT - 60, ORBIT - 52, 2), (ORBIT + 52, ORBIT + 60, 2)): gear += own(lambda: h.arc(g, r0, r1, 0, 360, -4, z1, GOLD, GOLD, physics="none"))
        for k in range(T_): a = 360 / T_ * (k + .5 * j); gear += own(lambda: h.poly(g, [P2(RADIUS - 2, a - 3.4), P2(RADIUS + 18, a - 2), P2(RADIUS + 18, a + 2), P2(RADIUS - 2, a + 3.4)], -5, 2.4, GOLD, physics="none"))
        for k in range(8): gear += own(lambda: h.poly(g, [P2(62, 45 * k - 4), P2(ORBIT - 60, 45 * k - 2.4), P2(ORBIT - 60, 45 * k + 2.4), P2(62, 45 * k + 4)], -4, 2, GOLD, physics="none"))
        g.brush(f"gear_{i}_{j}", gear, solid=False, at=(0, 0, 0))
        for k in range(HANDS):
            n = f"hand_{i}_{j * HANDS + k}"; solid(n, HAND[:2] + [0], HAND[2:]); x0, y0, x1, y1, top = HAND
            m = [g.cubes([((x0 - 2, y0 - 2, 6), (x1 + 2, y1 + 2, top))], MARBLE), g.cubes([((x0 - 6, y0 - 6, 2), (x1 + 6, y1 + 6, 9)), ((x0 - 5, y0 - 5, top - 2), (x1 + 5, y1 + 5, top + 6)), *[((x - 4, y0 - 5, 8), (x + 4, y1 + 5, top)) for x in (x0 + 4, x1 - 4)]], GOLD)]; m += own(lambda: (h.torus(g, (0, 0, top + 40), 30, 4, (0, 1, 0), SHINE, 28, 6), h.torus(g, (0, 0, 66), 34, 4, (0, 1, 0), GOLD, 28, 8), h.lathe(g, (0, 0, 54), [(9, 24), (15, 12), (9, 0)], GOLD, 12)))
            for a in range(0, 360, 45): t = math.radians(a); m += own(lambda: h.blade(g, (34 * math.cos(t), 0, top + 40 + 34 * math.sin(t)), (math.cos(t), 0, math.sin(t)), (math.sin(t), 0, -math.cos(t)), 17, 9, 0, 4, GOLD, n=3))
            g.brush(n, m, solid=False, at=(0, 0, 0))
    for j in range(len(COLS)):
        n = f"col_{i}_{j}"; r0 = THICK; g.brush(n, own(lambda: h.lathe(g, (0, 0, 0), [(r0 + 9, HIGH), (r0 + 9, HIGH - 12), (r0 + 2, HIGH - 26), (r0 - 1, HIGH - 30), (r0, 150), (r0 + 2, 148), (r0 + 2, 140), (r0, 138), (r0, 30), (r0 + 4, 26), (r0 + 4, 16), (r0 + 9, 13), (r0 + 9, 0)], [GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD, MARBLE], 18)), solid=False, at=(0, 0, 0))
        solid(n, (-r0, -r0, 0), (r0, r0, HIGH)); solid("lie_" + n, (0, -r0, 0), (HIGH, r0, 2 * r0 + 2)); g.brush("shade_" + n, own(lambda: h.poly(g, [(r0, -r0), (HIGH, -r0), (HIGH, r0), (r0, r0)], .6, 2, WHITE, physics="none")), solid=False, on=False, at=(0, 0, 0))        # shade: where it will land
# sky river: boats with sails of feathers go to and fro on three streams of light
RIVERS, BOAT = [170, 0, -170], [-104, -13, 104, 13, 134]
def panel(R1, y0, y1, mat, side=None, n=40):        # a disc that stands upright and looks to the angel
    loops = [[(q * math.sin(2 * math.pi * k / n), y, q * math.cos(2 * math.pi * k / n)) for k in range(n)] for q, y in ((R1, y1), (R1, y0))]; return art.loft(g, (0, y1, 0), loops, (0, y0, 0), [mat, side or mat, mat])
for r, y in enumerate(RIVERS):
    g.brush(f"river_{r}", own(lambda: h.poly(g, [(-860, -52), (860, -52), (860, 52), (-860, 52)], .8, 2, M("hr_river"), physics="none", tx=((1, 0, 0, 0), (0, -1, 0, 52), 512, 104))), solid=False, at=(0, 0, 0))
    for k in range(2):
        n = f"boat_{r}_{k}"; solid(n, BOAT[:2] + [0], BOAT[2:]); m = [g.cubes([((-98, -4, 24), (98, 4, 122))], IVORY), g.cubes([((-101, -5, 120), (101, 5, 126)), ((-3, -6, 20), (3, 6, 150))], GOLD)]
        def ship():
            h.lathe(g, (0, 0, 0), [(118, 30), (120, 25), (104, 13), (66, 3)], [GOLD, MARBLE, MARBLE], 32, squash=(1, .15))
            for side in (-1, 1):
                for q in range(9): x = -88 + 22 * q; h.blade(g, (x * .9, side * 5, 22), (x / 420, 0, 1), (1, 0, 0), 116 - abs(q - 4) * 5, 34, 0, 5, n=6)
                h.torus(g, (side * 106, 0, 42), 14, 3.5, (0, 1, 0), GOLD, 20, 8)
            h.torus(g, (0, 0, 164), 17, 3, (0, 1, 0), SHINE, 28, 6)
        g.brush(n, m + own(ship), solid=False, at=(0, 0, 0))
# halos: big rings of light with a marble shield inside, they roll across the whole lane
RINGS, ROLL, RING = [210, 70, -70, -210], 104, [-66, -11, 66, 11, 190]
def roller():
    panel(ROLL - 14, -7, 7, MARBLE, GOLD); h.torus(g, (0, 0, 0), ROLL - 11, 11, (0, 1, 0), SHINE, 56, 10); h.torus(g, (0, 0, 0), 40, 8, (0, 1, 0), GOLD, 36, 8)
    for side in (-1, 1):
        for a in range(0, 360, 30): t = math.radians(a); h.blade(g, (46 * math.cos(t), side * 8, 46 * math.sin(t)), (math.cos(t), 0, math.sin(t)), (math.sin(t), 0, -math.cos(t)), 42, 17, 0, 3, GOLD, n=4)
for r in range(len(RINGS)): solid(f"ring_{r}", RING[:2] + [0], RING[2:]); g.brush(f"ring_{r}", own(roller), solid=False, at=(0, 0, 0))
# organ: groups of pipes come up and go down like a melody
ORGAN, PIPES, PIPE = [185, 0, -185], [-450, -270, -90, 90, 270, 450], [-76, -16, 76, 16, 150]
def pipes():
    for q, top in enumerate((150, 166, 182, 166, 150)):
        x = -60 + 30 * q; h.lathe(g, (x, 0, 0), [(10, top), (15, top - 3), (15, top - 12), (14, top - 14), (14.8, 60), (14.8, 44), (10, 34), (13, 18)], [SHINE, GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD], 14)
for r in range(3):
    for k in range(6): n = f"pipe_{r}_{k}"; solid(n, PIPE[:2] + [0], PIPE[2:]); g.brush(n, [g.cubes([((-77, -17, 0), (77, 17, 20))], MARBLE), g.cubes([((-79, -19, 18), (79, 19, 25)), ((-79, -19, 0), (79, 19, 5)), ((-74, -5, 25), (74, 5, 146))], GOLD)] + own(pipes), solid=False, at=(0, 0, 0))
# storm: marble stones with a golden tip, lightning strikes one after the other
RODS, ROD = [(-430, 190), (-145, 205), (145, 175), (430, 190), (-290, 0), (0, -10), (290, 0), (-430, -185), (-145, -170), (145, -200), (430, -185)], [-56, -14, 56, 14, 130]
def tip(): h.lathe(g, (0, 0, 136), [(1, 62), (5, 40), (11, 34), (5, 28), (9, 0)], GOLD, 12); h.torus(g, (0, 0, 176), 17, 2.5, (0, 0, 1), SHINE, 24, 6)
for k in range(len(RODS)): n = f"rod_{k}"; solid(n, ROD[:2] + [0], ROD[2:]); g.brush(n, [g.cubes([((-55, -13, 6), (55, 13, 130))], MARBLE), g.cubes([((-60, -18, 0), (60, 18, 9)), ((-59, -17, 126), (59, 17, 136)), ((-40, -15, 60), (40, 15, 66)), ((-40, -15, 90), (40, 15, 96))], GOLD)] + own(tip), solid=False, at=(0, 0, 0))
def zigzag():
    q = [(0, 0), (26, 60), (-14, 105), (34, 170), (-8, 235), (22, 300), (0, 350)]
    for (x0, z0), (x1, z1) in zip(q, q[1:]):
        for turn in (0, 1): e = (lambda x, z, w: (x + w, 0, z)) if not turn else (lambda x, z, w: (x, w, z)); v = (0, 1, 0) if not turn else (1, 0, 0); f = [e(x0, z0, -5), e(x0, z0, 5), e(x1, z1, 5), e(x1, z1, -5)]; g.b.link(g.b.mesh([(v, f if not turn else f[::-1], 0, art.wrap(v, 256)), (tuple(-c for c in v), f[::-1] if not turn else f, 0, art.wrap(v, 256))], [WHITE], "none"))
g.brush("bolt", own(zigzag), on=False, solid=False, at=(0, 0, 0)); g.brush("strike", own(lambda: (h.arc(g, 88, 96, 0, 360, 1, 3.4, WHITE, physics="none"), h.arc(g, 40, 44, 0, 360, 1, 3, WHITE, physics="none"))), on=False, solid=False, at=(0, 0, 0))
def heap(k): Q = random.Random(20 + k); return own(lambda: [ball(Q.uniform(-150, 150), Q.uniform(-90, 90), Q.uniform(-14, 14), Q.uniform(80, 120), Q.uniform(70, 100), Q.uniform(36, 52), 12, 6) for _ in range(5)])
for k in range(3): g.brush(f"storm_{k}", heap(k), solid=False, color="120 126 160", at=(0, 0, 0))
# the wings of the angel: two arms with hanging feathers, a gate right before the finish. They swing up
SWEEP, ARM = [-1476, -9, 9, 132], 140
def arm(s):
    h.lathe(g, (0, 0, 0), [(20, 14), (26, 0), (20, -14)], GOLD, 16); g.b.link(g.cubes([((min(0, s * 588), -5, -6), (max(0, s * 588), 5, 6))], GOLD))
    for front, count, long, wide in ((-7, 17, 136, 50), (0, 16, 132, 50), (7, 17, 96, 44)):
        for q in range(count): x = 16 + (556 / (count - 1)) * q; h.blade(g, (s * x, front, 2), (s * .10, 0, -1), (1, 0, 0), long, wide, 3, 6, n=6)
for k, s in enumerate((1, -1)): solid(f"sweep_{k}", (min(0, s * 600), SWEEP[1], 0), (max(0, s * 600), SWEEP[2], SWEEP[3])); g.brush(f"sweep_{k}", own(lambda: arm(s)), solid=False, at=(0, 0, 0))        # 0 has its root at the wall in the west
# the light of the angel: a cone from the halo, and its spot on the floor
HALO = [0, BACK - 110, 1310]; FAR = 4000
def cone(R1, n=20): ring = [(FAR, R1 * math.cos(2 * math.pi * k / n), R1 * math.sin(2 * math.pi * k / n)) for k in range(n)]; start = [(60, 14 * math.cos(2 * math.pi * k / n), 14 * math.sin(2 * math.pi * k / n)) for k in range(n)]; return art.loft(g, (60, 0, 0), [start, ring], (FAR, 0, 0), [LIGHT] * 3)
g.brush("beam", own(lambda: (cone(170), cone(95))), on=False, solid=False, at=(0, 0, 0)); g.brush("spot", own(lambda: (h.poly(g, [P2(125, 10 * k) for k in range(36)], 1, 3.4, SPOT, physics="none"), h.arc(g, 118, 126, 0, 360, 1, 4, SHINE, physics="none"))), on=False, solid=False, at=(0, 0, 0))
# the cloud bank that drifts over the lane. You see out of it, nobody sees in
BANK = [430, 270, 150]
g.brush("bank", own(lambda: [ball(x + R.uniform(-30, 30), y + R.uniform(-24, 24), 62, R.uniform(128, 158), R.uniform(112, 134), R.uniform(94, 112), 12, 6) for x in range(-330, 331, 165) for y in (-165, 0, 165)]), on=False, solid=False, at=(0, 0, 0))
for i in range(4): h.torus(g, (0, 0, 0), 34, 3, (0, 0, 1), WHITE, 28, 6, f"mark_{i}")        # the angel aims at somebody
# ---------------------------------------------------------------- the angel, wings, columns, clouds
g.block((-90, BACK - 200, -40), (90, BACK - 20, 330), MARBLE); gold((-98, BACK - 208, 330), (98, BACK - 12, 342)); g.prop(h.ANGEL, (0, BACK - 110, 342), 90, 3.0)
h.torus(g, HALO, 95, 10, (0, .35, 1), WHITE, 56, 12, "halo"); g.brush("strip", [g.cubes([((-W + 4, REST, BALCONY - 24), (W - 4, REST + 4, BALCONY - 12))], WHITE)], solid=False)
for s in (-1, 1): h.wing(g, (s * 110, BACK - 130, 300), s, 900, face=1)
for s in (-1, 1):
    for y in range(-1950, 1801, 375): h.column(g, s * (SIDE + 26), y, -40, WALL + 330, 20); h.torus(g, (s * (SIDE + 26), y, WALL + 330), 34, 4, (0, 0, 1), SHINE, 24, 8)
    for y in range(-1900, 1801, 460): h.cloud(g, s * (SIDE + 130), y, -90, 190, R, balls=4)
for x in range(-600, 601, 400): h.cloud(g, x, YARD + 130, -90, 190, R, balls=4)
OX, S0, S1 = SIDE + 120, BACK - 240, YARD + 120
for k, (y0, y1) in enumerate(((S0, -L), (L, S1))): h.poly(g, [(-OX, y0), (OX, y0), (OX, y1), (-OX, y1)], -76, -40.2, MARBLE); art.island(g, art.ring(-OX, y0 - 60 * (k == 0), OX, y1 + 60 * (k == 1), 36, 4 + k, .03, cut=1.3), -76, 1000 - 200 * k, 6 + k, IVORY, rock=IVORY)        # two rocks, between them the lane hangs over the clouds
# boards: one behind the start, one under the balcony. Desks: yard and balcony
LINES = 7
for k, (y, face, z) in enumerate(((YARD - 5, 270, 306), (REST + 4, 90, 110))):
    s = -1 if face == 270 else 1
    if not k: g.b.link(g.cubes([((-330, YARD - 4, 118), (330, YARD - .5, 322))], M("dark")))
    for i in range(LINES if not k else 1): g.text("", (0, y + s * 2, z - 28 * i), face, (.9 if k else .5) if not i else .4, "255 205 100 255" if not i else "255 255 255 255", f"board_{k}_{i}", 64)
# our own models (models/set_hiderun.py): big masks look over the side walls into the lane, lights between them
MR = random.Random(77)
for s in (-1, 1):
    for i, (y, n, size) in enumerate(((-750, "mask_laugh", 2.7), (0, "candle_tree", 2.1), (750, "mask_cry", 2.7))):
        n = n if s > 0 or n == "candle_tree" else ("mask_cry" if n == "mask_laugh" else "mask_laugh"); g.model(n, (s * 910, y, 90), 180 if s > 0 else 0, size, solid=False); h.cloud(g, s * 925, y, -30, 150, MR, balls=5)
DESKS = [(0, 1786, 42), (0, BACK + 60, BALCONY + 42)]
for i, (x, y, z) in enumerate(DESKS): h.desk(g, x, y, z - 42, (90, 270)[i])
STARTS = [(x, y) for y in (1575, 1645, 1715) for x in range(-540, 541, 120)]; ENDS = [(x, y) for y in (-1560, -1640, -1720) for x in range(-540, 541, 120)]
STANDS = [(x, REST - 70) for x in (0, -180, 180, -360, 360, -520, 520, -90, 90, -270, 270)]; SEATS = [(s * 700, y, WALL + 4, 90 + 90 * s) for y in range(1300, -1301, -130) for s in (-1, 1)]
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((0, -1350 + 900 * k, 420), 300, 1100, "255 236 200", f"live_{k}", True)
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf"); g.fx(f"spark_{i}", "particles/impact_fx/impact_spark_spray_large.vpcf")
for n, f, far, v, p in (("beep", "ui/counter_beep", 5000, .5, .9), ("go", "ui/counter_beep_done", 5000, .7, 1), ("round", "ui/armsrace_level_up_e", 5000, .35, 1.2), ("hit", "ui/armsrace_kill_01", 1500, .7, 1), ("safe", "ui/armsrace_level_up_e", 5000, .45, 1.1), ("win", "ui/armsrace_level_up_e", 5000, .8, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 5000, .6, 1), ("click", "ui/menu_accept", 500, .6, 1), ("aim", "ui/counter_beep", 900, .6, 1.5), ("red", "ui/counter_beep_done", 6000, .8, .6), ("green", "ui/counter_beep_done", 6000, .7, 1.4), ("warn", "ui/counter_beep", 1400, .6, .55), ("flap", ["ambient/cbble/banner_flap_01", "ambient/cbble/banner_flap_04", "ambient/cbble/banner_flap_11"], 1300, .5, .8), ("crack", ["physics/concrete/rock_impact_hard1", "physics/concrete/rock_impact_hard5"], 1500, .7, .8), ("boom", "physics/concrete/boulder_impact_hard4", 2400, .9, .8), ("collapse", "physics/destruction/smash_rockcollapse1", 6000, .9, .8), ("gear", ["ambient/cbble/chain_gate_a_03", "ambient/cbble/chain_gate_b_04"], 1200, .35, .8), ("seen", "ui/counter_beep_done", 900, .6, 1.8), *[(f"note{i}", "ambient/common/tones/brass_bell_c", 1800, .55, round(2 ** (k / 12), 4)) for i, k in enumerate((-5, 0, 2, 4, 5, 7))], ("thunder", ["ambient/common/thunder/thunder_close_01", "ambient/common/thunder/thunder_04"], 5000, .8, 1), ("charge", "ambient/common/energy/zap2", 1400, .6, .8), ("sweep", ["ambient/common/wind/wind_gust_02", "ambient/common/wind/wind_gust_05"], 2600, .8, 1)): g.sound(n, f, far, v, float(p))
T, BARS = ui.T, 24
extra = f'<Panel id="run" class="Run Off" hittest="false"><Panel class="Line">{T("clock", "Clock")}<Panel class="Mid">{T("left", "Left")}{T("own", "Own")}</Panel><Panel id="lamp" class="Lamp">{T("lamptext", "LampText")}</Panel></Panel><Panel id="way" class="Bars">{"".join(f"""<Panel id="w{i}" class="Bar" />""" for i in range(BARS))}</Panel></Panel>'
css = """.Run { horizontal-align: center; margin-top: 96px; padding: 8px 20px; flow-children: down; BOX opacity: 1; transform: translateY(0px); SOFT }
.Run.Off { opacity: 0; transform: translateY(-70px); }
.Line { flow-children: right; }
.Clock { width: 100px; font-size: 50px; font-weight: bold; color: #ffd86a; vertical-align: center; text-align: center; }
.Mid { width: 380px; flow-children: down; vertical-align: center; }
.Left { horizontal-align: center; font-size: 25px; font-weight: bold; }
.Own { horizontal-align: center; font-size: 20px; color: #b9c0d8; }
.Lamp { width: 130px; height: 52px; border-radius: 8px; background-color: #2a3150; vertical-align: center; }
.Lamp.Green { background-color: #1f9d46; }
.Lamp.Yellow { background-color: #c98a12; }
.Lamp.Red { background-color: #c8203a; }
.LampText { horizontal-align: center; vertical-align: center; font-size: 26px; font-weight: bold; }
.Bars { flow-children: right; margin-top: 6px; horizontal-align: center; }
.Bars.Off { visibility: collapse; }
.Bar { width: 22px; height: 10px; margin: 0px 1px; border-radius: 3px; background-color: #2a3150; transition-property: background-color; transition-duration: 0.2s; }
.Bar.On { background-color: #ffd86a; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("cover", "NEW ZONES"), ("cloud", "CLOUD BANK"), ("side", "OTHER SIDE"), ("safe", "I AM SAFE")); g.hud("hiderun", ui.layout("hiderun", "HIDE AND RUN", 6, 6, 4, extra, TESTS), ui.style(css))
g.b.probe((-SIDE - 20, BACK - 20, -20), (SIDE + 20, YARD + 50, 620), 72); g.b.cubemap((0, 0, 330), (-SIDE - 200, S0 - 100, -60), (SIDE + 200, S1 + 100, 1400), 1)
def waves():
    import numpy as np; from PIL import Image; y, x = np.mgrid[:256, :1024]; u, v = x / 1024 * 2 * np.pi, y / 256; e = np.minimum(1, np.minimum(v, 1 - v) * 7)[..., None]
    q = sum(np.clip(1 - np.abs(v - c - .05 * np.sin(m * u + f) - .03 * np.sin(5 * u + 2 * f)) / w, 0, 1) for c, m, f, w in ((.2, 2, 0, .035), (.38, 3, 1, .025), (.55, 2, 3, .04), (.7, 3, 4, .025), (.84, 2, 5, .035)))[..., None]; c = np.array((104, 184, 255.)) + q * np.array((151, 71, 0.)); return Image.fromarray(np.clip(c * e + np.array((255, 214, 120.)) * (1 - e), 0, 255).astype("u1"))
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); glow("hr_beam", (1., .9, .62), .10); glow("hr_spot", (1., .86, .5), .28); glow("hr_river", alpha=.62, picture=waves()); art.materials(); h.materials()
    g.finish(dict(w=W, l=L, zone=ZONE, posts=POSTS, root=ROOT, wing=WING, gears=GEARS, orbit=ORBIT, hands=HANDS, hand=HAND, cols=COLS, thick=THICK, high=HIGH, halo=HALO, rivers=RIVERS, boat=BOAT, rings=RINGS, roll=ROLL, ring=RING, organ=ORGAN, pipes=PIPES, pipe=PIPE, rods=RODS, rod=ROD, sweep=SWEEP, arm=ARM, bank=BANK, gate=140, balcony=BALCONY, eyes=[[x, REST - 60, BALCONY + 64] for x in (-520, 0, 520)], angel=[0, BACK - 60, 560], starts=STARTS, ends=ENDS, stands=STANDS, seats=SEATS, desks=DESKS, lines=LINES, bars=BARS, low=-120), [(x, y, 4, 270) for x, y in STARTS[10:26]], [(x, y, BALCONY + 4, 90) for x, y in STANDS[:10]], moon=h.SUN, sun=(52, 128))

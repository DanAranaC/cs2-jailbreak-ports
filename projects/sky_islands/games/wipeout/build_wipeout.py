"""Wipeout, own test map. RACE: six parts around a pool, up to the golden halo. ARENA: the round floor in the middle with turning arms, pieces fall. Shapes: foam.py, sounds: noises.py.
    python build_wipeout.py [--script]      then build.sh wipeout"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import art, ui, heaven as h, foam as w
from heaven import P2, MARBLE, GOLD, PAVE, SHINE
g = Game("wipeout"); R = random.Random(8); CLIP = "materials/tools/toolsplayerclip.vmat"; C, H = 680, 130; WATER, POOL, RIM = -48, -300, 885        # middle and half width of the course, height of the water, ground of the pool, edge of the pool
def show(faces): return g.b.link(w.solid(g, faces))
def thing(name, shapes, at, inside=None, **k):
    """an entity. shapes are around (0, 0, 0), inside = the part you can stand on"""
    m = [w.solid(g, w.shift(f, at)) for f in shapes] + ([w.solid(g, w.shift(inside, at), "convex_single")] if inside else []); return g.brush(name, m, solid=bool(inside), at=at, **k)
FLOORS = []
def floor(x0, y0, x1, y1, z, colors, along=0, step=65, deep=44):
    """soft floor: pads side by side, and one flat invisible plate to walk on"""
    lo, hi = ((x0, x1), (y0, y1))[along]; n = max(1, round((hi - lo) / step))
    for i in range(n): a, b = lo + (hi - lo) * i / n + .3, lo + (hi - lo) * (i + 1) / n - .3; show(w.pad(w.round_rect(*((a, y0, b, y1) if along == 0 else (x0, a, x1, b)), 14), z - deep, z, colors[i % len(colors)], 8))
    g.block((x0, y0, z - deep + 4), (x1, y1, z), CLIP); FLOORS.append([x0, y0, x1, y1, z, z])
def arch(c, across, z, colors, name="", r=132, thick=15, face=0):
    """striped arch over the way, so high that the camera behind a jumping player stays under it. across = 0: it goes along x, 1: along y"""
    p = [(c[0] + (r * math.cos(math.radians(a)) if across == 0 else 0), c[1] + (r * math.cos(math.radians(a)) if across else 0), z - 30 + (r + 22) * math.sin(math.radians(a)) * 1.75) for a in range(0, 181, 5)]
    thing("", [w.tube([(a - c[0], b - c[1], h - z) for a, b, h in p], thick, (0, 1, 0) if across == 0 else (1, 0, 0), lambda i, j: colors[(i // 4) % len(colors)], 18)], (*c, z)); 
    if name:        # a soft sign, the name on both sides
        long = 15 * len(name) + 34; zz = z + r * 1.75 + 48; o = (math.cos(math.radians(face)), math.sin(math.radians(face))); sign = w.turn(w.pad(w.round_rect(-long / 2, -25, long / 2, 25, 17), -9, 9, colors[0], 6, 6), 90, 0); show(w.shift(w.turn(sign, face + 90), (c[0], c[1], zz)))
        for s in (1, -1): g.text(name, (c[0] + s * o[0] * 9.8, c[1] + s * o[1] * 9.8, zz), face if s > 0 else (face + 180) % 360, .5, "255 255 255 255" if colors[0] != "yellow" else "40 44 80 255", "", 64)
# ---------------------------------------------------------------- the pool: ground, walls, soft rings, water
g.b.link(g.cubes([((-RIM, -RIM, POOL - 20), (RIM, RIM, POOL))], M("w_pool"))); [g.b.link(g.cubes([(lo, hi)], M("w_pool"))) for lo, hi in (((-RIM - 14, -RIM - 14, POOL), (-RIM - .5, RIM + 14, -30)), ((RIM + .5, -RIM - 14, POOL), (RIM + 14, RIM + 14, -30)), ((-RIM, -RIM - 14, POOL), (RIM, -RIM - .5, -30)), ((-RIM, RIM + .5, POOL), (RIM, RIM + 14, -30)))]
def round_path(half, z, r=62, step=60):
    p = w.round_rect(-half, -half, half, half, r, 6); out = []
    for a, b in zip(p, p[1:] + p[:1]): k = max(1, round(math.dist(a, b) / step)); out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k, z) for i in range(k)]
    return out
for z, thick, colors in ((-34, 46, ("red", "white")), (-118, 50, ("yellow", "yellow")), (-204, 50, ("sky", "sky")), (-286, 46, ("pink", "pink"))): show(w.tube(round_path(RIM + 16, z), thick, (0, 0, 1), lambda i, j: colors[(i // 2) % 2], 14, True))
def water(name, z, size, mat, big):
    x = [-size, size]; f = [((0, 0, 1), [(x[0], x[0], z), (x[1], x[0], z), (x[1], x[1], z), (x[0], x[1], z)], 0, ((1, 0, 0, 0), (0, -1, 0, 0), big, big)), ((0, 0, -1), [(x[0], x[0], z - 330), (x[1], x[0], z - 330), (x[1], x[1], z - 330), (x[0], x[1], z - 330)], 1)]
    for n in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
        q = [(n[0] * size - n[1] * s * size, n[1] * size + n[0] * s * size, k) for s, k in ((-1, z - 330), (1, z - 330), (1, z), (-1, z))]; f.append((n, q, 0, (((-n[1]), n[0], 0, 0), (0, 0, -1, z), big, big)))
    return g.brush(name, [g.b.mesh(f, [mat, art.NODRAW], "none")], solid=False, at=(0, 0, z))
water("water_a", WATER, RIM - 1, M("w_water"), 620); water("water_b", WATER + 1.5, RIM - 32, M("w_foam"), 900)
# ---------------------------------------------------------------- the course. It runs around the pool: start in the south, east, north, west, and up to the finish
CPS = [[-560, -C - H, -330, -C + H, 0, 0], [C - H, -C - H, C + H, -C + H, 0, 90], [C - H, -60, C + H, 60, 0, 90], [C - H, C - H, C + H, C + H, 0, 180], [-C - H, C - H, -C + H, C + H, 0, 270], [-C - H, -60, -C + H, 60, 0, 270], [-C - H, -C - H, -C + H, -C + H, 256, 0]]        # where you come back. x0 y0 x1 y1 z yaw. The last one is the finish
for k, (c, along) in enumerate(((("blue", "white"), 0), (("yellow", "orange"), 1), (("yellow", "orange"), 1), (("purple", "pink"), 0), (("green", "white"), 1), (("orange", "yellow"), 1), (("yellow", "white"), 0))): x0, y0, x1, y1, z, _ = CPS[k]; floor(x0, y0, x1, y1, z, c, along)
PARTS = ["BIG BALLS", "PUNCH WALL", "DOORS", "CROSS THE RIVER", "WINDMILLS", "SLIDE HILL"]
arch((-338, -C), 1, 0, ("red", "white"), "1  BIG BALLS", face=180); arch((C, -C + H - 6), 0, 0, ("blue", "white"), "2  PUNCH WALL", face=270); arch((C, 54), 0, 0, ("yellow", "white"), "3  DOORS", face=270); arch((C - H + 6, C), 1, 0, ("green", "white"), "4  RIVER", face=0); arch((-C, C - H + 6), 0, 0, ("purple", "white"), "5  WINDMILLS", face=90); arch((-C, -52), 0, 0, ("orange", "white"), "6  HILL", face=90)
thing("gate", [w.pad(w.round_rect(-9, -H + 6, 9, H - 6, 8), 0, 96, "red", 7)], (-345, -C, 2), w.core(w.round_rect(-9, -H + 6, 9, H - 6, 8), 0, 96, "red", 2), on=False)
# 1 big balls
BALLS = [[-215, -C + 14, -60, 80], [-10, -C - 16, -60, 80], [195, -C + 16, -60, 80], [400, -C - 10, -60, 80]]
for i, (x, y, z, r) in enumerate(BALLS): c = [("red", "white"), ("blue", "yellow"), ("green", "white"), ("purple", "orange")][i]; thing(f"ball_{i}", [w.ball((0, 0, 0), r, lambda a, j: "white" if a in (0, 11) else c[(j // 4) % 2], 24, 12)], (x, y, z)); show(w.tube([(x, y, POOL), (x, y, -150)], 22, (1, 0, 0), "white", 12))
# 2 punch wall
FISTS = [[-500 + 100 * i, 46] for i in range(5)]; LEDGE = [640, -550, 766, -60]; floor(*LEDGE, 0, ("sky", "blue"), 1, 70)
for i in range(7): y = -515 + 70 * i; show(w.pad(w.round_rect(794, y - 34.7, 842, y + 34.7, 12), -44, 158, ("red", "white")[i % 2], 10))
for i, (y, z) in enumerate(FISTS):
    show(w.shift(w.turn(w.tube([(36 * math.cos(math.radians(a)), 36 * math.sin(math.radians(a)), 0) for a in range(0, 360, 20)], 7, (0, 0, 1), "yellow", 8, True), 90, 1), (793, y, z)))
    glove = [w.ball((30, 0, 0), 31, "red", 16, 10, (1, 1, .95)), w.ball((36, 0, 25), 13, "red", 12, 8, (1.5, .9, .8)), w.tube([(58, 0, 0), (74, 0, 0)], 20, (0, 0, 1), "white", 12), w.tube([(80, 0, 0), (190, 0, 0)], 11, (0, 0, 1), lambda k, j: "dark", 10)]; thing(f"fist_{i}", glove, (800, y, z))        # x of the entity = the front of the glove
# 3 doors
ROWS = [140, 255, 370, 485]; DOORX = [C - 96, C - 32, C + 32, C + 96]; floor(C - H, 60, C + H, 550, 0, ("white", "pink"), 1, 61)
for r, y in enumerate(ROWS):
    c = ("yellow", "sky", "orange", "green")[r]
    for x in (C - 128, C - 64, C, C + 64, C + 128): g.block((x - 3, y - 6, 0), (x + 3, y + 6, 116), CLIP); show(w.tube([(x, y, -6), (x, y, 124)], 8, (1, 0, 0), "white", 10))
    show(w.tube([(C - 130, y, 130), (C + 130, y, 130)], 12, (0, 0, 1), c, 12)); g.block((C - 130, y - 6, 118), (C + 130, y + 6, 330), CLIP)
    for k, x in enumerate(DOORX): o = w.round_rect(-25, -7, 25, 7, 6); thing(f"door_{r}_{k}", [w.pad(o, 0, 113, c, 5, 5), w.ball((0, -8, 58), 9, "white", 12, 6, (1, .4, 1)), w.ball((0, 8, 58), 9, "white", 12, 6, (1, .4, 1))], (x, y, 1), w.core(o, 0, 113, c, 1))
# 4 river: crocodiles and rafts are trains, the engine carries people. Turtles dive
LANES = [("croc", 455), ("turtle", 285), ("raft", 115), ("croc", -55), ("turtle", -225), ("raft", -395)]; ENDS = [550, 758]; TRAINS, TURTLES = [], []
def raft(kind):
    o = w.round_rect(-50, -86, 50, 86, 22); s = []
    if kind == "croc":
        s = [w.pad(o, -30, 0, "green", 9), w.pad(w.round_rect(-30, 80, 30, 128, 18), -30, -8, "green", 7), *[w.ball((e * 19, 84, 2), 9, "white", 12, 8) for e in (-1, 1)], *[w.ball((e * 19, 91, 4), 4, "dark", 8, 6) for e in (-1, 1)], *[w.ball((e * 9, 122, -8), 3, "dark", 8, 6) for e in (-1, 1)], *[w.ball((0, -70 + 24 * i, -1), 8, "yellow", 10, 6, (.5, 1, .7)) for i in range(6)], w.tube([(0, -80, -16), (6, -104, -14), (0, -126, -10)], [14, 9, 4], (0, 0, 1), "green", 10), *[w.ball((e * 22, 126 - 14 * i, -9), 4, "white", 6, 4) for e in (-1, 1) for i in range(3)]]
    else: s = [w.pad(w.round_rect(-50, a, 50, a + 57, 12), -30, 0, m, 9) for a, m in ((-86, "red"), (-28.6, "white"), (28.8, "red"))]
    return s, w.core(o, -30, 0, "green" if kind == "croc" else "red")
for n, (kind, x) in enumerate(LANES):
    if kind == "turtle":
        for k, y in enumerate((570, 672, 774)):
            o = w.circle((0, 0), 46); shell = [w.pad(o, -26, 0, ["green", "orange"], 10), *[w.ball((24 * math.cos(math.radians(60 * i)), 24 * math.sin(math.radians(60 * i)), -2), 9, "yellow", 10, 6, (1, 1, .35)) for i in range(6)], w.ball((0, 58, -6), 15, "green", 12, 8), *[w.ball((e * 7, 69, -2), 3.4, "dark", 8, 6) for e in (-1, 1)], *[w.ball((a * 44, b * 34, -18), 15, "green", 10, 6, (1, .7, .4)) for a in (-1, 1) for b in (-1, 1)]]; TURTLES.append([x, y, len(TURTLES) // 3, k]); thing(f"turtle_{len(TURTLES) - 1}", shell, (x, y, 0), w.core(o, -26, 0, "orange"))
    else:
        i = len(TRAINS); s, inside = raft(kind); at = (x, ENDS[i % 2], 0); g.train(f"log_{i}", [w.solid(g, w.shift(f, at)) for f in s] + [w.solid(g, w.shift(inside, at), "convex_single")], at, [(x, ENDS[0], 0), (x, ENDS[1], 0)], speed=120); TRAINS.append([x, i % 2])
# 5 windmills: two round floors with arms, a mill between them
DISCS = [[-C, 430, 98], [-C, 200, 98]]
def bar(r, z, colors, thick=10): return w.tube([(-r + 2 * r * i / 12, 0, z) for i in range(13)], thick, (0, 0, 1), lambda i, j: colors[i % 2], 12)
for i, (x, y, r) in enumerate(DISCS):
    o = w.circle((x, y), r, 32); show(w.pad(o, -44, 0, [("purple", "pink")[i], "white"], 9)); show(w.pad(w.circle((x, y), r - 30, 28), -6, 1.2, ("pink", "purple")[i], 1.5, 3)); g.b.link(w.solid(g, [(f[0], f[1], CLIP) for f in w.core(o, -44, .6, "red", 1)], "convex_single")); show(w.tube([(x, y, 0), (x, y, 40)], 11, (1, 0, 0), "yellow", 12)); show(w.tube([(x, y, POOL), (x, y, -50)], 26, (1, 0, 0), "white", 12)); thing(f"sweep_{i}", [bar(94, 24, ("red", "white")), w.ball((0, 0, 24), 16, "yellow", 14, 8)], (x, y, 0))
MILL = [-C, 315, 118, 104]; show(w.tube([(-C, 315, POOL), (-C, 315, 122)], 9, (1, 0, 0), "white", 12)); blades = [w.ball((0, 0, 0), 17, "yellow", 16, 10)]
for k in range(4): a = math.radians(45 + 90 * k); p = lambda q: (q * math.cos(a), 0, q * math.sin(a)); blades += [w.tube([p(14), p(40), p(74), p(97)], [6, 13, 15, 10], (0, 1, 0), lambda i, j: ("white", "white", "red", "red")[min(i, 3)], 10)]
thing("mill", blades, (-C, 315, 118))
# 6 the hill with rolling balls
HILL = [-C - H, -550, -C + H, -90]; hz = lambda y: 256 * (HILL[3] - y) / (HILL[3] - HILL[1]); n = 10
for i in range(n):
    b, a = HILL[3] - (HILL[3] - HILL[1]) * i / n, HILL[3] - (HILL[3] - HILL[1]) * (i + 1) / n; q = [(HILL[0], HILL[2], a + .2, b - .2, ("orange", "yellow")[i % 2])]
    for x0, x1, y0, y1, m in q: P = [(x, y, z) for z in (0, 1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; v = [(x, y, hz(y) - (.4 if z else 60)) for x, y, z in P]; F = [[4, 5, 6, 7], [3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]; mid = [sum(p[k] for p in v) / 8 for k in range(3)]; show([w.face([v[k] for k in f], mid, m) for f in F])
v = [(x, y, z) for x in (HILL[0], HILL[2]) for y, z in ((HILL[1], 196), (HILL[1], 256), (HILL[3], 0), (HILL[3], -50))]; mid = [sum(p[k] for p in v) / 8 for k in range(3)]; g.b.link(w.solid(g, [w.face([v[k] for k in f], mid, CLIP) for f in ([0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0])], "convex_single"))
FLOORS.append([*HILL, 256, 0])        # z at y0, z at y1
for x in (HILL[0] - 4, HILL[2] + 4): show(w.tube([(x, HILL[3] - 4 - (HILL[3] - HILL[1] - 8) * i / 12, hz(HILL[3] - 4 - (HILL[3] - HILL[1] - 8) * i / 12) - 12) for i in range(13)], 11, (1, 0, 0), lambda i, j: ("red", "white")[i % 2], 10))
ROLL = [-C - 84, -C, -C + 84]; BR = 44
for i in range(6): c = w.RAINBOW[i]; thing(f"roll_{i}", [w.ball((0, 0, 0), BR, lambda a, j: "white" if a in (4, 5) else c, 18, 10)], (0, 0, -1200), on=False)
# the tower of the finish: soft rings, a golden arch, wings, the halo
for i in range(9): z = -270 + 56 * i; g.b.link(w.solid(g, w.tube([(-C + 88 * math.cos(math.radians(a)), -C + 88 * math.sin(math.radians(a)), z) for a in range(0, 360, 15)], 31, (0, 0, 1), ("red", "white", "blue", "white")[i % 4], 12, True), "default"))        # solid, so the camera at the start stops in front of it
arch((-C, -C + H - 8), 0, 256, ("yellow", "white"), "FINISH", face=90); WINGS = lambda y, **k: [h.wing(g, (-C + s * 40, y, 290), s, 430, **k) for s in (-1, 1)]; WINGS(-C - H - 26, layers=((9, 1, .0), (7, .62, 26)), face=1); h.blade.__defaults__ = tuple(M("w_white") if d == h.FEATHER else d for d in h.blade.__defaults__); WINGS(-C - H - 44, layers=((9, .98, .0), (7, .62, 26)), face=-1); g.b.link(g.cubes([((-C - 60, -C - H - 40, 250), (-C + 60, -C - H - 4, 330))], GOLD))
thing("halo", [w.tube([(104 * math.cos(math.radians(a)), 104 * math.sin(math.radians(a)), 0) for a in range(0, 360, 12)], 9, (0, 0, 1), "halo", 10, True)], (-C, -C, 520))
# ---------------------------------------------------------------- the arena in the middle
N, RINGS, HUB = 12, [(70, 172), (176, 276), (280, 380)], 66
for r, (a, b) in enumerate(RINGS):
    for k in range(N): t0, t1 = 360 * k / N, 360 * (k + 1) / N; gap = 1.6; q = [P2(a, t0), P2(b, t0), P2(b, t1), P2(a, t1)]; q = w.inset(q, gap); c = [sum(p[i] for p in q) / 4 for i in (0, 1)]; o = [(x - c[0], y - c[1]) for x, y in q]; thing(f"tile_{r}_{k}", [w.pad(o, -34, 0, "tint", 7, 5)], (*c, 0), w.core(o, -34, 0, "tint", 5))
TILES = [[[round(sum(p[i] for p in w.inset([P2(a, 360 * k / N), P2(b, 360 * k / N), P2(b, 360 * (k + 1) / N), P2(a, 360 * (k + 1) / N)], 1.6)) / 4, 2) for i in (0, 1)] for k in range(N)] for a, b in RINGS]
o = w.circle((0, 0), HUB, 24); show(w.pad(o, -60, 4, ["yellow", "white"], 9)); g.b.link(w.solid(g, [(f[0], f[1], CLIP) for f in w.core(w.circle((0, 0), 58, 12), -60, 330, "red", 1)], "convex_single")); show(w.tube([(0, 0, POOL), (0, 0, -40)], 52, (1, 0, 0), "white", 20))
for i, (z, r, c) in enumerate(((22, 30, "blue"), (50, 27, "white"), (76, 25, "blue"), (102, 22, "white"), (126, 18, "yellow"))): show(w.ball((0, 0, z), r, c, 20, 10, (1, 1, .62)))
ARM = 372
for name, z, c in (("arm_low", 24, ("red", "white")), ("arm_low2", 24, ("blue", "white")), ("arm_high", 68, ("yellow", "dark"))): thing(name, [bar(ARM, z, c)], (0, 0, 0), on=name == "arm_low")
thing("halo2", [w.tube([(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a)), 0) for a in range(0, 360, 15)], 5, (0, 0, 1), "halo", 8, True)], (0, 0, 168))
# ducks swim around the arena, and go up with the flood
for i in range(3):
    c = ("yellow", "pink", "yellow")[i]; thing(f"duck_{i}", [w.ball((0, 0, 8), 34, c, 18, 10, (1.15, .85, .72)), w.ball((22, 0, 44), 19, c, 16, 10), w.ball((42, 0, 42), 9, "orange", 12, 6, (1.2, 1.1, .5)), *[w.ball((34, s * 11, 51), 3.4, "dark", 8, 6) for s in (-1, 1)], *[w.ball((-6, s * 27, 14), 17, c, 12, 8, (1.3, .4, .8)) for s in (-1, 1)], w.tube([(-30, 0, 18), (-42, 0, 30)], [12, 5], (0, 1, 0), c, 10), w.tube([(22 + 13 * math.cos(math.radians(a)), 13 * math.sin(math.radians(a)), 72) for a in range(0, 360, 24)], 2.4, (0, 0, 1), "halo", 8, True)], (430, 0, WATER))
# ---------------------------------------------------------------- the stand of the guards in the south: marble and gold like the hub, two cannons, the desk
SX, SY0, SY1, SZ = 430, -1085, -935, 180
g.block((-SX, SY0, SZ - 40), (SX, SY1, SZ), MARBLE)
for x in (-SX + 40, -145, 145, SX - 40):
    for y in (SY0 + 26, SY1 - 26): h.column(g, x, y, -330, SZ + 290, 20)
for lo, hi in (((-SX, SY1 - 10, SZ), (SX, SY1, SZ + 30)), ((-SX, SY0, SZ), (SX, SY0 + 10, SZ + 30)), ((-SX, SY0 + 10, SZ), (-SX + 10, SY1 - 10, SZ + 30)), ((SX - 10, SY0 + 10, SZ), (SX, SY1 - 10, SZ + 30))): g.block(lo, hi, MARBLE); g.b.link(g.cubes([((lo[0] - 2, lo[1] - 2, hi[2]), (hi[0] + 2, hi[1] + 2, hi[2] + 5))], GOLD))
g.block((-SX, SY0, SZ + 36), (SX, SY0 + 10, SZ + 400), CLIP)
CANNONS = [[-270, SY1 - 40, SZ], [270, SY1 - 40, SZ]]
for x, y, z in CANNONS: show(w.tube([(x, y - 34, z + 26), (x, y + 6, z + 42), (x, y + 46, z + 58), (x, y + 84, z + 73)], [19, 23, 20, 25], (1, 0, 0), lambda i, j: ("yellow", "yellow", "white")[min(i, 2)], 16)); [show(w.turn(w.tube([(x + 20 * math.cos(math.radians(a)), y + 20 * math.sin(math.radians(a)), z + 22) for a in range(0, 360, 20)], 6, (0, 0, 1), "red", 8, True), 90, 1, (x + s * 24, y, z + 22))) for s in (0,)]
for i in range(8): thing(f"shot_{i}", [w.ball((0, 0, 0), 30, lambda a, j: ("white", w.RAINBOW[i % 6])[(j // 3) % 2], 18, 10)], (0, 0, -1200), on=False)
DESKS = [(0, SY1 - 34, SZ + 42)]
for i, (x, y, z) in enumerate(DESKS): h.lathe(g, (x, y, SZ), [(22, 38), (24, 32), (14, 26), (12, 10), (24, 0)], [GOLD, MARBLE, MARBLE, GOLD], 16, "default"); g.brush(f"desk_{i}", [g.cube((x - 18, y - 18, SZ + 38), (x + 18, y + 18, SZ + 45), M("white"))], color="255 205 90", at=(x, y, z))
SEATS = [(x, y, SZ + 4, 90) for y in (-1050, -1012, -974) for x in range(-385, 386, 55) if not (y == -974 and (abs(x) < 60 or abs(abs(x) - 270) < 60))]
# ---------------------------------------------------------------- the board in the north and the big letters
LINES = 8; BY = 975; g.block((-330, BY, 60), (330, BY + 16, 330), M("dark")); show(w.tube([(x, BY + 4, z) for x, z in w.round_rect(-336, 54, 336, 336, 30, 4)], 13, (0, 1, 0), lambda i, j: ("yellow", "white")[i % 2], 10, True)); [show(w.tube([(x, BY + 8, -330), (x, BY + 8, 50)], 24, (1, 0, 0), "white", 12)) for x in (-250, 250)]
for i in range(LINES): g.text("", (0, BY - 2, 306 - 32 * i), 270, .5 if i else .62, "255 215 90 255" if not i else "255 255 255 255", f"board_{i}", 64)
LETTERS = []; size, thick, x = 1.35, 19, 0; total = sum(w.WIDE[c] for c in "WIPEOUT") * size + 6 * 44; x = -total / 2
for i, c in enumerate("WIPEOUT"): thing(f"letter_{i}", [s for s in w.letter(c, (0, 0, 0), size, thick, (*w.RAINBOW, "pink")[i])], (x, BY + 8, 392)); LETTERS.append([x, BY + 8, 392]); x += w.WIDE[c] * size + 44
# ---------------------------------------------------------------- only to look at: rainbow, balloons, clouds, sky
for i in range(6): r = 1720 - 44 * i; g.brush(f"bow_{i}", [w.solid(g, [(a, b, M("w_bow" + str(i))) for a, b, _ in w.tube([(r * math.cos(math.radians(t)), 1500, -500 + r * math.sin(math.radians(t))) for t in range(0, 181, 6)], 22, (0, 1, 0), "red", 10)])], solid=False)
BALLOONS = [[-2100, 900, 500], [2300, 300, 760], [1500, 2300, 1000], [-1500, -2300, 380], [2100, -1900, 200]]
for i, p in enumerate(BALLOONS):
    a, b = (("red", "white"), ("yellow", "blue"), ("pink", "white"), ("green", "yellow"), ("purple", "sky"))[i]; n = 20; rows = [(-150, 22), (-120, 52), (-70, 96), (-10, 126), (50, 132), (105, 108), (140, 66), (156, 16)]; loops = [[(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for j in range(n)] for z, r in rows]
    thing(f"balloon_{i}", [w.bands(loops, [(0, 0, 0)] * len(rows), lambda k, j: (a, b)[(j // 2) % 2]), w.pad(w.round_rect(-24, -24, 24, 24, 8), -232, -196, "orange", 5), *[w.tube([(x * 20, y * 20, -200), (x * 21, y * 21, -145)], 1.6, (1, -1, 0) if x == y else (1, 1, 0), "white", 6) for x in (-1, 1) for y in (-1, 1)]], tuple(p))
for x in range(-900, 901, 300):
    for y0 in (-1, 1): h.cloud(g, x, y0 * 1000 - (90 if y0 < 0 else 0), -400, 230, R, balls=5); h.cloud(g, y0 * 1010, x, -400, 230, R, balls=5)
for k, (x, y, z, s) in enumerate(((-6200, 3600, 300, 640), (6600, 2300, -300, 760), (-5200, -4800, -500, 700), (4800, -5600, 200, 560))): art.far_island(g, x, y, z, s, 80 + k, 6)
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g); g.b.probe((-1000, -1100, -60), (1000, 1000, 640), 72); g.b.probe((-2400, -2500, -400), (2500, 2500, 1300), 192); g.b.cubemap((0, -200, 420), (-1100, -1200, -340), (1100, 1100, 1500), 1)
for k in range(4): g.lamp((-300 if k % 2 else 300, -300 if k < 2 else 300, 260), 240, 1000, "255 244 220", f"live_{k}", True)
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf")
for i in range(8): g.fx(f"splash_{i}", "particles/explosions_fx/explosion_child_water_splash03a.vpcf"); g.fx(f"spark_{i}", "particles/impact_fx/impact_spark_spray_large.vpcf")
for n, f, far, v, p in (("beep", "ui/counter_beep", 4000, .5, .9), ("go", "ui/counter_beep_done", 4000, .7, 1), ("win", "ui/armsrace_level_up_e", 4000, .8, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 4000, .6, 1), ("click", "ui/menu_accept", 500, .6, 1), *((n, "wipeout/" + n, far, v, 1) for n, far, v in (("boing", 1100, .7), ("punch", 1100, .8), ("whoosh", 700, .35), ("splash", 1100, .75), ("pop", 900, .6), ("check", 900, .6), ("horn", 5000, .6), ("shoot", 2500, .7), ("crack", 1500, .6), ("music", 9000, .3), ("music_fast", 9000, .34)))): g.sound(n, f, far, v, float(p))
T = ui.T; extra = f"""<Panel id="water" class="Water Off" hittest="false" /><Panel id="intro" class="Intro Off" hittest="false">{"".join(f'<Label class="Title{i}" text="{c}" />' for i, c in enumerate("WIPEOUT"))}</Panel><Panel id="introline" class="IntroLine Off" hittest="false">{T("introtext", "IntroText")}</Panel>
<Panel id="run" class="Run Off" hittest="false"><Panel class="Box">{T("place", "Place")}{T("of", "Tiny")}</Panel><Panel class="Down"><Panel id="dots" class="Dots">{"".join(f'<Panel id="dot{i}" class="Dot" />' for i in range(6))}</Panel>{T("part", "Part")}</Panel><Panel class="Box">{T("clock", "Place")}{T("clocksmall", "Tiny")}</Panel></Panel>
<Panel id="top" class="Top5 Off" hittest="false">{"".join(T(f"top{i}", "TopLine") for i in range(5))}</Panel>"""
CSS = """.Water { width: 100%; height: 100%; background-color: #29c3e0b0; opacity: 1; transition-property: opacity; transition-duration: 0.35s; }
.Water.Off { opacity: 0; }
.Intro { horizontal-align: center; margin-top: 610px; flow-children: right; opacity: 1; transform: translateY(0px) scale3d(1, 1, 1); transition-property: opacity, transform; transition-duration: 0.5s; transition-timing-function: ease-in-out; }
.Intro.Off { opacity: 0; transform: translateY(-160px) scale3d(1.5, 1.5, 1); }
""" + "".join(f".Title{i} {{ font-size: 190px; font-weight: bold; color: rgb({','.join(map(str, w.COLORS[(*w.RAINBOW, 'pink')[i]]))}); text-shadow: 6px 8px 2px 4.0 #1b2140; margin-top: {(0, 22, 6, 26, 4, 20, 2)[i]}px; transform: rotateZ({(-7, 4, -3, 6, -4, 5, -6)[i]}deg); }}\n" for i in range(7)) + """.IntroLine { horizontal-align: center; margin-top: 860px; opacity: 1; transition-property: opacity; transition-duration: 0.5s; }
.IntroLine.Off { opacity: 0; }
.IntroText { font-size: 40px; font-weight: bold; text-shadow: 0px 0px 10px 5.0 #1b2140; }
.Run { horizontal-align: center; margin-top: 98px; flow-children: right; opacity: 1; transform: translateY(0px); SOFT }
.Run.Off { opacity: 0; transform: translateY(-60px); }
.Box { width: 170px; padding: 4px 10px; flow-children: down; background-color: #ffffffee; border: 4px solid #ff5a7a; border-radius: 20px; }
.Place { horizontal-align: center; font-size: 40px; font-weight: bold; color: #2a2f55; }
.Tiny { horizontal-align: center; font-size: 18px; color: #6a7096; }
.Down { flow-children: down; vertical-align: center; }
.Dots { horizontal-align: center; flow-children: right; padding: 8px 18px; margin: 0px 12px; background-color: #1b2140d0; border-radius: 26px; }
.Dot { width: 34px; height: 34px; margin: 0px 5px; border-radius: 50%; border: 4px solid #ffffff; background-color: #3a4270; transition-property: background-color, transform; transition-duration: 0.25s; }
.Dot.On { background-color: #4dff76; }
.Dot.Now { background-color: #ffd12c; transform: scale3d(1.18, 1.18, 1); }
.Dots.Off { visibility: collapse; }
.Part { horizontal-align: center; font-size: 26px; font-weight: bold; text-shadow: 0px 0px 8px 4.0 #1b2140; }
.Top5 { horizontal-align: right; margin-right: 26px; margin-top: 330px; width: 270px; padding: 10px 16px; flow-children: down; background-color: #1b2140c8; border-radius: 16px; opacity: 1; SOFT }
.Top5.Off { opacity: 0; }
.TopLine { font-size: 21px; font-weight: bold; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("next", "NEXT PART"), ("win", "I FINISH"), ("flood", "FLOOD"), ("tile", "DROP TILES"), ("throw", "THROW ME")); g.hud("wipeout", ui.layout("wipeout", "WIPEOUT", 6, 8, 6, extra, TESTS), ui.style(CSS))
if __name__ == "__main__":
    if "--script" not in sys.argv:
        lit("dark", (30, 38, 56), line=1); glow("white"); art.materials(); h.materials(); w.materials(); import noises; noises.make(os.path.join(OUT, "sounds", "wipeout"))
    g.finish(dict(c=C, half=H, water=WATER, cps=CPS, parts=PARTS, floors=FLOORS, balls=BALLS, fists=FISTS, ledge=LEDGE, rows=ROWS, doorx=DOORX, trains=TRAINS, ends=ENDS, turtles=TURTLES, discs=DISCS, mill=MILL, hill=HILL, roll=ROLL, br=BR, tiles=TILES, rings=RINGS, hub=HUB, arm=ARM, letters=LETTERS, desks=DESKS, seats=SEATS, cannons=CANNONS, lines=LINES, balloons=BALLOONS, shots=8, stand=[-SX, SY0, SX, SY1, SZ], rim=RIM, music=[38.4, 30.72]), SEATS[:18], SEATS[18:30], moon=art.SUN, sun=(46, 236))

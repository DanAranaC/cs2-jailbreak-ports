"""Colors, own test map. The floor is a window of stained glass: 15 x 15 cells that the script colors, and that can drop away. Look: heaven.py.
    python build_colors.py            map, script, materials, HUD, sounds (close the map in Hammer first)
    python build_colors.py --script   only the script, no build
Then build.sh"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
from colors_ui import COLORS, layout, style
import art, heaven as h
from heaven import MARBLE, GOLD, PAVE, SOFT, SHINE, IVORY, P2
N, S, PIT, RIM = 15, 60, -330, 60; H = N * S / 2                # cells in a row, size of a cell, bottom of the pit, clock lights around the floor
DARK, WHITE, CELL, FIELD, TAIL, GREEN, GREEN_, RED, RED_, STRING = (M(n) for n in ("dark", "white", "co_glass", "co_field", "co_tail", "co_green", "co_green_a", "co_red", "co_red_a", "co_string")); CLIP = "materials/tools/toolsplayerclip.vmat"        # own names: all games share one material folder
g = Game("colors"); R = random.Random(4)
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k       # shapes for a moving thing instead of the world
def gold(*boxes): [g.b.link(g.cubes([q], GOLD)) for q in boxes]
def rim(lo, hi, e=3): gold(((lo[0] - e, lo[1] - e, hi[2]), (hi[0] + e, hi[1] + e, hi[2] + 5)))
def ball(x, y, z, rx, ry, rz, mat=SOFT, n=24, m=12): art.loft(g, (x, y, z + rz), [[(x + rx * math.sin(math.pi * k / m) * math.cos(2 * math.pi * j / n), y + ry * math.sin(math.pi * k / m) * math.sin(2 * math.pi * j / n), z + rz * math.cos(math.pi * k / m)) for j in range(n)] for k in range(1, m)], (x, y, z - rz), [mat] * m)
at = lambda c, r: (-H + (c + .5) * S, -H + (r + .5) * S)

# ---------------------------------------------------------------- the floor: cell_0 is south west, then to the east, row by row to the north
def tile(cx, cy, w, d, top, deep, mat=CELL):
    """box whose top shows the picture of one cell exactly once"""
    f = box((cx - w / 2, cy - d / 2, top - deep), (cx + w / 2, cy + d / 2, top)); tx = lambda n: ((1, 0, 0, -(cx - w / 2)), (0, -1, 0, cy + d / 2), w, d) if n[2] else ((0, 1, 0, -(cy - d / 2)), (0, 0, -1, top), d, deep) if n[0] else ((1, 0, 0, -(cx - w / 2)), (0, 0, -1, top), w, deep)
    return g.b.mesh([(*q, tx(q[0])) for q in f], [mat], "convex_single")
for i in range(N * N):
    x, y = at(i % N, i // N); r, gg, bl = COLORS[i % N // 5 + 3 * (i // N // 5)][1]; g.brush(f"cell_{i}", [tile(x, y, S, S, 0, 16)], color=f"{r} {gg} {bl}", at=(x, y, -8))
# the pit. Whoever lands in it is brought out by the script
g.block((-H - 16, -H - 16, PIT - 16), (H + 16, H + 16, PIT), art.CLOUD)
for i in range(16): ball(-330 + 220 * (i % 4) + R.uniform(-40, 40), -330 + 220 * (i // 4) + R.uniform(-40, 40), PIT - 8, R.uniform(120, 160), R.uniform(120, 160), R.uniform(46, 74))      # a hole in the floor looks down on clouds
for s in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((s * H, s * (H + 16)), (-H - 16, H + 16), (PIT, -16))])], MARBLE); g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((-H, H), (s * H, s * (H + 16)), (PIT, -16))])], MARBLE)
# the clock: 60 lights around the floor that go out one after the other, from the north clockwise. The rim is level with the floor
for i in range(RIM):
    k, j = divmod(i, 15); a = -H + (j + .5) * S; x, y, w, d = [(a, H + 8, S, 16), (H + 8, -a, 16, S), (-a, -H - 8, S, 16), (-H - 8, a, 16, S)][k]; g.brush(f"rim_{i}", [tile(x, y, w, d, 0, 16)], color="60 70 110", at=(x, y, -8))
for x in (-1, 1):
    for y in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted((s * H, s * (H + 16))) for s in (x, y)], (-16, 0))], GOLD)
# the golden frame of the window: it stays when cells fall
E_ = H + 16; g.b.link(g.cubes([((-H + S * k - 2.4, -H, -3), (-H + S * k + 2.4, H, .7)) for k in range(1, N)] + [((-H, -H + S * k - 2.4, -3), (H, -H + S * k + 2.4, .5)) for k in range(1, N)], GOLD))
gold(*[((x - 4, -E_, -3), (x + 4, E_, 1.2)) for x in (-H, H, -E_, E_)], *[((-E_, y - 4, -3), (E_, y + 4, 1)) for y in (-H, H, -E_, E_)])
# ---------------------------------------------------------------- the island: a ring of 1600 x 1600
A, B = 800, H + 16
for lo, hi in (((-A, B), (A, A)), ((-A, -A), (A, -B)), ((-A, -B), (-B, B)), ((B, -B), (A, B))): g.block((*lo, -64), (*hi, 0), PAVE)
for lo, hi in (((-A, A - 14), (A, A)), ((-A, -A), (A, -A + 14)), ((-A, -A + 14), (-A + 14, A - 14)), ((A - 14, -A + 14), (A, A - 14))): g.block((*lo, 0), (*hi, 40), MARBLE); rim((*lo, 0), (*hi, 40)); g.block((*lo, 45), (*hi, 700), CLIP)
C = 950
for lo, hi in (((-C, A), (C, C)), ((-C, -C), (C, -A)), ((-C, -A), (-A, A)), ((A, -A), (C, A))): g.block((*lo, -80), (*hi, -44), MARBLE); rim((*lo, 0), (*hi, -50.5), 4)        # the gold ends 1.5 under the marble: at the same height both flicker
ro = art.ring(-C + 6, -C + 6, C - 6, C - 6, 36, 4, .02, cut=1.3); low, tip = art.under(ro, -78, 1050, 6); hole = lambda z: [(x * .56, y * .56, z) for x, y in ro]
art.loft(g, (0, 0, -420), [hole(-420), hole(-78), [(x, y, -78) for x, y in ro], *low], tip, [IVORY] * (len(low) + 4))        # the rock, with a shaft in the middle: the pit goes down into it
for s in (-1, 1):
    for q in range(-780, 781, 312):
        for x, y in ((q, s * 850), (s * 850, q)): h.column(g, x, y, -44, 390, 20); h.torus(g, (x, y, 372), 34, 4, (0, 0, 1), SHINE, 24, 8)
    for q in range(-840, 841, 280): h.cloud(g, q, s * 960, -96, 180, R, balls=4); h.cloud(g, s * 960, q, -96, 180, R, balls=4)
# the angel stands behind the STAR
g.block((-64, 806, -44), (64, 926, 430), MARBLE); rim((-64, 806, 0), (64, 926, 430), 7); g.prop(h.ANGEL, (0, 866, 435), 270, 1.6); h.torus(g, (0, 866, 965), 56, 6, (0, -.3, 1), SHINE, 40, 10)
for s in (-1, 1): h.wing(g, (s * 74, 880, 350), s, 640)
# our own models (models/set_colors.py): the crystal stands behind the MOON, across from the angel, so high that it shows over the wings of the board. The rest is outside of the wall, only to look at
g.block((-84, -950, -44), (84, -790, 615), MARBLE); rim((-84, -950, 0), (84, -790, 615), 7); g.model("prism", (0, -870, 620), 90, 1.5, solid=False); g.turning("prism_a", "prism_a", (0, -870, 845), "z", 9, size=1.5); g.turning("prism_b", "prism_b", (0, -870, 845), "z", 15, size=1.5, back=True)
g.model("easel", (624, 862, -44), 270, 2.3, solid=False); g.model("easel", (-862, -624, -44), 0, 2.3, solid=False)
for x, y, yaw in ((862, -624, 180), (-624, -862, 90)): g.block((x - 95, y - 75, -44) if yaw == 90 else (x - 75, y - 95, -44), (x + 95, y + 75, 36) if yaw == 90 else (x + 75, y + 95, 36), MARBLE); g.model("paint_pots", (x, y, 36), yaw, 2.1, solid=False)
# ---------------------------------------------------------------- four towers with a sign each: something to turn to
SIGNS = dict(STAR=("...##...", "...##...", "########", ".######.", "..####..", ".######.", ".##..##.", "##....##"), HEART=(".##..##.", "########", "########", "########", ".######.", "..####..", "...##...", "........"),
             MOON=("..####..", ".###....", "###.....", "###.....", "###.....", "####...#", ".######.", "..####.."), BOLT=("...####.", "..####..", ".####...", "#######.", "...###..", "..###...", ".##.....", "#......."))
SIDES = [("STAR", 0, 1, "255 226 24"), ("HEART", 1, 0, "255 60 90"), ("MOON", 0, -1, "120 200 255"), ("BOLT", -1, 0, "190 90 255")]       # north, east, south, west
PADS = []; SIGN_AT = []       # SIGN_AT = the pivot of each sign: a brush without at= turns and moves around its own middle, not around 0 0 0
for k, (n, sx, sy, color) in enumerate(SIDES):
    D, px = 700, 26; face = {(0, 1): 270, (1, 0): 180, (0, -1): 90, (-1, 0): 0}[sx, sy]; right = (sy, -sx)        # right hand of a player in the middle who looks at the sign
    def slab(u0, u1, z0, z1, d0, d1): p = [(sx * d + right[0] * u, sy * d + right[1] * u) for u in (u0, u1) for d in (d0, d1)]; return (min(q[0] for q in p), min(q[1] for q in p), z0), (max(q[0] for q in p), max(q[1] for q in p), z1)
    g.block(*slab(-190, 190, 0, 420, D, D + 24), DARK); g.block(*slab(-246, 246, 420, 440, D - 6, D + 30), MARBLE); gold(slab(-252, 252, 440, 450, D - 12, D + 36), slab(-190, 190, 414, 420, D - 3, D), slab(-190, 190, 0, 6, D - 3, D), slab(-190, -184, 0, 420, D - 3, D), slab(184, 190, 0, 420, D - 3, D))
    for u in (-216, 216): h.column(g, sx * (D + 12) + right[0] * u, sy * (D + 12) + right[1] * u, 0, 420, 18)
    if n != "STAR":        # a fan of feathers and a halo on top
        for front, count, long, wide in ((16, 11, 230, 74), (8, 9, 160, 60), (2, 7, 100, 46)):
            for j in range(count): a = math.radians(12 + 156 * j / (count - 1)); c_, s_ = math.cos(a), math.sin(a); h.blade(g, (sx * (D + front) + right[0] * 26 * c_, sy * (D + front) + right[1] * 26 * c_, 448 + 10 * s_), (right[0] * c_, right[1] * c_, s_), (right[0] * s_, right[1] * s_, -c_), long, wide, 0, 6)
        h.torus(g, (sx * (D - 4), sy * (D - 4), 520), 52, 6, (sx, sy, 0), SHINE, 40, 10)
    q = g.brush(f"sign_{k}", [g.cubes([slab((c - 4) * px + .5, (c - 3) * px - .5, 390 - (r + 1) * px + .5, 390 - r * px - .5, D - 6, D - .5) for r, row in enumerate(SIGNS[n]) for c, q in enumerate(row) if q == "#"], WHITE)], solid=False, color=color); SIGN_AT.append([round(float(v), 3) for v in vec(g.E[q]["a"]["origin"][1])])
    p = lambda z: (sx * (D - 2), sy * (D - 2), z)
    for j in range(3): g.text(("", "COLORS", "")[j], p(152 - 42 * j), face, .6, name=f"screen_{j}", size=64)        # three lines, the script wraps long words
    g.text("press E at the desk", p(26), face, .32, "190 200 230 255", name="screen_info", size=64)
    for j, (u, z, c) in enumerate(((-58, 338, "255 40 40"), (58, 338, "40 90 255"), (-58, 226, "255 220 30"), (58, 226, "40 220 70"))): lo, hi = slab(u - 52, u + 52, z - 52, z + 52, D - 8, D - .5); g.brush(f"pad_{k}_{j}", [g.cube(lo, hi, WHITE)], on=False, color=c); PADS.append([sx * (D - 8) + right[0] * u, sy * (D - 8) + right[1] * u, z, j])     # Simon
# ---------------------------------------------------------------- guard stand in the north west, with the desk
g.block((-790, 520, 0), (-520, 790, 96), MARBLE); gold(((-790, 517, 92), (-517, 523, 97)), ((-523, 517, 92), (-517, 640, 97)))
for i in range(6): g.block((-520, 640, 0), (-520 + 28 * (6 - i), 790, 16 * (i + 1)), MARBLE)
DESKS = [(-560, 560, 96), (560, -560, 0)]
for i, (x, y, z) in enumerate(DESKS): h.desk(g, x, y, z, (315, 135)[i])
# parts that wait under the pit until an order needs them: blocks to climb, boxes to hide in (open on top, 48 wide inside), targets for the decoys
PARK = PIT - 200
for i in range(24): g.brush(f"block_{i}", [g.cube((-29, -29, PARK - 20), (29, 29, PARK + 20), MARBLE), g.cubes([((-30.5, -30.5, PARK + z), (30.5, 30.5, PARK + z + 5)) for z in (-20, 14.6)], GOLD)], on=False, at=(0, 0, PARK))
for i in range(24):
    z0, z1 = PARK - 23, PARK + 23; w = [((-30, -30), (-24, 30)), ((24, -30), (30, 30)), ((-24, -30), (24, -24)), ((-24, 24), (24, 30))]; g.brush(f"box_{i}", [g.cube((*a, z0), (*b, z1), SOFT) for a, b in w] + [g.cubes([((a[0] - 1, a[1] - 1, z), (b[0] + 1, b[1] + 1, z + 4)) for a, b in w for z in (z0, z1 - 3.4)], GOLD)], on=False, at=(0, 0, PARK))
def flyer():        # a box with four small wings
    for s in (-1, 1):
        for k, a in enumerate((50, 22, -8)): t = math.radians(a); h.blade(g, (s * 30, 0, PARK + 14), (s * math.cos(t), 0, math.sin(t)), (s * math.sin(t), 0, -math.cos(t)), 78 - 14 * k, 26, 4, 5, SOFT, n=5)
for i in range(3): g.brush(f"target_{i}", [g.cubes([((-32, -32, PARK - 32), (32, 32, PARK + 32))], WHITE), *own(flyer)], on=False, solid=False, at=(0, 0, PARK))
# ---------------------------------------------------------------- parts of the lasers. Everything is made around (0, 0, 0), hidden, the script puts it into its place
hide = lambda name, meshes: g.brush(name, meshes, on=False, solid=False, at=(0, 0, 0))
def pylon(x, top): h.lathe(g, (x, 0, 0), [(3, top + 16), (9, top + 8), (9, top - 4), (6, top - 8), (5, 9), (11, 6), (11, 1)], [GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD], 12); h.torus(g, (x, 0, top + 22), 9, 1.6, (0, 0, 1), SHINE, 18, 6)
def beam(far, z, core, haze): return [g.cubes([((-far, -1.5, z - 1.5), (far, 1.5, z + 1.5))], WHITE), g.cubes([((-far, -3.4, z - 3.4), (far, 3.4, z + 3.4))], core), g.cubes([((-far, -8, z - 7), (far, 8, z + 7))], haze)]
for i in range(4):
    for n, z, c, c_ in (("low", 14, GREEN, GREEN_), ("high", 58, RED, RED_)): hide(f"{n}_{i}", beam(H, z, c, c_)[1:] + own(lambda: [pylon(s * (H + 8), z) for s in (-1, 1)]))
for i in range(N): hide(f"harp_{i}", [g.cubes([((x - 1.2, -1.2, 5), (x + 1.2, 1.2, 128)) for x in (-24, -12, 0, 12, 24)], SHINE), g.cubes([((-30, -5, 126), (30, 5, 136)), ((-30, -6, 1), (30, 6, 7))], GOLD), g.cubes([((-30, -.6, 7), (30, .6, 126))], STRING)])
hide("spin_low0", beam(640, 14, GREEN, GREEN_)[1:] + own(lambda: pylon(0, 24))); hide("spin_high0", beam(640, 58, RED, RED_)[1:] + own(lambda: pylon(0, 66)))
# crates that fall and stay: solid ones, others only to look at while they fall, and frames that show the place. The pivot is the middle of the lower side
CRATES = dict(n=7, high=48, count=100, air=12); K = H / 7 - .1; hh = CRATES["high"]
def crate(z, solid): return [(g.cube if solid else lambda lo, hi, m: g.cubes([(lo, hi)], m))((-K + 1.3, -K + 1.3, z), (K - 1.3, K - 1.3, z + hh), MARBLE), g.cubes([((-K, -K, z + a), (K, K, z + b)) for a, b in ((1, 6), (hh - 6, hh - .5))], GOLD)] + own(lambda: [h.torus(g, (0, 0, z + hh), 34, 1.6, (0, 0, 1), GOLD, 20, 4), *[h.torus(g, (x * (K - 1.3), y * (K - 1.3), z + hh / 2), 11, 2, (x, y, 0), GOLD, 10, 4) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]])
for i in range(CRATES["count"]): g.brush(f"crate_{i}", crate(PARK, True), on=False, at=(0, 0, PARK))
for i in range(CRATES["air"]):
    hide(f"fall_{i}", crate(0, False))
    hide(f"aim_{i}", [g.cubes([((-K + 1, s * (K - 4) - 3, 0), (K - 1, s * (K - 4) + 3, 3)) for s in (-1, 1)] + [((s * (K - 4) - 2.5, -K + 9, .2), (s * (K - 4) + 2.5, K - 9, 2.8)) for s in (-1, 1)] + [((x * (K - 4) - 1.2, y * (K - 4) - 1.2, 3.5), (x * (K - 4) + 1.2, y * (K - 4) + 1.2, 110)) for x in (-1, 1) for y in (-1, 1)], WHITE), g.cubes([((-K + 9, -K + 9, .6), (K - 9, K - 9, 1.6))], RED_)])
# falling stars: they come all from the same side, so the tail is part of the shape. STAR_WAY = way back up per second
STAR_WAY, STARS = [-250, 170, 560], [9, 4]
def star(k):
    l = math.sqrt(sum(q * q for q in STAR_WAY)); w = [q / l for q in STAR_WAY]; u = [-w[1], w[0], 0]; m = math.hypot(*u); u = [q / m for q in u]; v = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]]; ball(0, 0, 0, 17 * k, 17 * k, 17 * k, SHINE, 12, 6)
    for a in range(0, 360, 45): t = math.radians(a); g_ = (.0 if a % 90 else .0); d = [math.cos(t) * p + math.sin(t) * q for p, q in zip(u, v)]; e = [-math.sin(t) * p + math.cos(t) * q for p, q in zip(u, v)]; h.blade(g, [q * 10 * k for q in d], d, e, (58 if a % 90 == 0 else 36) * k, 20 * k, 0, 7 * k, GOLD, n=4)
    for r0, far in ((15, 420), (8, 620)):
        c = lambda d, r: [tuple(d * w[i] + r * (math.cos(2 * math.pi * j / 12) * u[i] + math.sin(2 * math.pi * j / 12) * v[i]) for i in range(3)) for j in range(12)]; art.loft(g, tuple(q * far * k for q in w), [c(far * k * .97, .6), c(6 * k, r0 * k)], (0, 0, 0), [TAIL] * 3)
for i in range(sum(STARS)): hide(f"star_{i}", own(lambda: star(1.0 if i < STARS[0] else 1.7)))
# sun and shadow: wings that turn above the floor, and a sun over them
WING = dict(half=32, far=440, high=400, sun=640)
def shade():
    for down, count, long, wide in ((0, 9, 380, 120), (9, 8, 262, 92), (17, 7, 160, 66)):
        for j in range(count): a = math.radians(-WING["half"] + 2 + (2 * WING["half"] - 4) * j / (count - 1)); h.blade(g, (60 * math.cos(a), 60 * math.sin(a), -down), (math.cos(a), math.sin(a), 0), (math.sin(a), -math.cos(a), 0), long, wide, 14, 9)
    h.lathe(g, (0, 0, -24), [(20, 44), (46, 30), (46, 18), (20, 0)], GOLD, 20)
for i in range(2): hide(f"shade_{i}", own(shade))
def sun():
    ball(0, 0, 0, 62, 62, 62, SHINE, 20, 10); h.torus(g, (0, 0, 0), 92, 6, (0, 0, 1), GOLD, 48, 10)
    for j in range(16): a = math.radians(22.5 * j); h.blade(g, (100 * math.cos(a), 100 * math.sin(a), 0), (math.cos(a), math.sin(a), 0), (math.sin(a), -math.cos(a), 0), 120 if j % 2 == 0 else 74, 30, 0, 7, GOLD, n=5)
hide("sun0", own(sun))
# a wall of light around the floor while a game runs
g.brush("field", [g.cubes([((-B, s * B - 1, 0), (B, s * B + 1, 90)) for s in (-1, 1)] + [((s * B - 1, -B + 2, 0), (s * B + 1, B - 2, 90)) for s in (-1, 1)], FIELD)], on=False, solid=False, color="255 222 140")
# ---------------------------------------------------------------- light, effects, sounds
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k, (x, y) in enumerate(((-300, -300), (300, -300), (300, 300), (-300, 300))): g.lamp((x, y, 210), 420, 700, "255 236 200", f"live_{k}", True)
for sx in (-1, 1):
    for sy in (-1, 1): g.lamp((sx * 640, sy * 640, 300), 120, 1100, "255 236 206")
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf")
for i in range(8): g.fx(f"spark_{i}", "particles/explosions_fx/bumpmine_detonate_sparks.vpcf")
g.sound("beep", "ui/counter_beep", volume=.8); g.sound("go", "ui/counter_beep_done", volume=1.0); g.sound("order", "ui/armsrace_kill_01", volume=.6); g.sound("good", "ui/xp_star_ticker_01", volume=.6); g.sound("bad", "ui/armsrace_level_down", 1200, .8); g.sound("drop", "physics/glass/glass_sheet_break1", volume=.8)
g.sound("win", "ui/armsrace_level_up_e", volume=.9); g.sound("party", "ui/chickens/photobooth_fx_confetti_01", volume=.7); g.sound("level", "ui/xp_milestone_01", volume=.7); g.sound("shuffle", "ui/armsrace_knife_reached_swish", volume=.8); [g.sound(f"tone{i}", "ui/counter_beep", volume=.9, pitch=q) for i, q in enumerate((.7, .9, 1.15, 1.45))]; g.sound("pop", "ui/armsrace_kill_02", volume=.5); g.sound("click", "ui/menu_accept", 500, .6)
g.sound("laser", "ambient/common/energy/zap2", 2600, .5, 1.1); g.sound("harp", "ambient/common/tones/brass_bell_c", 2600, .6, 1.5); g.sound("smash", "physics/concrete/boulder_impact_hard4", 2200, .8, .9); g.sound("star", "physics/glass/glass_sheet_break1", 2200, .8, .8); g.sound("fly", "ambient/common/wind/wind_gust_02", 1300, .5, 1.6); g.sound("sweep", "ambient/common/wind/wind_gust_05", 2600, .9); g.sound("burn", "ambient/common/energy/zap3", 2600, .6)
g.hud("colors", layout(), style())
g.b.probe((-900, -900, PIT - 20), (900, 900, 700), 64); g.b.cubemap((0, 0, 120), (-1000, -1000, -20), (1000, 1000, 1000), 1); g.b.cubemap((0, 0, PIT / 2), (-H, -H, PIT), (H, H, -20), 2)

def materials():
    import numpy as np; from PIL import Image
    art.materials(); h.materials(); lit("dark", (30, 38, 56), line=1); glow("white"); glow("co_field", (1, 1, 1), alpha=.10); glow("co_tail", (1., .84, .45), alpha=.34)
    glow("co_green", (.45, 1., .55)); glow("co_green_a", (.15, 1., .35), alpha=.3); glow("co_red", (1., .5, .55)); glow("co_red_a", (1., .1, .2), alpha=.3); glow("co_string", (1., .82, .4), alpha=.2)
    # one cell of stained glass: a cut edge (light from the upper left), clouds in the glass, a soft streak of light. The golden frame lies on top of it
    n = 256; y, x = (np.mgrid[:n, :n] + .5) / (n / 2) - 1; q = np.maximum(abs(x), abs(y)); side = np.where(abs(x) > abs(y), np.where(x < 0, .06, -.16), np.where(y < 0, .10, -.22)); v = .93 - .10 * np.hypot(x, y) ** 2 + .07 * (art.noise(n, 31, 1.7) - .5) * 2; streak = np.exp(-((x + y * .8 + .35) / .16) ** 2) * .07 + np.exp(-((x + y * .8 - .05) / .05) ** 2) * .05
    v = np.where(q > .80, v + side, v + streak); v = np.where(abs(q - .80) < .012, v * .82, v); glow("co_glass", picture=Image.fromarray(np.clip(v[..., None] * 255, 0, 255).astype("u1").repeat(3, 2)))
if __name__ == "__main__":
    if "--script" not in sys.argv: materials()
    T = [(-280 + 80 * (i % 8), -560 - 80 * (i // 8), 4, 90) for i in range(16)]; CT = [(-740 + 60 * (i % 4), 560 + 60 * (i // 4), 100, 315) for i in range(12)]
    g.finish(dict(n=N, size=S, pit=PIT, rim=RIM, colors=[[n, *c] for n, c in COLORS], signs=[n for n, *_ in SIDES], signAt=SIGN_AT, signColors=[[int(q) for q in c.split()] for *_, c in SIDES], pads=PADS, park=PARK, crates=CRATES, stars=STARS, starWay=STAR_WAY, wing=WING, hidden=[["low_", 4], ["high_", 4], ["harp_", N], ["spin_low", 1], ["spin_high", 1], ["crate_", CRATES["count"]], ["fall_", CRATES["air"]], ["aim_", CRATES["air"]], ["star_", sum(STARS)], ["shade_", 2], ["sun", 1]], desks=[[x, y, z + 42] for x, y, z in DESKS], out=[[-500 + 100 * i, -640, 4] for i in range(11)]), T, CT, moon=h.SUN, sun=(52, 128))

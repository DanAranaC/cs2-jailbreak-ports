"""Dodge course, own test map: a platform of 520 x 400 that seems to fly along x. It stands still: rings of light, columns and everything dangerous come to it. The script moves them, here are only the shapes. Look: heaven.py.
    python build_dodge.py [--script]      then build.sh dodge"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, P2
g = Game("dodge"); R = random.Random(33); CLIP = "materials/tools/toolsplayerclip.vmat"; WHITE, GLOW = M("white"), M("la_haze")
X, Y, LANES, RAMS, ROWS, LOGS, BLADES, STONES = 260, 200, 5, 4, 10, 10, 8, 9; LANE = 2 * Y / LANES; RAM = 2 * X / RAMS; ARM, FAR, LOOP = 520, 1500, 3600; POOL = [30, 22, 22]
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k
def gold(lo, hi): g.b.link(g.cubes([(lo, hi)], GOLD))
# ---------------------------------------------------------------- the platform
g.block((-X, -Y, -30), (X, Y, 0), PAVE); gold((-X - 6, -Y - 6, -42), (X + 6, Y + 6, -30.4))
E = .6        # a bit over the edge: at the same place it flickers
for lo, hi in (((-X - E, -Y - E), (X + E, -Y + 5)), ((-X - E, Y - 5), (X + E, Y + E)), ((-X - E, -Y + 5), (-X + 5, Y - 5)), ((X - 5, -Y + 5), (X + E, Y - 5))): gold((*lo, -.6), (*hi, .8))
h.disc(g, (0, 0), 120, -.6, .7, PLAZA, GOLD, 40, True, physics="none"); g.brush("fence", [g.cube(lo, hi, CLIP) for lo, hi in (((-X - 12, -Y - 12, 0), (X + 12, -Y - 2, 500)), ((-X - 12, Y + 2, 0), (X + 12, Y + 12, 500)), ((-X - 12, -Y - 2, 0), (-X - 2, Y + 2, 500)), ((X + 2, -Y - 2, 0), (X + 12, Y + 2, 500)))], on=False)
art.island(g, art.ring(-X - 20, -Y - 20, X + 20, Y + 20, 28, 3, .03, cut=1.3), -42.5, 520, 14, IVORY, rock=IVORY); g.model("swan", (X + 96, 0, -118), 0, 1.15, solid=False); h.cloud(g, X + 96, 0, -140, 150, R, balls=5)
for s in (-1, 1): h.cloud(g, -X - 40, s * 130, -90, 170, R, balls=5); g.model("crystals", (-X - 34, s * 130, -56), 90, .8, solid=False)
# ---------------------------------------------------------------- what comes. All made around 0 0 0 = its place on the floor
NAMES = []
def thing(name, meshes, color="255 255 255"): NAMES.append(name); g.brush(name, meshes, on=False, solid=False, color=color, at=(0, 0, 0))
def along_y(half, r, z, mat, n=16, e=0):
    xz = lambda q, y: [(q * math.sin(2 * math.pi * j / n), y, z + q * math.cos(2 * math.pi * j / n)) for j in range(n)]; return art.loft(g, (0, -half, z), [xz(r, y) for y in (-half, half)], (0, half, z), [mat] * 3)
W = LANE / 2 - 4
for i in range(POOL[0]): thing(f"column_{i}", own(lambda: h.lathe(g, (0, 0, 0), [(W, 158), (W, 146), (27, 134), (24, 128), (24, 26), (28, 22), (28, 14), (W, 10), (W, 0)], [GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD, MARBLE], 20)))
for i in range(POOL[1]): thing(f"hurdle_{i}", [g.cubes([((-12, -W, 1), (12, W, 12))], MARBLE), g.cubes([((-14, -W - 1, 11), (14, W + 1, 16))], GOLD)])
for i in range(POOL[2]): thing(f"beam_{i}", [g.cubes([((-12, -W, 62), (12, W, 118))], MARBLE), g.cubes([((-14, -W - 1, 58), (14, W + 1, 64)), ((-14, -W - 1, 116), (14, W + 1, 124))], M("do_violet"))])
def log():
    along_y(Y + 14, 7.4, 0, MARBLE, 14)
    for y in (-Y - 14, -Y / 2, 0, Y / 2, Y + 14): along_y_ring(y)
def along_y_ring(y): xz = lambda q, d: [(q * math.sin(2 * math.pi * j / 14), y + d, q * math.cos(2 * math.pi * j / 14)) for j in range(14)]; art.loft(g, (0, y - 6, 0), [xz(8.4, -6), xz(8.4, 6)], (0, y + 6, 0), [GOLD] * 3)
for i in range(LOGS): thing(f"log_{i}", own(log)); thing(f"bar_{i}", own(lambda: (along_y(Y + 14, 4, 62, WHITE, 10), along_y(Y + 14, 8, 62, GLOW, 12))), "190 90 255")
for k in range(RAMS):
    r = RAM / 2 - 8; thing(f"ram_{k}", [g.cubes([((-r, -Y, 8), (r, Y, 150))], MARBLE), g.cubes([((-r - 2, -Y - 2, 1), (r + 2, Y + 2, 9)), ((-r - 2, -Y - 2, 74), (r + 2, Y + 2, 82)), ((-r - 2, -Y - 2, 150), (r + 2, Y + 2, 160)), *[((-9, y - 9, 160), (9, y + 9, 700)) for y in (-120, 120)]], GOLD)])
    thing(f"stripe_{k}", [g.cubes([((-RAM / 2 + 4, -Y + 6, .9), (RAM / 2 - 4, -Y + 14, 2)), ((-RAM / 2 + 4, Y - 14, .9), (RAM / 2 - 4, Y - 6, 2)), ((-RAM / 2 + 4, -Y + 15, .9), (-RAM / 2 + 12, Y - 15, 2)), ((RAM / 2 - 12, -Y + 15, .9), (RAM / 2 - 4, Y - 15, 2)), *[((-RAM / 2 + 16, y - 7, .9), (RAM / 2 - 16, y + 7, 1.8)) for y in range(-150, 151, 50)]], WHITE)])
n_, p_, _ = next(iter(box((0, 0, 0), (1, 1, 1)))); a_, b_ = [[p_[k][m] - p_[0][m] for m in range(3)] for k in (1, 2)]; CCW = sum(q * w for q, w in zip((a_[1] * b_[2] - a_[2] * b_[1], a_[2] * b_[0] - a_[0] * b_[2], a_[0] * b_[1] - a_[1] * b_[0]), n_)) > 0        # which way round does a face go here?
def blade():        # the pivot is 0 0 0, the moon hangs ARM below
    g.b.link(g.cubes([((-3, -3, -ARM + 40), (3, 3, -20))], GOLD)); h.torus(g, (0, 0, 0), 34, 5, (1, 0, 0), SHINE, 28, 8); n = 20; a = [math.radians(200 + 140 * i / n) for i in range(n + 1)]
    outer = [(56 * math.cos(t), -ARM + 14 + 56 * math.sin(t)) for t in a]; inner = [(q * .97, -ARM + 42 - (1 - (q / 53) ** 2) * 12) for q, _ in outer]; faces = []
    def face(pts, way):        # flat faces with their own normal: a loft makes ridges here
        u, v = [[pts[k][m] - pts[0][m] for m in range(3)] for k in (1, 2)]; q = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); l = math.hypot(*q); d = sum(m * w for m, w in zip(q, way)); faces.append((tuple(m / l * (1 if d > 0 else -1) for m in q), pts if (d > 0) == CCW else pts[::-1], 0))
    for (o0, o1, i0, i1) in zip(outer, outer[1:], inner, inner[1:]):
        for x in (-7, 7): face([(x * .3, *o0), (x * .3, *o1), (x, *i1), (x, *i0)], (x, 0, 0))        # sharp below, thick above
        face([(-2.1, *o0), (-2.1, *o1), (2.1, *o1), (2.1, *o0)], (0, o0[0] + o1[0], o0[1] + o1[1] + 2 * ARM - 28)); face([(-7, *i0), (-7, *i1), (7, *i1), (7, *i0)], (0, 0, 1))
    for o, i, w in ((outer[0], inner[0], -1), (outer[-1], inner[-1], 1)): face([(-2.1, *o), (2.1, *o), (7, *i), (-7, *i)], (0, w, 0))
    g.b.link(g.b.mesh(faces, [GOLD], "none"))
for i in range(BLADES): thing(f"blade_{i}", own(blade))
def stone(k):
    Q = random.Random(50 + k); n = 14; art.loft(g, (0, 0, 100), [[(52 * math.sin(math.pi * i / 8) * Q.uniform(.88, 1.02) * math.cos(2 * math.pi * j / n), 52 * math.sin(math.pi * i / 8) * Q.uniform(.88, 1.02) * math.sin(2 * math.pi * j / n), 50 + 50 * math.cos(math.pi * i / 8)) for j in range(n)] for i in range(1, 8)], (0, 0, 0), [IVORY] * 8)
for k in range(STONES): thing(f"stone_{k}", own(lambda: stone(k))); thing(f"ring_{k}", own(lambda: (h.arc(g, 50, 57, 0, 360, .9, 2.2, WHITE, physics="none"), h.arc(g, 20, 25, 0, 360, .9, 2.2, WHITE, physics="none"))))
# what flies past: rings of light around the platform, columns on both sides
SCENERY = []
for i in range(4): n = f"fly_ring_{i}"; q = own(lambda: (h.torus(g, (0, 0, 0), 430, 9, (1, 0, 0), SHINE, 72, 10), [h.lathe(g, (0, 430 * math.cos(math.radians(a)), 430 * math.sin(math.radians(a)) - 26), [(1, 52), (15, 30), (15, 22), (1, 0)], GOLD, 10) for a in range(0, 360, 45)])); g.brush(n, q, solid=False, at=(0, 0, 0)); SCENERY.append(dict(n=n, x=LOOP / 4 * i, y=0, z=40, turn=9 if i % 2 else -9))
for i in range(6):
    for s in (-1, 1): n = f"fly_col_{i}_{(s + 1) // 2}"; g.brush(n, own(lambda: (h.column(g, 0, 0, 0, 420, 24), h.torus(g, (0, 0, 446), 34, 4, (0, 0, 1), SHINE, 24, 8), h.cloud(g, 0, 0, -14, 150, random.Random(i), balls=4))), solid=False, at=(0, 0, 0)); SCENERY.append(dict(n=n, x=LOOP / 6 * i + 300 + 60 * s, y=s * 500, z=-300))
for s in (-1, 1):        # clouds hide where the rings come from and go to
    for y in range(-520, 521, 208): h.cloud(g, s * 1880, y, -160 + 60 * (abs(y) < 300), 400, R, balls=6)
T = h.terrace(g, -590, R); LINES = h.board(g, 690, R)
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((-160 if k % 2 else 160, -120 if k < 2 else 120, 300), 280, 900, "255 250 235", f"live_{k}", True)
h.finale(g)
for n, f, far, v, p in (("wave", "ui/armsrace_level_up_e", 5000, .4, 1.2), ("free", "ui/counter_beep_done", 5000, .5, 1.5), ("boom", "ui/armsrace_kill_01", 4000, .8, .45)): g.sound(n, f, far, v, p)
extra, css = ui.survive("PART")
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("walls", "WALLS"), ("logs", "LOGS"), ("rams", "PRESSES"), ("blades", "BLADES"), ("stones", "STONES"), ("mix", "LOGS + STONES")); g.hud("dodge", ui.layout("dodge", "DODGE COURSE", 6, 8, 4, extra, TESTS, room=True), ui.style(css))
g.b.probe((-840, -1120, -40), (840, 740, 560), 80); g.b.probe((-840, -560, -340), (840, 560, -40), 160); g.b.probe((-1900, -560, -320), (-840, 560, 560), 160); g.b.probe((840, -560, -320), (1900, 560, 560), 160); g.b.cubemap((0, -200, 300), (-1950, -1250, -400), (1950, 800, 1100), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); lit("do_violet", (150, 90, 215), line=1); glow("white"); glow("la_haze", alpha=.22); art.materials(); h.materials()
    g.finish(dict(x=X, y=Y, lanes=LANES, rams=RAMS, rows=ROWS, logs=LOGS, blades=BLADES, stones=STONES, pool=POOL, arm=ARM, far=FAR, loop=LOOP, scenery=SCENERY, things=NAMES, low=-200, watch=T["watch"], room=T["room"], desks=T["desks"], lines=LINES), T["spawn_t"], T["spawn_ct"], moon=h.SUN, sun=(52, 128))

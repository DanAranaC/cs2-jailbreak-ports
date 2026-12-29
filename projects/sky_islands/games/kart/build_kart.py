"""Kart race, own test map: a road in the clouds, about 19000 units around, 360 wide. The script knows it as a ring of points and drives the karts, nothing here is solid but the terrace. Look: heaven.py.
    python build_kart.py [--script]      then build.sh kart"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, P2
g = Game("kart"); R = random.Random(55); KARTS, HALF, LINE = 16, 180, -150
# the middle of the road. It starts at 0 LINE and runs to +x
WAY = [(0, LINE, 0), (1000, LINE, 0), (2000, LINE, 0), (2950, 150, 30), (3400, 950, 130), (3100, 1800, 260), (2250, 2150, 340), (1450, 1800, 300), (700, 1500, 190), (150, 2050, 90), (650, 2850, 60), (1500, 3400, 150), (1150, 4200, 280), (200, 4350, 330), (-650, 3850, 250), (-1050, 3000, 120), (-1150, 2100, 60), (-1800, 1500, 110), (-2700, 1750, 200), (-3450, 1250, 230), (-3400, 350, 120), (-2700, LINE - 20, 20), (-1800, LINE, 0), (-900, LINE, 0)]
def spline(step=60):
    n = len(WAY); fine = []
    for i in range(n):
        a, b, c, d = (WAY[(i + k) % n] for k in (-1, 0, 1, 2))
        for q in range(40): t = q / 40; fine.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(3)))
    long = [0]; [long.append(long[-1] + math.dist(fine[i], fine[(i + 1) % len(fine)])) for i in range(len(fine))]; m = round(long[-1] / step); out = []; j = 0
    for i in range(m):
        s = long[-1] * i / m
        while long[j + 1] <= s: j += 1
        t = (s - long[j]) / (long[j + 1] - long[j]); p, q = fine[j], fine[(j + 1) % len(fine)]; out.append(tuple(round(p[k] + (q[k] - p[k]) * t, 2) for k in range(3)))
    return out, long[-1]
ROAD, LONG = spline(); ROAD = ROAD[6:] + ROAD[:6]; X0 = ROAD[0][0]; N = len(ROAD); way = lambda i: math.atan2(ROAD[(i + 1) % N][1] - ROAD[i - 1][1], ROAD[(i + 1) % N][0] - ROAD[i - 1][0]); at = lambda i, side, up=0: (ROAD[i % N][0] - math.sin(way(i % N)) * side, ROAD[i % N][1] + math.cos(way(i % N)) * side, ROAD[i % N][2] + up)
turn = [math.remainder(way((i + 3) % N) - way((i - 3) % N), 2 * math.pi) / 360 for i in range(N)]; SHARP = 1 / max(map(abs, turn)); near_ = min(math.dist(ROAD[i][:2], ROAD[j][:2]) for i in range(N) for j in range(i + 14, N) if N - j + i > 14); print(f"road {LONG:.0f} long, {N} points, sharpest curve radius {SHARP:.0f}, other parts at least {near_:.0f} away"); assert SHARP > HALF + 60 and near_ > 2 * HALF + 40
def tube(section, mats, a=0, b=None):
    """a body along the road. section = corners (side, up), clockwise seen along the way. mats = one per side. a, b = from which point to which, None = the whole ring"""
    m = len(section); names = list(dict.fromkeys(mats)); ring_ = b is None; ids = range(N) if ring_ else range(a, b); f = []; P = lambda i, k: at(i, *section[k % m])
    def put(q, name): n = normal(q); f.append((n, q, names.index(name), art.wrap(n, 512 if name in (PAVE, MARBLE) else 256)))
    for i in ids:
        for k in range(m): q = [P(i, k), P(i, k + 1), P(i + 1, k + 1), P(i + 1, k)]; put([q[2], q[1], q[0]], mats[k]); put([q[3], q[2], q[0]], mats[k])
    if not ring_: put([P(a, k) for k in range(m)], mats[0]); put([P(b, k) for k in range(m)][::-1], mats[0])
    return g.b.mesh(f, names, "none", smooth=.5)
flat = lambda s0, s1, z0, z1: [(s0, z1), (s0, z0), (s1, z0), (s1, z1)]        # as a section: down on the left side, under it, up on the right, over the top
for c in range(12): a, b = N * c // 12, N * (c + 1) // 12; g.b.link(tube(flat(HALF, -HALF, -22, 0), [MARBLE, MARBLE, MARBLE, PAVE], a, b)); [g.b.link(tube(flat(s + 9, s - 9, -30, 7), [GOLD] * 4, a, b)) for s in (HALF + 9.1, -HALF - 9.1)]
for i in range(2, N, 4): [h.lathe(g, at(i, s, -60), [(.1, 30), (30, 26), (22, 0), (.1, -26)], GOLD, 8) for s in (HALF - 30, -HALF + 30)]
g.brush("rails", [tube([(s + 4 * math.cos(math.pi / 3 * k), 38 + 4 * math.sin(math.pi / 3 * k)) for k in range(6)][::-1], [SHINE] * 6) for s in (HALF + 6, -HALF - 6)] + [g.cubes([((x - 3, y - 3, z + 6), (x + 3, y + 3, z + 40)) for i in range(0, N, 2) for s in (HALF + 6, -HALF - 6) for x, y, z in [at(i, s)]], GOLD)], solid=False)
# start line, arrows, a gate over the line
g.b.link(g.cubes([((X0 - 23.9 + 24 * a, LINE - HALF + 6.1 + 24 * b, .3), (X0 + 24 * a - .1, LINE - HALF + 29.9 + 24 * b, 1.4)) for a in range(2) for b in range(14) if (a + b) % 2], M("dark"))); g.b.link(g.cubes([((X0 - 23.9 + 24 * a, LINE - HALF + 6.1 + 24 * b, .3), (X0 + 24 * a - .1, LINE - HALF + 29.9 + 24 * b, 1.4)) for a in range(2) for b in range(14) if not (a + b) % 2], M("white")))
for s in (-1, 1): h.column(g, X0, LINE + s * (HALF + 50), -60, 380, 24); h.torus(g, (X0, LINE + s * (HALF + 50), 350), 40, 4, (0, 0, 1), SHINE, 28, 8)
g.b.link(g.cubes([((X0 - 9, LINE - HALF - 40, 236), (X0 + 9, LINE + HALF + 40, 304))], M("dark"))); g.b.link(g.cubes([((X0 - 12, LINE - HALF - 40, z), (X0 + 12, LINE + HALF + 40, z + 8)) for z in (228, 304)], GOLD)); g.text("START", (X0 - 10.5, LINE, 270), 180, .75, "255 205 100 255", "", 64); g.text("FINISH", (X0 + 10.5, LINE, 270), 0, .75, "255 205 100 255", "", 64)
PADS = [at(i, s) for i, s in ((int(N * .09), 70), (int(N * .30), -80), (int(N * .47), 60), (int(N * .62), -60), (int(N * .74), 70), (int(N * .9), -70))]; IDS = [int(N * q) for q in (.09, .30, .47, .62, .74, .9)]
def arrow(p, i):
    a = way(i); up = (ROAD[(i + 1) % N][2] - ROAD[i - 1][2]) / math.dist(ROAD[(i + 1) % N][:2], ROAD[i - 1][:2]); q = lambda u, v, z: (p[0] + u * math.cos(a) - v * math.sin(a), p[1] + u * math.sin(a) + v * math.cos(a), p[2] + u * up + z); out = []
    for d in (-34, 0, 34):
        for s in (-1, 1): c = [(d - 14, s * 40), (d + 4, s * 40), (d + 26, 0), (d + 8, 0)]; c = c if s < 0 else c[::-1]; lo, hi = [q(*k, .6) for k in c], [q(*k, 2.4) for k in c]; f = [(normal(hi), hi, 0), (normal(lo[::-1]), lo[::-1], 0)] + [(normal(w), w, 0) for k in range(4) for w in [[lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]]]]; out.append(g.b.mesh(f, [M("ka_pad")], "none"))
    return out
g.brush("pads", [m for p, i in zip(PADS, IDS) for m in arrow(p, i)], solid=False)
# ---------------------------------------------------------------- karts: own models, the script moves them
for i in range(KARTS):
    g.b.point(dict(classname="prop_dynamic", targetname=f"kart_{i}", model=f"models/sky/kart_{i % 8}.vmdl", solid=0, disableshadows=0, StartDisabled=1, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), (0, 0, -900))
    def jet():
        for s in (-1, 1): art.loft(g, (-100, s * 13, 9), [[(x, s * 13 + r * math.cos(math.pi / 4 * j), 9 + r * math.sin(math.pi / 4 * j)) for j in range(8)] for x, r in ((-78, 2.4), (-56, 5), (-40, 5.5))], (-34, s * 13, 9), [M("ka_jet")] * 4)
    n = len(g.b.kids); jet(); q = g.b.kids[n:]; del g.b.kids[n:]; g.brush(f"jet_{i}", q, on=False, solid=False, at=(0, 0, 0))
# ---------------------------------------------------------------- the world around it
T = h.terrace(g, -430, R); LINES = h.board(g, 330, R)
def islet(x, y, z, w, seed): art.island(g, art.ring(x - w, y - w, x + w, y + w, 22, seed, .12, cut=1.1), z, w * 1.6, seed, IVORY, rock=IVORY)
SPOTS = [(2350, 1000, 60, 260, "windmill", 1.6), (700, 2150, 40, 200, "crystals", 2.2), (300, 3400, 100, 260, "ice_castle", 1.5), (-1900, 700, 0, 300, "fish_fountain", 1.7), (-2500, 2600, 60, 260, "angel_seraph", 2.0), (2600, 3000, 80, 260, "prism", 2.4), (-600, 1300, 30, 200, "swan", 2.2)]
for i, (x, y, z, w, m, size) in enumerate(SPOTS):
    d = min(math.dist((x, y), p[:2]) for p in ROAD); assert d > HALF + w + 20, (m, d, w); islet(x, y, z, w, 60 + i); g.model(m, (x, y, z), math.degrees(math.atan2(-y, -x)), size, solid=False); [h.cloud(g, x + w * math.cos(a), y + w * math.sin(a), z - 50, w * .7, R, balls=4) for a in (1, 2.9, 5)]
for i in range(6, N, 12): p = at(i, (HALF + 190) * (1 if i % 24 < 12 else -1), -170 - 60 * R.random()); all(math.dist(p[:2], q[:2]) > HALF + 150 for q in ROAD) and h.cloud(g, *p, R.uniform(240, 380), R, balls=5)
for i in range(10, N, 40): x, y, z = ROAD[i]; h.torus(g, (x, y, z + 40), 300, 8, (math.cos(way(i)), math.sin(way(i)), 0), SHINE, 64, 8)
art.sky(g, (0, 1900), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((-340 if k % 2 else 340, -560 if k < 2 else -800, 300), 280, 900, "255 250 235", f"live_{k}", True)
h.finale(g)
for n, f, far, v, p in (("bump", "ui/armsrace_kill_01", 260, .5, .7), ("fall", "ui/armsrace_kill_01", 260, .7, .5), ("boost", "ui/armsrace_level_up_e", 260, .45, 1.6), ("lap", "ui/counter_beep_done", 260, .7, 1.3)): g.sound(n, f, far, v, p)
extra = f'<Panel id="run" class="Run Off" hittest="false"><Panel class="Row_">{ui.T("place", "Place")}{ui.T("of", "Of")}</Panel>{ui.T("lap", "Lap")}{ui.T("time", "Time")}<Panel class="Row_">{ui.T("speed", "Speed")}<Label class="Of" text="KM/H" /></Panel><Panel id="slide" class="Slide Off" /></Panel>'
css = """.Run { horizontal-align: right; vertical-align: center; margin-right: 40px; padding: 14px 22px; flow-children: down; width: 230px; BOX }
.Run.Off { visibility: collapse; }
.Row_ { flow-children: right; }
.Place { font-size: 74px; font-weight: bold; color: #ffd86a; }
.Of { font-size: 22px; color: #b9c0d8; vertical-align: bottom; margin-bottom: 12px; margin-left: 8px; }
.Lap { font-size: 32px; font-weight: bold; }
.Time { font-size: 28px; color: #b9c0d8; }
.Speed { font-size: 42px; font-weight: bold; }
.Slide { width: 180px; height: 12px; margin-top: 6px; background-color: #6fa8ff; }
.Slide.Off { visibility: collapse; }
.Slide.One { background-color: #ffb03a; }
.Slide.Two { background-color: #ff4fd0; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("last", "MY LAST LAP"), ("boost", "BOOST"), ("auto", "DRIVE FOR ME")); g.hud("kart", ui.layout("kart", "KART RACE", 5, 7, 4, extra, TESTS, room=True), ui.style(css))
g.b.probe((-840, -970, -40), (840, -420, 460), 80); g.b.probe((-3800, -420, -160), (3700, 4700, 640), 320); g.b.cubemap((0, -600, 300), (-3900, -1250, -400), (3900, 4800, 1100), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); glow("ka_pad", (1, .72, .2)); glow("ka_jet", (.45, .85, 1)); art.materials(); h.materials()
    g.finish(dict(road=ROAD, half=HALF, karts=KARTS, pads=[[round(v, 1) for v in p] for p in PADS], low=-300, watch=T["watch"], room=T["room"], desks=T["desks"], lines=LINES), T["spawn_t"], T["spawn_ct"], moon=h.SUN, sun=(52, 128))

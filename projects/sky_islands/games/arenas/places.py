"""The five big arenas of Arenas, one fight at a time, the others watch from the gallery around it. Used by build_arenas.py.
PLACES = pure numbers around the middle of each arena, the same from both sides (turned by 180 degrees), checked by the simulator. build(g, place) makes the walls, the gallery and the look."""
import math, random
from common import *
import art, heaven as h
from heaven import MARBLE, GOLD, PAVE, IVORY, SHINE
H, GAL, DEEP = 440, 200, 100          # half of the inside, height of the gallery, how wide it is
CLIP = "materials/tools/toolsplayerclip.vmat"; ICE, ROOF, DARK = M("h_ice"), M("h_roof"), M("dark")
both = lambda boxes: boxes + [(-b[2], -b[3], -b[0], -b[1], *b[4:]) for b in boxes]          # x0, y0, x1, y1, z0, z1, material
spots = lambda points: points + [(-x, -y) for x, y in points]
middle_out = lambda xs: sorted(xs, key=lambda x: (abs(x), x))

def maze(seed=4, n=8, size=110, high=128, more=.3):
    """n x n fields, every field can be reached, the same from both sides. more = so many of the other walls are gone too: no long dead ends"""
    R = random.Random(seed); walls = [(a, x, y) for x in range(n) for y in range(n) for a in (0, 1) if (x if a == 0 else y) < n - 1]; R.shuffle(walls); up = set(walls); root = list(range(n * n))
    def find(i):
        while root[i] != i: i = root[i]
        return i
    turned = lambda w: (w[0], n - 1 - w[1] - (w[0] == 0), n - 1 - w[2] - (w[0] == 1)); ends = lambda w: (w[1] * n + w[2], (w[1] + (w[0] == 0)) * n + w[2] + (w[0] == 1))
    for w in walls:
        if w in up and find(ends(w)[0]) != find(ends(w)[1]):
            for v in (w, turned(w)):
                up.discard(v); a, b = (find(i) for i in ends(v)); root[a] = b
    for w in walls:
        if w in up and R.random() < more / 2: up.discard(w); up.discard(turned(w))
    out = []; half = n * size / 2
    for a in (0, 1):          # walls in one line become one piece. The two directions are not equally high: no flickering where they cross
        for k in range(n - 1):
            i = 0
            while i < n:
                j = i
                while j < n and (a, *((k, j) if a == 0 else (j, k))) in up: j += 1
                if j > i:
                    c, lo, hi = (k + 1) * size - half, max(i * size - half - 7, -half), min(j * size - half + 7, half); out.append((c - 7, lo, c + 7, hi, 0, high, MARBLE) if a == 0 else (lo, c - 7, hi, c + 7, 0, high - 2, MARBLE))
                i = j + 1
    fields = [((x + .5) * size - half, (y + .5) * size - half) for x in range(n) for y in range(n)]; return out, fields

LINE = [(x, 400) for x in middle_out(range(-300, 301, 75))]
M_WALLS, M_FIELDS = maze()
PLACES = [
    dict(name="SKY BRIDGE", at=(-1850, 1250), open=True, line=[(x, 412) for x in middle_out(range(-240, 241, 60))],
        floor=both([(-300, 330, 300, 440, -24, 0, MARBLE), (250, -330, 300, 0, -24, 0, MARBLE), (250, 0, 300, 330, -24, 0, MARBLE), (80, -32, 250, 32, -24, 0, MARBLE)]) + [(-80, -330, 80, 330, -24, 0, PAVE)],
        boxes=both([(-130, 366, -70, 382, 0, 56, MARBLE), (70, 366, 130, 382, 0, 56, MARBLE), (28, 170, 80, 188, 0, 76, MARBLE)]) + [(-30, -9, 30, 9, 0, 76, MARBLE)],
        more=spots([(0, 270), (-40, 120), (275, 200), (275, 80), (165, 0), (-275, 360), (0, 60)])),
    dict(name="MOON TOWERS", at=(-1850, -1250), moon=True, line=LINE,
        boxes=[(-60, -60, 60, 60, 0, 150, MARBLE)] + both([(190, 90, 310, 210, 0, 100, MARBLE), (-310, 90, -190, 210, 0, 100, MARBLE), (-60, 250, 60, 330, 0, 60, MARBLE), (350, -40, 420, 40, 0, 60, MARBLE)]),
        more=spots([(130, 0), (130, 150), (-130, 150), (250, 280), (-250, 280), (395, 120), (250, 0)])),
    dict(name="THE MAZE", at=(-3050, 1250), line=[(x, 385) for x in middle_out([-385 + 110 * i for i in range(8)])], boxes=M_WALLS, more=[f for f in M_FIELDS if abs(f[1]) < 380]),
    dict(name="ICE HALL", at=(-3050, -1250), ice=True, line=LINE, ground=ICE,
        boxes=[(-70, -12, 70, 12, 0, 112, ICE)] + both([(-270, 110, -170, 134, 0, 112, ICE), (170, 110, 270, 134, 0, 112, ICE), (-32, 226, 32, 250, 0, 52, ICE), (330, -44, 354, 44, 0, 112, ICE), (120, 300, 180, 324, 0, 52, ICE)]),
        more=spots([(120, 0), (-120, 60), (0, 160), (390, 0), (300, 220), (-300, 220), (390, 260)])),
    dict(name="CLOUD VILLAGE", at=(-2450, 0), line=LINE,
        boxes=both([(-300, 130, -130, 300, 0, 92, IVORY), (130, 130, 300, 300, 0, 92, IVORY), (-306, 124, -124, 306, 92, 100, ROOF), (124, 124, 306, 306, 92, 100, ROOF),          # houses, their roofs, bridges between the roofs
            (-124, 196, 124, 236, 92, 100, MARBLE), (-236, -124, -196, 124, 92, 100, MARBLE), (-364, 186, -306, 244, 0, 48, GOLD), (306, 186, 364, 244, 0, 48, GOLD),          # crates to climb up
            (-290, 262, -254, 296, 100, 160, IVORY), (254, 262, 290, 296, 100, 160, IVORY), (-190, 150, -150, 162, 100, 146, MARBLE)]) + [(-50, -50, 50, 50, 0, 100, MARBLE)],
        more=spots([(0, 100), (100, 0), (0, 340), (400, 100), (-400, 100), (80, 160), (-80, 280)])),
]
for q in PLACES:
    q["starts"] = [[(-x, -y) for x, y in q["line"]], q["line"]]; spots = [p for s in q["starts"] for p in s] + q["more"]; free = [spots.pop(0)]          # all against all: the next one always starts as far as possible from the others
    while spots: p = max(spots, key=lambda p: min(math.dist(p, f) for f in free)); spots.remove(p); free.append(p)
    q["free"] = free; q["seats"] = [(x, s * (H + 58), GAL + 4, -90 * s) for x in range(-400, 401, 100) for s in (1, -1)] + [(s * (H + 58), y, GAL + 4, 90 + 90 * s) for y in range(-400, 401, 100) for s in (1, -1)]

def data():
    """for the script. The first floor of a place without an own one is the whole inside"""
    return [dict(name=q["name"], at=q["at"], half=H, moon=bool(q.get("moon")), ice=bool(q.get("ice")), starts=q["starts"], free=q["free"], seats=[(x + q["at"][0], y + q["at"][1], z, a) for x, y, z, a in q["seats"]],
        floor=[b[:4] for b in q.get("floor", [(-H, -H, H, H)])], boxes=[b[:6] for b in q["boxes"]]) for q in PLACES]

def build(g, q, R):
    X, Y = q["at"]; at = lambda x, y, z: (x + X, y + Y, z); E = H + DEEP; block = lambda a, b, mat: g.block(at(*a), at(*b), mat); gold = lambda many: g.b.link(g.cubes([(at(*a), at(*b)) for a, b in many], GOLD))
    ring = lambda a, b: ((-b, a, b, b), (-b, -b, b, -a), (-b, -a, -a, a), (a, -a, b, a))          # four pieces around a square hole
    for x0, y0, x1, y1 in ring(H, E): block((x0, y0, GAL - 16), (x1, y1, GAL), PAVE)
    for x0, y0, x1, y1 in ring(H, H + 8): block((x0, y0, GAL + 5), (x1, y1, GAL + 440), CLIP); gold([((x0 + .5, y0 + .5, GAL + .1), (x1 - .5, y1 - .5, GAL + 5))])          # nobody drops in, bullets and eyes go through
    for x0, y0, x1, y1 in ring(E, E + 12): block((x0, y0, GAL - 16), (x1, y1, GAL + 34), MARBLE); block((x0, y0, GAL + 40), (x1, y1, GAL + 440), CLIP); gold([((x0 - 2, y0 - 2, GAL + 34), (x1 + 2, y1 + 2, GAL + 40))])
    if q.get("open"):
        for x0, y0, x1, y1, z0, z1, m in q["floor"]: block((x0, y0, z0), (x1, y1, z1), m)
        for a in range(4): t = math.radians(45 + 90 * a); h.cloud(g, X + 420 * math.cos(t), Y + 420 * math.sin(t), -330, 230, R, balls=5)
    else:
        block((-H - 16, -H - 16, -40), (H + 16, H + 16, 0), q.get("ground", PAVE))
        for x0, y0, x1, y1 in ring(H, H + 16): block((x0, y0, 0), (x1, y1, GAL - 16), MARBLE)
        art.island(g, art.ring(X - H - 60, Y - H - 60, X + H + 60, Y + H + 60, 28, 4 + X % 7, .03, cut=1.3), -42, 760, 6, IVORY, rock=IVORY)
        for s in (-1, 1): h.cloud(g, X + s * (H + 60), Y, -110, 170, R, balls=4); h.cloud(g, X, Y + s * (H + 60), -110, 170, R, balls=4)
    for x0, y0, x1, y1, z0, z1, m in q["boxes"]:
        block((x0, y0, z0), (x1, y1, z1), m)
        if m == MARBLE and z0 == 0 and q["name"] != "THE MAZE": gold([((x0 - 1.5, y0 - 1.5, z1 - 7), (x1 + 1.5, y1 + 1.5, z1 - 2))])          # below the top: the top stays flat for feet
        if m == IVORY and z0 == 0:          # doors and windows, only to look at
            c = (x0 + x1) / 2; g.b.link(g.cubes([(at(c - 16, y0 - 1, 0.5), at(c + 16, y0 - .1, 62)), (at(c - 16, y1 + .1, .5), at(c + 16, y1 + 1, 62))] + [(at(c + d - 11, y, 34), at(c + d + 11, y + .9, 62)) for d in (-52, 52) for y in (y0 - 1, y1 + .1)], DARK))
    for sx in (-1, 1):
        for sy in (-1, 1): h.column(g, X + sx * (E - 4), Y + sy * (E - 4), GAL, 260, 15); h.torus(g, (X + sx * (E - 4), Y + sy * (E - 4), GAL + 275), 30, 4, (0, 0, 1), SHINE, 24, 8)
    for s in (-1, 1): g.text(q["name"], at(0, s * (E - 2), GAL + 90), 270 if s > 0 else 90, .8, "255 205 100 255", "", 64)
    g.b.probe(at(-E, -E, -60), at(E, E, 520), 88); g.b.cubemap(at(0, 0, 300), at(-E - 40, -E - 40, -80), at(E + 40, E + 40, 900), 1)

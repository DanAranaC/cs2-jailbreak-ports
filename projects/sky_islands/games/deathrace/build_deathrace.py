"""Timer deathrace, own test map with two tracks. CLASSIC: 5 lanes over a pit. SKY CLIMB: 7 stages that wind up into the air and surf down again.
Every stage has several parts, the script mixes a new course for every race.
    python build_deathrace.py [--script]      then build.sh deathrace
All blocks of one color, size and beat of a part are ONE entity: a switch is one input, and everything changes in the same moment."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import ui, art, heaven as h, machines as mach
A, X, PIT, L, PITCH, HALF, WALLTOP, SKY = 800, 620, -330, 1240, 260, 112, 130, 2600        # half of the island, end of the blocks, bottom, length of a lane, from lane to lane, half width, height of the light walls, middle of the second track
DARK, WALL, PATH, CELL, WHITE, FIELD, GHOST, ICE = (M(n) for n in ("dark", "wall", "path", "cell", "white", "field", "ghost", "ice")); SIDE = M("side"); CLIP, LADDER = "materials/tools/toolsplayerclip.vmat", "materials/tools/toolsinvisibleladder.vmat"
COLORS = [("GREEN", (40, 230, 90)), ("BLUE", (50, 110, 255)), ("RED", (255, 45, 60))]; GOLD, MACHINE, PINK, ORANGE, GLASS, DANGER = "255 196 60", "190 80 255", "255 90 200", "255 140 40", "150 225 255", "255 50 60"
g = Game("deathrace"); Y = [-520, -260, 0, 260, 520]; WAY = [1, -1, 1, -1, 1]        # middle and direction of each lane
def tile(r, top, deep, mat=CELL): f, m = art.beveled(r, top, deep, [SIDE if mat == CELL else mat, mat]); return g.b.mesh(f, m, "convex_single")
def rims(many, w=6):
    """a line of light around the top and the middle of the sides. It shines by itself in the color of the block: colors and the white warning stay clear in the shade"""
    out = []
    for (x0, y0, x1, y1), z in many:
        for a, b, c, d in ((x0 + 1, y0 + 1, x1 - 1, y0 + w), (x0 + 1, y1 - w, x1 - 1, y1 - 1), (x0 + 1, y0 + w + .2, x0 + w, y1 - w - .2), (x1 - w, y0 + w + .2, x1 - 1, y1 - w - .2)): out.append(((a, b, z - 1.5), (c, d, z + .5)))
        for a, b, c, d in ((x0 - .4, y0 - .4, x1 + .4, y0 + .4), (x0 - .4, y1 - .4, x1 + .4, y1 + .4), (x0 - .4, y0 + .7, x0 + .4, y1 - .7), (x1 - .4, y0 + .7, x1 + .4, y1 - .7)): out.append(((a, b, z - 9), (c, d, z - 5)))
    return g.cubes(out, WHITE)
def panels(r):
    """long floors are made of parts of about 250. One long body with cut edges gets no collision (compiler, 2026-12-26), and the picture would be stretched"""
    x0, y0, x1, y1 = r; a = x1 - x0 < y1 - y0; n = max(1, round(max(x1 - x0, y1 - y0) / 250)); t = lambda i: (y0 + (y1 - y0) * i / n) if a else (x0 + (x1 - x0) * i / n); return [[x0, t(i), x1, t(i + 1)] if a else [t(i), y0, t(i + 1), y1] for i in range(n)]
class Frame:
    """a stage: s = way from its start, u = across (always +y or +x), z = height at the start and at the end"""
    def __init__(self, x, y, axis, sign, long, z0=0, z1=0): self.x, self.y, self.axis, self.sign, self.long, self.z0, self.z1 = x, y, axis, sign, long, z0, z1
    def at(self, s, u): return (self.x + self.sign * s, self.y + u) if self.axis == 0 else (self.x + u, self.y + self.sign * s)
    def rect(self, a, b, u0, u1): p, q = self.at(a, u0), self.at(b, u1); return [round(v, 2) for v in (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))]
    def solid(self, rings, mat, physics="convex_single"):
        """convex body between cross sections. rings = [(s, [(u, z), ...]), (s, ...)], same number of points"""
        (s0, a), (s1, b) = rings; P = [(*self.at(s0, u), z) for u, z in a]; Q = [(*self.at(s1, u), z) for u, z in b]; c = [sum(p[i] for p in P + Q) / (2 * len(P)) for i in range(3)]; faces = []
        for pts in [P, Q] + [[P[i], P[(i + 1) % len(P)], Q[(i + 1) % len(P)], Q[i]] for i in range(len(P))]:
            n = normal(pts); m = [sum(p[i] for p in pts) / len(pts) - c[i] for i in range(3)]; faces.append((n if sum(x * y for x, y in zip(n, m)) > 0 else [-x for x in n], pts, 0))
        return g.b.mesh(faces, [mat], physics)
    def slope(self, s0, s1, u0, u1, za, zb, deep, mat, physics="convex_single"): return self.solid([(s0, [(u0, za), (u1, za), (u1, za - deep), (u0, za - deep)]), (s1, [(u0, zb), (u1, zb), (u1, zb - deep), (u0, zb - deep)])], mat, physics)
# ---------------------------------------------------------------- the parts. beat 0 = two colors, 1 2 3 = two colors, the three parts of the sprint, 4 = three colors. size 0 = big (easy, medium), 1 = small. row = the order of the way, -1 = goes nowhere
PIECES = []
class Piece:
    def __init__(self, track, stage, f, name, tip, hard=False):
        n = sum(p["track"] == track and p["stage"] == stage for p in PIECES); self.f = f; self.L = f.long; self.z = f.z0
        self.d = dict(id=f"{track}{stage}{'abcdef'[n]}", track=track, stage=stage, name=name, tip=tip, hard=hard, z=[f.z0, f.z1], blocks=[[], []], **{k: [] for k in ("solid", "pads", "tiles", "arms", "fists", "box", "ladders", "curtains", "beams", "barrels", "cable", "ramp", "surf")}); PIECES.append(self.d)
    def block(self, size, a, b, color, beat=0, u0=-HALF, u1=HALF, z=0, way=0, row=0, **more): self.d["blocks"][size].append(dict(s=[round(a, 2), round(b, 2)], u=[round(u0, 2), round(u1, 2)], z=self.z + z, beat=beat, color=color, way=way, row=row, r=self.f.rect(a, b, u0, u1), **more))
    def part(self, kind, a, b, u0=-HALF, u1=HALF, z=0, **more): self.d[kind].append(dict(s=[round(a, 2), round(b, 2)], u=[round(u0, 2), round(u1, 2)], z=self.z + z, r=self.f.rect(a, b, u0, u1), **more))
    def box(self, s, u, z=0): self.d["box"].append([*map(lambda v: round(v, 2), self.f.at(s, u)), self.z + z + 40])
    def machine(self, kind, s, **more): x, y = self.f.at(s, 0); self.d[kind].append(dict(at=[round(x, 2), round(y, 2), self.z], s=round(s, 2), **more))
def slots(n, long, a=0, b=L):
    w = (b - a) / n; return [(a + w * (i + .5) - long / 2, a + w * (i + .5) + long / 2) for i in range(n)]
SIZES = (0, 1)
def stairs(p):
    for size in SIZES:
        for i, (a, b) in enumerate(slots(6, (150, 122)[size], 0, p.L)): p.block(size, a, b, i % 2, z=(16, 40, 64, 64, 40, 16)[i], row=i)
    p.box(p.L / 2, 88, 64)
def snake(p):
    n = round(p.L / 177); w = p.L / n
    for size in SIZES:
        h = (72, 52)[size]
        for i, (a, b) in enumerate(slots(n, w * (.7, .54)[size], 0, p.L)): m = (-40, 40)[i % 2]; p.block(size, a, b, i % 2, u0=m - h, u1=m + h, row=i)
    p.box(p.L / 2, 78)
def needles(p):
    n = round(p.L / 150)
    for size in SIZES:
        for i, (a, b) in enumerate(slots(n, (48, 38)[size], 0, p.L)): m = (0, 46, 0, -46)[i % 4]; h = (24, 19)[size]; p.block(size, a, b, i % 2, u0=m - h, u1=m + h, z=(0, 10, 20, 10)[i % 4], row=i)
def three(p):
    ROWS = [(0, 1, 2), (2, 0, 1), (0, 1, 2), (1, 2, 0), (2, 0, 1), (0, 1, 2)]       # the next color is never more than one field to the side in the next row
    for size in SIZES:
        for i, (a, b) in enumerate(slots(6, (134, 116)[size], 0, p.L)):
            for k in range(3): p.block(size, a, b, ROWS[i][k], beat=4, u0=-111 + 75 * k, u1=-39 + 75 * k, row=i)
    p.box(p.L * .583, 75)
def maze(p):
    """5 x 5 fields. One way through, the others end"""
    way = [(0, 2), (0, 3), (1, 3), (1, 4), (2, 4), (2, 3), (2, 2), (3, 2), (3, 1), (3, 0), (4, 0), (4, 1)]; dead = {(0, 0): 1, (0, 1): 0, (1, 0): 0, (1, 1): 2, (2, 0): 1, (4, 3): 1, (4, 4): 2, (3, 4): 0}; w = p.L / 5
    for size in SIZES:
        for (r, c), color, row in [(q, i % 3, i) for i, q in enumerate(way)] + [(q, k, -1) for q, k in dead.items()]: m = w * (r + .5); h = w * (.38, .33)[size]; u = 76 * (c - 2); p.block(size, m - h, m + h, color, beat=4, u0=u - (35, 32)[size], u1=u + (35, 32)[size], row=row)
    p.box(w * 4.5, 152)
def two_ways(p):
    for size in SIZES:
        for i, (a, b) in enumerate(slots(7, (177, 138)[size], 0, p.L)): p.block(size, a, b, i % 2, u0=-HALF, u1=-8, row=i)
        for i, (a, b) in enumerate(slots(5, (112, 92)[size], 0, p.L)): p.block(size, a, b, i % 2, u0=16, u1=108, way=1, row=i)
    p.box(p.L / 2, 62)
def lasers(p):
    """gold floor, red curtains that go with the beat, low beams that come to you"""
    p.part("solid", 0, p.L); n = round(p.L / 200)
    for i in range(n): p.part("curtains", p.L * (i + .5) / n - 3, p.L * (i + .5) / n + 3, color=i % 2)
    for i in range(3): p.machine("beams", 0, turn=i / 3)
    p.box(p.L * .5, 0)
def glass(p):
    n = max(5, round(p.L / 177)); w = p.L / n
    for i, (a, b) in enumerate(slots(n, w * .69, 0, p.L)):
        for k in (0, 1): p.part("tiles", a, b, (-110, 20)[k], (-20, 110)[k], row=i, col=k, glass=1)       # the gap is wider than a player: nobody stands on both
def crumble(p):
    n = max(5, round(p.L / 177)); w = p.L / n
    for i, (a, b) in enumerate(slots(n, w * .67, 0, p.L)):
        for k in range(3):
            if k != (1, 0, 2, 1, 2, 0, 1)[i]: p.part("tiles", a, b, -110 + 77 * k, -44 + 77 * k, z=min(i, n - 1 - i) * 14, row=i, col=k, glass=0)
    p.box(p.L / 2, 75, 42)
LEDGES = [(300, 350), (610, 660), (940, 990)]        # always solid. Waiting for a sliding block must be safe: on medium two colors take exactly as long as a slider needs to come back (simulator)
def sliders(p):
    for size in SIZES:
        for j, (a, b) in enumerate(((0, 300), (660, 940))):
            for i, (c, d) in enumerate(slots(2, (b - a) / 2 - (0, 28)[size], a, b)): p.block(size, c, d, i, row=10 * j + i)
    for q in LEDGES: p.part("solid", *q)
    p.box(800, 90)
NARROW = 72        # half of the floor with machines. The light walls are at 130: with a wide floor they caught everybody who was pushed (João)
def machines(p, slide=True, hard=False):
    if slide: floors, arms, fists = ((0, 350), (610, 990)), ((90, 250) if hard else (165,)), ((690, 790, 890) if hard else (730, 870))
    else: q = p.L / 1000; floors, arms, fists = ((0, p.L),), ((150 * q, 500 * q, 850 * q) if hard else (170 * q, 830 * q)), ((270 * q, 385 * q, 615 * q, 730 * q) if hard else (400 * q, 600 * q))
    for q in floors: p.part("solid", *q, u0=-NARROW, u1=NARROW)
    for i, s in enumerate(arms): p.machine("arms", s, long=64 if hard and slide else 78, turn=i * 50, back=i % 2)
    for i, s in enumerate(fists): p.machine("fists", s, half=[26, 40], swing=66, turn=i * .5)
    p.box((fists[0] + fists[1]) / 2, 0)
def cable(p):
    n = int((p.L - 160) / 170)
    p.d["cable"].append(dict(u=[-75, 0, 75], first=170, step=170, rows=n))
def barrels(p):
    p.d["ramp"].append(dict(s=[0, p.L], u=[-HALF, HALF], z=[p.f.z0, p.f.z1], r=p.f.rect(0, p.L, -HALF, HALF)))
    for i in range(4): p.machine("barrels", 0, turn=i / 4)
def sprint(p):
    q = p.L / L
    for size in SIZES:
        for k, a in enumerate((0, 430 * q, 860 * q)):
            for i, (c, d) in enumerate(slots(3, (126.66, 100)[size] * q, a, a + 380 * q)): p.block(size, c, d, (i + k) % 2, beat=1 + k, row=10 * k + i)
    for a, b in ((380, 430), (810, 860)): p.part("solid", a * q, b * q)      # their beats do not fit together, so there is a place to wait
    p.box(620 * q, 90)
def launch(p):
    q = p.L / L
    for size in SIZES:
        long = (150, 124)[size] * max(q, .8)
        for k, m in enumerate((375 * q, 815 * q)):
            for i in (0, 1): p.block(size, m - long / 2, m + long / 2, (i + k) % 2, u0=(-HALF, 2)[i], u1=(-2, HALF)[i], z=24 + 20 * k, row=k)
    for a, z, to in ((14, 0, 365), (452, 24, 805), (892, 44, 1240 + 70 / q)): p.part("pads", a * q, a * q + 80 * max(q, .8), z=z, to=to * q)
    p.box(590 * q, 0, 90)
def bounce(p):
    """every block throws you on to the next one. In the air you steer to the side with the right color"""
    n = round(p.L / 235); w = p.L / (n + .5); p.part("pads", 14, 84, to=w)
    for size in SIZES:
        h = (64, 50)[size]
        for k in range(n):
            m = w * (k + 1)
            for i in (0, 1): p.block(size, m - h, m + h, (i + k) % 2, u0=(-HALF, 2)[i], u1=(-2, HALF)[i], z=12 * (k % 2), row=k, to=w * (k + 2) if k < n - 1 else p.L + 80)
    p.box(w * 2.5, 0, 90)
def zigzag(p):
    """pink pads shoot you from side to side"""
    q = p.L / 900; p.part("pads", 14, 84, to=300 * q, tu=125)
    for size in SIZES:
        h = (66, 54)[size] * q
        for k, (m, u) in enumerate(((300 * q, 125), (620 * q, -125))):
            for i in (0, 1): p.block(size, m - h, m + h, (i + k) % 2, u0=u + (-76, 2)[i], u1=u + (-2, 76)[i], z=20, row=k)
    p.part("pads", 386 * q, 452 * q, 50, 200, z=20, to=620 * q, tu=-125, cu=125); p.part("pads", 706 * q, 772 * q, -200, -50, z=20, to=p.L + 80, tu=0, cu=-125)
    p.box(460 * q, 0, 110)
def spiral(p):
    """around a pillar, one and a half times"""
    n = 10; rise = (p.f.z1 - p.f.z0) / (n + .5); m = p.L / 2; R = 155; p.part("solid", m - 34, m + 34, -34, 34, z=p.f.z1 - p.f.z0 + 60, pillar=1)
    for size in SIZES:
        h = (44, 35)[size]
        for i in range(n): a = math.radians(180 + i * 60); s, u = m + R * math.cos(a) * (1.18 if i in (0, 9) else 1), R * math.sin(a); p.block(size, s - h, s + h, i % 2, u0=u - h, u1=u + h, z=rise * (i + 1), row=i)
def climb(p):
    """two walls with ladders that take turns"""
    h = (p.f.z1 - p.f.z0) / 2; q = p.L / 600
    p.part("solid", 0, 190 * q); p.part("solid", 190 * q, 400 * q, z=h, deep=h + 16); p.part("solid", 400 * q, p.L, z=2 * h, deep=h + 16)
    for k, s in enumerate((190 * q, 400 * q)):
        for i in (0, 1): p.part("ladders", s - 7, s, (-84, 20)[i], (-20, 84)[i], z=k * h, top=p.z + (k + 1) * h, color=(i + k) % 2, row=k)
    p.box(300 * q, 90, h)
def surf(p):
    """one straight hull per ramp, so there is no joint that can stop you. size 0: one long ramp, size 1: two, one on each side"""
    a, b, w, h, drop = 50, p.L - 90, 96, 128, p.f.z0 - p.f.z1; k = (drop - 150) / (b - a); top = lambda s: p.f.z0 - 6 - k * (s - a); m = (a + b) / 2
    for size, list_ in ((0, ((a, b, 0),)), (1, ((a, m - 50, -58), (m + 50, b, 58)))):
        for s0, s1, u in list_: p.d["surf"].append(dict(size=size, s=[round(s0), round(s1)], u=u, w=w, h=h, z=[round(top(s0), 1), round(top(s1), 1)]))
def stage(track, k, f, *makers):
    for m in makers:
        make, name, tip, *more = m; hard = "hard" in more; p = Piece(track, k, f, name, tip, hard); make(p) if make is not machines else machines(p, "slide" in more, hard)
STAIRS, SNAKE, NEEDLES = (stairs, "STAIRS", "up and down with the beat"), (snake, "SNAKE", "left, right, left"), (needles, "NEEDLES", "small posts, one jump per color", "hard")
THREE, TWO, LASERS, MAZE = (three, "THREE COLORS", "green, blue, red: find the way"), (two_ways, "TWO WAYS", "one side: 5 long jumps, other side: longer but safe"), (lasers, "LASERS", "red curtains go with the beat. Jump over the low beams"), (maze, "MAZE", "three colors, one way through, many dead ends")
GLASSES, CRUMBLES, CABLE = (glass, "GLASS BRIDGE", "one of two panes breaks. Watch the others"), (crumble, "CRUMBLE", "orange breaks slowly, RED at once. It changes with the beat"), (cable, "CABLE", "just run or jump off the edge. A and D: next cable")
SPRINT, LAUNCH, BOUNCE, ZIGZAG = (sprint, "SPRINT", "faster and faster, rest on gold"), (launch, "LAUNCH", "pink shoots you forward. A and D steer in the air"), (bounce, "BOUNCE", "every block throws you on. A and D: to the right color"), (zigzag, "ZIGZAG", "pink shoots you from side to side")
SPIRAL, BARRELS, CLIMB, SURF = (spiral, "SPIRAL", "around the pillar and up"), (barrels, "BARRELS", "run up, jump over the barrels"), (climb, "LADDERS", "the ladders take turns"), (surf, "SURF", "hold A or D against the ramp, never W")
MACH = lambda *w: (machines, "MACHINES", "jump over the arm, run past the walls", *w); GAUNT = lambda *w: (machines, "GAUNTLET", "more arms, more walls, no rest", "hard", *w)
FRAMES = [[Frame(-X * w, y, 0, w, L) for w, y in zip(WAY, Y)]]
for k, m in enumerate(((STAIRS, SNAKE, NEEDLES), (THREE, TWO, LASERS), (GLASSES, CRUMBLES, CABLE), ((sliders, "SLIDERS", "gold blocks slide and carry you"), MACH("slide"), GAUNT("slide")), (SPRINT, LAUNCH, BOUNCE))): stage(0, k, FRAMES[0][k], *m)
# the second track. Stage 4 and 5 go over stage 1, at the end down again
Q = SKY; FRAMES.append([Frame(Q - 520, -650, 0, 1, 770), Frame(Q + 380, -520, 1, 1, 600, 0, 256), Frame(Q + 250, 210, 0, -1, 550, 256, 256), Frame(Q - 430, 80, 1, -1, 600, 256, 512), Frame(Q - 300, -650, 0, 1, 840, 512, 512), Frame(Q + 670, -520, 1, 1, 1040, 512, 160), Frame(Q + 540, 660, 0, -1, 900, 160, 160)])
for k, m in enumerate(((MAZE, LASERS, MACH()), (SPIRAL, BARRELS), (GLASSES, CRUMBLES, BOUNCE), (CLIMB, CABLE), (LAUNCH, BOUNCE, NEEDLES), (SURF, CABLE), (ZIGZAG, SPRINT, GAUNT()))): stage(1, k, FRAMES[1][k], *m)
# ---------------------------------------------------------------- brushes
SETS = []        # which color brushes exist: id, size, beat, color
for q in PIECES:
    on = q["id"][2] == "a"; f = FRAMES[q["track"]][q["stage"]]; along = f.axis == 0
    for size in SIZES:
        for beat, color in sorted({(b["beat"], b["color"]) for b in q["blocks"][size]}):
            mine = [(b["r"], b["z"]) for b in q["blocks"][size] if (b["beat"], b["color"]) == (beat, color)]; key = f"{q['id']}{size}_{beat}_{color}"; SETS.append([q["id"], size, beat, color]); rgb = "%d %d %d" % COLORS[color][1]; inset = lambda r, d: [r[0] + d, r[1] + d, r[2] - d, r[3] - d]
            g.brush("b_" + key, [tile(r, z, 16) for r, z in mine] + [rims(mine)], on=False, color=rgb)
            g.brush("g_" + key, [g.cubes([((i[0], i[1], z - 15), (i[2], i[3], z - 1)) for i, z in ((inset(r, 1), z) for r, z in mine)], GHOST)], on=on and not size, solid=False, color=rgb)
            for k, (i, j) in enumerate(((0, 1), (1, 1), (1, 0), (0, 0))):        # the clock: four white fields on every block that go out one after the other
                plates = []
                for r, z in mine: x0, y0, x1, y1 = inset(r, 8); w, d = (x1 - x0) / 2, (y1 - y0) / 2; plates.append(((x0 + i * w + 2, y0 + j * d + 2, z), (x0 + (i + 1) * w - 2, y0 + (j + 1) * d - 2, z + .7)))
                g.brush(f"q_{key}_{k}", [g.cubes(plates, WHITE)], on=False, solid=False, color="235 245 255")
    if q["solid"]: g.brush("solid_" + q["id"], [tile(r, b["z"], b["z"] - q["z"][0] + 16 if b.get("pillar") else b.get("deep", 16)) for b in q["solid"] for r in panels(b["r"])], on=on, color=GOLD)
    for i, b in enumerate(q["pads"]): g.brush(f"pad_{q['id']}_{i}", [tile(b["r"], b["z"], 16), rims([(b["r"], b["z"])])], on=on, color=PINK)
    for i, b in enumerate(q["tiles"]): g.brush(f"tile_{q['id']}_{i}", [tile(b["r"], b["z"], 8, ICE if b["glass"] else CELL)], on=on, color=GLASS if b["glass"] else ORANGE)
    for i, m in enumerate(q["arms"]): g.brush(f"arm_{q['id']}_{i}", mach.meshes(g.b, mach.turned(mach.arm(m["long"]), True, m["at"])), on=on, solid=False, at=m["at"])
    for i, m in enumerate(q["fists"]): g.brush(f"fist_{q['id']}_{i}", mach.meshes(g.b, mach.turned(mach.ram(), along, m["at"])), on=on, solid=False, at=m["at"])
    if q["fists"]: g.brush("rails_" + q["id"], [x for m in q["fists"] for x in mach.meshes(g.b, mach.turned(mach.rails(116), along, m["at"]))], on=on, solid=False)
    for x, y, z in q["box"]: g.brush("box_" + q["id"], [g.cubes([((x - 13, y - 13, z - 13), (x + 13, y + 13, z + 13))], CELL)], on=on, solid=False, color=MACHINE, at=(x, y, z))
    for i, b in enumerate(q["ladders"]):
        (x0, y0, x1, y1), z0, z1 = b["r"], b["z"], b["top"]; rgb = "%d %d %d" % COLORS[b["color"]][1]; bars = [((x0, y0, z), (x1, y1, z + 5)) for z in range(int(z0) + 10, int(z1), 18)] + [((x0, y0, z0), (x1, y0 + 6, z1)), ((x0, y1 - 6, z0), (x1, y1, z1))] if f.axis == 0 else [((x0, y0, z), (x1, y1, z + 5)) for z in range(int(z0) + 10, int(z1), 18)] + [((x0, y0, z0), (x0 + 6, y1, z1)), ((x1 - 6, y0, z0), (x1, y1, z1))]
        g.brush(f"ladder_{q['id']}_{i}", [g.cubes(bars, WHITE), g.cube((x0, y0, z0), (x1, y1, z1), LADDER)], on=False, color=rgb); g.brush(f"ladghost_{q['id']}_{i}", [g.cubes([((x0 + 1, y0 + 1, z0), (x1 - 1, y1 - 1, z1))], GHOST)], on=on, solid=False, color=rgb)
    for i, b in enumerate(q["curtains"]):
        x0, y0, x1, y1 = b["r"]; z = b["z"]; g.brush(f"curtain_{q['id']}_{i}", [g.cubes([((x0, y0, z), (x1, y1, z + 110))], ICE)], on=False, solid=False, color=DANGER); posts = [f.rect(b["s"][0] - 5, b["s"][1] + 5, u, u + 8) for u in (-HALF, HALF - 8)]; g.brush(f"posts_{q['id']}_{i}", [g.cubes([((r[0], r[1], z), (r[2], r[3], z + 116)) for r in posts], CELL)], on=on, solid=False, color=MACHINE)
    for i, m in enumerate(q["beams"]): x, y, z = m["at"]; r = f.rect(-3, 3, -HALF, HALF); g.brush(f"beam_{q['id']}_{i}", [g.cubes([((r[0], r[1], z + 12), (r[2], r[3], z + 20))], WHITE)], on=on, solid=False, color=DANGER, at=(x, y, z))
    for b in q["ramp"]: g.brush("ramp_" + q["id"], [f.slope(*b["s"], *b["u"], *b["z"], 20, CELL)], on=on, color=GOLD)
    for i, m in enumerate(q["barrels"]):
        x, y, z = m["at"]; ring = [(17 * math.cos(math.radians(30 * k)), 17 * math.sin(math.radians(30 * k))) for k in range(12)]; pt = (lambda w, a, h: (x + a, y + w, z + 18 + h)) if along else (lambda w, a, h: (x + w, y + a, z + 18 + h)); P, R_ = [pt(-34, *k) for k in ring], [pt(34, *k) for k in ring]; side = (0, 1, 0) if along else (1, 0, 0)
        faces = [([-v for v in side], P, 0), (side, R_, 0)] + [((lambda a, h: (a, 0, h) if along else (0, a, h))(math.cos(math.radians(30 * k + 15)), math.sin(math.radians(30 * k + 15))), [P[k], P[(k + 1) % 12], R_[(k + 1) % 12], R_[k]], 0) for k in range(12)]
        g.brush(f"barrel_{q['id']}_{i}", [g.b.mesh(faces, [CELL], "none")], on=on, solid=False, color=MACHINE, at=(x, y, z + 18))
    for c in q["cable"]:
        lift = 88; z = lambda s: q["z"][0] + (q["z"][1] - q["z"][0]) * s / f.long; g.brush("cable_" + q["id"], [f.slope(-20, f.long + 20, u - 2, u + 2, z(0) + lift, z(f.long) + lift, 4, WHITE, "none") for u in c["u"]] + [g.cubes([((t[0], t[1], z(0) + .2), (t[2], t[3], z(0) + 1)) for u in c["u"] for t in [f.rect(-34, -4, u - 30, u + 30)]] + [((t[0], t[1], z(k) + lift - 26), (t[2], t[3], z(k) + lift - 21)) for u in c["u"] for k in (14, 44) for t in [f.rect(k - 2, k + 2, u - 14, u + 14)]] + [((t[0], t[1], z(k) + lift - 20.8), (t[2], t[3], z(k) + lift - 6)) for u in c["u"] for k in (14, 44) for t in [f.rect(k - 1.5, k + 1.5, u - 1.5, u + 1.5)]], WHITE)], on=on, solid=False, color=PINK)
        for r in range(c["rows"]):
            for k, u in enumerate(c["u"]): s = c["first"] + c["step"] * r; g.brush(f"stop_{q['id']}_{r}_{k}", [(lambda t: g.cubes([((t[0], t[1], z(s) - 14), (t[2], t[3], z(s) + 100))], ICE))(f.rect(s - 5, s + 5, u - 34, u + 34))], on=False, solid=False, color=DANGER)
    for size in SIZES:
        mine = [b for b in q["surf"] if b["size"] == size]
        if mine: g.brush(f"surf_{q['id']}{size}", [f.solid([(b["s"][e], [(b["u"], b["z"][e]), (b["u"] + b["w"], b["z"][e] - b["h"]), (b["u"] - b["w"], b["z"][e] - b["h"])]) for e in (0, 1)], CELL) for b in mine], on=on and not size, color="70 200 255")
# lane 4 of the classic track: two sliding blocks (trains, they carry people), in all its parts
SLIDERS = []; f = FRAMES[0][3]
for i, (a, b) in enumerate(((350, 610), (990, 1240))):
    long = 90; ends = [((lambda r: ((r[0] + r[2]) / 2, Y[3], -8))(f.rect(s, s + long, -10, 10))) for s in (a + 10, b - 10 - long)]; x, y, z = ends[0]
    g.train(f"slider_{i}", [tile([x - long / 2, y - 100, x + long / 2, y + 100], 0, 16)], ends[0], ends, GOLD); SLIDERS.append(dict(ends=[e[0] for e in ends], s=[a, b], long=long))
# ---------------------------------------------------------------- platforms: start, four turns, finish. PLACES = where you are put after a fall, from the end of the lane before to the beginning of the next
PLATFORMS = [(-A, -650, -X, -390), (X, -650, A, -130), (-A, -390, -X, 130), (X, -130, A, 390), (-A, 130, -X, 650), (X, 390, A, 650)]
def trim(x0, y0, x1, y1, z):
    """a golden line around a platform, only to look at"""
    g.b.link(g.cubes([((x0 - 1.5, y0 - 1.5, z - 13), (x1 + 1.5, y0 + .5, z - 6)), ((x0 - 1.5, y1 - .5, z - 13), (x1 + 1.5, y1 + 1.5, z - 6)), ((x0 - 1.5, y0 + 1, z - 13), (x0 + .5, y1 - 1, z - 6)), ((x1 - .5, y0 + 1, z - 13), (x1 + 1.5, y1 - 1, z - 6))], h.GOLD))
for i, (x0, y0, x1, y1) in enumerate(PLATFORMS):
    g.block((x0, y0, -64), (x1, y1, 0), M("r_pave")); trim(x0, y0, x1, y1, 0); y = Y[min(i, 4)]; x = x1 - 8 if x0 < 0 else x0; g.brush(f"cp_{i}", [g.cube((x, y - 118, 0), (x + 8, y + 118, .8), WHITE)], solid=False, color=GOLD if i == 5 else "70 80 120")      # the line where the next lane starts
for s in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((s * A, s * (A + 16)), (-A, A), (-80, WALLTOP))])], M("r_marble"))
for s in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((-A, A), (s * 654, s * A), (-80, 100))])], M("r_pave"))       # galleries for guards and for who is ready
def veil(lo, hi):
    """wall of light: a bright line on top, almost nothing in the middle"""
    h = hi[2] - lo[2]; return g.b.mesh([(*q, ((1, 0, 0, 0) if q[0][1] else (0, 1, 0, 0), (0, 0, -1, hi[2]), 256, h) if not q[0][2] else ((1, 0, 0, 0), (0, 1, 0, 0), 1e6, 1e6)) for q in box(lo, hi)], [FIELD], "convex_single")
glass = []
for k in range(4):        # walls of light between the lanes, open where the lanes turn
    y = (Y[k] + Y[k + 1]) / 2; x0, x1 = (-A, X) if WAY[k] > 0 else (-X, A); glass.append(((x0, y - 3, -64), (x1, y + 3, WALLTOP)))
for s in (-1, 1): glass.append(((-A, s * 652 - 2, -64), (A, s * 652 + 2, WALLTOP)))
for (x0, y0, _), (x1, y1, _) in glass: x0, x1 = (-X, X) if abs(y0) > 600 else (x0, x1); g.block((x0, y0, WALLTOP), (x1, y1, 560), CLIP)       # nobody flies over a wall. At the platforms guards can jump down from the gallery
for i, q in enumerate(glass): g.brush(f"glass_{i}", [veil(*q)], color="150 215 255")
g.brush("gate", [veil((-X - 4, -648, 0), (-X + 2, -392, 200))], on=False, color="255 90 90")
# ---------------------------------------------------------------- boards
def board(x0, x1, y0, y1, z0, z1):
    g.block((x0, y0, z0), (x1, y1, z1), DARK)
    for lo, hi in (((x0 - 3, y0 - 14, z1), (x1 + 3, y1 + 14, z1 + 14)), ((x0 - 3, y0 - 14, z0 - 14), (x1 + 3, y1 + 14, z0)), ((x0 - 3, y0 - 14, z0), (x1 + 3, y0, z1)), ((x0 - 3, y1, z0), (x1 + 3, y1 + 14, z1))): g.b.link(g.cubes([(lo, hi)], h.GOLD))
for s in (-1, 1): board(s * 792 - 8, s * 792 + 8, -230, 230, 150, 400)
for i in range(5): g.text(("TIMER DEATHRACE", "", "", "", "")[i], (782, 0, 372 - 46 * i), 180, .5 if i else .6, GOLD + " 255" if not i else "255 255 255 255", f"board_{i}", 64)
for i in range(3): g.text(("TIMER", "DEATHRACE", "two tracks, a new course in every race")[i], (-782, 0, (350, 275, 200)[i]), 0, (.9, .9, .45)[i], ("40 230 90 255", "90 150 255 255", "220 225 245 255")[i], f"title_{i}", 64)
for i, y in enumerate(Y): g.text(str(i + 1), (WAY[i] * -790, y, 112), 0 if WAY[i] > 0 else 180, .7, "255 215 90 255", "", 64); g.text("PART", (WAY[i] * -790, y, 78), 0 if WAY[i] > 0 else 180, .32, "255 255 255 255", f"name_0{i}", 64)
DESKS = [(-500, -720, 100), (500, 720, 100)]
for i, (x, y, z) in enumerate(DESKS): g.block((x - 16, y - 16, z), (x + 16, y + 16, z + 38), M("r_marble")); g.brush(f"desk_{i}", [g.cube((x - 20, y - 20, z + 38), (x + 20, y + 20, z + 46), WHITE)], color="80 255 130", at=(x, y, z + 42))
# ---------------------------------------------------------------- the second track: platforms in the air, a gallery in the middle, a dark floor far below
PLATFORMS2 = [(-800, -780, -520, -520, 0), (250, -780, 510, -520, 0), (250, 80, 510, 340, 256), (-560, 80, -300, 340, 256), (-560, -780, -300, -520, 512), (540, -780, 800, -520, 512), (540, 520, 800, 800, 160), (-630, 530, -360, 790, 160)]
for i, (x0, y0, x1, y1, z) in enumerate(PLATFORMS2):
    g.block((Q + x0, y0, z - 32), (Q + x1, y1, z), M("r_pave")); trim(Q + x0, y0, Q + x1, y1, z)
    if i < 7: f = FRAMES[1][i]; r = f.rect(-8, 0, -118, 118); g.brush(f"cp2_{i}", [g.cube((r[0], r[1], z), (r[2], r[3], z + .8), WHITE)], solid=False, color="70 80 120"); x, y = f.at(60, 0); face = ((180, 270) if f.sign > 0 else (0, 90))[f.axis]; g.text(PIECES[0]["name"], (*f.at(30, 0), z + 190), face, .45, "255 255 255 255", f"name_1{i}", 64); g.text(str(i + 1), (*f.at(30, 0), z + 230), face, .8, "255 215 90 255", "", 64)
g.block((Q + 540, 800, 160), (Q + 800, 816, 420), M("r_marble")); g.block((Q - 646, 530, 128), (Q - 630, 790, 300), M("r_marble"))       # who comes fast is stopped here
GALLERY = (Q - 150, -330, Q + 150, -30, 600); g.block((*GALLERY[:2], 584), (*GALLERY[2:4], 600), M("r_pave"))
for s, (x, y) in enumerate(((Q, -326), (Q, -34))): g.block((Q - 150, y - 4, 600), (Q + 150, y + 4, 632), M("r_marble"))
for (x, y, z) in ((Q - 770, -750, 0), (Q, -180, 600)): g.block((x - 16, y - 16, z), (x + 16, y + 16, z + 38), M("r_marble")); g.brush(f"desk_{len(DESKS)}", [g.cube((x - 20, y - 20, z + 38), (x + 20, y + 20, z + 46), WHITE)], color="80 255 130", at=(x, y, z + 42)); DESKS.append((x, y, z))
board(Q - 836, Q - 820, -780, -520, 90, 330)
for i in range(5): g.text(("SKY CLIMB", "", "", "", "")[i], (Q - 816, -650, 300 - 44 * i), 0, .42 if i else .5, GOLD + " 255" if not i else "255 255 255 255", f"board_{i}", 64)
# invisible walls on both sides of every stage: the only way to the next one is over its platform (Joao, 2026-12-27). x0 y0 z0 x1 y1 z1, x from the middle of the track
WALLS2 = [(-836, -439, -150, 184, -435, 360), (-836, -869, -150, 579, -865, 360), (575, -865, -150, 579, -70, 280), (180, -435, -150, 184, 64, 700),        # stage 1 and 2
    (494, -435, 280, 498, -70, 1000), (494, -520, 274, 579, -70, 280), (494, -74, 280, 534, -70, 1000), (530, -74, -150, 579, -70, 280), (530, -70, -150, 534, 516, 1000), (494, -865, 274, 498, -435, 478),        # between 2 and 6. The surf ramp hangs over the edge of stage 2, so the wall has a step and a lid under the ramp
    (-284, 60, 100, 184, 64, 700), (-584, 356, 100, 534, 360, 700), (-284, -439, 100, -280, 64, 1000), (-584, -435, 100, -580, 360, 1000),        # stage 3 and 4
    (-584, -869, 360, -580, -435, 1000), (-284, -439, 360, 498, -435, 1000), (-584, -869, 360, 874, -865, 1000),        # stage 5, over stage 1
    (575, -869, -150, 874, -865, 360), (870, -869, -150, 874, 820, 1000), (530, 816, -150, 874, 820, 1000), (530, 516, 320, 534, 820, 1000), (530, 816, 10, 534, 888, 700), (-650, 884, 10, 534, 888, 700), (-650, 432, 10, 534, 436, 700), (-650, 432, 10, -646, 888, 700)]        # stage 6 and 7. Over the platform before the last part the way is only 160 high, so everybody goes through the calm place (calm in deathrace.js)
WALLS2 = [[Q + a, b, c, Q + d, e, f] for a, b, c, d, e, f in WALLS2]; [g.block(tuple(q[:3]), tuple(q[3:]), CLIP) for q in WALLS2]
# heaven: halos over the platforms, wings behind the boards and at the end, columns at the corners. The marble (r_) is darker than in the hub, the sun is stronger here. Only to look at, nothing stands in the way
HALO = h.SHINE
for x0, y0, x1, y1, z in PLATFORMS2: h.torus(g, (Q + (x0 + x1) / 2, (y0 + y1) / 2, z + 285), 74, 5, (0, 0, 1), HALO, 40, 8)
for s in (-1, 1):
    for y in (-1, 1): h.column(g, s * 850, y * 850, -60, 420, 26); h.torus(g, (s * 850, y * 850, 410), 40, 5, (0, 0, 1), HALO, 32, 8)
    h.wing(g, (Q - 495 + s * 30, 850, 300), s, 520, face=-1)        # the end of the sky climb
# our own models (models/set_deathrace.py), nothing solid and nothing over the lanes. The sun comes from +x +y, so the high ones stand on the other side: no shadow on the blocks
g.model("hourglass", (-1230, 0, -40), 0, 2.1, solid=False); g.turning("hour_ring", "hour_ring", (-1230, 0, 275), "x", 6, size=2.1); g.turning("minute_ring", "minute_ring", (-1230, 0, 275), "x", 11, size=2.1, back=True)
for x, y, yaw, n in ((-640, -885, 90, "metronome"), (640, -885, 90, "gramophone")): g.model(n, (x, y, 60), yaw, 1.5, solid=False)        # only a few things: it was overloaded (João, 2026-12-28)
import scenery; scenery.make(g, Q, A, FRAMES[1], PLATFORMS2, GALLERY)
# ---------------------------------------------------------------- light, effects, sounds
for k, (x, y) in enumerate(((-400, -300), (400, -300), (400, 300), (-400, 300))): g.lamp((x, y, 240), 500, 900, "150 170 255", f"live_{k}", True)
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf")
for n, f, far, v, p in (("beep", "ui/counter_beep", 4000, .5, .8), ("go", "ui/counter_beep_done", 4000, .7, .9), ("finish", "ui/armsrace_kill_01", 2000, .7, 1), ("win", "ui/armsrace_level_up_e", 3500, .8, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 3500, .6, 1), ("click", "ui/menu_accept", 500, .6, 1), ("glass", "physics/glass/glass_sheet_break1", 1100, .7, 1), ("crumble", "physics/glass/glass_impact_bullet1", 500, .3, .7),
    *((n, "deathrace/" + n, far, v, 1) for n, far, v in (("wood", 700, .22), ("wood2", 700, .22), ("check", 900, .6), ("box", 800, .6), ("launch", 900, .6), ("hit", 900, .8), ("fall", 700, .4), ("zap", 800, .5))), *((f"m{l}_{i}", f"deathrace/m{l}_{i}", 6000, .42, 1) for l in range(5) for i in range(8))): g.sound(n, f, far, v, float(p))
SEG = 8; T = ui.T
extra = f'<Panel id="race" class="Race Off" hittest="false"><Panel class="Place">{T("place", "PlaceText")}{T("of", "OfText")}</Panel><Panel class="Beat"><Panel id="now" class="Now">{T("nowtext", "NowText")}</Panel><Panel class="Segs">{"".join(f"""<Panel id="seg{i}" class="Seg" />""" for i in range(SEG))}</Panel></Panel><Panel class="Place">{T("time", "PlaceText")}{T("lane", "OfText")}</Panel></Panel><Panel id="powerbox" class="Power Off" hittest="false">{T("power", "PowerText")}</Panel>'
css = """.Race { horizontal-align: center; margin-top: 98px; padding: 8px 18px; flow-children: right; BOX opacity: 1; transform: translateY(0px); SOFT }
.Race.Off { opacity: 0; transform: translateY(-60px); }
.Place { width: 170px; flow-children: down; }
.PlaceText { horizontal-align: center; font-size: 42px; font-weight: bold; }
.OfText { horizontal-align: center; font-size: 19px; color: #b9c0d8; }
.Beat { width: 520px; flow-children: down; }
.Now { horizontal-align: center; width: 500px; height: 44px; border-radius: 8px; background-color: #1f9d46; }
.Now.Blue { background-color: #2f5cf0; }
.Now.Red { background-color: #d8203a; }
.Now.None { background-color: #6b5420; }
.Power { horizontal-align: center; margin-top: 196px; padding: 6px 20px; border-radius: 8px; background-color: #7a2bb8e0; opacity: 1; transform: scale3d(1, 1, 1); SOFT }
.Power.Off { opacity: 0; transform: scale3d(1.6, 1.6, 1); }
.PowerText { font-size: 24px; font-weight: bold; }
.NowText { horizontal-align: center; vertical-align: center; font-size: 30px; font-weight: bold; }
.Segs { horizontal-align: center; flow-children: right; margin-top: 6px; }
.Seg { width: 57px; height: 16px; margin: 0px 3px; border-radius: 5px; background-color: #2a3150; }
.Seg.On { background-color: #ffffff; }
"""
PLAY, ADV, MODS = 6, 10, 4; TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("next", "NEXT LANE"), ("begin", "TO THE START"), ("win", "I WIN"), ("part", "NEXT PART"), ("course", "NEW COURSE"), ("power", "POWER-UP"))
g.hud("deathrace", ui.layout("deathrace", "DEATHRACE", PLAY, ADV, MODS, extra, TESTS), ui.style(css).replace(ui.BOX, "background-color: gradient(linear, 0% 0%, 0% 100%, from(#1a2140f2), to(#0c0f1df2)); border: 2px solid #d9a441; border-radius: 10px;"))
g.b.probe((-A - 20, -A, PIT - 20), (A + 20, A, 700), 64); g.b.cubemap((0, 0, 200), (-A - 20, -A, -20), (A + 20, A, 700), 1); g.b.probe((Q - A - 120, -A - 120, PIT - 20), (Q + A + 120, A + 120, 1000), 80); g.b.cubemap((Q, -180, 720), (Q - A - 120, -A - 120, PIT), (Q + A + 120, A + 120, 1000), 1); g.b.cubemap((0, -130, PIT / 2), (-A, -A, PIT), (A, A, -20), 2)
def materials():
    import numpy as np; from PIL import Image
    lit("dark", (30, 38, 56), line=1); glow("white"); glow("ghost", (1, 1, 1), alpha=.2); glow("ice", (1, 1, 1), alpha=.45); art.materials(); pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1"))
    y = np.mgrid[:256, :256][0] / 256; see = .05 + .13 * np.exp(-((y - .67) / .05) ** 2) + .6 * (y < .022) + .10 * np.exp(-y / .12); glow("field", picture=pic(np.full((256, 256, 3), 255.)), mask=pic(see * 255))        # 0 = top of the wall
    # the blocks: painted panel with a bright rim, a thin groove and a soft pattern. They get sun and shadow and still shine a bit by themselves, so the colors stay clear in the shade
    y, x = (np.mgrid[:512, :512] + .5) / 256 - 1; m = np.maximum(abs(x), abs(y)); v = .80 - .10 * np.hypot(x, y) ** 2 + .035 * (((x + y) * 9) % 1 < .5); v = np.where(m > .93, 1., np.where(m > .905, .42, v)); art.shiny("cell", pic(v[..., None].repeat(3, 2) * 255), .8, .4); art.shiny("side", None, .8, .4, (.62, .62, .62))
def darker():
    import numpy as np; from PIL import Image
    for a in ("pave", "marble"): p = np.asarray(Image.open(os.path.join(OUT, "materials", "sky_games", f"h_{a}_color.png")).convert("RGB")).astype(float); lit("r_" + a, None, picture=Image.fromarray(np.clip(p * (.64, .63, .62), 0, 255).astype("u1")), rough=.45)
if __name__ == "__main__":
    if "--script" not in sys.argv: materials(); h.materials(); darker(); mach.materials(); import music; music.make(os.path.join(OUT, "sounds", "deathrace"))
    START = [[-780 + 34 * i, -628 + 43 * j, 4] for j in range(6) for i in range(5)]
    def info(k, name, frames, plats, start, ready):
        out = []
        for i, f in enumerate(frames):
            back = f.at(-90 if k == 0 else -80, 0); out.append(dict(f=[f.x, f.y, f.axis, f.sign, f.long], z=[f.z0, f.z1], back=[*back, f.z0], yaw=((0, 90) if f.sign > 0 else (180, 270))[f.axis], goal=plats[i + 1]))
        return dict(name=name, stages=out, first=plats[0], start=start, ready=ready)
    S2 = [[Q - 780 + 43 * i, -760 + 44 * j, 4] for i in range(5) for j in range(1, 6)] + [[Q - 560, -760 + 44 * j, 4] for j in range(1, 6)]
    g.finish(dict(pit=PIT, seg=SEG, walls=WALLS2, sky=SKY, colors=[[n, *c] for n, c in COLORS], pieces=PIECES, sets=SETS, sliders=SLIDERS, desks=[[x, y, z + 42] for x, y, z in DESKS], tracks=[info(0, "classic", FRAMES[0], [[*q, 0] for q in PLATFORMS], START, [[-300 + 60 * i, 720, 104] for i in range(11)]), info(1, "sky climb", FRAMES[1], [[Q + q[0], q[1], Q + q[2], q[3], q[4]] for q in PLATFORMS2], S2, [[Q - 120 + 60 * i, -290 + 60 * j, 604] for i in range(5) for j in (0, 1, 3)])]),
        [(*q, 0) for q in START[::2]], [(-420 + 60 * i, s * 720, 104, -90 * s) for s in (-1, 1) for i in range(6)], moon=art.SUN, sun=(46, 235))

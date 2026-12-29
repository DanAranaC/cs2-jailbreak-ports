"""Sky climb, own test map: THE NIGHT GLOBE. A marble clock tower with golden gears, on it a huge globe with the night inside, held by two wings. The first climb (THE TOWER) winds up into the globe and ends on it. There the second, harder one starts (THE MOON): around a crystal spire up to a crescent moon.
    python build_climb.py [--script]      then build.sh climb
Every climb = 6 sections, between them a terrace (= saved). The builder checks every jump: is something in the way, and is there room to run up for the speed it needs (fly)?"""
import math, os, random, sys
HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE_, "..")); sys.path.insert(0, os.path.join(HERE_, "..", "wipeout")); sys.path.insert(0, HERE_)
from common import *
import art, ui, heaven as h, foam as w
from heaven import P2, MARBLE, GOLD, PAVE, SHINE
g = Game("climb"); R = random.Random(4); CLIP = "materials/tools/toolsplayerclip.vmat"; NIGHT, GLOBE, SUNNY, COMET = (M("c_" + n) for n in ("night", "globe", "sun", "comet")); WORLDS = [M(f"c_world{i}") for i in range(6)]
RAD, TURN, RISE, HALF, PLAZA_R, TOWER, TOWER_TOP = 400, 200, 300, 16, 790, 170, 985        # radius of the ways, degrees and height of a section, half a terrace in degrees, plaza, tower
BALL, BALL_Z, TOP = 720, 1720, 2476                                         # the globe, the terrace over it
SUN_AT = (0, 0, 1520); ARC = math.radians(TURN - 2 * HALF) * RAD; Z = [RISE * k for k in range(7)]
PARTS = ["COLUMNS", "CLOCKWORK", "FEATHERS", "CLOUD JUMP", "PLANETS", "STAR PATH"]
# r = radius of a step, n = steps, zig = so far to the left and right of the middle line. vz, go = what a cloud gives
WAYS = [dict(name="THE TOWER", at=0, color=[120, 200, 255], zig=22, columns=(([0, 1], 42, 8), ([2], 26, 6), ([3], 18, 6)), gears=(([0, 1], 40, 6, (2, 5), 0), ([2], 32, 5, (1, 2, 3, 4, 5), 30), ([3], 26, 5, (0, 1, 2, 3, 4, 5), 30)), feathers=(44, 7, 3.0), clouds=(62, 4, 310, 657), planets=(48, 40, 1), stars=(([0, 1], 42, 7), ([2], 28, 6), ([3], 26, 5)))]        # columns, gears and stars: one set for each difficulty (0 normal, 1 hard, 2 insane, 3 impossible)
AIR = (0, 25, 50, 85)        # so much faster than 250 a good player flies with strafes (middle of the jump), for each difficulty
ONLY = []; LVS = {}        # [entity, difficulties it is there for], and the same for every shape
def for_levels(name, lvs, make, **k):
    """everything make() builds that does not move, as one entity that is there for some difficulties only"""
    made = own(make); MOVES.update({m: name for m in made}); LVS.update({m: set(lvs) for m in made}); ONLY.append([name, lvs]); return g.brush(name, made, on=0 in lvs, solid=True, at=k.get("at", (0, 0, 0)))
tag = lambda part, lvs: f"{part}@{'+'.join(map(str, lvs))}"
def pend(clock, x, y, top, a, phase, lvs):
    i = len(PENDS); m = [w.solid(g, f) for f in (w.tube([(0, 0, -4), (0, 0, -140)], 3.5, (1, 0, 0), "yellow", 8), w.ball((0, 0, -160), 27, "yellow", 18, 12, (.62, .62, 1)), w.tube([(27 * math.cos(t), 0, -160 + 27 * math.sin(t)) for t in [2 * math.pi * v / 20 for v in range(20)]], 3, (0, 1, 0), "halo", 8, True))]
    LVS.update({q: set(lvs) for q in m}); thing(f"pend_{i}", m, (0, 0, 0)); PENDS.append([clock, round(x, 1), round(y, 1), round(top, 1), round(a % 360, 1), 160, round(phase, 4), lvs])
SHAPES = {}; make_mesh = g.b.mesh
def mesh_(faces, mats, *a, **k): i = make_mesh(faces, mats, *a, **k); SHAPES[i] = ([f[1] for f in faces], mats); return i
g.b.mesh = mesh_; MOVES = {}        # shape -> the moving thing it belongs to
show = lambda faces: g.b.link(w.solid(g, faces))
def own(make):
    """what make() puts into the world, taken out again: for an entity"""
    n = len(g.b.kids); make(); got = g.b.kids[n:]; del g.b.kids[n:]; return got
def thing(name, meshes, at, solid=None, **k): MOVES.update({m: name for m in meshes}); return g.brush(name, meshes + ([solid] if solid else []), solid=bool(solid), at=at, **k)
def cyl(x, y, r, z0, z1, n=16): return w.solid(g, [((0, 0, 1), [(*p, z1) for p in w.circle((x, y), r, n)], CLIP), ((0, 0, -1), [(*p, z0) for p in w.circle((x, y), r, n)], CLIP)] + [(normal(q), q, CLIP) for p in [w.circle((x, y), r, n)] for i in range(n) for q in [[(*p[i], z0), (*p[(i + 1) % n], z0), (*p[(i + 1) % n], z1), (*p[i], z1)]]], "convex_single")
def sign(lines, c, z, yaw, wide, high):
    """night blue plate with a golden rim, the same text on both sides. lines = [(text, px, color, up, name)], yaw = where the front looks to"""
    plate = w.turn(w.turn(w.pad(w.round_rect(-wide / 2, -high / 2, wide / 2, high / 2, 8), -5, 5, "dark", 2, 2), 90, 0), yaw + 90); show(w.shift(plate, (*c, z))); u = (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0); o = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))
    show(w.tube([(c[0] + u[0] * a, c[1] + u[1] * a, z + b) for a, b in w.round_rect(-wide / 2, -high / 2, wide / 2, high / 2, 8, 4)], 3, (o[0], o[1], 0), "yellow", 8, True))
    for text, px, color, up, name in lines:
        for s in (1, -1): g.text(text, (c[0] + s * o[0] * 5.8, c[1] + s * o[1] * 5.8, z + up), yaw if s > 0 else (yaw + 180) % 360, px, color, name, 64)
FLIGHTS = []
def pace(d):        # so fast is a player who ran d (sv_accelerate 5.5, sv_friction 5.2)
    v = x = 0.
    while x < d and v < 250: v = min(250, v + (1375 - 5.2 * v) / 128); x += v / 128
    return v
def fly(name, p, q, run, v=302, bulge=0, skip=(), top=250, air=0):
    """a jump from p to q (middle of the body at both ends). run = so much room to run up, bulge = so far he steers outwards on the way"""
    T = (v + math.sqrt(v * v - 1600 * (q[2] - p[2]))) / 800; a0, a1 = math.atan2(p[1], p[0]), math.atan2(q[1], q[0]); a1 = a0 + (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; pts = []
    for k in range(25):
        f = k / 24; x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f
        if bulge: rr = math.hypot(p[0], p[1]) + bulge * 4 * f * (1 - f); a = a0 + (a1 - a0) * f; x, y = rr * math.cos(a), rr * math.sin(a)
        pts.append((x, y, p[2] + v * T * f - 400 * (T * f) ** 2 + 2))
    need = sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:])) / T; have = min(top, pace(run)) + air if run is not None else 9999; FLIGHTS.append((name, pts, set(skip), need, have)); return pts
SOLID = []        # everything solid near the ways, for the check: [name, x, y, r, z0, z1]
def equirect(c, r, tris, mat, n=48, rows=24, inside=False, flip=False):
    """faces of a ball with one picture around it. tris(lon, lat) = keep this piece"""
    P = lambda i, j: (c[0] + r * math.sin(math.pi * i / rows) * math.cos(2 * math.pi * j / n), c[1] + r * math.sin(math.pi * i / rows) * math.sin(2 * math.pi * j / n), c[2] + r * math.cos(math.pi * i / rows)); out = []
    for i in range(rows):
        for j in range(n):
            for t in ([(i, j), (i + 1, j), (i + 1, j + 1)] if i < rows - 1 else [], [(i, j), (i + 1, j + 1), (i, j + 1)] if i else [], [(i, j), (i + 1, j), (i, j + 1)] if i == rows - 1 else []):
                if len(t) < 3 or i == rows - 1 and t[1] == (i + 1, j + 1): continue
                pts = [P(a, b % n) for a, b in t]; uv = [((b if a not in (0, rows) else j + .5) / n, a / rows) for a, b in t]; mid = [sum(p[k] for p in pts) / 3 for k in range(3)]
                if tris and not all(tris(p) for p in pts): continue
                a, b = w.sub(pts[1], pts[0]), w.sub(pts[2], pts[0]); aa, ab, bb = w.dot(a, a), w.dot(a, b), w.dot(b, b); D = aa * bb - ab * ab; ax = []
                for q in (0, 1):
                    d1, d2 = uv[1][q] - uv[0][q], uv[2][q] - uv[0][q]; s, u = (d1 * bb - d2 * ab) / D, (d2 * aa - d1 * ab) / D; G = [(s * a[k] + u * b[k]) for k in range(3)]; ax.append((*[x * 2048 for x in G], (uv[0][q] - w.dot(G, pts[0])) * 2048))
                nn = normal(pts); nn = nn if w.dot(nn, w.sub(mid, c)) > 0 else [-x for x in nn]; nn = [-x for x in nn] if inside else nn; out.append((nn, pts, mat, (*ax, 2048, 2048)))
    return out
def world(c, r, k, n=20, rows=12): return equirect(c, r, None, WORLDS[k % 6], n, rows)
def gear(r, teeth, deep, z, mat=GOLD, hole=.72, tooth=.13):
    """a toothed ring, lies flat, middle in (0, 0)"""
    lo, li = [], []
    for i in range(teeth):
        for f, k in ((.0, 1), (.28, 1), (.40, 1 + tooth), (.62, 1 + tooth), (.74, 1)): a = 2 * math.pi * (i + f) / teeth; lo.append((r * k * math.cos(a), r * k * math.sin(a))); li.append((r * hole * math.cos(a), r * hole * math.sin(a)))
    n = len(lo); f = []
    for i in range(n):
        j = (i + 1) % n; a, b, c, d = li[i], lo[i], lo[j], li[j]; q = [(*b, z), (*c, z), (*c, z + deep), (*b, z + deep)]; f += [((0, 0, 1), [(*p, z + deep) for p in (a, b, c, d)], mat), ((0, 0, -1), [(*p, z) for p in (a, b, c, d)], mat), (normal(q), q, mat)]; q = [(*a, z), (*a, z + deep), (*d, z + deep), (*d, z)]; f.append((normal(q), q, mat))
    return f
def outward(p, c): n = normal(p); return n if w.dot(n, w.sub(p[0], c)) > 0 else [-v for v in n]
def spokes(r, z, deep, n=5, wide=9, mat=GOLD): return [w.turn(boxes((0, -wide / 2, z), (r, wide / 2, z + deep), mat), 360 * i / n) for i in range(n)]
def boxes(lo, hi, mat): return [(n, p, mat) for n, p, _ in box(lo, hi)]
def star(r, z0, z1, side, top, points=5):
    """flat star with round arms (the solid part is the circle inside)"""
    pts = [P2(r * (1.34 if i % 2 == 0 else .92), 180 * i / points + 90) for i in range(2 * points)]; n = len(pts); f = []
    for i in range(n): a, b = pts[i], pts[(i + 1) % n]; q = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; f += [((0, 0, 1), [(0, 0, z1), (*a, z1), (*b, z1)], top), ((0, 0, -1), [(0, 0, z0), (*b, z0), (*a, z0)], side), (normal(q), q, side)]
    return f
# ---------------------------------------------------------------- the plaza, the rock below, the clouds around
art.island(g, [P2(PLAZA_R - 6, 15 * i) for i in range(24)], -40, 760, 12, h.IVORY, rock=h.IVORY)
h.disc(g, (0, 0), PLAZA_R, -40, 0, M("h_plaza"), MARBLE, 48, True); h.torus(g, (0, 0, -8), PLAZA_R + 2, 9, (0, 0, 1), GOLD, 72, 8)
for i in range(24):
    a = 15 * i + 7.5
    if i % 2 == 0: x, y = P2(PLAZA_R - 26, a); h.column(g, x, y, 0, 118, 11); show(w.ball((x, y, 132), 13, "halo", 14, 8))
for i in range(22): a = 360 * i / 22 + R.uniform(-5, 5); x, y = P2(PLAZA_R + R.uniform(70, 200), a); h.cloud(g, x, y, R.uniform(-150, -70), R.uniform(130, 230), R, balls=5)
# ---------------------------------------------------------------- the tower: marble, golden rings, four clocks, big gears
h.lathe(g, (0, 0, 0), [(TOWER * a, b) for a, b in ((1.42, TOWER_TOP), (1.36, TOWER_TOP - 26), (1.06, TOWER_TOP - 70), (1.02, TOWER_TOP - 84), (.94, TOWER_TOP - 92), (.94, 640), (1.0, 632), (1.0, 612), (.94, 604), (.96, 334), (1.02, 326), (1.02, 306), (.96, 298), (1.0, 60), (1.12, 48), (1.12, 24), (1.24, 16), (1.24, 0))], [GOLD, MARBLE, GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD, MARBLE, MARBLE], 32, "default")
SOLID.append(["tower", 0, 0, TOWER * 1.24, 0, TOWER_TOP - 100]); SOLID.append(["tower head", 0, 0, TOWER * 1.42, TOWER_TOP - 100, TOWER_TOP])
for i in range(16):        # flutes
    x, y = P2(TOWER * .955, 22.5 * i); [g.b.link(g.b.mesh([(n, [(a + x, b + y, c) for a, b, c in p], 0) for n, p, _ in w.turn(boxes((-5, -4, z0), (6, 4, z1), GOLD), 22.5 * i)], [GOLD], "none")) for z0, z1 in ((64, 294), (338, 600), (644, 890))]
CLOCKS = []
for i in range(4):        # clocks on the tower, their hands show the time of the race
    a, z = 45 + 90 * i, 440; x, y = P2(TOWER * .96 + 6, a)
    # the dial: a flat box with the picture, standing upright
    ux, uy = -math.sin(math.radians(a)), math.cos(math.radians(a)); ox, oy = math.cos(math.radians(a)), math.sin(math.radians(a)); q = [(x + ox * 8 + ux * 84 * math.cos(t), y + oy * 8 + uy * 84 * math.cos(t), z + 84 * math.sin(t)) for t in [2 * math.pi * k / 32 for k in range(32)]]; b = [(p[0] - ox * 20, p[1] - oy * 20, p[2]) for p in q]; mv = -(x * ux + y * uy)
    f = [((ox, oy, 0), q, 0, ((ux, uy, 0, mv + 84), (0, 0, -1, z + 84), 168, 168)), ((-ox, -oy, 0), b[::-1], 1)] + [(normal(s), s, 1) for k in range(32) for s in [[b[k], b[(k + 1) % 32], q[(k + 1) % 32], q[k]]]]; g.b.link(g.b.mesh([(n if w.dot(normal(p), n) > 0 else [-v for v in n], p, m, *t) for n, p, m, *t in f], [M("c_dial"), GOLD], "none")); h.torus(g, (x + ox * 8, y + oy * 8, z), 86, 6, (ox, oy, 0), GOLD, 40, 8)
    for name, long, wide in (("hour", 42, 7), ("minute", 66, 5)): thing(f"{name}_{i}", [w.solid(g, w.shift(boxes((0, -wide / 2, -8), (3, wide / 2, long), M("dark")), (0, 0, 0)))], (0, 0, 0), None); CLOCKS.append([name, round(x + ox * (11 if name == "hour" else 15), 1), round(y + oy * (11 if name == "hour" else 15), 1), z, a])
WHEELS = []
for i, (a, z, r, teeth, way) in enumerate(((0, 180, 78, 18, 1), (62, 180, 52, 12, -1), (150, 180, 78, 18, 1), (242, 190, 52, 12, -1), (90, 440, 40, 11, 1), (180, 440, 40, 11, -1), (290, 770, 74, 18, 1), (345, 655, 50, 12, -1))):
    x, y = P2(TOWER * 1.0 + 16, a); thing(f"wheel_{i}", [w.solid(g, f) for f in (gear(r, teeth, 12, -6), *spokes(r * .75, -4, 8), w.shift(w.ball((0, 0, 0), r * .2, "yellow", 14, 8), (0, 0, 0)))], (0, 0, 0)); WHEELS.append([round(x, 1), round(y, 1), z, a, round(way * 900 / teeth, 1)])
# ---------------------------------------------------------------- the two ways
at_ = lambda a, r=RAD: tuple(round(v, 1) for v in P2(r, a))
ROUTES = []; COGS = []; PENDS = []; TRAINS = []; HOLES = []
def cog(name, x, y, z, r, teeth): thing(name, [w.solid(g, w.shift(f, (x, y, z))) for f in (gear(r, teeth, 11, -25, hole=.6),)], (x, y, z)); COGS.append([name, x, y, z, round(560 / teeth, 1)])
def terrace(k, a, z, way, last, name=None):
    A = way["at"] + a; h.arc(g, 331 if z == TOP else 318, 482, A - HALF, A + HALF, z - 26, z, PAVE, MARBLE, step=8); SOLID.append(["terrace", 318, 482, A - HALF, z - 26, z, A + HALF])
    for r in (317, 483): [show(w.tube([(*P2(r, A - HALF + 2 * HALF * i / 12), z - 6) for i in range(13)], 5, (0, 0, 1), "yellow", 8))]
    for s in (-1, 1): x0, y0 = P2(317, A + s * HALF); x1, y1 = P2(483, A + s * HALF); show(w.tube([(x0, y0, z - 6), (x1, y1, z - 6)], 5, (0, 0, 1), "yellow", 8))
    if z < TOWER_TOP - 60:        # it hangs on the tower
        for s in (-9, 9): p, q, m = P2(150, A + s), P2(330, A + s), P2(250, A + s); d_ = (54, 48) if k == 2 else (120, 62); show(w.tube([(*p, z - d_[0]), (*m, z - d_[1]), (*q, z - 30)], 9, (-math.sin(math.radians(A + s)), math.cos(math.radians(A + s)), 0), "white", 10))
    else: h.torus(g, (*P2(RAD, A), z - 60), 62, 5, (0, 0, 1), SHINE, 40, 8); h.lathe(g, (*P2(RAD, A), z - 26), [(70, 0), (52, -26), (16, -60), (3, -92)], [MARBLE, MARBLE, GOLD], 16)
    if not last:        # a gate of light in the color of the way, the name of the next part over it
        B = A + HALF - 5; c = P2(RAD, B); ux, uy = P2(1, B); arch = [(c[0] + ux * 74 * math.cos(math.radians(t)), c[1] + uy * 74 * math.cos(math.radians(t)), z + 36 + 92 * math.sin(math.radians(t))) for t in range(0, 181, 12)]; arch = [(c[0] + ux * 74, c[1] + uy * 74, z), *arch, (c[0] - ux * 74, c[1] - uy * 74, z)]
        show(w.tube(arch, 7, (-uy, ux, 0), lambda i, j: "yellow" if i % 5 == 2 else "white", 12))
        sign([(name, .30, "255 214 110 255", 0, "")], c, z + 156, (B - 90) % 360, 15 * len(name) * .72 + 30, 34)
    x, y = P2(RAD, A); return dict(x=round(x, 1), y=round(y, 1), z=z, a=A % 360, yaw=round((A + 90) % 360, 1))
for wi, way in enumerate(WAYS):
    base = way["at"]; rests = [dict(zip("xy", at_(base - 10)), z=0, a=(base) % 360, yaw=(base + 90) % 360)]; sections = []
    for k, part in enumerate(PARTS):
        a0, z0 = base + TURN * k, Z[k]; steps = []; more = {}; deg = lambda s: math.degrees(s / RAD)
        tags = [part]
        def line(r, n, zig=way["zig"]):        # n equal steps with equal gaps
            gap = (ARC - 2 * r * n) / (n + 1); return [(a0 + HALF + deg(gap * (j + 1) + r * (2 * j + 1)), z0 + round(RISE * (j + 1) / (n + 1), 1), RAD + zig * (1 if j % 2 else -1)) for j in range(n)]
        def put_(a, z, rr, r, ent=None, **q): x, y = at_(a, rr); steps.append(dict(x=x, y=y, z=round(z, 1), r=r, **({"e": ent} if ent else {}), **q)); return x, y
        if k == 0:
            tags = []
            for si, (lvs, r, n) in enumerate(way["columns"]):
                name = tag(part, lvs); tags.append((name, len(steps), lvs)); fixed = []
                for j, (a, z, rr) in enumerate(line(r, n)):
                    e = f"col_{si}_{j}" if j < 2 else None; x, y = put_(a, z, rr, r, e, lv=lvs, n=j); q = r / 30
                    make = lambda: (h.lathe(g, (x, y, 0), [(30 * q, z), (30 * q, z - 7), (24 * q, z - 15), (20 * q, z - 18), (18 * q, z - 22), (21 * q, min(18, z * .3)), (27 * q, min(12, z * .2)), (27 * q, 0)] if z > 50 else [(30 * q, z), (30 * q, z - 7), (24 * q, z - 14), (26 * q, 0)], ([MARBLE, GOLD, GOLD, GOLD, MARBLE, GOLD, MARBLE] if z > 50 else [MARBLE, GOLD, MARBLE]), 18), R.random() < .7 and h.torus(g, (x, y, z * .55), 20 * q + 1, 3 * q, (0, 0, 1), GOLD, 20, 6), g.b.link(cyl(x, y, r, 0, z)))
                    if e: for_levels(e, lvs, make, at=(x, y, 0))
                    else: fixed.append(own(make))
                    SOLID.append([name, x, y, r, 0, z])
                for_levels(f"columns_{si}", lvs, lambda: [g.b.link(m) for q in fixed for m in q])
        elif k == 1:
            tags = []
            for si, (lvs, r, n, swings, lift) in enumerate(way["gears"]):
                name = tag(part, lvs); tags.append((name, len(steps), lvs)); pos = line(r, n); fixed = []
                def fix(make): fixed.extend(own(make))
                for j, (a, z, rr) in enumerate(pos):
                    x, y = put_(a, z, rr, r, lv=lvs, n=j); fix(lambda: show(w.pad(w.circle((x, y), r, 20), z - 13, z, ["yellow", "white"], 3, 3))); fix(lambda: show(w.tube([(x, y, z - 60), (x, y, z - 13)], 7, (1, 0, 0), "yellow", 10))); fix(lambda: g.b.link(cyl(x, y, r, z - 14, z))); SOLID.append([name, x, y, r, z - 34, z]); n0 = len(SHAPES); cog(f"cog_{si}_{j}", x, y, z, r + 11, 10 + r // 6); LVS.update({m: set(lvs) for m in list(SHAPES)[n0:]}); ONLY.append([f"cog_{si}_{j}", lvs]); ix, iy = P2(150, a); dial = min(abs((a - 45 - 90 * i + 180) % 360 - 180) for i in range(4)) < 32 and z - 52 > 316; fix(lambda: show(w.tube([(ix, iy, 316 if dial else z - 52), (x, y, z - 52)], 5, (0, 0, 1), "white", 8)))        # under the clock, not through it
                ends = [(a0 + HALF, z0, RAD), *pos, (a0 + TURN - HALF, z0 + RISE, RAD)]
                for s in swings:        # pendulum over the gap before step s
                    p, q = ends[s], ends[s + 1]; a = (p[0] + q[0]) / 2; zm = (p[1] + q[1]) / 2; top = zm + 196 + lift; x, y = P2(RAD, a); X0, Y0 = P2(150, a); fix(lambda: show(w.tube([(X0, Y0, top), (x, y, top)], 7, (0, 0, 1), "white", 10))); fix(lambda: show(w.ball((x, y, top), 13, "yellow", 14, 8))); pend(0, x, y, top, a, len(PENDS) * .37, lvs)
                for_levels(f"clockwork_{si}", lvs, lambda: [g.b.link(m) for m in fixed])
        elif k == 2:
            r, n, hold = way["feathers"]
            for j, (a, z, rr) in enumerate(line(r, n, 0)):
                e = f"fea_{wi}_{j}"; x, y = put_(a, z, rr, r, e, fea=1, hold=hold, box=[round(a % 360, 2), r + 32, 270, 140], tol=30); o, t = P2(1, a), P2(1, a + 90); ix, iy = P2(150, a); fx = lambda s, d, zz: (x + o[0] * d + t[0] * s, y + o[1] * d + t[1] * s, zz)
                feather = lambda mat, physics: own(lambda: h.blade(g, (ix, iy, z - 26), (o[0], o[1], .045), (t[0], t[1], 0), 370, 2 * r + 26, 6, 8, mat=mat, physics=physics))        # solid = exactly what you see, from the tower to the tip (before: a box in the middle, João fell through the ends)
                thing(e, feather(h.FEATHER, "none"), (x, y, z)); g.brush("solid_" + e, feather(CLIP, "convex_single"), at=(x, y, z)); SOLID.append([part, x, y, r, z - 12, z])
        elif k == 3:
            r, n, vz, shot = way["clouds"]
            c0 = 88 + r; pitch = (ARC - c0) / n; p = [(a0 + HALF + deg(c0 + pitch * j), z0 + 26 + 15 * j, RAD + way["zig"] * (1 if j % 2 else -1)) for j in range(n)]; goals = [(*at_(a, rr), z) for a, z, rr in p[1:]] + [(*at_(a0 + TURN - HALF + 6), z0 + RISE)]        # the first one is a normal jump, then they throw forward, the last one straight into the night
            for j, (a, z, rr) in enumerate(p):
                e = f"cloud_{wi}_{j}"; x, y = put_(a, z, rr, r, e, cloud=1, to=list(goals[j]), vz=vz if j < n - 1 else shot); thing(e, own(lambda: (h.cloud(g, 0, 0, -.42 * r, r * .92, R, .62, 6), h.torus(g, (0, 0, -.40 * r), r * 1.12, 2.4, (0, 0, 1), SHINE, 32, 6))), (0, 0, 0))
                path = fly(part, (x, y, z), goals[j], None, vz if j < n - 1 else shot, skip=(part,)); ins = [math.dist((q[0], q[1], q[2] + 36), (0, 0, BALL_Z)) < BALL for q in path]
                if ins[-1] and not ins[0]: HOLES.append(tuple(path[ins.index(True)][c] + (0, 0, 36)[c] for c in range(3)))        # here he flies into the globe
        elif k == 4:
            rs, rt, stops = way["planets"][1], way["planets"][0], way["planets"][2]; marks = [a0 + HALF + (TURN - 2 * HALF) * i / (stops + 1) for i in range(stops + 2)]; heights = [z0 + RISE * i / (stops + 1) for i in range(stops + 2)]
            for i in range(stops + 1):
                e = f"plan_{wi}_{i}"; free = 26; s0 = (0 if i == 0 else rs) + free + rt; s1 = (0 if i == stops else rs) + free + rt; p0, p1 = at_(marks[i] + deg(s0)), at_(marks[i + 1] - deg(s1)); A = (*p0, heights[i] + 14); B = (*p1, heights[i + 1] - 22); x, y, z = A; kind = (wi * 3 + i) % 6
                look = [w.solid(g, f) for f in ([q for q in world((x, y, z - rt * .95), rt * 1.1, kind) if min(p[2] for p in q[1]) > -1e9], w.pad(w.circle((x, y), rt, 24), z - 9, z, ["yellow", "white"], 3, 2))]; ringed = own(lambda: h.torus(g, (x, y, z - rt * .95), rt * 1.62, 3.4, (.25, .1, 1), SHINE, 40, 6)); g.train(e, look + ringed + [cyl(x, y, rt, z - 9, z)], A, [A, B], speed=100)
                steps.append(dict(x=x, y=y, z=A[2], r=rt, e=e, train=len(TRAINS))); TRAINS.append(dict(e=e, a=[round(v, 1) for v in A], b=[round(v, 1) for v in B], way=wi))
                if i < stops: x, y = put_(marks[i + 1], heights[i + 1], RAD, rs); show(world((x, y, z_ := heights[i + 1] - rs * .95), rs * 1.1, kind + 3)); show(w.pad(w.circle((x, y), rs, 24), heights[i + 1] - 9, heights[i + 1], ["yellow", "white"], 3, 2)); g.b.link(cyl(x, y, rs, heights[i + 1] - 9, heights[i + 1])); SOLID.append([part, x, y, rs, heights[i + 1] - 9, heights[i + 1]])
        else:
            tags = []
            for si, (lvs, r, n) in enumerate(way["stars"]):
                name = tag(part, lvs); tags.append((name, len(steps), lvs)); last = None; fixed = []
                for j, (a, z, rr) in enumerate(line(r, n)):
                    e = f"star_{si}_{j}"; x, y = put_(a, z, rr, r, e, star=j % 2, lv=lvs, n=j); thing(e, [w.solid(g, w.shift(star(r, -9, 0, M("c_starside"), M("c_star")), (x, y, z)))], (x, y, z), cyl(x, y, r, z - 9, z), on=0 in lvs); thing(f"ghost_{si}_{j}", [w.solid(g, w.shift(star(r * .97, -6, -4, M("c_ghost"), M("c_ghost")), (x, y, z)))], (x, y, z), on=0 in lvs); ONLY.append([f"ghost_{si}_{j}", lvs]); SOLID.append([name, x, y, r, z - 9, z])
                    if last: d = math.dist(last, (x, y, z - 5)); u = [(q - p) / d for p, q in zip(last, (x, y, z - 5))]; fixed += own(lambda: show(w.tube([tuple(p + v * r * 1.3 for p, v in zip(last, u)), tuple(p - v * r * 1.3 for p, v in zip((x, y, z - 5), u))], 1.1, (-u[1], u[0], 0), M("c_line"), 6)))
                    last = (x, y, z - 5)
                for m in fixed: MOVES[m] = f"starline_{si}"
                g.brush(f"starline_{si}", fixed, on=0 in lvs, solid=False, at=(0, 0, 0)); ONLY.append([f"starline_{si}", lvs])
            # the inner lane: small crystals, higher jumps, they never go out but they fall at once. In the middle it touches the golden way: change there
            tags.append(("CRYSTALS", len(steps), None)); r, n, R1 = 22, 5, 292; arc1 = math.radians(TURN - 2 * HALF) * R1; gap = (arc1 - 2 * r * n) / (n + 1)
            for j in range(n):
                a = a0 + HALF + math.degrees((gap * (j + 1) + r * (2 * j + 1)) / R1); z = z0 + RISE * (j + 1) / (n + 1); e = f"crystal_{j}"; x, y = put_(a, z, R1, r, e, fea=1, hold=.6, lane=1, n=j + 3); g.brush("solid_" + e, [cyl(x, y, r, z - 12, z)], at=(x, y, z)); SOLID.append(["CRYSTALS", x, y, r, z - 12, z])
                thing(e, [w.solid(g, w.shift(f, (x, y, z))) for f in (w.pad(w.circle((0, 0), r, 8), -10, 0, "dark", 3, 2), w.pad(w.circle((0, 0), r - 7, 8), -3, .8, "halo", 1, 2))] + own(lambda: (h.torus(g, (x, y, z - 5), r + 1, 2.6, (0, 0, 1), GOLD, 20, 8), h.lathe(g, (x, y, z - 10), [(r - 7, 0), (r * .5, -16), (2, -46)], [M("m_crystal"), M("m_crystal")], 8))), (x, y, z))
        if k in (0, 1, 5):        # the fast lane, far outside: golden springs. They throw up, the speed and the way are his own
            R1, r, vz, n = 505, 26, 480, 5; long_ = math.radians(TURN - 2 * HALF) * R1; first_ = 176; gap = (long_ - first_) / n; pts = []
            for j in range(n):
                a = a0 + HALF + math.degrees((first_ + gap * j) / R1); z = z0 + 30 + 54 * j; e = f"spring_{k}_{j}"; x, y = put_(a, z, R1, r, e, cloud=1, pad=1, lane=1, vz=vz, n=2 * j); pts.append((x, y, z)); thing(e, own(lambda: (show(star(r * .8, -7, 0, M("c_starside"), M("c_star"))), h.torus(g, (0, 0, -4), r + 5, 3, (0, 0, 1), SHINE, 32, 8), h.torus(g, (0, 0, -16), r * .72, 2.4, (0, 0, 1), SHINE, 28, 6), h.torus(g, (0, 0, -27), r * .45, 1.8, (0, 0, 1), SHINE, 24, 6))), (0, 0, 0))
            q0_, q1_ = at_(a0 + HALF - 1, 472), at_(a0 + TURN - HALF + 2, 470); way_ = [(*q0_, z0), *pts, (*q1_, z0 + RISE)]
            for j, (p, q) in enumerate(zip(way_, way_[1:])): l = math.dist(p[:2], q[:2]); u = [(q[c] - p[c]) / l * 14 for c in (0, 1)]; fly("SPRINGS", (p[0] + u[0], p[1] + u[1], p[2]), (q[0] - u[0], q[1] - u[1], q[2]), 200, vz if j else 302, skip=("SPRINGS",), air=45)
        sections.append(dict(kind=part.lower().split()[0], steps=steps, **more)); rests.append(terrace(k + 1, TURN * (k + 1), Z[k + 1], way, k == 5, PARTS[k + 1] if k < 5 else None))
        if k in (0, 1, 2, 5):        # normal jumps from step to step, at the edges
            tags = [(part, 0, None)] if tags == [part] else tags
            for (name, i0, lvs), nxt in zip(tags, [*tags[1:], (0, len(steps) - (5 if k in (0, 1, 5) else 0), 0)]):
                R1 = 292 if name == "CRYSTALS" else RAD; line_ = [(*at_(a0 + HALF - 1, max(R1, 336)), z0, 0), *[(q["x"], q["y"], q["z"], q["r"]) for q in steps[i0:nxt[1]]], (*at_(a0 + TURN - HALF + 1, max(R1, 336)), z0 + RISE, 0)]
                for p, q in zip(line_, line_[1:]): d = math.dist(p[:2], q[:2]); u = [(q[c] - p[c]) / d for c in (0, 1)]; fly(name, (p[0] + u[0] * (p[3] + 10), p[1] + u[1] * (p[3] + 10), p[2]), (q[0] - u[0] * (q[3] + 8), q[1] - u[1] * (q[3] + 8), q[2]), 2 * p[3] + 20 if p[3] else 100, skip=(name,), air=AIR[lvs[0]] if lvs else 0)
    # the start: a gate with the name, golden floor line to the first column
    B = base - 7; c = P2(RAD, B); ux, uy = P2(1, B); arch = [(c[0] + ux * 86 * math.cos(math.radians(t)), c[1] + uy * 86 * math.cos(math.radians(t)), 60 + 100 * math.sin(math.radians(t))) for t in range(0, 181, 12)]; show(w.tube([(c[0] + ux * 86, c[1] + uy * 86, 0), *arch, (c[0] - ux * 86, c[1] - uy * 86, 0)], 11, (-uy, ux, 0), lambda i, j: "yellow" if i % 5 == 2 else "white", 14))
    sign([(way["name"], .46, " ".join(map(str, way["color"])) + " 255", 6, ""), ("", .22, "255 90 90 255", -20, f"door_{wi}")], c, 208, (B - 90) % 360, 176, 62)
    # the beam of light at the end: up through the globe into the sun
    x, y = rests[6]["x"], rests[6]["y"]; h.torus(g, (x, y, Z[6] + 3), 40, 4, (0, 0, 1), SHINE, 36, 8)
    for q in range(4): a = 45 * q; dx, dy = 34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a)); art.sheet(g, "beam", [(x - dx, y - dy, Z[6]), (x + dx, y + dy, Z[6]), (x + dx, y + dy, TOP + 40), (x - dx, y - dy, TOP + 40)], M("c_beam"), (dx / 34, dy / 34, 0, 34 - (x * dx + y * dy) / 34), (0, 0, -1, TOP + 40), 68, TOP + 40 - Z[6])
    ROUTES.append(dict(name=way["name"], color=way["color"], at=base, rests=rests, parts=sections, names=PARTS, top=[TOP, 330]))
exec(open(os.path.join(HERE_, "moon.py"), encoding="utf8").read())        # the second climb
# ---------------------------------------------------------------- the globe: outside blue and gold, inside the night. Two round holes where the ways go in
keep = lambda r: lambda m: all(math.dist([q * BALL / r for q in m], hole_at(o)) > 169 for o in HOLES)
def hole_at(o): d = math.sqrt(sum(q * q for q in o)); return [q / d * BALL for q in o]
HOLES = [(x, y, z - BALL_Z) for x, y, z in HOLES]; assert len(HOLES) == 1; HOLES.append((-HOLES[0][0], -HOLES[0][1], HOLES[0][2]))        # the second one is a window
outer = equirect((0, 0, 0), BALL, keep(BALL), GLOBE, 80, 40); inner = equirect((0, 0, 0), BALL - 8, keep(BALL - 8), NIGHT, 80, 40, True); key = lambda p: tuple(round(v, 1) for v in p); edges = {}
for n, p, *_r in outer:
    p = p if w.dot(normal(p), n) > 0 else p[::-1]
    for a, b in zip(p, p[1:] + p[:1]): edges[key(a), key(b)] = (a, b)
def rounded(faces, r):        # the corners at a hole go onto its circle: a clean edge
    count = {}
    for n, p, *_r in faces:
        for a, b in zip(p, p[1:] + p[:1]): e = frozenset((key(a), key(b))); count[e] = count.get(e, 0) + 1
    edge = {k for e, c in count.items() if c == 1 for k in e}
    def to(p):
        if key(p) not in edge: return p
        o = min((unit_(o) for o in HOLES), key=lambda o: math.dist([q * r for q in o], p)); d = w.dot(o, p) / r; side = w.unit([a - o[k] * w.dot(o, p) for k, a in enumerate(p)]); t = 172 / BALL; return tuple(r * (o[k] * math.sqrt(1 - t * t) + side[k] * t) for k in range(3))
    return [(n, [to(p) for p in pts], *q) for n, pts, *q in faces]
unit_ = w.unit; outer, inner = rounded(outer, BALL), rounded(inner, BALL - 8); edges = {}
for n, p, *_r in outer:
    p = p if w.dot(normal(p), n) > 0 else p[::-1]
    for a, b in zip(p, p[1:] + p[:1]): edges[key(a), key(b)] = (a, b)
s = (BALL - 8) / BALL; rim = [(a, b) for (ka, kb), (a, b) in edges.items() if (kb, ka) not in edges]
faces = outer + inner + [(normal(q), q, GOLD) for a, b in rim for q in [[b, a, tuple(v * s for v in a), tuple(v * s for v in b)]]]; show([(n, [(x, y, z + BALL_Z) for x, y, z in p], m, *[((*q[0][:3], q[0][3] - q[0][2] * BALL_Z), (*q[1][:3], q[1][3] - q[1][2] * BALL_Z), *q[2:]) for q in t]) for n, p, m, *t in faces])
for o in HOLES: c = hole_at(o); h.torus(g, (c[0], c[1], c[2] + BALL_Z), 172, 15, c, GOLD, 56, 12)
h.lathe(g, (0, 0, 0), [(TOWER * 1.5, BALL_Z - 700), (TOWER * 1.62, BALL_Z - 715), (TOWER * 1.2, TOWER_TOP + 6), (TOWER * .9, TOWER_TOP - 6)], [GOLD, GOLD, GOLD], 32)
for i, (r, ax) in enumerate(((729, (.35, .1, 1)), (735, (1, .25, .4)), (741, (.2, 1, .55)))): thing(f"ring_{i}", own(lambda: h.torus(g, (0, 0, 0), r, 5, ax, GOLD, 96, 8)), (0, 0, 0))
# inside: a sun, planets around it, golden circles, falling stars
thing("sun", [w.solid(g, equirect((0, 0, 0), 92, None, SUNNY, 32, 16))], (0, 0, 0)); thing("corona", own(lambda: [h.torus(g, (0, 0, 0), r, 2.2, ax, SHINE, 56, 6) for r, ax in ((112, (0, 0, 1)), (124, (1, .2, .3)), (136, (.2, 1, .3)))]), (0, 0, 0))
ORBITS = [[165, 13, 34, 0, 8], [200, 19, 23, 2, -12], [238, 16, 17, 4, 16], [272, 24, 11, 1, -7]]
for i, (r, size, speed, kind, tilt) in enumerate(ORBITS): thing(f"orb_{i}", [w.solid(g, world((0, 0, 0), size, kind, 18, 10))] + (own(lambda: h.torus(g, (0, 0, 0), size * 1.75, 2, (.3, 0, 1), SHINE, 32, 6)) if i in (1, 3) else []), (0, 0, 0)); thing(f"path_{i}", own(lambda: h.torus(g, (0, 0, 0), r, .9, (0, 0, 1), M("c_line"), 72, 5)), (0, 0, 0))
for i in range(4): thing(f"comet_{i}", [w.solid(g, w.ball((0, 0, 0), 6, SHINE, 10, 6)), w.solid(g, w.tube([(-8, 0, 0), (-60, 0, 0), (-150, 0, 0)], [5, 3, .6], (0, 0, 1), COMET, 8))], (0, 0, 0))
# ---------------------------------------------------------------- over the globe: the terrace of the winners, a halo, wings
h.disc(g, (0, 0), 330, TOP - 30, TOP, M("h_plaza"), MARBLE, 48, True); h.torus(g, (0, 0, TOP - 8), 332, 8, (0, 0, 1), GOLD, 64, 8); h.lathe(g, (0, 0, TOP - 30), [(300, 0), (210, -40), (170, -62)], [GOLD, MARBLE], 32)
for i, (dx, deep, r) in enumerate(((0, 60, 46), (-96, 40, 40), (96, 26, 40))): show(w.pad(w.circle((dx, 40), r, 28), TOP - 4, TOP + deep, ["white", "yellow"], 4, 3)); g.b.link(cyl(dx, 40, r, TOP - 4, TOP + deep)); g.text(str(i + 1), (dx, 40 - r - 1.5, TOP + deep / 2), 270, .42, "255 214 110 255", "", 64)
PODIUM = [[0, 40, TOP + 63], [-96, 40, TOP + 43], [96, 40, TOP + 29]]
thing("halo", own(lambda: h.torus(g, (0, 0, 0), 210, 12, (0, 0, 1), SHINE, 72, 12)), (0, 0, 0))
for s in (-1, 1): h.wing(g, (s * 850, 190, BALL_Z - 700), s, 1900, .10); show(w.tube([(s * 585, -150, BALL_Z - 400), (s * 740, -40, BALL_Z - 440), (s * 880, 190, BALL_Z - 420)], [30, 24, 34], (0, 0, 1), "yellow", 14))
for i in range(10): a = 36 * i + 10; x, y = P2(R.uniform(840, 1500), a); h.cloud(g, x, y, R.uniform(300, 2300), R.uniform(120, 260), R, balls=6)
# ---------------------------------------------------------------- the desk, the board, where people stand
# our own models (models/set_show.py, set_shared.py) at the edge of the plaza: the star sphere with its turning rings and the telescope
def sphere(x, y, z, q):
    g.model("sphere_stand", (x, y, z), 0, q)
    for n, axis, speed, back in (("a", "x", 26, False), ("b", "y", 34, True), ("c", "x", 46, False), ("star", "z", 30, False)): g.turning("model_sphere_" + n, "sphere_" + n, (x, y, z + 100 * q), axis, speed, size=q, back=back)
sphere(*P2(PLAZA_R - 100, 225), 0, 1.5); g.model("telescope", (*P2(PLAZA_R - 95, 195), 0), 195)        # the prisoners start between 244 and 294 degrees, the guards between 92 and 122
DESKS = [[*P2(640, 78), 42]]; x, y, z = DESKS[0]; h.desk(g, x, y, 0, 258)
LINES = 9; BY = -700; g.block((290, BY - 8, 60), (610, BY + 8, 350), M("dark")); show(w.tube([(450 + x, BY, zz) for x, zz in w.round_rect(-166, 54, 166, 356, 16, 4)], 9, (0, 1, 0), "yellow", 10, True)); [show(w.tube([(450 + x, BY, 0), (450 + x, BY, 50)], 14, (1, 0, 0), "white", 12)) for x in (-120, 120)]
for i in range(LINES): g.text("", (450, BY + 9.5, 330 - 31 * i), 90, .40 if i else .56, "255 215 90 255" if not i else "255 255 255 255", f"board_{i}", 64)
for i in range(LINES): g.text("", (450, BY - 9.5, 330 - 31 * i), 270, .40 if i else .56, "255 215 90 255" if not i else "255 255 255 255", f"board_{i}", 64)
SEATS = [[round(v, 1) for v in P2(rr, a)] + [3, round((a + 90) % 360, 1)] for a in range(-24, -73, -8) for rr in (330, 378, 426, 474, 522)][:32]        # right behind the gate THE TOWER (angle -7, radius 400), everybody looks through it (João, 2026-12-28)
for x, y, *_ in SEATS: assert all(math.hypot(x - q[1], y - q[2]) > q[3] + 24 or q[4] > 76 for q in SOLID if q[0] != "plaza"), ("something stands on a start place", x, y)
CT = [[round(v, 1) for v in P2(rr, a)] + [3, 270] for rr in (590, 700) for a in (92, 98, 104, 110, 116, 122)]
# the storm: a dark cloud that climbs after the players
art.sheet(g, "storm_a", [(-1500, -1500, 0), (1500, -1500, 0), (1500, 1500, 0), (-1500, 1500, 0)], M("c_storm"), (1, 0, 0, 1500), (0, -1, 0, 1500), 3000, 3000); art.sheet(g, "storm_b", [(-1500, -1500, -26), (1500, -1500, -26), (1500, 1500, -26), (-1500, 1500, -26)], M("c_storm"), (.8, .6, 0, 900), (.6, -.8, 0, 300), 2100, 2100)
# ---------------------------------------------------------------- is anything in the way? The body of a jumping player against everything solid
def blocked():
    bad = []; hits = lambda p, skip: [s[0] for s in SOLID if s[0] not in skip and (p[2] < s[5] - 1 and p[2] + 72 > s[4] and ((math.hypot(p[0] - s[1], p[1] - s[2]) < s[3] + 17) if len(s) == 6 else (s[1] - 17 < math.hypot(p[0], p[1]) < s[2] + 17 and abs((math.degrees(math.atan2(p[1], p[0])) - (s[3] + s[6]) / 2 + 180) % 360 - 180) < (s[6] - s[3]) / 2 + 2.4)))]
    lv_ = lambda n: set(n.split("@")[1].split("+")) if "@" in n else {"0", "1", "2", "3"}
    for name, pts, skip, need, have in FLIGHTS:
        skip = skip | {s_[0] for s_ in SOLID if not lv_(s_[0]) & lv_(name)}        # what is there for another difficulty is not in the way
        for i, c in enumerate(pts[1:-1]): bad += [(name, x, i) for x in hits(c, skip) if not (x == "terrace" and (i < 5 or i > 17))]
        if need > have * .93: bad.append((name, "too far", round(need), round(have)))
    o = [q / BALL for q in hole_at(HOLES[0])]
    for name, pts, *_ in FLIGHTS:        # through the globe only at the hole
        for a, b in zip(pts, pts[1:]):
            for up in (0, 36, 72):
                q = [(v[0], v[1], v[2] + up - BALL_Z) for v in (a, b)]; l = [math.hypot(*v) for v in q]
                if (l[0] < BALL) != (l[1] < BALL) and math.dist([v / l[1] * BALL for v in q[1]], [v * BALL for v in o]) > 150: bad.append((name, "through the globe", up))
    return sorted(set(bad), key=str)
b_ = blocked(); assert not b_, b_
def overlaps():
    """does a gear, wheel or pendulum run into something? The room it needs while it turns against points on every other shape"""
    import numpy as np
    def dots(polys, step=5):
        out = []
        for p in polys:
            p = np.array([v[:3] for v in p], float)
            for i in range(1, len(p) - 1):
                a, b, c = p[0], p[i], p[i + 1]; n = int(min(60, max(1, math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / step)))); u, v = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n); k = u + v <= 1.0001; out.append(a + u[k][:, None] * (b - a) + v[k][:, None] * (c - a))
        return np.concatenate(out)
    linked = set(g.b.kids); seen = {i: q for i, (q, mats) in SHAPES.items() if (i in linked or i in MOVES) and not any("tools" in m for m in mats)}; box_ = {i: (np.min([v[:3] for p in q for v in p], 0), np.max([v[:3] for p in q for v in p], 0)) for i, q in seen.items()}; cache = {}; bad = {}
    turning = [(name, (x, y, z), (0, 0, 1), (x, y, z)) for name, x, y, z, _ in COGS] + [(f"wheel_{i}", (x, y, z), (*P2(1, a), 0), (0, 0, 0)) for i, (x, y, z, a, _) in enumerate(WHEELS)] + [(f"pend_{i}", (x, y, z), (*P2(1, a + 90), 0), (0, 0, 0)) for i, (_, x, y, z, a, *_) in enumerate(PENDS)]; room = {}
    for name, c, ax, zero in turning:
        own_ = np.concatenate([dots(seen[i]) for i, m in MOVES.items() if m == name and i in seen]) - zero
        if name[0] == "w": h_, r_ = own_[:, 2], np.hypot(own_[:, 0], own_[:, 1])
        elif name[0] == "p": h_, r_ = own_[:, 1], np.hypot(own_[:, 0], own_[:, 2])
        else: h_, r_ = own_[:, 2], np.hypot(own_[:, 0], own_[:, 1])
        room[name] = (np.array(c, float), np.array(ax, float), h_.min(), h_.max(), r_.max(), 0 if name[0] == "w" else r_.min())
    skip = lambda name, i: MOVES.get(i) == name or MOVES.get(i, "").startswith(("star", "comet", "storm", "gust", "hand", "halo", "ring", "orb", "sun", "corona", "path", "cloud", "ghost", "plan", "hop", "lit", "hour", "minute", "wheel", "cog", "pend"))
    all_ = {0, 1, 2, 3}; lvs_ = lambda name: next((LVS[i] for i, m in MOVES.items() if m == name and i in LVS), all_)
    for name, (c, ax, h0, h1, r1, r0) in room.items():
        for i in seen:
            lo, hi = box_[i]
            if skip(name, i) or not lvs_(name) & LVS.get(i, all_) or (lo > c + r1 + 9).any() or (hi < c - r1 - 9).any(): continue
            if i not in cache: cache[i] = dots(seen[i])
            q = cache[i] - c; hh = q @ ax; rr = np.linalg.norm(q - hh[:, None] * ax, axis=1); inside = (hh > h0 + .5) & (hh < h1 - .5) & (rr < r1 - .5) & (rr > r0 + .5)
            if name[0] == "p": inside &= (np.degrees(np.arctan2(np.linalg.norm(q - hh[:, None] * ax - (0, 0, 1) * q[:, 2:3], axis=1), -q[:, 2])) < (46 if PENDS[int(name[5:])][0] else 56)) & (rr > 16)        # it swings 46 degrees to both sides, over the hop plates 36
            if name[0] == "w": tower = np.hypot(cache[i][:, 0], cache[i][:, 1]) < TOWER * 1.03; inside &= ~tower        # the axle is in the tower
            if inside.any(): m = cache[i][inside].mean(0); bad.setdefault(name, []).append((MOVES.get(i) or seen_name(i), tuple(int(v) for v in m)))
    names = list(room)
    for a in range(len(names)):        # two turning things
        for b in range(a):
            (c, ax, h0, h1, r1, _), (d, bx, k0, k1, s1, _) = room[names[a]], room[names[b]]
            if np.linalg.norm(c - d) > r1 + s1 + 40 or not lvs_(names[a]) & lvs_(names[b]): continue
            t = np.linspace(0, 2 * np.pi, 180); ring_ = lambda c, ax, h, r: (lambda u: c + ax * h + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * np.cross(ax, u)))(np.cross(ax, (0, 0, 1)) if abs(ax[2]) < .9 else np.array((1., 0, 0))); q = np.concatenate([ring_(d, bx, h, r) for h in (k0, k1) for r in (s1, s1 * .8)]) - c; hh = q @ ax; rr = np.linalg.norm(q - hh[:, None] * ax, axis=1); inside = (hh > h0) & (hh < h1) & (rr < r1)
            if inside.any() and "p" not in names[a][0] + names[b][0]: bad.setdefault(names[a], []).append((names[b], tuple(int(v) for v in (c + d) / 2)))
    dials = [i for i, (_, mats) in SHAPES.items() if M("c_dial") in mats]        # and nothing goes through a clock
    for i in dials:
        lo, hi = box_[i]; c = (lo + hi) / 2; ax = np.array((c[0], c[1], 0)) / math.hypot(c[0], c[1])
        for k in seen:
            if k in dials or MOVES.get(k, "").startswith(("hour", "minute")) or (box_[k][0] > hi + 4).any() or (box_[k][1] < lo - 4).any(): continue
            if k not in cache: cache[k] = dots(seen[k])
            q = cache[k] - c; hh = q @ ax; rr = np.linalg.norm(q - hh[:, None] * ax, axis=1); inside = (hh > 11) & (hh < 40) & (rr < 80)
            if inside.any(): bad.setdefault("clock", []).append((MOVES.get(k) or seen_name(k), tuple(int(v) for v in cache[k][inside].mean(0))))
    return bad
def crowded():
    """THE MOON: every part and every terrace needs its own place. Nothing closer than 14 to a thing of another part, no thing of another part in the room over a floor or in the way of a jump (body 32 x 32 x 72). Parts for different difficulties are never there together"""
    import numpy as np
    keys = list(SHAPES); group = {}; [group.update({keys[i]: name for i in range(a, b)}) for name, a, b in GROUPS]; lv = lambda n: set(n.split("@")[1].split("+")) if "@" in n else {"0", "1", "2", "3"}; both = lambda a, b: bool(lv(a) & lv(b)); base = lambda n: n.split("@")[0]
    linked = set(g.b.kids); got = {}; soft = ("h_soft", "c_line", "c_beam", "tools", "c_storm", "m_wind")
    for i, (q, mats) in SHAPES.items():
        if (i in linked or i in MOVES) and not any(k in m for m in mats for k in soft) and not MOVES.get(i, "").startswith(("hand", "gust", "comet", "storm", "halo", "ring", "sun", "corona", "orb", "path")) and max(v[2] for p in q for v in p) > TOP + 20: got.setdefault(group.get(i, "the rest"), []).extend(q)
    pts = {}
    for name, q in got.items():        # points on every face, 10 apart
        out = []
        for p in q:
            p = np.array([v[:3] for v in p], float)
            for i in range(1, len(p) - 1):
                a, b, c = p[0], p[i], p[i + 1]; n = int(min(60, max(1, math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / 10)))); u, v = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n); k = u + v <= 1.0001; out.append(a + u[k][:, None] * (b - a) + v[k][:, None] * (c - a))
        pts[name] = np.concatenate(out)
    bad = {}; order_ = ["terrace 0"]; [order_.extend([n, f"terrace {k + 1}"]) for k, n in enumerate(NAMES)]; near = lambda a, b: base(a) in order_ and base(b) in order_ and abs(order_.index(base(a)) - order_.index(base(b))) <= 1
    cell = lambda q: q[:, 0] * 4_000_000 + q[:, 1] * 2000 + q[:, 2]; vox = {n: np.unique(np.floor((q[np.hypot(q[:, 0], q[:, 1]) > 135] + 5000) / 14).astype(np.int64), axis=0) for n, q in pts.items()}        # rings around the spire belong there
    for a in vox:        # two parts touch
        if a in ("the rest", "terrace 6"): continue        # the ring of the beam stands on the last terrace
        big = np.unique(np.concatenate([cell(vox[a] + (i, j, k)) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]))
        for b in vox:
            if b == a or base(a) == base(b) or not both(a, b) or near(a, b): continue
            hit = np.isin(cell(vox[b]), big)
            if hit.any(): bad.setdefault((a, b), tuple(int(v) for v in vox[b][hit].mean(0) * 14 - 5000))
    for k, t in enumerate(rests):        # the room over a terrace
        for b, q in pts.items():
            if b in (f"terrace {k}", "the rest") or b == "LADDERS" and k == 0: continue
            d, a = np.hypot(q[:, 0], q[:, 1]), np.degrees(np.arctan2(q[:, 1], q[:, 0])); m = (d > 318) & (d < 482) & (abs((a - t["a"] + 180) % 360 - 180) < HALF - 1) & (q[:, 2] > t["z"] + 2) & (q[:, 2] < t["z"] + 200)
            if m.any(): bad[(f"over terrace {k}", b)] = tuple(int(v) for v in q[m].mean(0))
    for name, way, *_ in FLIGHTS:        # and every jump
        if base(name) not in NAMES and "ladder" not in name: continue
        p = np.array(way); me = "LADDERS" if "ladder" in name else name
        for b, q in pts.items():
            if b == me or not both(me, b): continue
            c = q[(q > p.min(0) - (17, 17, 3)).all(1) & (q < p.max(0) + (17, 17, 75)).all(1)]
            if not len(c): continue
            for i, v in enumerate(p):
                if near(me, b) and not 5 < i < 18: continue
                m = (abs(c[:, 0] - v[0]) < 16.5) & (abs(c[:, 1] - v[1]) < 16.5) & (c[:, 2] > v[2] + 1) & (c[:, 2] < v[2] + 73)
                if m.any(): bad[("jump " + name, b)] = tuple(int(x) for x in v); break
    return bad
c_ = crowded(); print("parts of the moon in each other's way:", len(c_)); [print("  CROWDED", k, v) for k, v in c_.items()]; assert not c_ or "--look" in sys.argv
def seen_name(i): return "+".join(m.split("/")[-1].replace(".vmat", "") for m in SHAPES[i][1])
o_ = overlaps(); assert not o_ or "--look" in sys.argv, o_; o_ and [print("OVERLAP", k, v) for k, v in o_.items()]; print("overlaps:", len(o_))
for n_ in dict.fromkeys(f[0] for f in FLIGHTS if f[0][:7] != "ladder "): q = [(round(f[3]), round(f[4])) for f in FLIGHTS if f[0] == n_]; print(f"{n_}: {len(q)} jumps, speed needed at most {max(a for a, _ in q)}")
T = ui.T; extra = f"""<Panel id="run" class="Run Off" hittest="false"><Panel id="boxl" class="Box">{T("place", "Place")}{T("of", "Tiny")}</Panel><Panel class="Down"><Panel class="Dots">{"".join(f'<Panel id="dot{i}" class="Dot" />' for i in range(6))}</Panel>{T("part", "Part")}</Panel><Panel class="Box">{T("clock", "Place")}{T("clocksmall", "Tiny")}</Panel></Panel>
<Panel id="top" class="Top5 Off" hittest="false">{"".join(T(f"top{i}", "TopLine") for i in range(5))}</Panel>
<Panel id="tall" class="Tall Off" hittest="false"><Panel class="Line" /><Panel class="Night" />{"".join(f'<Panel class="Tick T{i}" />' for i in range(7))}<Panel id="danger" class="Danger H0" /><Panel id="me" class="Me H0" /></Panel><Panel id="flash" class="Flash Off" hittest="false" />"""
CSS = """.Run { horizontal-align: center; margin-top: 98px; flow-children: right; opacity: 1; transform: translateY(0px); SOFT }
.Run.Off { opacity: 0; transform: translateY(-60px); }
.Box { width: 170px; padding: 4px 10px; flow-children: down; BOX }
.Place { horizontal-align: center; font-size: 40px; font-weight: bold; color: #ffe9b8; }
.Tiny { horizontal-align: center; font-size: 18px; color: #b9c0d8; }
.Down { flow-children: down; vertical-align: center; }
.Dots { horizontal-align: center; flow-children: right; padding: 8px 18px; margin: 0px 12px; BOX }
.Dot { width: 34px; height: 34px; margin: 0px 5px; border-radius: 50%; border: 3px solid #d9a441; background-color: #1a2140; transition-property: background-color, transform; transition-duration: 0.25s; }
.Dot.On { background-color: #d9a441; }
.Dot.Now { background-color: #fff4dc; transform: scale3d(1.18, 1.18, 1); }
.Part { horizontal-align: center; font-size: 26px; font-weight: bold; text-shadow: 0px 0px 8px 4.0 #1b2140; }
.Top5 { horizontal-align: right; margin-right: 26px; margin-top: 330px; width: 270px; padding: 10px 16px; flow-children: down; BOX opacity: 1; SOFT }
.Top5.Off { opacity: 0; }
.TopLine { font-size: 21px; font-weight: bold; }
.Tall { horizontal-align: left; vertical-align: center; margin-left: 34px; width: 46px; height: 460px; opacity: 1; SOFT }
.Tall.Off { opacity: 0; transform: translateX(-60px); }
.Line { width: 6px; height: 440px; horizontal-align: center; vertical-align: center; background-color: gradient(linear, 0% 0%, 0% 100%, from(#fff0c0), to(#8a6428)); border-radius: 3px; }
.Night { width: 34px; height: 160px; horizontal-align: center; margin-top: 10px; border-radius: 17px; background-color: #14205cd0; border: 2px solid #d9a441; }
.Tick { width: 20px; height: 3px; horizontal-align: center; background-color: #ffe9b8; }
.Me { width: 24px; height: 24px; horizontal-align: center; border-radius: 50%; background-color: #ffffff; border: 4px solid #ffb52e; box-shadow: #ffd97a 0px 0px 10px 2px; transition-property: margin-top; transition-duration: 0.3s; }
.Danger { width: 46px; height: 8px; horizontal-align: center; border-radius: 4px; background-color: #ff4055; transition-property: margin-top; transition-duration: 0.3s; }
.Danger.H0 { opacity: 0; }
.Flash { width: 100%; height: 100%; background-color: #fff6dc; opacity: 1; transition-property: opacity; transition-duration: 0.35s; }
.Flash.Off { opacity: 0; }
""" + "".join(f".T{i} {{ margin-top: {438 - 72 * i}px; }}\n" for i in range(7)) + "".join(f".H{i} {{ margin-top: {428 - 11 * i}px; }}\n" for i in range(40))
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("next", "NEXT PART"), ("win", "TO THE BEAM"), ("feather", "DROP FEATHERS"), ("storm", "STORM HIGHER")); g.hud("climb", ui.layout("climb", "SKY CLIMB", 7, 8, 4, extra, TESTS), ui.style(CSS).replace(ui.BOX, "background-color: gradient(linear, 0% 0%, 0% 100%, from(#1a2140f2), to(#0c0f1df2)); border: 2px solid #d9a441; border-radius: 10px;"))
# ---------------------------------------------------------------- light, sky, sounds
art.sky(g); art.far_island(g, -6200, 3600, 300, 640, 80, 6); art.far_island(g, 6600, 2300, -300, 760, 81, 6); art.far_island(g, 5000, -5600, 200, 560, 82, 6)
g.b.probe((-900, -900, -60), (900, 900, 1050), 96); g.b.probe((-900, -900, 1050), (900, 900, 2420), 96); g.b.probe((-1700, -1700, -400), (1700, 1700, 5000), 256); g.b.probe((-660, -660, 2420), (660, 660, 4200), 96); g.b.cubemap((0, -500, 300), (-900, -900, -60), (900, 900, 1050), 1); g.b.cubemap((330, 0, 1650), (-560, -560, 1150), (560, 560, 2300), 2); g.b.cubemap((0, -200, TOP + 120), (-900, -900, TOP - 40), (900, 900, 5000), 1)
g.lamp(SUN_AT, 11000, 1300, "255 206 130"); [g.lamp((*P2(300, 45 + 90 * k), z), 2400, 900, "130 155 255") for k, z in enumerate((1330, 1800, 1420, 1900))]
for wi in (0,): x, y = ROUTES[wi]["rests"][6]["x"], ROUTES[wi]["rests"][6]["y"]; g.lamp((x, y, Z[6] + 150), 900, 420, "255 232 180")
for k in range(4): g.lamp((*P2(250, 45 + 90 * k), TOP + 170), 240, 700, "255 244 220", f"live_{k}", True)
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf"); g.fx(f"spark_{i}", "particles/impact_fx/impact_spark_spray_large.vpcf")
NOTES = 12; EARS = 64
for n, f, far, v in (("beep", "ui/counter_beep", 4000, .5), ("go", "ui/counter_beep_done", 4000, .7), ("win", "ui/armsrace_level_up_e", 4000, .8), ("party", "ui/chickens/photobooth_fx_confetti_01", 4000, .6), ("click", "ui/menu_accept", 500, .6), *[(f"n{i}", f"climb/n{i}", 700, .45) for i in range(NOTES)], *[(n, "climb/" + n, far, v) for n, far, v in (("saved", 1200, .6), ("fall", 900, .5), ("cloud", 1100, .6), ("hit", 1100, .7), ("tick", 900, .22), ("drop", 900, .4), ("beam", 2600, .8), ("horn", 6000, .6), ("thunder", 6000, .7))]): g.sound(n, f, far, v)
SONG = os.path.join(HERE_, "song.wav"); MUSIC = os.environ.get("SONG_SECONDS") or (open(SONG + ".txt").read() if os.path.exists(SONG) else 0)        # a real song: the file is not in git
if MUSIC:        # every player hears it for himself, see music() in climb.js
    g.sound("music", "climb/song/song", 9000, .30); g.sound("silence", "climb/tick", 9000, 0.0); TRIG = "materials/tools/toolstrigger.vmat"; lo, hi = ((-2600, -2600, -600), (2600, 2600, 5600))
    for i in range(EARS): g.b.point(dict(classname="filter_activator_name", targetname=f"only_ear{i}", filtername=f"ear{i}", Negated=0), (0, 0, 60))
    for scape, event, trigger in (("scape_song", "climb.music", "hear"), ("scape_silence", "climb.silence", "hush")):
        g.b.point(dict(classname="env_soundscape_triggerable", targetname=scape, radius=-1, soundscape="Nothing", enablesoundevent=1, soundevent=event, StartDisabled=0), (0, 0, 1900))
        for i in range(EARS): g.b.link(g.b.brush_entity(dict(classname="trigger_soundscape", targetname=f"{trigger}_{i}", soundscape=scape, spawnflags=1, StartDisabled=1, filtername=f"only_ear{i}"), [g.b.mesh([(n, p, 0) for n, p, _ in box(lo, hi)], [TRIG], "convex_single")]))
def noises(folder):
    import numpy as np, noises as q
    from music import R as rate, hz, note, save
    os.makedirs(folder, exist_ok=True); t = np.arange(int(rate * .9)) / rate; rng = np.random.default_rng(3); wind = rng.normal(size=len(t)); soft = lambda n: np.convolve(wind, np.ones(n) / n, "same") * np.sqrt(n); scale = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 88]
    bell = lambda n, long, d: (lambda s: sum(a * np.sin(2 * np.pi * hz(n) * f * s) * np.exp(-d * f ** .7 * s) for f, a in ((1, 1), (2.76, .32), (5.4, .12), (2, .3))) * np.minimum(1, s / .003))(np.arange(int(rate * long)) / rate)
    for i, n in enumerate(scale): save(folder, f"n{i}", bell(n, .9, 5), .6)
    add = lambda out, x, at, v: out.__setitem__(slice(int(rate * at), int(rate * at) + len(x)), out[int(rate * at):int(rate * at) + len(x)] + v * x)
    s = np.zeros(int(rate * 1.8)); [add(s, bell(n, 1.2, 4), .09 * i, .6) for i, n in enumerate((72, 76, 79, 84))]; save(folder, "saved", s); save(folder, "fall", np.sin(2 * np.pi * (520 * t - 300 * t ** 2)) * np.exp(-4 * t) * np.minimum(1, t / .01) + .3 * soft(20) * np.exp(-5 * t))
    save(folder, "cloud", np.sin(2 * np.pi * (190 * t + 420 * t ** 2)) * np.exp(-6 * t) * np.minimum(1, t / .01) + .8 * soft(30) * np.exp(-((t - .12) / .12) ** 2)); save(folder, "hit", bell(45, .9, 7) + .5 * soft(8) * np.exp(-40 * t)); save(folder, "tick", bell(91, .2, 30)[:int(rate * .2)]); save(folder, "drop", soft(16) * np.exp(-((t - .25) / .16) ** 2))
    s = np.zeros(int(rate * 3.4)); [add(s, bell(n, 1.6, 2.5), .12 * i, .5) for i, n in enumerate((60, 64, 67, 72, 76, 79, 84, 88))]; save(folder, "beam", s); save(folder, "horn", np.concatenate([sum(q.horn(hz(n), .25) for n in (57, 60, 64)), np.zeros(int(rate * .06)), sum(q.horn(hz(n), 1.0) for n in (57, 60, 64, 69))])); u = np.arange(int(rate * 2.6)) / rate; big = np.convolve(rng.normal(size=len(u)), np.ones(90) / 90, "same") * 9; save(folder, "thunder", big * np.exp(-1.7 * u) * (.6 + .4 * np.sin(2 * np.pi * 7 * u)) * np.minimum(1, u / .01))
    if MUSIC: song_mp3(SONG, "climb")
def pictures():
    import numpy as np; from PIL import Image, ImageDraw, ImageFilter
    pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1")); W, H = 4096, 2048; rng = np.random.default_rng(11); big = lambda s, p: np.asarray(Image.fromarray(art.noise(1024, s, p).astype("f4")).resize((W, H), Image.BICUBIC)); y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None]; warp, soft, fine = big(61, 2.1), big(62, 1.9), big(63, 1.4)
    band = np.exp(-((y - .5 - .16 * np.sin(2 * np.pi * x) - .10 * (warp - .5)) / .11) ** 2); neb = np.clip(band * (.35 + 1.0 * soft), 0, 1)[..., None]; pink = np.clip((soft - .52) * 3, 0, 1)[..., None] * neb
    def stars(im, n, sizes, warm=.25):
        d = ImageDraw.Draw(im)
        for _ in range(n):
            u, v = rng.uniform(0, W), H * np.arccos(rng.uniform(-.97, .97)) / np.pi; r = rng.choice(sizes); e = r / max(.25, np.sin(np.pi * v / H)); c = (255, 226, 170) if rng.random() < warm else (205, 224, 255); d.ellipse((u - e, v - r, u + e, v + r), fill=c)
        return im
    def signs(im, col, wide, dots):        # our own pictures of stars, joined by thin golden lines
        d = ImageDraw.Draw(im); r = np.random.default_rng(5)
        for i in range(16):
            cx, cy = W * (i + .5) / 16 + r.uniform(-60, 60), H * (.30 if i % 2 else .66) + r.uniform(-90, 90); p = [(cx + r.uniform(-105, 105), cy + 58 * (k - 2.5) + r.uniform(-20, 20)) for k in range(6)]; d.line(p, fill=col, width=wide); d.line([p[1], (p[1][0] + r.uniform(60, 120), p[1][1] - 40)], fill=col, width=wide)
            for a, b in p: q = r.uniform(.7, 1.3) * dots; d.ellipse((a - q, b - q, a + q, b + q), fill=(255, 240, 200))
        return im
    base = np.array((9, 13, 44.)) + (np.array((44, 46, 122.)) * .62 * neb) + np.array((112, 40, 104.)) * .42 * pink + np.array((10, 16, 34.)) * fine[..., None]; im = stars(pic(base), 5200, (1, 1, 1.5, 2)); im = stars(im, 420, (2.5, 3, 4)); im = signs(im, (150, 128, 84), 2, 6); g_ = im.filter(ImageFilter.GaussianBlur(7)); glow("c_night", picture=pic(np.asarray(im).astype(float) + .3 * np.asarray(g_).astype(float)))
    base = np.array((24, 44, 122.)) * (.8 + .35 * soft[..., None]) + np.array((40, 60, 120.)) * neb * .6; im = stars(pic(base), 1500, (2, 3)); d = ImageDraw.Draw(im); G = (226, 172, 74)
    for i in range(24): d.line([(W * i / 24, 0), (W * i / 24, H)], fill=G, width=5 if i % 6 else 13)
    for i in range(1, 12): d.line([(0, H * i / 12), (W, H * i / 12)], fill=G, width=5 if i % 3 else 13)
    art.shiny("c_globe", signs(im, (240, 196, 104), 6, 12), .42, .22); s = big(66, 1.5)[:1024, :2048]; s2 = big(67, 2.0)[:1024, :2048]; glow("c_sun", picture=pic(np.array((255, 176, 52.)) * (.80 + .35 * s2)[..., None] + np.array((60, 90, 90.)) * np.clip((s - .45) * 3, 0, 1)[..., None]))
    yy = np.linspace(0, 1, 512)[:, None]; f1, f2 = big(68, 1.7)[:512, :1024], big(69, 2.2)[512:1024, :1024]
    fade = np.linspace(0, 1, 96)[None]; loop = lambda q: np.concatenate([q[:, :-96], q[:, -96:] * (1 - fade) + q[:, :1] * fade], 1); f1, f2 = loop(f1), loop(f2); mix = lambda a, b, t: np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]; bands_ = .5 + .5 * np.sin(yy * 42 + 5 * (f1 - .5)); land = np.clip((f2 - .5) * 14, 0, 1)
    for i, p in enumerate((mix((226, 184, 130), (150, 92, 62), bands_), mix((40, 92, 176), (92, 150, 86), land), mix((206, 96, 58), (120, 48, 38), np.clip(f1 * 1.6 - .4, 0, 1)), mix((150, 206, 232), (232, 244, 250), .5 + .5 * np.sin(yy * 22 + 6 * (f2 - .5))), mix((112, 78, 178), (206, 140, 214), np.clip(f2 * 2 - .5, 0, 1)), mix((186, 182, 176), (118, 114, 116), np.clip((f1 - .42) * 5, 0, 1)))): art.shiny(f"c_world{i}", pic(p), .38, .7)
    n = 512; im = Image.new("RGB", (n, n), (244, 238, 224)); d = ImageDraw.Draw(im); c = n / 2; d.ellipse((10, 10, n - 10, n - 10), outline=(200, 150, 60), width=10); d.ellipse((150, 150, n - 150, n - 150), outline=(200, 150, 60), width=5)
    for i in range(60): a = math.radians(6 * i); q = (c + 226 * math.sin(a), c - 226 * math.cos(a)); r = 190 if i % 5 == 0 else 212; d.line([q, (c + r * math.sin(a), c - r * math.cos(a))], fill=(30, 34, 66), width=13 if i % 5 == 0 else 4)
    lit("c_dial", None, picture=im, rough=.35); art.shiny("c_star", None, .75, .3, (1, .9, .62)); art.shiny("c_starside", None, .6, .3, (.95, .68, .28)); glow("c_ghost", (.55, .65, 1), .16); glow("c_line", (1, .84, .5), .45); glow("c_comet", (.8, .9, 1), .5)
    s = np.mgrid[:512, :128]; side = np.sin(np.pi * (s[1] + .5) / 128) ** 1.4; up = np.minimum(1, s[0] / 90); glow("c_beam", picture=pic(np.ones((512, 128, 3)) * (255, 240, 198)), mask=pic(255 * .55 * side * up)); q = art.noise(1024, 71, 2.0); e = np.mgrid[:1024, :1024] / 1023 - .5; edge = np.clip((.5 - np.hypot(*e)) * 7, 0, 1); glow("c_storm", picture=pic((np.array((34, 30, 52.)) + 80 * np.clip(q - .45, 0, 1)[..., None])), mask=pic(255 * edge * np.clip(.62 + .6 * (q - .4), 0, .96)))
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); art.materials(); h.materials(); w.materials(); pictures(); moon_materials(); noises(os.path.join(OUT, "sounds", "climb"))
    g.finish(dict(rad=RAD, half=HALF, out=PLAZA_R, top=TOP, ball=[BALL, BALL_Z], parts=PARTS, routes=ROUTES, cogs=COGS, pends=PENDS, trains=TRAINS, clocks=CLOCKS, wheels=WHEELS, sun=SUN_AT, orbits=ORBITS, podium=PODIUM, desks=DESKS, seats=SEATS, seats2=SEATS2, hands=HANDS, bulge=BULGE, walls=[WALLS[4 * i:4 * i + 4] for i in range(4)], only=ONLY, streams=STREAMS, stand=CT, lines=LINES, notes=NOTES, ears=EARS, music=float(MUSIC)), SEATS[:20], [tuple(c) for c in CT[:10]], moon=h.SUN, sun=(42, 62))

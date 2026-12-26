"""Test map 1 of our own map: gliding islands, living roads, wind, mushroom, falling rocks, ledges, weather. All gray and green, numbers from ../../PLAN.md.
    python build_sky_test1.py            writes map, script, materials, sky and sounds into the addon jail_sky_islands (close the map in Hammer first)
    python build_sky_test1.py --script   only the script: no build needed
Then: bash projects/sky_islands/tests/sky_test1/build.sh"""
import json, math, os, random, shutil, struct, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, *[".."] * 4)); sys.path[:0] = [os.path.join(ROOT, "tools")]
import numpy as np
from scipy.spatial import ConvexHull
from meshgen import *
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON, MAP = "jail_sky_islands", "sky_test1"
OUT = os.path.join(CS2, "content", "csgo_addons", ADDON); GAME = os.path.join(CS2, "game", "csgo_addons", ADDON); TEMPLATE = os.path.join(CS2, "content", "csgo_addons", "addon_template")
M = lambda n: f"materials/sky_test/{n}.vmat"
GRASS, ROCK, PATH, WALL, VINE, VINE2, RIM = (M(n) for n in ("grass", "rock", "path", "wall", "vine", "vine2", "rim"))
RED, YELLOW, GREEN, BLUE, WHITE, CLOUD = (M(n) for n in ("red", "yellow", "green", "blue", "white", "cloud"))
DOCKS = [("NW", -2400, 2700, 400), ("N", 0, 2700, 0), ("NE", 2400, 2700, -300), ("SW", -2400, -2700, -300), ("S", 0, -2700, 0), ("SE", 2400, -2700, 400)]
ISLANDS = [("A", "train", "255 210 200"), ("B", "train", "255 235 190"), ("C", "move", "210 255 200"), ("D", "move", "200 255 245"), ("E", "teleport", "205 215 255"), ("F", "teleport", "240 205 255")]
PIECE, WIDE, DEATH = 48, 96, -2100

b = Builder(os.path.join(TEMPLATE, "maps", "xxx_mapname_xxx.vmap")); E = b.E
b.keep({"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match", "info_player_terrorist", "info_player_counterterrorist"})

# ---------------------------------------------------------------- shapes
def hull(points, materials, top=None):
    """Closed convex mesh around the points. Faces that look up get material number `top`."""
    P = np.array(points, float); h = ConvexHull(P); groups = {}
    for tri, eq in zip(h.simplices, h.equations): groups.setdefault(tuple(np.round(eq, 3) + 0.), set()).update(tri)
    faces = []
    for eq, ids in groups.items():
        n = np.array(eq[:3]); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); q = P[sorted(ids)]; c = q.mean(0)
        q = sorted(q.tolist(), key=lambda p: math.atan2(np.dot(p - c, v), np.dot(p - c, u))); faces.append((tuple(n), [tuple(p) for p in q], top if top is not None and n[2] > .9 else 0))
    return b.mesh(faces, materials, "convex_single")
def cube(lo, hi, material): return b.mesh(box(lo, hi), [material], "convex_single")
def shift(p, o): return tuple(a + c for a, c in zip(p, o))
def ring(w, h, z, scale, rng, n=16, at=(0, 0)):
    out = []
    for i in range(n):
        t = (i + rng.uniform(-.18, .18)) / n * math.tau; c, s = math.cos(t), math.sin(t); k = scale * rng.uniform(.93, 1) * (abs(c) ** 4 + abs(s) ** 4) ** -.25; out.append((at[0] + c * w / 2 * k, at[1] + s * h / 2 * k, z))
    return out
def rock(o, w, h, seed, depth=800, top=GRASS):
    """An island: convex layers, each one smaller, down to a point. The top is flat at o."""
    rng = random.Random(seed); d = depth / 800; lean = (rng.uniform(-.12, .12) * w, rng.uniform(-.12, .12) * h)
    base = [p[:2] for p in ring(w, h, 0, 1, rng)]; base = [base[i] for i in ConvexHull(np.array(base)).vertices]       # the same outline in every ring: flat sides. With an own outline per ring CS2 made no collision for the ground
    R = [[(x * k + lean[0] * -z / 800, y * k + lean[1] * -z / 800, z * d) for x, y in base] for z, k in ((0, .97), (-70, 1), (-260, .8), (-520, .46), (-800, .1))]
    return [hull([shift(p, o) for p in R[i] + R[i + 1]], [ROCK, top], 1 if not i else None) for i in range(4)]
def landing(o, side, x=0, far=800, near=520): y = sorted((side * near, side * far)); return cube(shift((x - 90, y[0], -44), o), shift((x + 90, y[1], 2), o), PATH)
def hut(o):
    """A room with one door: how dark is it inside, on an island that moves and on one that does not?"""
    x, y = 420, 330; w = 16; H = 140
    return [cube(shift(lo, o), shift(hi, o), WALL) for lo, hi in [((x - 130, y - 130, 0), (x - 130 + w, y + 130, H)), ((x + 130 - w, y - 130, 0), (x + 130, y + 130, H)), ((x - 114, y + 114, 0), (x + 114, y + 130, H)),
            ((x - 114, y - 130, 0), (x - 40, y - 114, H)), ((x + 40, y - 130, 0), (x + 114, y - 114, H)), ((x - 40, y - 130, 104), (x + 40, y - 114, H)), ((x - 130, y - 130, H), (x + 130, y + 130, H + 14))]]

LOOK = dict(rendercolor="255 255 255", renderamt=255, lightmapstatic=0)
def brush(name, meshes, on=True, solid=True, at=None, parent="", color="255 255 255"):
    k = b.link(b.brush_entity({**dict(classname="func_brush", targetname=name, parentname=parent, Solidity=0 if solid else 1, spawnflags=2, StartDisabled=int(not on)), **LOOK, "rendercolor": color}, meshes))
    if at: set_origin(E[k], *at)
    return k
def text(message, pos, ang, px, color="255 255 255 255", name="", parent=""):
    k = b.text(message, pos, ang, px, color); setp(E, E[k], "targetname", name); setp(E, E[k], "parentname", parent); return k

# ---------------------------------------------------------------- plants: models of CS2
F = "models/props/de_aztec/hr_aztec/aztec_foliage/"
TREES = [F + "hr_aztec_banyan_medium_02.vmdl", "models/de_anubis/foliage/palm_tree_small_01.vmdl", "models/de_anubis/foliage/palm_tree_small_03.vmdl"]
SMALL = [F + "aztec_fern_style_a_01.vmdl", F + "aztec_fern_style_a_03.vmdl", F + "aztec_fern_style_a_edge_cluster_01.vmdl", "models/de_overpass/foliage/eg_huckleberry/eg_huckleberry_bush_01.vmdl", "models/de_inferno/grass_tall_01/inferno_grass_tall_01.vmdl", "models/de_cbble/cbble_foliage/cbble_bush_02.vmdl"]
COUNT = dict(static=0, moving=0)
def plants(o, w, h, trees, small, seed, free, parent=""):
    rng = random.Random(seed); used = []
    for i in range(trees + small):
        for _ in range(400):
            x, y = rng.uniform(-.42, .42) * w, rng.uniform(-.42, .42) * h; gap = 170 if i < trees else 40
            if all(not (r[0] - gap / 2 < x < r[2] + gap / 2 and r[1] - gap / 2 < y < r[3] + gap / 2) for r in free) and all(math.dist((x, y), q) > gap for q in used): break
        else: continue
        used.append((x, y)); model = TREES[0 if i % 4 == 0 else 1 + i % 2] if i < trees else rng.choice(SMALL); COUNT["moving" if parent else "static"] += 1
        keys = dict(model=model, solid=6 if i < trees else 0, skin="default", **{**LOOK, "lightmapstatic": 0 if parent else 1})
        if parent: keys.update(classname="prop_dynamic_override", targetname="plant", parentname=parent)
        else: keys.update(classname="prop_static")
        b.point(keys, shift((x, y, -3), o), (0, rng.uniform(0, 360), 0))

# ---------------------------------------------------------------- fixed islands
for k in rock((0, 0, 0), 3200, 1800, 5, 1000): b.link(k)
for side in (-1, 1):
    for x in (-1150, 0, 1150): b.link(landing((0, 0, 0), side, x, 900, 560))
for x0, x1 in ((-1600, -1340), (1340, 1600)): b.link(cube((x0, -90, -44), (x1, 90, 2), PATH))
for o, w, h, seed in (((-5400, 0, 0), 3000, 4400, 8), ((4300, 0, 0), 1400, 1400, 9)):       # surf and mystery island: only their size for now
    for k in rock(o, w, h, seed, 1100): b.link(k)
b.link(cube((-4160, -90, -44), (-3900, 90, 2), PATH)); b.link(cube((3600, -90, -44), (3860, 90, 2), PATH))
for k in hut((0, 0, 0)): b.link(k)
# cells: six open boxes in the south, with bars and a view of the sky
CX = [-1180 + 150 * i for i in range(7)]
for x in CX: b.link(cube((x - 8, -640, 0), (x + 8, -460, 128), WALL))
b.link(cube((CX[0] - 8, -648, 128), (CX[-1] + 8, -452, 142), WALL)); b.link(cube((CX[0] + 8, -648, 0), (CX[-1] - 8, -640, 24), WALL))
for i in range(6 * 5): x = CX[0] + 15 + 30 * i; b.link(cube((x - 3, -647, 24), (x + 3, -641, 128), RIM))
# lighthouse with the sky table in front of it
for i, (r, z) in enumerate(((120, 0), (105, 200), (90, 400))): b.link(hull([(1000 + r * math.cos(t * math.tau / 12), 330 + r * math.sin(t * math.tau / 12), q) for t in range(12) for q in (z, z + 200)], [WHITE if i % 2 == 0 else RED]))
b.link(cube((904, 234, 600), (1096, 426, 616), WALL))
TABLE = (260, 0, 40); b.link(cube((TABLE[0] - 100, -56, 0), (TABLE[0] + 100, 56, 40), WALL)); PADS = {}
def pad(name, x, y, label, color):
    c = (TABLE[0] + x, y, 43); PADS[name] = c; brush("pad_" + name, [cube((c[0] - 9, c[1] - 9, 40), (c[0] + 9, c[1] + 9, 46), WHITE)], solid=False, color=color); text(label, (c[0], c[1] - 14, 40.3), (0, 0, 0), .11, "255 255 255 255", "padtext_" + name)
for i, (n, x, y, z) in enumerate(DOCKS): pad(str(i), x * .011, y * .012, n, "120 120 120")
pad("shuffle", 74, 32, "SHUFFLE", "255 90 60"); pad("weather", 74, 0, "WEATHER", "70 150 255"); pad("speed", 74, -32, "SPEED", "255 220 60")
text("SKY TABLE   press E", (TABLE[0], 47, 40.3), (0, 0, 0), .11, "255 220 60 255")

# ---------------------------------------------------------------- islands that move. Every position counts from the middle of the island
FREE = [(-110, -900, 110, -480), (-110, 480, 110, 900), (250, 160, 590, 500), (-130, -130, 130, 130)]
for i, (n, how, color) in enumerate(ISLANDS):
    o = DOCKS[i][1:]; name = "island_" + n; meshes = rock(o, 1600, 1600, 20 + i) + [landing(o, 1), landing(o, -1)] + hut(o) + [cube(shift((-60, -8, 0), o), shift((60, 8, 150), o), WALL)]
    if how == "train": k = b.link(b.brush_entity({**dict(classname="func_tracktrain", targetname=name, target=f"way_{i}_dock", spawnflags=531, startspeed=900, speed=0, velocitytype=0, orientationtype=0, wheels=50, height=0, bank=0, dmg=0), **LOOK, "rendercolor": color}, meshes)); set_origin(E[k], *o)
    else: brush(name, meshes, at=o, color=color)
    brush("panel_" + n, [cube(shift((-24, -14, 60), o), shift((24, -8, 100), o), YELLOW)], solid=True, parent=name)
    for y, yaw in ((-8.5, 180), (8.5, 0)): text(f"{n}", shift((0, y, 122), o), (0, yaw, 90), .9, "20 20 20 255", parent=name)
    plants(o, 1600, 1600, 8, 26, 40 + i, FREE, name)
FAR = []
for i, (n, x, y, z) in enumerate(DOCKS):
    s = 1 if y > 0 else -1; far = (x * 1.35, y + s * 2700, z - 1300); FAR.append(far)
    for part, pos, nxt in (("far", far, f"way_{i}_dock"), ("dock", (x, y, z), "")): b.point(dict(classname="path_track", targetname=f"way_{i}_{part}", speed=0, spawnflags=0, orientationtype=0, **({"target": nxt} if nxt else {})), pos)
    b.point(dict(classname="radar_element", targetname=f"radar_{i}", element_type=0, element_color=i % 5 + 1, team_filter=0), (x, y, z + 100))
plants((0, 0, 0), 3200, 1800, 14, 60, 70, [(-1200, -700, -260, -420), (-300, -330, 480, 330), (840, 170, 1160, 500), (250, 160, 590, 500), (-1600, -120, -1300, 120), (1300, -120, 1600, 120), (560, -620, 1100, -300)] + [(x - 110, a, x + 110, c) for x in (-1150, 0, 1150) for a, c in ((-900, -540), (540, 900))])
plants((-5400, 0, 0), 3000, 4400, 24, 90, 71, []); plants((4300, 0, 0), 1400, 1400, 8, 26, 72, [(-720, -110, -400, 110)])

# ---------------------------------------------------------------- roads: pieces between two cross sections, so there is never a step or a gap
ROADS = []
def smooth(points, step=8):
    """Curve through all points (Catmull-Rom), as a list of places 8 units apart."""
    P = [np.array(p, float) for p in points]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; L = []
    for a, c, d, e in zip(P, P[1:], P[2:], P[3:]):
        for i in range(60): t = i / 60; L.append(.5 * (2 * c + (d - a) * t + (2 * a - 5 * c + 4 * d - e) * t * t + (3 * c - a - 3 * d + e) * t ** 3))
    return L + [P[-2]]
def bezier(p, q, r, s, n=200): p, q, r, s = (np.array(x, float) for x in (p, q, r, s)); return [(1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * q + 3 * (1 - t) * t * t * r + t ** 3 * s for t in (i / n for i in range(n + 1))]
def cut(line, piece=PIECE):
    d = [0]; line = np.array(line)
    for p, q in zip(line, line[1:]): d.append(d[-1] + np.linalg.norm(q - p))
    n = max(1, round(d[-1] / piece)); at = np.linspace(0, d[-1], n + 1); return np.stack([np.interp(at, d, line[:, a]) for a in range(3)], 1), d[-1]
def road(name, kind, parts):
    """parts = [(line, distance at its start, width, piece numbers that are missing)]. Pieces are named NAME_0, NAME_1 ..."""
    pieces = []; total = 0
    for line, start, wide, missing in parts:
        C, length = cut(line); n = len(C) - 1; side = []
        for i in range(n + 1): d = C[min(n, i + 1)] - C[max(0, i - 1)]; s = np.array((d[1], -d[0], 0)); side.append(s / np.linalg.norm(s))
        for i in range(n):
            if i in missing: continue
            q = [C[j] + side[j] * w + (0, 0, z) for j in (i, i + 1) for w in (-wide / 2, wide / 2) for z in (0, -9)]; meshes = [hull(q, [VINE if len(pieces) % 2 else VINE2])]
            if kind == "warden": meshes += [hull([C[j] + side[j] * (e * (wide / 2 - v)) + (0, 0, z) for j in (i, i + 1) for v in (0, 6) for z in (-9, 20)], [RIM]) for e in (-1, 1)]
            mid = (C[i] + C[i + 1]) / 2; brush(f"{name}_{len(pieces)}", meshes, on=False, at=tuple(mid)); a, e = start + length * i / n, start + length * (i + 1) / n; total = max(total, e)
            pieces.append(dict(s=round(a, 1), e=round(e, 1), a=[round(float(v), 1) for v in C[i]], b=[round(float(v), 1) for v in C[i + 1]], w=wide))
    ends = [min(pieces, key=lambda p: p["s"])["a"], max(pieces, key=lambda p: p["e"])["b"]]
    brush("bud_" + name, [hull([shift(ends[0], (r * x, r * y, 34 + r * z)) for r in (13,) for x, y, z in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.4), (0, 0, -1.4))], [YELLOW])], on=False, solid=False, at=shift(ends[0], (0, 0, 34)))
    ROADS.append(dict(name=name, kind=kind, pieces=pieces, length=round(total, 1), ends=ends)); return pieces
for i, (n, x, y, z) in enumerate(DOCKS):
    s = 1 if y > 0 else -1; sx = 1150 * (x > 0) - 1150 * (x < 0); p, q = (sx, 900 * s, 2), (x, y - 800 * s, z + 2)
    road(f"road{i}", "warden", [(bezier(p, (sx, 1300 * s, 2 + z * .12), (x, y - 1200 * s, z * .88 + 2), q), 0, WIDE, ())])
EAST = [(1600, 0, 2), (1900, 0, 14), (2200, 330, 90), (2620, 480, 150), (2960, 190, 185), (2760, -230, 175), (2940, -580, 130), (3330, -480, 60), (3480, -120, 14), (3600, 0, 2)]
road("east", "wild", [(smooth(EAST), 0, WIDE, (38, 39, 40))]); b.link(hull([shift(p, (2660, 150, z)) for z, k in ((330, .55), (120, 1), (-160, .8), (-420, .15)) for p in ring(230, 230, 0, k, random.Random(3), 9)], [ROCK]))
trunk = [(-1600, 0, 2), (-1850, 0, 20), (-2100, 0, 40)]; short = [(-2100, 0, 40), (-2500, -60, 60), (-3000, -60, 60), (-3400, 0, 40)]; long = [(-2100, 0, 40), (-2350, 260, 60), (-2750, 400, 90), (-3150, 260, 60), (-3400, 0, 40)]; end = [(-3400, 0, 40), (-3650, 0, 20), (-3900, 0, 2)]
T, SH, LO = (cut(smooth(q))[1] for q in (trunk, short, long)); road("west", "wild", [(smooth(trunk), 0, WIDE, ()), (smooth(short), T, 44, (8, 9, 17, 18, 19)), (smooth([(x, y, z - .5) for x, y, z in long]), T, WIDE, ()), (smooth(end), T + (SH + LO) / 2, WIDE, ())])
for r in ROADS[6:]:       # a seed at both ends: the way back grows too
    for j, p in enumerate(r["ends"]): s = -1 if (j == 0) == (p[0] > 0) else 1; q = (p[0] + s * 60, 70, 2); r.setdefault("seeds", []).append(list(q)); brush(f"seed_{r['name']}_{j}", [hull([shift(q, (14 * math.cos(t), 14 * math.sin(t), z)) for t in (k * math.tau / 8 for k in range(8)) for z in (0, 22)] + [shift(q, (0, 0, 40))], [GREEN])])
    x = 1450 if r["name"] == "east" else -1450; text({"east": "WILD ROAD EAST\ncurves and a jump", "west": "WILD ROAD WEST\nleft or right?"}[r["name"]] + "\nE on the seed, then RUN", (x, 150, 90), (0, 270 if x > 0 else 90, 90), .3, "255 220 60 255")

# ---------------------------------------------------------------- mushroom, wind, falling rocks, ledges
MUSHROOM = (640, -460); b.link(hull([(MUSHROOM[0] + r * math.cos(t * math.tau / 12), MUSHROOM[1] + r * math.sin(t * math.tau / 12), z) for t in range(12) for r, z in ((22, 0), (18, 24))], [WHITE]))
b.link(hull([(MUSHROOM[0] + r * math.cos(t * math.tau / 16), MUSHROOM[1] + r * math.sin(t * math.tau / 16), z) for t in range(16) for r, z in ((52, 20), (60, 28), (44, 42), (20, 46))], [RED], None))
for k in rock((930, -460, 420), 300, 300, 77, 200): b.link(k)
ROCKS = []
for i in range(7):
    c = (770 + 143 * i, 2700 + (45 if i % 2 else -45), -30 - 30 * i); ROCKS.append(c); rng = random.Random(100 + i); brush(f"rock_{i}", [hull([shift(p, c) for p in ring(104, 104, 0, 1, rng, 8) + ring(110, 110, -16, 1, rng, 8) + ring(50, 50, -60, 1, rng, 8)], [ROCK, PATH], 1)], at=c)
RIDES = []; LEAVES = 8
def wind(name, pad_at, points, speed):
    line, length = cut(smooth(points), 40); x, y, z = pad_at; b.link(hull([(x + r * math.cos(t * math.tau / 12), y + r * math.sin(t * math.tau / 12), z + q) for t in range(12) for r, q in ((62, -20), (62, 3))], [BLUE]))
    for i in range(LEAVES): p = tuple(float(v) for v in line[i * len(line) // LEAVES]); brush(f"leaf_{name}_{i}", [hull([shift(p, q) for q in ((12, 0, 0), (-12, 0, 0), (0, 5, 0), (0, -5, 0), (0, 0, 3), (0, 0, -3))], [WHITE])], solid=False, at=p)
    RIDES.append(dict(name=name, pad=[x, y, z], line=[[round(float(v), 1) for v in p] for p in line], length=round(length, 1), speed=speed))
wind("dock", (-1400, 330, 3), [(-1400, 330, 6), (-1440, 420, 180), (-1700, 900, 430), (-2050, 1500, 640), (-2200, 2000, 640), (-2250, 2250, 500)], 700)
for i, (x, y, to) in enumerate([(-600, -1310, (-600, -620)), (600, 1310, (600, 640)), (-1990, -420, (-1330, -300))]):
    for k in rock((x, y, -700), 400, 300, 80 + i, 300): b.link(k)
    ex, ey = (x, y - 90) if i == 0 else (x, y + 90) if i == 1 else (x - 120, y); m = [(a + c) / 2 for a, c in zip((ex, ey), to)]; wind(f"ledge{i}", (ex, ey, -697), [(ex, ey, -694), (ex, ey, -350), (ex, ey, 60), (*m, 260), (*to, 90)], 620)

# ---------------------------------------------------------------- clouds below, sky, sun, fog, light points, spawns, sounds
b.link(b.mesh(box((-15000, -15000, -2320), (15000, 15000, -2300)), [CLOUD], "none"))
b.point(dict(classname="env_gradient_fog", targetname="sky_fog", StartDisabled=0, fogcolor="190 215 255", fogstrength=1, fogmaxopacity=.35, fogstart=3000, fogend=15000, fogfalloffexponent=1, heightfog=0, fogstartheight=0, fogendheight=4000, fogverticalexponent=1, fadetime=2, farz=-1), (0, 0, 300))
b.probe((-7200, -6400, -1900), (5200, 6400, 1500), 256); b.probe((-1800, -1500, -1100), (1800, 1500, 700), 96); b.cubemap((0, 200, 90), (-7200, -6400, -2200), (5200, 6400, 1500), 0)
b.point(dict(classname="point_script", targetname="sky_script", cs_script=f"maps/scripts/{MAP}.vjs"), (0, 0, 200))
n = dict(info_player_terrorist=0, info_player_counterterrorist=0)
for i in list(b.kids):
    e = E[i]; c = cls(E, e) if e["t"] == "CMapEntity" else ""
    if c in n: k = n[c]; n[c] += 1; set_origin(e, (-260 if c.endswith("_terrorist") else -60) + 60 * (k % 3), -160 + 60 * (k // 3), 4); set_angles(e, 0, 0, 0)
    elif c in ("info_player_start", "team_select", "end_of_match"): set_origin(e, 0, 0, 4 if c == "info_player_start" else 90); set_angles(e, 0, 0, 0)
    elif c == "env_sky": setp(E, e, "skyname", "materials/skybox/sky_test.vmat")
    elif c == "light_environment":
        set_angles(e, 52, 215, 0)
        for a, v in dict(directlight="3", castshadows="1", color="255 244 220", clientSideEntity="0").items(): setp(E, e, a, v)      # 3 = baked for what stands still, live shadows for what moves
SOUNDS = dict(wind="ambient/cbble/cbble_ext_wind_gusty", crack="ambient/cbble/tree_branch_01", thunder="ambient/common/thunder/thunder_01", horn="ambient/common/vehicles/train_horn_1", click="buttons/blip1", boing="sky_test/boing", **{f"note{i}": f"sky_test/note{i}" for i in range(8)})
for s in SOUNDS: b.point(dict(classname="point_soundevent", targetname="snd_" + s, soundName="Sky." + s, startOnSpawn=0, toLocalPlayer=0, stopOnNew=1), (0, 0, 60))
DATA = dict(docks=[[n, x, y, z] for n, x, y, z in DOCKS], far=FAR, islands=[[n, how] for n, how, _ in ISLANDS], roads=ROADS, pads=PADS, rides=RIDES, rocks=ROCKS, mushroom=[*MUSHROOM, 46], death=DEATH, leaves=LEAVES)

# ---------------------------------------------------------------- files
def put(path, data):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf8", newline="\n") as f: f.write(data)
def lit(color, surface): return f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_lightmappedgeneric.vfx"\n\t"TextureLayer1Roughness"\t\t"[0.900000 0.900000 0.900000 0.000000]"\n\t"TextureLayer1AmbientOcclusion"\t\t"materials/default/default_ao.tga"\n\t"F_LAYERS"\t\t"0"\n\t"g_vLayer1Tint"\t\t"[1.000000 1.000000 1.000000]"\n\t"F_TEXTURETRANSFORMS"\t\t"0"\n\t"TextureLayer1Color"\t\t"{color}"\n\t"SystemAttributes"\n\t{{\n\t\t"PhysicsSurfaceProperties"\t\t"{surface}"\n\t}}\n}}\n'
def noise(n, cells, rng):
    """Soft noise that repeats, 0 to 1."""
    out = np.zeros((n, n)); weight = 0
    for o in range(4):
        c = cells * 2 ** o; g = rng.random((c, c)); x = np.arange(n) / n * c; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); a, d = g[i % c], g[(i + 1) % c]
        rows = a * (1 - f)[:, None] + d * f[:, None]; out += (rows[:, i % c] * (1 - f) + rows[:, (i + 1) % c] * f) / 2 ** o; weight += 1 / 2 ** o
    return out / weight
def textures():
    from PIL import Image
    d = os.path.join(OUT, "materials", "sky_test"); os.makedirs(d, exist_ok=True); rng = np.random.default_rng(1)
    for name, base, lines, surface in (("grass", (86, 132, 62), .82, "grass"), ("rock", (176, 124, 88), .9, "rock"), ("path", (200, 178, 140), .85, "rock"), ("wall", (170, 170, 172), .85, "concrete"), ("vine", (96, 170, 60), .75, "wood"), ("vine2", (66, 140, 52), .75, "wood"), ("rim", (120, 90, 50), .9, "wood")):
        k = .8 + .4 * noise(512, 8, rng); y, x = np.mgrid[:512, :512]; k[(x % 256 < 4) | (y % 256 < 4)] *= lines       # a line every 64 units: speed and size can be seen
        Image.fromarray(np.clip(k[..., None] * np.array(base), 0, 255).astype("u1")).save(os.path.join(d, name + "_color.png")); put(f"materials/sky_test/{name}.vmat", lit(f"materials/sky_test/{name}_color.png", surface))
    for name, c in dict(red=(.8, .08, .05), yellow=(1, .8, .1), green=(.2, 1, .3), blue=(.15, .5, 1), white=(.9, .9, .9), cloud=(.78, .87, .97)).items():
        put(f"materials/sky_test/{name}.vmat", '"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"TextureColor"\t\t"[%.6f %.6f %.6f 1.000000]"\n\t"F_BLEND_MODE"\t\t"0"\n}\n' % c)
def sky(n=1024):
    """Deep blue above, bright at the horizon, soft clouds. The recipe for the picture of the cube is the one of the Arcade port."""
    sys.path.insert(0, os.path.join(ROOT, "projects", "arcade")); import make_sky as S; S.A = os.path.join(OUT, "materials", "skybox"); N = noise(1024, 6, np.random.default_rng(5)); Z = np.zeros((3 * n, 4 * n, 3), "f4"); u, v = S.grid(n)
    for f, (r, c, q, m) in S.CELL.items():
        a, right, down = (np.array(w, float) for w in S.CUBE[f]); d = a + u[..., None] * right + v[..., None] * down; d /= np.linalg.norm(d, axis=-1, keepdims=True); h = np.clip(d[..., 2], 0, 1)
        blue = np.array((150, 200, 245)) * (1 - h[..., None] ** .55) + np.array((22, 78, 190)) * h[..., None] ** .55; ang = (np.arctan2(d[..., 1], d[..., 0]) / math.tau + .5) * 1024; up = np.arcsin(np.clip(d[..., 2], -1, 1)) / math.pi * 1500
        k = N[(up % 1024).astype(int), (ang % 1024).astype(int)]; k = np.clip((k - .5) * 5, 0, 1) * np.clip(d[..., 2] * 9, 0, 1) * np.clip(1.25 - 1.7 * h, 0, 1); pic = blue * (1 - k[..., None]) + 245 * k[..., None]
        below = np.clip(-d[..., 2] * 12, 0, 1)[..., None]; pic = pic * (1 - below) + np.array((200, 222, 247)) * below; g = np.rot90(pic, q); Z[r * n:(r + 1) * n, c * n:(c + 1) * n] = g[:, ::-1] if m else g
    S.write("sky_test", Z)
def tone(path, wave_of, seconds, rate=44100):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(b"".join(struct.pack("<h", int(13000 * max(-1, min(1, wave_of(i / rate))) * min(1, i / 200))) for i in range(int(seconds * rate))))
def sounds():
    for i, hz in enumerate((261.63, 293.66, 329.63, 392, 440, 523.25, 587.33, 659.26)): tone(os.path.join(OUT, "sounds", "sky_test", f"note{i}.wav"), lambda t: (math.sin(math.tau * hz * t) + .35 * math.sin(math.tau * 2 * hz * t) + .15 * math.sin(math.tau * 4 * hz * t)) / 1.5 * math.exp(-7 * t), .6)
    tone(os.path.join(OUT, "sounds", "sky_test", "boing.wav"), lambda t: math.sin(math.tau * (140 * t + 260 * t * t)) * math.exp(-5 * t), .6)
    curve = lambda far: f"\t\tdistance_volume_mapping_curve = \n\t\t[\n\t\t\t[0.0, 1.0, 0.0, 0.0, 2.0, 3.0],\n\t\t\t[{far}.0, 0.0, 0.0, 0.0, 2.0, 3.0],\n\t\t]\n"
    far = dict(thunder=(9000, 1), horn=(9000, .5), wind=(900, .7), click=(500, .6))
    put("soundevents/soundevents_addon.vsndevts", "<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n{\n" + "".join(f'\t"Sky.{s}" = \n\t{{\n\t\ttype = "csgo_mega"\n\t\tvolume = {far.get(s, (1800, .8))[1]}\n\t\tpitch = 1.0\n{curve(far.get(s, (1800, .8))[0])}\t\tvsnd_files_track_01 = "sounds/{f}.vsnd"\n\t}}\n' for s, f in SOUNDS.items()) + "}\n")

if __name__ == "__main__":
    js = open(os.path.join(HERE, "sky_test1.js"), encoding="utf8").read(); assert js.count("/*MAPDATA*/{}") == 1; put(f"maps/scripts/{MAP}.js", js.replace("/*MAPDATA*/{}", json.dumps(DATA, separators=(",", ":"))))
    if "--script" in sys.argv: print("only the script written"); sys.exit()
    for part in ("postprocess",): shutil.copytree(os.path.join(TEMPLATE, part), os.path.join(OUT, part), dirs_exist_ok=True)
    os.makedirs(GAME, exist_ok=True); info = os.path.join(GAME, "addoninfo.txt")
    if not os.path.exists(info): open(info, "w", newline="\r\n").write('"AddonInfo"\n{\n}')       # not a copy of the template: that one says "not playable"
    textures(); sky(); sounds()
    print("roads", [(r["name"], len(r["pieces"]), r["length"]) for r in ROADS]); print("plants", COUNT, "entities", sum(E[i]["t"] == "CMapEntity" for i in b.kids)); print("bytes", b.finish(os.path.join(OUT, "maps", MAP + ".vmap")))

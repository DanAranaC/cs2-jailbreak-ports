"""The jail of the Dragon, for 4 people (runs in Blender). Reference: design/concepts/jails_reference.jpg, number 9.
    blender -b --factory-startup --python-exit-code 7 -P jail_dragon.py -- OUT_FOLDER [CONTENT_FOLDER]      pictures, and with a content folder also the models for CS2
The Dragon sits in a marble well behind the cage, only neck and head come out. So no body is needed and it is clearly a prisoner."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from kit import *
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); R_ = np.random.default_rng(4)
IN, WALL, DOME, TOP = 236, 178, 262, 400          # inside radius, height where the dome starts, its top in the middle, radius of the platform
SIZE = 1.25; WELL = (-352, 0); WELLTOP = 172; HEAD = np.array((WELL[0] + 214 * SIZE, 0, WELLTOP - 4))          # the Dragon: size, middle and height of the well, place of the model
END = [HEAD + np.array(e) * SIZE for e in ((-190, -330, 240), (-190, 330, 240), (-40, -230, -10), (-40, 230, -10))]          # here its four chains end
N = 8; at = lambda i: PI / N + 2 * PI * i / N          # eight pillars, the door is in the middle between the last and the first
b = Part("dragon_jail")
# ---------------------------------------------------------------- platform: three steps, a frieze with gold, an underside that gets smaller
b.lathe((0, 0, 0), [(0, 0), (TOP - 26, 0), (TOP - 24, 0)][::-1], "marble", 96)
b.lathe((0, 0, 0), [(TOP - 24, 0), (TOP - 24, -8), (TOP - 10, -8), (TOP - 10, -16), (TOP, -16), (TOP, -24), (TOP - 8, -26), (TOP - 8, -58), (TOP, -60), (TOP, -68), (TOP - 14, -72), (TOP - 60, -96), (TOP - 66, -104), (250, -150), (238, -152), (238, -162), (150, -206), (142, -208), (142, -218), (60, -262), (0, -330)], "marble", 96)
for r, z, t in ((TOP + .5, -20, 3.2), (TOP - 1, -64, 3.2), (TOP - 62, -100, 4), (239, -157, 4), (143, -213, 4)): b.lathe((0, 0, z), [(r + t * math.cos(q), t * math.sin(q)) for q in np.linspace(0, 2 * PI, 9)], "gold", 96)
b.lathe((0, 0, -330), [(0, -46), (9, -30), (14, -8), (9, 8), (20, 20)], "gold", 20)
for i in range(32):
    a = 2 * PI * (i + .5) / 32; p = polar(TOP - 7.6, a, -42); t = np.array((-math.sin(a), math.cos(a), 0)); o = polar(1, a)
    b.add([p + t * x * 9 + np.array((0, 0, z * 12)) + o * d for x, z, d in ((-1, 0, 0), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, 3))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "rune" if i % 4 == 0 else "gold")
for i in range(16):          # brackets under the edge
    a = 2 * PI * i / 16; q = [(TOP - 10, -70), (TOP - 14, -82), (330, -112), (262, -146), (246, -168), (240, -150), (300, -92)]; t = np.array((-math.sin(a), math.cos(a), 0)) * 9; k = len(q); b.add([polar(r, a, z) + s * t for s in (-1, 1) for r, z in q], [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], "marble")
for i in range(24): a0, a1 = 2 * PI * i / 24, 2 * PI * (i + 1) / 24; b.hull([polar(r, a, z) for r, z in ((0, 0), (TOP, 0), (TOP, -60), (0, -90)) for a in ((a0, a1) if r else (a0,))])
# floor inlay: gold rings and rays, only as high as a line
for r, w in ((IN - 20, 3), (128, 3), (120, 1.6), (TOP - 40, 3), (TOP - 48, 1.6)): b.ring((0, 0, 0), r, w, .5, "gold", 96, bevel=.1)
for i in range(16): a = 2 * PI * i / 16; b.box((128, -1, 0), (IN - 21, 1, .45), "gold", a, bevel=0, solid=False); b.box((IN + 26, -1, 0), (TOP - 48, 1, .45), "gold", a, bevel=0, solid=False)
for i in (0, 1, 2, 5, 6, 7): a = 2 * PI * (i + .5) / 8; b.add([polar(174, a, .4) + polar(r, a + w, 0) for r, w in ((26, 0), (8, PI / 2), (26, PI), (8, -PI / 2))], [(0, 1, 2, 3)], "warm")
# ---------------------------------------------------------------- pillars, arches, bars
b.ring((0, 0, 0), IN + 14, 28, 12, "marble", 96, a0=.24, a1=2 * PI - .24); b.ring((0, 0, WALL), IN + 14, 34, 20, "marble", 96); b.ring((0, 0, WALL + 20), IN + 14, 40, 5, "gold", 96); b.ring((0, 0, WALL + 3), IN - 3.2, 1.4, 14, "gold", 96, bevel=.3)
for i in range(48):
    a = 2 * PI * (i + .5) / 48; b.box((IN + 30.6, -2.4, WALL + 5), (IN + 32, 2.4, WALL + 15), "rune", a, bevel=.3, solid=False)
for i in range(N):
    p = polar(IN + 14, at(i)); b.lathe(p, [(0, 0), (24, 0), (24, 10), (19, 14), (17, 20), (14.5, 24), (13, 90), (12.4, WALL - 26), (14, WALL - 24), (14, WALL - 20), (19, WALL - 10), (21, WALL), (0, WALL)], "marble", 20); b.lathe(p + (0, 0, WALL - 24), [(13, 0), (16, 1.5), (16, 4.5), (13, 6)], "gold", 20); b.lathe(p + (0, 0, 20), [(15, 0), (18, 1.5), (18, 4.5), (15, 6)], "gold", 20); b.hull([p + polar(22, q, z) for q in 2 * PI * np.arange(8) / 8 for z in (0, WALL)])
    b.lathe(p + (0, 0, WALL + 25), [(10, 0), (11, 3), (6, 7), (8, 13), (8, 17), (4, 25), (0, 44)], "gold", 14)          # a flame of gold on every pillar
    q = polar(IN + 14, at(i + 1)); door = i == N - 1; mid = (at(i) + at(i + 1)) / 2; d = unit(q - p)
    if not door:
        for h, t in ((70, 3), (128, 3)): b.tube([polar(IN + 14, at(i) + (at(i + 1) - at(i)) * k / 6, h) for k in range(7)], t, "gold", 6)
        for k in range(1, 6): a = at(i) + (at(i + 1) - at(i)) * k / 6; c = polar(IN + 14, a); b.lathe(c, [(3.4, 11), (3.4, WALL)], "gold", 8); b.lathe(c + (0, 0, 99), [(3.4, -9), (7, -4), (7, 4), (3.4, 9)], "gold", 8)
        for k in (0, 1, 2, 3, 4, 5): a0, a1 = (at(i) + (at(i + 1) - at(i)) * w / 6 for w in (k, k + 1)); m = [polar(IN + 14, a0 + (a1 - a0) * w, z) for w, z in ((0, 134), (.08, 149), (.22, 162), (.38, 171), (.5, WALL - 1), (.62, 171), (.78, 162), (.92, 149), (1, 134))]; b.tube(m, 2, "gold", 5)
        for k in range(2): a0, a1 = (at(i) + (at(i + 1) - at(i)) * w / 2 for w in (k, k + 1)); b.hull([polar(r, a, z) for r in (IN + 8, IN + 20) for a in (a0, a1) for z in (0, WALL)])
# the door: a pointed gate of gold between two pillars, two wings (own model), a seraph eye above it
g0, g1 = polar(IN + 14, at(N - 1)), polar(IN + 14, at(0)); w = 52; x = IN + 14
for s in (-1, 1):
    b.box((x - 11, s * w - 7 if s > 0 else -w - 7, 0), (x + 11, s * w + 7 if s > 0 else -w + 7, 126), "marble"); b.box((x - 13, s * w - 9, 0), (x + 13, s * w + 9, 9), "gold", solid=False); y0, y1 = s * (w + 7), s * (abs(g1[1]) - 12)
    for k in (.33, .67): b.lathe((x - 8, y0 + (y1 - y0) * k, 0), [(3, 0), (3, WALL)], "gold", 8)
    b.hull([(x + e, y, z) for e in (-16, 4) for y in (y0, y1) for z in (0, WALL)])
b.arch((x, -w - 2), (x, w + 2), 126, 168, 20, "gold", 1, 8, 16); b.tube([(x + 4, 0, 176), (x + 12, 0, 184)], 5, "gold")
b.lathe((x + 22, 0, WALL + 8), [(0, 8), (8, 6.5), (13, 1), (13, -1), (8, -4)][::-1], "gold", 24, axis=(1, 0, 0)); b.lathe((x + 26, 0, WALL + 8), [(7, 0), (5.6, 3.4), (0, 5.4)], "rune", 16, axis=(1, 0, 0)); b.hull([(x + e, y, z) for e in (-14, 14) for y in (-w, w) for z in (164, WALL)])
# the dome: sixteen ribs, three rings, open to the sky so that everybody sees the Dragon
dome = lambda t: (IN + 14 - (IN - 14) * (1 - math.cos(t * PI / 2)) if t < 1 else 28, WALL + 24 + (DOME - WALL - 24) * math.sin(t * PI / 2)); ribs = np.linspace(0, 1, 11); sag = lambda t: ((IN + 14) * math.cos(t * PI / 2 * .93), WALL + 22 + (DOME - WALL - 22) * math.sin(t * PI / 2 * .93))
for i in range(24): a = 2 * PI * (i + .5) / 24; b.tube([polar(sag(t)[0], a, sag(t)[1]) for t in ribs], 4 if i % 3 == 1 else 2.8, "gold", 8)
for t, k in ((.36, 3), (.68, 3), (1, 6)): r, z = sag(t); b.lathe((0, 0, z), [(r + k * math.cos(q), k * math.sin(q)) for q in np.linspace(0, 2 * PI, 8)], "gold", 72)
for i in range(16):
    a0, a1 = 2 * PI * i / 16, 2 * PI * (i + 1) / 16
    for t0, t1 in ((0, .5), (.5, 1)): b.hull([polar(sag(t)[0], a, sag(t)[1] + e) for t in (t0, t1) for a in (a0, a1) for e in (-4, 5)])
r, z = sag(1); b.hull([polar(r, 2 * PI * i / 12, z + e) for i in range(12) for e in (-4, 5)])
# ---------------------------------------------------------------- the well of the Dragon, buttresses and the four posts of its chains
W = np.array((*WELL, 0.)); r = 104
b.lathe(W, [(r + 16, -70), (r + 16, 10), (r + 10, 16), (r + 4, 22), (r, 30), (r - 3, WELLTOP - 30), (r + 4, WELLTOP - 22), (r + 12, WELLTOP - 12), (r + 12, WELLTOP), (r - 20, WELLTOP), (r - 22, WELLTOP - 40), (0, WELLTOP - 44)], "marble", 56)
for z, q, t in ((WELLTOP + 2, r - 8, 8), (WELLTOP - 24, r + 2, 3), (26, r + 2, 3)): b.lathe(W + (0, 0, z), [(q + t * math.cos(v), t * math.sin(v)) for v in np.linspace(0, 2 * PI, 9)], "gold", 56)
for i in range(16): a = 2 * PI * i / 16; b.lathe(W + polar(r - 1, a, 34), [(5, 0), (5, WELLTOP - 66)], "marble", 8); b.lathe(W + polar(r - 8, a, WELLTOP + 9), [(4, 0), (3, 10), (0, 26)], "gold", 8)          # small columns, thorns against the neck
for i in range(8): a = 2 * PI * (i + .5) / 8; b.box((r - 3, -9, 80), (r + 1.5, 9, 116), "rune" if i % 2 else "gold", a, W, solid=False)
for i in range(6): b.hull([W + polar(r + 14, 2 * PI * (i + q) / 6, z) for q in (0, 1) for z in (-60, WELLTOP)] + [W + (0, 0, z) for z in (-60, WELLTOP - 20)])
b.lathe(W + (0, 0, -70), [(0, -190), (30, -150), (74, -100), (80, -92), (80, -84), (r + 16, 0)], "marble", 40); b.lathe(W + (0, 0, -158), [(80 + 4 * math.cos(v), 4 * math.sin(v)) for v in np.linspace(0, 2 * PI, 9)], "gold", 40); b.lathe(W + (0, 0, -260), [(0, -40), (8, -22), (12, -4), (4, 6)], "gold", 14)
def tower(q, z):
    """round tower: eight thin columns around a thick one, a gallery, then slim with bands of gold and runes up to the hook"""
    b.lathe(q, [(38, 0), (38, 8), (32, 14), (28, 18), (19, 24), (19, 128), (30, 140), (35, 144), (35, 154), (24, 156), (21, 164), (17, 172), (13.5, z - 46), (22, z - 30), (25, z - 26), (25, z - 14), (16, z - 8), (14, z - 5), (0, z - 5)], "marble", 32)
    for h, w, t in ((20, 28, 2.4), (138, 29, 2.2), (155, 27, 2.4), (166, 21, 2.2), (z - 44, 14.4, 2.2), (z - 12, 21, 2.4), ((166 + z) / 2 - 60, 16.6, 2), ((166 + z) / 2 + 60, 15.2, 2)): b.lathe(q + (0, 0, h), [(w + t * math.cos(v), t * math.sin(v)) for v in np.linspace(0, 2 * PI, 9)], "gold", 32)
    b.lathe(q + (0, 0, z - 5), [(14, 0), (14, 3), (8, 5), (0, 5)], "gold", 20)
    for i in range(8):
        a = 2 * PI * i / 8; e = q + polar(26, a); b.lathe(e, [(4.6, 16), (3.4, 24), (3.2, 120), (5, 130), (5, 140)], "marble", 10); b.lathe(q + polar(31, a, 154), [(3.2, 0), (4.4, 5), (2.4, 11), (0, 24)], "gold", 10); c = polar(1, a); t = polar(1, a + PI / 2)
        for h, k, m in ((74, 15, "rune" if i % 2 else "gold"), ((166 + z) / 2, 22, "rune" if i % 2 == 0 else "gold")): w = 19.2 if h < 100 else 15.4; b.add([q + c * (w + d) + t * x * 3.4 + np.array((0, 0, h + y * k)) for x, y, d in ((-1, 0, 0), (0, -1, 0), (1, 0, 0), (0, 1, 0), (0, 0, 2))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m)
    for r0, z0, r1, z1 in ((36, 0, 30, 24), (30, 24, 34, 154), (22, 154, 20, z)): b.hull([q + polar(r_, 2 * PI * i / 8, z_) for i in range(8) for r_, z_ in ((r0, z0), (r1, z1))])
def post(p, r, crown):
    """marble post under the end of a chain. p = the hook"""
    x, y, z = p; q = np.array((x, y, 0.)); s = r / 16; far = math.hypot(x, y) > TOP - 30
    if far:          # stands outside: an own console on the platform
        d = unit(-q); b.lathe(q, [(0, -150), (10, -130), (26, -84), (40, -52), (44, -46), (44, -16), (40, -12), (40, 0), (0, 0)], "marble", 32); b.lathe(q + (0, 0, -49), [(44 + 3 * math.cos(v), 3 * math.sin(v)) for v in np.linspace(0, 2 * PI, 9)], "gold", 32); L = math.hypot(x, y) - TOP + 40; a = math.atan2(d[1], d[0]); b.box((20, -22, -30), (L + 30, 22, -.4), "marble", a, q); b.hull([q + polar(42, 2 * PI * i / 10, e) for i in range(10) for e in (-40, 0)]); b.lathe(q + (0, 0, -150), [(0, -24), (7, -10), (10, 4)], "gold", 12)
    if far: return tower(q, z)
    b.box((-r * 1.5, -r * 1.5, 0), (r * 1.5, r * 1.5, 14), "marble", 0, q); b.box((-r * 1.3, -r * 1.3, 14), (r * 1.3, r * 1.3, 18), "gold", 0, q, solid=False); b.box((-r, -r, 18), (r, r, z - 20), "marble", 0, q); b.box((-r * 1.15, -r * 1.15, z - 20), (r * 1.15, r * 1.15, z - 15), "gold", 0, q, solid=False); b.box((-r * 1.35, -r * 1.35, z - 15), (r * 1.35, r * 1.35, z - 4), "marble", 0, q)
    for k in range(4): b.box((r - .6, -r * .55, 34), (r + 1.2, r * .55, min(z - 36, 150)), "gold", k * PI / 2, q, solid=False, bevel=.5); b.box((r + .4, -r * .4, 40), (r + 1.9, r * .4, min(z - 42, 144)), "marble", k * PI / 2, q, solid=False, bevel=.5)
    b.lathe(q + (0, 0, z - 4), [(r, 0), (r, 3), (r * .5, 5), (0, 5)], "gold", 20)
[post(p, 19 if i < 2 else 15, 0) for i, p in enumerate(END)]
for i in range(N):          # flying buttresses with a curved back, not at the door and not in the well
    a = at(i)
    if i in (3, 4): continue
    o = polar(1, a); t = np.array((-math.sin(a), math.cos(a), 0)); q0, q1 = IN + 26, TOP - 34; T = np.linspace(0, 1, 11); top = [(q0 + (q1 - q0) * v, WALL - 6 - (WALL - 74) * v ** .55) for v in T]; low = [(q0 + (q1 - q0) * .82 * v, 118 - 118 * v ** 2.2) for v in T]; P = [o * r_ + np.array((0, 0, z_)) + t * s * 9 for s in (-1, 1) for r_, z_ in top + low]; n = 11
    F = [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)]; F += [tuple(2 * n + v for v in f)[::-1] for f in F] + [(j, 2 * n + j, 2 * n + j + 1, j + 1) for j in range(n - 1)] + [(n + j, n + j + 1, 3 * n + j + 1, 3 * n + j) for j in range(n - 1)] + [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]; b.add(P, F, "marble"); b.tube([o * r_ + np.array((0, 0, z_ + 1)) for r_, z_ in top], 3.4, "gold", 8)
    e = o * (TOP - 28); b.box((-17, -17, 0), (17, 17, 84), "marble", a, e); b.box((-20, -20, 0), (20, 20, 10), "marble", a, e, solid=False); b.box((-20.5, -20.5, 84), (20.5, 20.5, 90), "gold", a, e); b.box((-17, -17, 90), (17, 17, 97), "marble", a, e, solid=False); b.lathe(e + (0, 0, 97), [(9, 0), (13, 8), (13, 12), (6, 20), (0, 36)], "gold", 16)
    for j in range(5): b.hull([o * top[k][0] + t * s * 9 + np.array((0, 0, z_)) for k in (j * 2, j * 2 + 2) for s in (-1, 1) for z_ in (top[k][1], low[k][1])])
# ---------------------------------------------------------------- inside: bowls of fire, burnt floor, claw marks, bones, chests
IT = Part("dragon_things")
BOWLS = [polar(IN - 34, a) for a in (at(1) - .39, at(6) + .39, at(2) + .06, at(5) - .06)]
for p in BOWLS:
    IT.lathe(p, [(15, 0), (15, 3), (6, 7), (4, 18), (6, 30), (20, 36), (27, 46), (24, 47), (17, 40), (0, 38)], "gold", 24); IT.hull([p + polar(18, 2 * PI * i / 8, z) for i in range(8) for z in (0, 47)])
    for k in range(9): c = p + polar(R_.uniform(3, 15), R_.uniform(0, 6.28), 41 + R_.uniform(0, 4)); s = R_.uniform(3, 6); IT.add([c + np.array(v) * s * R_.uniform(.7, 1.2) for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], "ember" if k % 2 else "burnt")
for a, n_ in ((2.3, 4), (-1.9, 3), (.75, 3)):          # claws went through the marble
    for k in range(n_): p = polar(166, a, .55); d = polar(1, a + 1.1); t = np.array((-d[1], d[0], 0)); IT.add([p + t * (k * 11 + w_) + d * l_ for w_, l_ in ((0, -34 + 5 * k), (2.6, 0), (0, 34 - 4 * k), (-2.6, 0))], [(3, 2, 1, 0)], "burnt")
def chest(at_, yaw):
    """open wooden chest, its front looks to -y before the turn"""
    c, s = math.cos(yaw), math.sin(yaw); T = lambda x, y, z: (at_[0] + x * c - y * s, at_[1] + x * s + y * c, z); IT.box((-24, -15, 0), (24, 15, 21), "wood", yaw, at_); [IT.box((x - 2, -16.4, -1), (x + 2, 16.4, 22.2), "gold", yaw, at_, solid=False, bevel=.4) for x in (-21, 0, 21)]
    [IT.box((-25.2, y - 2.4, z), (25.2, y + 2.4, z + 3), "gold", yaw, at_, solid=False, bevel=.4) for y in (-15, 15) for z in (.4, 18.2)]; IT.box((-4, -19, 10), (4, -14, 20), "gold", yaw, at_, solid=False, bevel=.8)
    n = 9; A_ = [PI * k / n for k in range(n + 1)]; prof = [(15 + 14 * math.sin(a) * .8, 36 + 15 * math.cos(a)) for a in A_]          # the lid stands open behind it: half a barrel. g: the gold lies around the wood on ALL sides, also inside the lid, else both flicker
    for x0, x1, m, g in ((-24, 24, "wood", 0), (-22.9, -19.1, "gold", 1.1), (-1.9, 1.9, "gold", 1.1), (19.1, 22.9, "gold", 1.1)): q = [(15 - g + (y - 15) * (1 + 2 * g / 11.2), 36 + (z - 36) * (1 + g / 15)) for y, z in prof]; k = len(q); IT.add([T(x, y, z) for x in (x0, x1) for y, z in q], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [tuple(range(k)), tuple(range(k, 2 * k))[::-1], (0, k, 2 * k - 1, k - 1)], m)
    IT.hull([T(x, y, z) for x in (-24, 24) for y, z in ((14, 21), (26, 26), (26, 46), (14, 51))])
    [coin(IT, T(R_.uniform(-19, 19), R_.uniform(-11, 11), 20.5 + R_.uniform(0, 5)), unit((R_.normal(0, .5), R_.normal(0, .5), 1))) for _ in range(44)]
def coin(w_, p, up, r=3.4, m="gold"): w_.lathe(p, ([(0, .55), (r * .7, .55), (r * .72, .8), (r, .8), (r, -.5), (0, -.5)] if r > 6 else [(0, .3), (r * .8, .7), (r, .5), (r, -.5)])[::-1], m, 9 if r < 6 else 24, axis=up)
CHESTS = [polar(IN - 44, a) for a in (2.75, -2.62)]; chest(CHESTS[0], 2.75 - PI / 2); chest(CHESTS[1], -2.62 - PI / 2)
# ---------------------------------------------------------------- the hoard with the egg
H = Part("dragon_hoard"); RH, HH = 92, 38; hill = lambda r_: HH * (1 - min(r_ / RH, 1) ** 1.7)
H.lathe((0, 0, 0), [(r_, hill(r_) - 1.6) for r_ in np.linspace(RH, 0, 12)], "gold", 40)
for i in range(1150): r_ = RH * math.sqrt(R_.uniform(0, 1.12)); a = R_.uniform(0, 6.283); g = min(r_, RH) / RH; n_ = unit(np.array((math.cos(a) * g * .7, math.sin(a) * g * .7, 1)) + R_.normal(0, .28, 3)); coin(H, polar(r_, a, max(.6, hill(r_)) + R_.uniform(-.4, 1.1)), n_, R_.uniform(2.8, 4))
for i in range(5):          # cups and small crowns in the gold
    a = 1.1 + i * 1.27; r_ = 40 + 9 * (i % 3); p = polar(r_, a, hill(r_) - 2); ax = unit((R_.normal(0, .5), R_.normal(0, .5), 1)); H.lathe(p, [(5, 0), (5, 1.2), (1.4, 3), (1.2, 8), (5.6, 12), (7, 20), (6.2, 20), (4, 12)] if i % 2 else [(8, 2), (8.6, 2), (9.2, 9), (8.6, 9), (8, 2)], "gold", 14, axis=ax)
for i in range(8): H.hull([polar(RH, 2 * PI * (i + q) / 8, 0) for q in (0, 1)] + [polar(52, 2 * PI * (i + q) / 8, hill(52)) for q in (0, 1)] + [(0, 0, 0), (0, 0, HH - 2)])
H.lathe((0, 0, HH - 8), [(17, 0), (18, 4), (12, 9), (12, 14), (19, 20), (17, 21), (10, 17), (0, 16)], "marble", 24); H.lathe((0, 0, HH + 11), [(19 + 1.8 * math.cos(v), 1.8 * math.sin(v)) for v in np.linspace(0, 2 * PI, 8)], "gold", 24)
egg = lambda t: (15 * math.sin(t * PI) ** .9 * (1.08 - .22 * t), 44 * t); H.lathe((0, 0, HH + 7), [egg(t) for t in np.linspace(0, 1, 15)], "egg", 24); H.hull([polar(18, 2 * PI * i / 8, z) for i in range(8) for z in (HH - 8, HH + 12)] + [polar(9, 2 * PI * i / 6, HH + 46) for i in range(6)])
for j in range(11):          # scales on the egg
    t = .1 + .075 * j; r_, z_ = egg(t); n_ = max(5, round(r_ * 1.15))
    for k in range(n_): a = 2 * PI * (k + .5 * (j % 2)) / n_; o = polar(1, a); t_ = np.array((-math.sin(a), math.cos(a), 0)); c = o * r_ + np.array((0, 0, HH + 7 + z_)); w_ = PI * r_ / n_; H.add([c + t_ * w_ - (0, 0, .5), c + o * 1.8 + (0, 0, 3.4), c - t_ * w_ - (0, 0, .5), c + o * .3 - (0, 0, 3.6)], [(0, 1, 3), (1, 2, 3)], "egg" if (j + k) % 5 else "gold")
# door wings: hinge at x = IN + 14, y = +-45, both the same model
D = Part("dragon_door"); L = 44
for y in np.linspace(2, L, 6): z = 126 + 40 * math.sin(PI / 2 * min(1, y / L)) ** .8 - 8; D.lathe((0, -y, 0), [(2.6, 4), (2.6, z)], "gold", 8); D.lathe((0, -y, 62), [(2.6, -7), (5.4, -3), (5.4, 3), (2.6, 7)], "gold", 8)
for z in (6, 34, 90, 120): D.box((-2.6, -L, z - 2.6), (2.6, 0, z + 2.6), "gold", solid=False)
D.lathe((3, -L + 4, 62), [(0, 0), (9, 0), (9, 2), (5, 4), (0, 4)], "rune", 16, axis=(1, 0, 0)); D.hull([(x_, y_, z_) for x_ in (-4, 4) for y_ in (-L, 0) for z_ in (2, 150)])
C1 = Part("dragon_coin"); coin(C1, (0, 0, 0), (1, 0, 0), 11); C1.lathe((0, 0, 0), [(0, 1.9), (4, 1.5), (4, -1.4), (0, -1.6)][::-1], "rune", 4, axis=(1, 0, 0))
PARTS = [b, IT, H, D, C1]; [p.make() for p in PARTS]
for p in PARTS: print(f"PART {p.name}: {p.tris} triangles, {len(p.hulls)} hulls", flush=True)
# ---------------------------------------------------------------- pictures with the Dragon in its place, two doors, some people as size
CO = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games"
def dragon():
    bpy.ops.wm.obj_import(filepath=CO + "/models/dragon/head.obj", forward_axis="X", up_axis="Y"); o = bpy.context.object; o.location = HEAD; o.scale = (SIZE,) * 3; T = CO + "/materials/dragon/skin_"
    for i, s in enumerate(o.material_slots):
        n = s.material.name.split(".")[0]; m = bpy.data.materials.new("d_" + n); m.use_nodes = True; t = m.node_tree; q = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); s.material = m
        if n == "skin":
            for k, to in (("game", "Base Color"), ("rough", "Roughness"), ("normal", "Normal")):
                x = t.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(T + k + ".png"); x.image.colorspace_settings.name = "sRGB" if k == "game" else "Non-Color"
                if k == "normal": y = t.nodes.new("ShaderNodeNormalMap"); t.links.new(x.outputs[0], y.inputs["Color"]); t.links.new(y.outputs[0], q.inputs[to])
                else: t.links.new(x.outputs[0], q.inputs[to])
        else: c, g = dict(tooth=((.8, .7, .5), 0), gold=((.86, .50, .13), 0), eye=((1, .45, .04), 1.5), pupil=((.01, .01, .01), 0), rune=((.35, .78, 1), 4)).get(n, ((.5, .5, .5), 0)); q.inputs["Base Color"].default_value = q.inputs["Emission Color"].default_value = (*c, 1); q.inputs["Emission Strength"].default_value = g; q.inputs["Metallic"].default_value = float(n == "gold"); q.inputs["Roughness"].default_value = .3
    return o
def people():
    m = bpy.data.materials.new("man"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, .25, .02, 1)
    for x_, y_ in ((150, -70), (120, 110), (-60, 150), (330, 60)): bpy.ops.mesh.primitive_cylinder_add(radius=13, depth=72, location=(x_, y_, 36)); bpy.context.object.data.materials.append(m)
def models(content):
    f = f"{content}/models/jails"; os.makedirs(f, exist_ok=True); J = {}
    for p in PARTS:
        export(p.ob, f"{f}/{p.name}.obj"); phys = ""
        if p.hulls:
            bm = bmesh.new()
            for h in p.hulls: k = bmesh.new(); [k.verts.new(q) for q in h]; bmesh.ops.remove_doubles(k, verts=k.verts, dist=.01); g = bmesh.ops.convex_hull(k, input=k.verts); bmesh.ops.delete(k, geom=list({v for v in g["geom_interior"] + g["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS"); q = bpy.data.meshes.new("h"); k.to_mesh(q); k.free(); bm.from_mesh(q)
            q = bpy.data.meshes.new("phys"); bm.to_mesh(q); o = bpy.data.objects.new("phys", q); bpy.context.scene.collection.objects.link(o); export(o, f"{f}/{p.name}_phys.obj"); bpy.data.objects.remove(o)
            phys = f'   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "concrete" collision_prop = "default" filename = "models/jails/{p.name}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n'
        maps = ", ".join(f'{{ from = "{m}.vmat" to = "materials/jails/{m}.vmat" }}' for m in p.F)
        with open(f"{f}/{p.name}.vmdl", "w", newline="\n") as w: w.write(KV3 + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/jails/{p.name}.obj" import_scale = 1.0 }} ] }},\n{phys}  ]\n }}\n}}\n')
        J[p.name] = dict(tris=p.tris, hulls=len(p.hulls))
    json.dump(dict(parts=J, inside=IN, top=TOP, wall=WALL, dome=DOME, head=HEAD.tolist(), size=SIZE, hinge=IN + 14, door=45, hill=RH, hillhigh=HH, bowls=[q.tolist() for q in BOWLS], chests=[q.tolist() for q in CHESTS]), open(f"{f}/dragon.json", "w"))
if __name__ == "__main__":
    if len(A) > 1 and A[1] != "-": models(A[1])
    dragon(); people(); d0 = D.ob; d0.location = (IN + 14, 45, 0); d1 = d0.copy(); d1.location = (IN + 14, -45, 0); d1.rotation_euler[2] = PI; bpy.context.scene.collection.objects.link(d1); C1.ob.location = (150, 20, 34)
    os.makedirs(A[0], exist_ok=True); V = dict(front=((1000, -760, 420), (-90, 0, 130), 32), inside=((205, 60, 64), (-60, -8, 92), 17), side=((-250, -1350, 330), (-60, 0, 100), 34), up=((120, -40, 64), (-90, 0, 330), 17), chest=((-60, 20, 74), (-180, 78, 18), 26))
    for n, (e, t, l) in V.items():
        if len(A) < 3 or n in A[2].split(","): picture(f"{A[0]}/{n}.png", e, t, lens=l)
    print("done")

"""The hub: an island that is an angel, seen from above. Head = warden, chest = plaza and cells, wings = the places of the games, robe = hide and run. DESIGN MAP, `HUB.md`.
    python build_hub_jail.py      then build.sh hub_jail"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, SOFT, P2
g = Game("hub_jail"); R = random.Random(8); RP, DECK = 800, 1700        # radius of the plaza, size of a game place
SEATS = [("COLORS", -2000, 1250), ("ARENAS", 2000, 1250), ("WIPEOUT", -2000, -750), ("GAME HALL", 2000, -750), ("SLITHER", -3900, 1250), ("GUEST", 3900, 1250), ("SKY CLIMB", -3900, -750), ("TIMER DEATHRACE", 3900, -750)]        # what floats in front of the wing tips: the sky climb tower and the second track of deathrace
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
def gold_rim(x0, y0, x1, y1, z, sides="nsew", w=14):
    for s, r in dict(s=(x0, y0, x1, y0 + w), n=(x0, y1 - w, x1, y1), w=(x0, y0 + w, x0 + w, y1 - w), e=(x1 - w, y0 + w, x1, y1 - w)).items():
        if s in sides: g.b.link(g.cubes([((r[0], r[1], z - .5), (r[2], r[3], z + 1.2))], GOLD))
def rock(outline, top, deep, seed): art.island(g, outline, top, deep, seed, IVORY, rock=IVORY)
def edge_clouds(pts, z, w, balls=5):
    for x, y in pts: h.cloud(g, x, y, z + R.uniform(-30, 10), w * R.uniform(.8, 1.25), R, balls=balls)
# ---------------------------------------------------------------- chest: the plaza
h.disc(g, (0, 0), RP, -40, 0, PLAZA, MARBLE, 48, True); rock(art.ring(-RP * 1.02, -RP * 1.02, RP * 1.02, RP * 1.02, 32, 3, .03, cut=1.0), -38, 1300, 3)
for a0, a1 in ((180, 254), (286, 360)):
    h.arc(g, RP - 26, RP, a0, a1, 0, 34, MARBLE); h.arc(g, RP - 32, RP + 6, a0, a1, 34, 42, GOLD, MARBLE)
    for k in range(5): h.column(g, *P2(RP - 60, a0 + (a1 - a0) * (k + .5) / 5), 0, 300, 20)
    h.arc(g, RP - 86, RP - 34, a0 + 4, a1 - 4, 300, 330, MARBLE); h.arc(g, RP - 92, RP - 28, a0 + 4, a1 - 4, 330, 342, GOLD)
for a0, a1 in ((192, 247), (293, 348)):       # two lawns with a golden edge: a rest for the eyes, and the yard
    h.arc(g, 470, 650, a0, a1, 0, 5, art.GRASS); h.arc(g, 462, 470, a0, a1, 0, 9, GOLD); h.arc(g, 650, 658, a0, a1, 0, 9, GOLD)
    for i in range(16): art.plant(g, R.choice(("fern", "hosta", "leaf", "leaf")), (*P2(R.choice((490, 630)), R.uniform(a0 + 2, a1 - 2)), 5), R, (.7, 1.2), 1)
# middle: fountain with the angel, a small halo over it, sky table of the warden is in the head
h.lathe(g, (0, 0, 0), [(176, 26), (176, 0)], GOLD, 32, "default"); h.lathe(g, (0, 0, 0), [(168, 30), (190, 30), (196, 24), (196, 0)], MARBLE, 32, "default"); h.disc(g, (0, 0), 160, 30, 32, art.WATER, MARBLE, 24); h.lathe(g, (0, 0, 30), [(52, 120), (60, 112), (44, 100), (38, 24), (58, 10), (66, 0)], [GOLD, GOLD, MARBLE, GOLD, MARBLE], 20, "default")
g.prop(h.ANGEL, (0, 0, 150), 270, 1.6); h.torus(g, (0, 0, 640), 74, 7, (0, -.25, 1), SHINE, 32, 10, "halo_small")
# ---------------------------------------------------------------- cells: the choir. Two floors of three cells on each side of the stairs. Open to the sky at the back
CELLS, HIGH, DEEP = [], 144, 200
for a0, a1 in ((45, 80), (100, 135)):
    step = (a1 - a0) / 3
    h.arc(g, RP, RP + DEEP, a0, a1, -40, 0, PAVE, MARBLE); h.arc(g, RP - 100, RP + DEEP, a0, a1, HIGH - 14, HIGH, PAVE, MARBLE); h.arc(g, RP - 104, RP - 96, a0, a1, HIGH + 34, HIGH + 40, GOLD); h.arc(g, RP - 20, RP + DEEP + 14, a0, a1, 2 * HIGH, 2 * HIGH + 20, MARBLE); h.arc(g, RP - 30, RP + DEEP + 22, a0, a1, 2 * HIGH + 20, 2 * HIGH + 32, GOLD, GOLD)
    rock([P2(RP + DEEP + 26, a0 - 2 + (a1 - a0 + 4) * i / 9) for i in range(10)] + [P2(RP - 60, a1 + 2 - (a1 - a0 + 4) * i / 9) for i in range(10)], -39, 700, int(a0))
    for i in range(4):
        a = a0 + step * i; h.arc(g, RP - 6, RP + DEEP, a - .55, a + .55, 0, 2 * HIGH, MARBLE); h.column(g, *P2(RP - 96, min(max(a, a0 + 1.5), a1 - 1.5)), 0, HIGH - 14, 13)
        for s in (-.55, .55): pass
    for f in range(2):
        z = f * HIGH
        for i in range(3):
            a = a0 + step * i; m = a + step / 2; CELLS.append([*P2(RP + DEEP / 2, m), z, (m + 180) % 360]); h.arc(g, RP + DEEP - 10, RP + DEEP, a + .5, a + step - .5, z, z + 40, MARBLE, step=20)        # low wall to the sky
            for k in range(13):         # golden bars, the door stands open
                b = a + .9 + (step - 1.8) * k / 12
                if not 4 < k < 9: x, y = P2(RP - 3, b); g.b.link(g.cube((x - 2, y - 2, z), (x + 2, y + 2, z + HIGH - 14), GOLD))
            h.arc(g, RP - 8, RP + 2, a + .5, a + step - .5, z + HIGH - 26, z + HIGH - 14, GOLD, step=20)
            x, y = P2(RP + 150, m); g.block((x - 26, y - 26, z), (x + 26, y + 26, z + 18), SOFT)      # a bed of cloud
    for i in range(12):        # stairs from the gallery down to the plaza
        s = -1 if a0 == 45 else 1; edge = a0 if s < 0 else a1; b, c = sorted((edge + s * 1.5 * i, edge + s * 1.5 * (i + 1))); h.arc(g, RP - 100, RP - 24, b, c, 0, HIGH - 12 * i, MARBLE, step=20)
# ---------------------------------------------------------------- head: stairs up, the place of the warden, two giant wings and the halo
HEAD = (0, 1500); HZ = 168
for i in range(14): y = 772 + 21 * i; g.block((-150, y, -40), (150, y + 21 + (0 if i < 13 else 40), 12 * (i + 1) - (i == 13)), MARBLE)
for s in (-1, 1): g.block((s * 150 if s > 0 else -176, 780, -40), (176 if s > 0 else -150, 1090, HZ + 20), MARBLE); g.block((s * 150 - (4 if s > 0 else 26), 776, HZ + 20), (s * 150 + (26 if s > 0 else 4), 1094, HZ + 28), GOLD); g.prop(h.ANGEL, (s * 163, 812, HZ + 28), 270 + s * 10, .62)
h.disc(g, HEAD, 440, HZ - 40, HZ, PLAZA, MARBLE, 40, True); rock(art.ring(-452, HEAD[1] - 452, 452, HEAD[1] + 452, 28, 9, .03, cut=1.0), HZ - 38, 1100, 9)
for i in range(12):
    a = -60 + i * 300 / 11
    if not 60 < a % 360 < 120: h.column(g, *P2(400, a + 0, HEAD), HZ, 260, 17)
for a0, a1 in ((-62, 58), (122, 242)): h.arc(g, 372, 428, a0, a1, HZ + 260, HZ + 284, MARBLE, c=HEAD); h.arc(g, 366, 434, a0, a1, HZ + 284, HZ + 295, GOLD, c=HEAD)
tx, ty = 0, HEAD[1] + 200; g.block((-70, ty - 60, HZ), (70, ty + 60, HZ + 14), GOLD); g.block((-54, ty - 40, HZ + 14), (54, ty + 50, HZ + 50), MARBLE); g.block((-54, ty + 30, HZ + 50), (54, ty + 52, HZ + 190), MARBLE); [g.block((s * 54 - 9, ty - 40, HZ + 50), (s * 54 + 9, ty + 50, HZ + 76), GOLD) for s in (-1, 1)]; h.torus(g, (0, ty + 40, HZ + 225), 44, 5, (0, -1, 0), SHINE, 28, 8)
h.lathe(g, (0, HEAD[1] - 40, HZ), [(86, 44), (92, 38), (30, 30), (24, 10), (52, 0)], [GOLD, MARBLE, MARBLE, GOLD], 28, "default")        # the sky table: a small angel island will float over it
h.wing(g, (60, HEAD[1] + 420, HZ - 60), 1, 1900); h.wing(g, (-60, HEAD[1] + 420, HZ - 60), -1, 1900)
HALO = (0, HEAD[1] + 330, 1560); h.torus(g, HALO, 430, 24, (0, -1, .22), SHINE, 64, 12, "halo_big"); h.torus(g, HALO, 500, 7, (0, -1, .22), GOLD, 64, 8)
for i in range(16):         # rays around the halo
    a = math.radians(i * 22.5); u = (math.cos(a), math.sin(a) * .22, math.sin(a) * .976); h.blade(g, tuple(HALO[k] + u[k] * 520 for k in range(3)), u, (-math.sin(a), 0, math.cos(a)), 230 if i % 2 else 380, 46, 0, 8, GOLD)
# ---------------------------------------------------------------- wings: an arm on each side, two rows of game places, feathers all around
for s in (-1, 1):
    X = lambda a, b: (min(s * a, s * b), max(s * a, s * b)); x0, x1 = X(740, 4750); g.block((x0, 100, -41), (x1, 400, -1), PAVE); rock([(x, y) for x, y in art.ring(min(s * 760, s * 4700), 120, max(s * 760, s * 4700), 380, 40, 5, 0)], -39, 420, 14 + s)
    for x in range(1000, 4700, 475):       # avenue: arches of light, one golden line along the middle
        for y in (112, 388): h.column(g, s * x, y, 0, 250, 14)
        h.arc(g, 126, 150, 0, 180, 0, 1, MARBLE) if False else None; g.block((s * x - 16, 96, 250), (s * x + 16, 404, 268), MARBLE); g.b.link(g.cubes([((s * x - 20, 92, 268), (s * x + 20, 408, 276))], GOLD)); h.torus(g, (s * x, 250, 330), 40, 4, (1, 0, 0), SHINE, 24, 8)
    x0, x1 = X(830, 4740); g.b.link(g.cubes([((x0, 244, -.5), (x1, 256, .8))], GOLD))
for i, (name, cx, cy) in enumerate(SEATS):
    a = DECK / 2; c = 130; s = 1 if cx > 0 else -1; up = cy > 0; x0, y0, x1, y1 = cx - a, cy - a, cx + a, cy + a; near = y0 if up else y1; far = y1 if up else y0
    pts = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]; h.poly(g, pts, -40, 0, PAVE, MARBLE); rock(art.ring(x0 + 20, y0 + 20, x1 - 20, y1 - 20, 32, 30 + i, .02, cut=1.3), -39, 620, 30 + i)
    gold_rim(x0 + c, y0, x1 - c, y1, 0, "ns"); [g.b.link(g.cubes([((q - (14 if q == x1 else 0), y0 + c, -.5), (q + (14 if q == x0 else 0), y1 - c, 1.2))], GOLD)) for q in (x0, x1)]
    q = near + (44 if up else -44); face = 270 if up else 90
    for k in (-1, 1): h.column(g, cx + k * 190, q, 0, 270, 20)
    g.block((cx - 230, q - 22, 270), (cx + 230, q + 22, 340), MARBLE); g.b.link(g.cubes([((cx - 238, q - 28, 340), (cx + 238, q + 28, 352))], GOLD)); [g.text(name, (cx, q + e * 24, 305), 90 * e % 360, .55 if len(name) < 12 else .4, "190 130 30 255", "", 64) for e in (-1, 1)]
    h.torus(g, (cx, q, 440), 62, 7, (0, 1, 0), SHINE, 32, 10); [h.blade(g, (cx + k * 50, q, 370), (k * math.cos(t), 0, math.sin(t)), (-k * math.sin(t), 0, math.cos(t)), 230 - 40 * j, 62, 0, 6) for k in (-1, 1) for j, t in enumerate((1.05, .62, .22))]
    edge_clouds([(x0 + 60, far), (cx, far + (30 if up else -30)), (x1 - 60, far)], -80, 250, 4)
for s in (-1, 1):           # the feathers: long ones at the lower edge and the tip, short ones over them. They are ways too: the backs are solid
    for layer, (count, long, wide, z) in enumerate(((13, 2500, 560, -150), (10, 1700, 470, -108))):
        for k in range(count):
            t = k / (count - 1); a = math.radians(-97 + 128 * t ** 1.5); bx, by = s * (1250 + 3250 * min(1, t * 1.35)), -1150 + 2300 * max(0, (t - .55) / .45) ** 1.2; l = long * (.55 + .45 * math.sin(math.pi * (.18 + .62 * t)))
            h.blade(g, (bx, by, z - 6 * (k % 2)), (s * math.cos(a), math.sin(a), .02 + .10 * t), (s * -math.sin(a), math.cos(a), 0), l, wide, (1 if s > 0 else -1) * 60, 18, physics="default")
    for k in range(7): t = k / 6; a = math.radians(72 - 40 * t); h.blade(g, (s * (1500 + 2900 * t), 2020, -120 - 5 * (k % 2)), (s * math.cos(a), math.sin(a), .06), (s * -math.sin(a), math.cos(a), 0), 760 + 420 * t, 420, 0, 14, physics="default")
# ---------------------------------------------------------------- robe: the golden gate, and the lane for hide and run
for s in (-1, 1): h.lathe(g, (s * 260, -850, 0), [(60, 520), (74, 508), (58, 490), (50, 470), (56, 60), (76, 44), (84, 0)], [GOLD, GOLD, GOLD, MARBLE, GOLD, MARBLE], 20, "default"); h.wing(g, (s * 262, -850, 380), s, 620, 0, ((7, 1, 0), (6, .62, 40)), 1); h.lathe(g, (s * 260, -850, 520), [(6, 74), (26, 60), (34, 34), (26, 8), (12, 0)], GOLD, 16)
for k in range(13):         # the gate itself, half open
    t = -1 + 2 * k / 12
    if abs(t) > .42: x = t * 196; top = 330 + 120 * math.sqrt(1 - t * t); g.b.link(g.cube((x - 4, -854, 0), (x + 4, -846, top), GOLD))
for i in range(12): a, b = math.radians(15 * i), math.radians(15 * i + 15); q = [(200 * math.cos(a), 330 + 130 * math.sin(a)), (200 * math.cos(b), 330 + 130 * math.sin(b)), (222 * math.cos(b), 330 + 152 * math.sin(b)), (222 * math.cos(a), 330 + 152 * math.sin(a))]; fr, bk = [(x, -862, z) for x, z in q], [(x, -838, z) for x, z in q]; mx, mz = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4; f = [((0, -1, 0), fr, 0), ((0, 1, 0), bk, 0)]; [f.append(((lambda v, e: v if sum(p * w for p, w in zip(v, e)) > 0 else [-p for p in v])(normal([fr[j], fr[(j + 1) % 4], bk[(j + 1) % 4], bk[j]]), ((fr[j][0] + fr[(j + 1) % 4][0]) / 2 - mx, 0, (fr[j][2] + fr[(j + 1) % 4][2]) / 2 - mz)), [fr[j], fr[(j + 1) % 4], bk[(j + 1) % 4], bk[j]], 0)) for j in range(4)]; g.b.link(g.b.mesh(f, [GOLD], "none"))
h.torus(g, (0, -850, 600), 90, 9, (0, 1, 0), SHINE, 40, 10); LANE = [(-790, 330), (-1500, 420), (-2500, 560), (-3900, 760)]
for (y1, w1), (y0, w0) in zip(LANE, LANE[1:]): h.poly(g, [(-w0, y0), (w0, y0), (w1, y1), (-w1, y1)], -44, -4, PAVE, MARBLE)
g.block((-240, -880, -5), (240, -770, -1), MARBLE); o = [(w, y) for y, w in LANE[::-1]] + [(-w, y) for y, w in LANE]; o = [(x * 1.03, y - 20) for x, y in o]; o = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for (x0, y0), (x1, y1) in zip(o, o[1:] + o[:1]) for t in (0, .33, .66)]; rock(o, -43, 760, 21)
for k, y in enumerate(range(-1150, -3900, -390)):
    w = next(a[1] + (b[1] - a[1]) * (a[0] - y) / (a[0] - b[0]) for a, b in zip(LANE, LANE[1:]) if b[0] <= y <= a[0])
    for s in (-1, 1): h.column(g, s * (w - 40), y, -4, 220 + 20 * (k % 2), 17); h.torus(g, (s * (w - 40), y, 270 + 20 * (k % 2)), 30, 4, (0, 0, 1), SHINE, 24, 8); h.blade(g, (s * (w - 30), y + 150, -90), (s * .72, -.69, -.05), (.69, s * .72, 0), 760 + 60 * k, 420, 0, 14)
for (y1, w1), (y0, w0) in zip(LANE[1:], LANE[2:]):       # lawns along the robe
    for s in (-1, 1): q = [(s * (w0 - 190), y0 + 12), (s * (w0 - 80), y0 + 12), (s * (w1 - 80), y1 - 12), (s * (w1 - 190), y1 - 12)]; h.poly(g, q if s > 0 else q[::-1], -4, 1, art.GRASS)
for y, xs in ((-1750, (-170, 190)), (-2150, (0,)), (-2500, (-330, 300)), (-2900, (-90, 400)), (-3300, (-430, 180))): [h.cloud(g, x, y, 24, 88, R, .8, 5) for x in xs]       # cover: clouds
g.prop(h.ANGEL, (0, -3760, -4), 90, 2.4); h.torus(g, (0, -3760, 480), 110, 9, (0, 0, 1), SHINE, 40, 10)
# ---------------------------------------------------------------- water, light, clouds, flowers
for k, a in enumerate((200, 236, 304, 340)): x, y = P2(RP, a); h.falls(g, f"fall_{k}", x, y, 0, a, 120, 1700)
edge_clouds([P2(RP + 40, a) for a in (188, 215, 246, 294, 322, 352)], -110, 230); edge_clouds([P2(470, a, HEAD) for a in range(-40, 230, 30)], HZ - 110, 200); edge_clouds([(s * x, y) for s in (-1, 1) for x in (1500, 2500, 3400) for y in (2130,)], -150, 330)
for k in range(5):          # light that falls from the halo on the plaza
    a = -44 + 22 * k; x = math.sin(math.radians(a)); top, low, w = (HALO[0] + 300 * x, HALO[1] - 40, HALO[2] - 60), (900 * x, -260 + 100 * abs(x), 0), (90, 230); q = [(top[0] - w[0], *top[1:]), (low[0] - w[1], *low[1:]), (low[0] + w[1], *low[1:]), (top[0] + w[0], *top[1:])]; q = q if normal(q)[1] < 0 else q[::-1]
    d = (low[0] - top[0], low[1] - top[1], low[2] - top[2]); l = math.sqrt(sum(p * p for p in d)); v = [p / l for p in d]; art.sheet(g, f"beam_{k}", q, h.BEAM, (1, 0, 0, -(top[0] + low[0]) / 2 + 230), (*v, -sum(p * w_ for p, w_ in zip(v, top))), 460, l)
for i in range(26):
    a = (28 + i * 14) % 360
    if (184 < a < 252 or 288 < a < 356): x, y = P2(RP - 118, a); art.plant(g, R.choice(("fern", "hosta", "leaf")), (x, y, 0), R, (.7, 1.1), 1)
for i, a in enumerate((187, 220, 247, 293, 320, 353)): x, y = P2(RP - 118, a); g.prop(art.MODEL["ivy"], (*P2(RP - 62, a), 296), a, 1)
for k, (x, y, z, w) in enumerate(((-7600, 2600, 300, 620), (7400, 3300, -300, 760), (-6200, -5200, -500, 700), (5600, -5600, 200, 560), (0, 6400, 500, 640))): art.far_island(g, x, y, z, w, 60 + k, 6)
g.fx("sunglow", "particles/environment/env_sun_floating_island.vpcf", (0, 0, 600)); setp(g.E, g.E[g.b.kids[-1]], "start_active", 1)
for k in range(4): g.lamp(P2(300, 90 * k + 45) + (420,), 60, 700, "255 230 180")
g.b.probe((-5000, -4100, -300), (5000, 2300, 1100), 192); g.b.probe((-1100, -1000, -60), (1100, 2100, 700), 72); g.b.cubemap((0, -300, 260), (-5200, -4200, -400), (5200, 2400, 2400), 1)
import hub_jail_ui; g.hud("hub_jail", hub_jail_ui.layout(), hub_jail_ui.style())        # only the look
if __name__ == "__main__":
    if "--script" not in sys.argv: art.materials(); h.materials()
    T = [(x + 24 * dx, y + 24 * dy, z + 4, yaw) for x, y, z, yaw in CELLS for dx, dy in ((-1, 0), (1, 0), (0, 1))]
    g.finish(dict(places=[p[0] for p in hub_jail_ui.PLACES] + ["hide"], low=-900, back=[0, -330, 8]), T[::2], [(-200 + 45 * i, HEAD[1] - 200, HZ + 4, 270) for i in range(10)], moon=h.SUN, sun=(34, 128))

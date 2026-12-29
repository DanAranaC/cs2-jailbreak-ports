"""Puzzle tower, own test map: two towers of eight floors. A floor is a ledge, the next one lies 480 away and higher, so the way goes to and fro. Look: heaven.py.
    python build_tower.py [--script]      then build.sh tower
Places of a floor: u = to the side, v = -240 the edge where one stands, +240 the edge of the next ledge, w = over the ledge. d turns every second floor around."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, P2
g = Game("tower"); R = random.Random(66); CLIP = "materials/tools/toolsplayerclip.vmat"; DARK = M("dark"); RGB = dict(red=(225, 45, 62), blue=(45, 115, 245), green=(35, 185, 95), yellow=(245, 185, 30), violet=(160, 85, 235)); COL = list(RGB); MAT = {c: M("tw_" + c) for c in COL}; LIT = {c: M("tw_lit_" + c) for c in COL}
CX, HX, EDGE, DEEP, PARK = 560, 200, 240, 150, 440; RISE = [160, 160, 176, 160, 160, 160, 176, 176]; Z = [sum(RISE[:k]) for k in range(9)]
FLOORS, BLOCKS, THINGS, BALLS, SOLID = [], [], [], [], []
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k
def solid(lo, hi, mat=PAVE, trim=True):
    lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]; g.block(tuple(lo), tuple(hi), mat); SOLID.append([*lo, *hi]); trim and g.b.link(g.cubes([((lo[0] - 4, lo[1] - 4, lo[2] - 9), (hi[0] + 4, hi[1] + 4, lo[2] - .4))], GOLD))
def tip(x, y, z, r, deep): h.lathe(g, (x, y, z - deep), [(r, deep), (r * .8, deep * .7), (r * .34, deep * .3), (.1, 0)], IVORY, 9)
for side in (0, 1):
    cx = CX * (2 * side - 1)
    for k in range(9):
        s = -1 if k % 2 == 0 else 1; y = s * (EDGE + DEEP / 2); FLOORS.append(dict(side=side, k=k, x=cx, y=y, z=Z[k], hx=HX, hy=DEEP / 2)); solid((cx - HX, y - DEEP / 2, Z[k] - 22), (cx + HX, y + DEEP / 2, Z[k])); [tip(cx + a, y, Z[k] - 31.5, 58, 90) for a in (-120, 0, 120)]
        for e in (-1, 1): h.column(g, cx + e * (HX - 14), s * (EDGE + DEEP - 14), Z[k], 118, 9)
        a, b = sorted((s * (EDGE + DEEP - 6), s * (EDGE + DEEP))); g.block((cx - HX + 30, a, Z[k]), (cx + HX - 30, b, Z[k] + 30), MARBLE); g.text(str(k + 1) if k < 8 else "TOP", (cx, s * (EDGE + DEEP - 7), Z[k] + 70), 90 if s < 0 else 270, .8, "255 205 100 255", "", 64)
    for a, b in (((-306, -560), (-298, 560)), ((298, -560), (306, 560)), ((-298, -404), (298, -396)), ((-298, 396), (298, 404))): g.block((cx + a[0], a[1], -260), (cx + b[0], b[1], Z[8] + 420), CLIP)
    for k in range(8):
        d = 1 if k % 2 == 0 else -1; P = lambda u, v, w: (cx + u, d * v, Z[k] + w); H = RISE[k]
        def block(group, u, v, w, color, i=0, half=(46, 45), park=None, speed=620, rise=0):
            at, home = P(u, v, w + rise), park and P(*park) or P(PARK * (1 if (u > 0 or u == 0 and i % 2) else -1), v, w); n = f"bl_{side}_{len([b for b in BLOCKS if b['side'] == side])}"; x, y, z = home; a, b = half; lo, hi = (x - a, y - b, z - 20), (x + a, y + b, z)
            look = [g.cube(lo, hi, MARBLE), g.cubes([((x - a - 2, y - b - 2, z - 24), (x + a + 2, y + b + 2, z - 17)), ((x - a - 1.5, y - b - 1.5, z - 6), (x + a + 1.5, y + b + 1.5, z - 2))], LIT[color]), g.cubes([((x - a + 8, y - b + 8, z - .4), (x + a - 8, y + b - 8, z + .6))], MAT[color])]
            g.train(n, look, home, [home, at], speed=speed); BLOCKS.append(dict(n=n, side=side, k=k, group=group, i=i, x=x, y=y, z=z, to=list(at), hx=a, hy=b, speed=speed))
        def thing(kind, key, u, v, w=0, color="yellow", i=0):
            x, y, z = P(u, v, w); n = len(THINGS); THINGS.append(dict(id=n, side=side, k=k, kind=kind, key=key, i=i, x=x, y=y, z=z)); st = lambda o, make: g.brush(f"th_{n}_{o}", own(make), on=o == "off", solid=False, at=(x, y, z))
            if kind == "plate":
                g.b.link(g.cubes([((x - 43, y - 43, z - .4), (x + 43, y + 43, z + 1.6))], GOLD)); [st(o, lambda: g.b.link(g.cubes([((x - 36, y - 36, z + 1), (x + 36, y + 36, z + t))], m[color]))) for o, t, m in (("off", 6, MAT), ("on", 2.6, LIT))]; return
            h.lathe(g, (x, y, z), [(12, 34), (13, 34), (13, 30), (8, 27), (7, 8), (14, 3), (14, 0)], [GOLD, GOLD, GOLD, MARBLE, MARBLE, GOLD, GOLD], 16); g.block((x - 9, y - 9, z), (x + 9, y + 9, z + 34), CLIP)
            if kind == "lever":
                [st(o, lambda: (art.loft(g, (x - 1, y, z + 32), [[(x + t * q + 2 * math.cos(a), y + 2 * math.sin(a), z + 33 + 20 * q) for a in [math.pi / 3 * j for j in range(6)]] for q in (.01, 1)], (x + t, y, z + 54), [GOLD] * 3), h.lathe(g, (x + t, y, z + 50), [(.1, 10), (4.5, 7), (4.5, 3), (.1, 0)], (LIT if o == "on" else MAT)[color], 10))) for o, t in (("off", -12), ("on", 12))]
            else: [st(o, lambda: h.lathe(g, (x, y, z + 34), [(.1, t), (7, t - .6), (9, t - 2.4), (9, 0)], m[color], 18)) for o, t, m in (("off", 8, MAT), ("on", 4.5, LIT))]
        def ball(u, v, w, solo=False): x, y, z = P(u, v, w); n = len(BALLS); BALLS.append(dict(id=n, side=side, k=k, x=x, y=y, z=z, solo=solo)); h.torus(g, (x, y, z + 1), 13, 2, (0, 0, 1), GOLD, 20, 6); g.brush(f"ball_{n}", own(lambda: (h.lathe(g, (0, 0, 0), [(max(.1, 14 * math.sin(math.pi * i / 10)), 14 * math.cos(math.pi * i / 10)) for i in range(11)], [LIT["violet"]] + [MAT["violet"]] * 8 + [LIT["violet"]], 18), h.torus(g, (0, 0, 0), 14.2, 1.3, (0, 0, 1), GOLD, 28, 6), h.torus(g, (0, 0, 0), 14.2, 1.3, (1, 0, 0), GOLD, 28, 6))), solid=False, at=(0, 0, 0))
        def rock(u, v, w, a=45, b=45): x, y, z = P(u, v, w); solid((x - a, y - b, z - 16), (x + a, y + b, z), MARBLE); tip(x, y, z - 25.5, min(a, b) * .8, 70)
        def lift(group):       # up to a bridge. The wall under the bridge keeps everybody out of the gap between lift and bridge
            x = -60; block(group, x, -165, 0, "violet", park=(x, -165, 0), half=(70, 70), speed=130, rise=H); solid(P(x - 70, -90, H - 16), P(x + 70, EDGE - 5, H)); solid(P(x - 70, -90, -20), P(x + 70, -78, H - 25.5), MARBLE)
        steps = lambda group, color, n=3: [block(group, -40 if i % 2 else 40, -EDGE + 480 * (i + .5) / n if n == 4 else (-150, 0, 150)[i], H * (i + 1) / (n + 1), color, i) for i in range(n)]
        if k == 0: [block(q, u, v, H * (i + 1) / 4, c, i) for i, (q, u, v, c) in enumerate((("left", -50, -150, "red"), ("right", 50, 0, "blue"), ("left", -50, 150, "red")))]; thing("button", "left", -140, -300, color="red"); thing("button", "right", 140, -300, color="blue")
        if k == 1: [block("lever", 0, (-165, -55, 55, 165)[i], 32 * (i + 1), "yellow", i, half=(46, 40)) for i in range(4)]; [thing("lever", "lever", u, -310, i=i) for i, u in enumerate((-150, -50, 50, 150))]
        if k == 2: lift("ball"); rock(150, -110, 34); ball(150, -110, 34); thing("plate", "ball", -130, -330, color="violet")
        if k == 3: steps("plate", "green"); thing("plate", "plate", 140, -320, color="green"); thing("plate", "plate2", -140, 320, H, "green"); ball(-140, -350, 0, True)
        if k == 4: rock(-150, 0, 60, 60, 60); block("chain", -150, -130, 30, "red"); thing("button", "chain", 140, -300, color="red"); thing("button", "chain2", -178, 26, 60, "blue"); block("chain2", -45, 60, 97, "blue", half=(40, 40)); block("chain2", 50, 150, 130, "blue", half=(45, 45))
        if k == 5:
            [block("code", (-40, 40, -40)[i], (-150, 0, 150)[i], H * (i + 1) / 4, "yellow", i) for i in range(3)]; [thing("code", "code", u, -310, color=COL[i], i=i) for i, u in enumerate((-150, -50, 50, 150))]; rock(130, -100, 34, 70, 55); x, y, z = P(156, -135, 34); g.block((x - 44, y - 3, z), (x + 44, y + 3, z + 74), MARBLE); g.b.link(g.cubes([((x - 47, y - 5, z + 74), (x + 47, y + 5, z + 80))], GOLD)); f = y + d * 3
            for i in range(6):
                for c in range(4): px, pz = x + d * (28 - 28 * (i % 3)), z + 56 - 30 * (i // 3); g.brush(f"code_{side}_{i}_{c}", [g.cubes([((px - 9, min(f, f + d * 2), pz - 9), (px + 9, max(f, f + d * 2), pz + 9))], LIT[COL[c]])], on=False, solid=False)
                g.text(str(i + 1), (px, f + d * .6, pz - 15), 90 if d > 0 else 270, .13, "90 60 20 255", "", 64)
        if k == 6: lift("relayLift"); rock(150, 70, 70); ball(150, 70, 70); [block("relay", 150, v, w, "red", half=(45, 42)) for v, w in ((-170, 24), (-60, 48))]; thing("button", "relay", 60, -330, color="red"); thing("plate", "relay", -130, -330, color="violet")
        if k == 7:
            rock(0, 0, 88, 60, 50); [block("lock", u, v, w, "green", i, half=(46, 42)) for i, (u, v, w) in enumerate(((-40, -175, 30), (40, -95, 60)))]; [block("lock2", u, v, w, "red", i, half=(46, 40)) for i, (u, v, w) in enumerate(((-40, 100, 118), (40, 180, 148)))]
            thing("plate", "lock", 140, -320, color="green"); ball(-140, -350, 0, True); thing("button", "lock2", 40, 28, 88, "red"); thing("lever", "lock", 140, 310, H, "green")
    for e in (-1, 1): h.column(g, cx + e * 330, 470, -200, Z[8] + 420, 26); h.torus(g, (cx + e * 330, 470, Z[8] + 270), 44, 5, (0, 0, 1), SHINE, 32, 8)
    art.island(g, art.ring(cx - 360, 380, cx + 360, 540, 28, 4 + side, .04, cut=1.3), -200, 520, 11 + side, IVORY, rock=IVORY)
    [h.cloud(g, cx + e * R.uniform(860, 960), R.uniform(-200, 300), z, R.uniform(180, 280), R, balls=5) for z in range(-160, Z[8], 330) for e in ((-1) if side == 0 else 1,)]
    g.brush(f"goal_{side}", own(lambda: (h.torus(g, (0, 0, 190), 70, 7, (0, 0, 1), SHINE, 48, 10), h.torus(g, (0, 0, 220), 40, 5, (0, 0, 1), SHINE, 40, 8), h.lathe(g, (0, 0, 236), [(.1, 74), (18, 44), (18, 34), (.1, 0)], LIT["yellow"], 6))), solid=False, at=(0, 0, 0))
T = h.terrace(g, -620, R); LINES = h.board(g, 760, R)
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((-560 if k % 2 else 560, 0, 300 if k < 2 else 1000), 280, 1000, "255 250 235", f"live_{k}", True)
h.finale(g)
for n, f, far, v, p in (("press", "ui/menu_accept", 900, .7, .8), ("take", "ui/menu_accept", 700, .5, 1.3), ("put", "ui/menu_accept", 700, .6, .6), ("plate", "ui/menu_accept", 900, .6, .5), ("tick", "ui/counter_beep", 500, .5, 1.3), ("move", "ui/counter_beep_done", 1300, .4, .8), ("leave", "ui/armsrace_kill_01", 1300, .4, .6), ("solved", "ui/armsrace_level_up_e", 900, .6, 1.2), ("floor", "ui/counter_beep_done", 700, .7, 1.4), ("wrong", "ui/armsrace_kill_01", 900, .7, .6), ("fall", "ui/armsrace_kill_01", 700, .5, .5)): g.sound(n, f, far, v, p)
extra = f'<Panel id="run" class="Run Off" hittest="false">{ui.T("red", "Red")}{ui.T("clock", "Clock")}{ui.T("blue", "Blue")}</Panel><Panel id="stay" class="Stay Off" hittest="false">{ui.T("staytext", "StayText")}</Panel><Panel id="act" class="Act Off" hittest="false">{ui.T("acttext", "ActText")}</Panel>'
css = """.Run { horizontal-align: center; margin-top: 96px; padding: 8px 20px; flow-children: right; BOX }
.Run.Off { visibility: collapse; }
.Red { width: 120px; font-size: 38px; font-weight: bold; color: #ff6a7c; }
.Clock { width: 130px; font-size: 32px; font-weight: bold; text-align: center; vertical-align: center; }
.Blue { width: 120px; font-size: 38px; font-weight: bold; color: #6fa8ff; text-align: right; }
.Stay { horizontal-align: center; margin-top: 176px; padding: 4px 18px; BOX }
.Stay.Off { visibility: collapse; }
.Stay.Late { background-color: #a8202edd; }
.StayText { font-size: 44px; font-weight: bold; color: #ffd86a; }
.Act { horizontal-align: center; margin-top: 620px; padding: 6px 18px; BOX }
.Act.Off { visibility: collapse; }
.ActText { font-size: 24px; font-weight: bold; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("up", "ONE FLOOR UP"), ("open", "OPEN ALL"), ("end", "END IN 3 S")); g.hud("tower", ui.layout("tower", "PUZZLE TOWER", 5, 4, 4, extra, TESTS, room=True), ui.style(css))
g.b.probe((-1100, -1160, -60), (1100, 560, 760), 110); g.b.probe((-1100, -420, 760), (1100, 420, 1800), 130); g.b.cubemap((0, -200, 700), (-1950, -1250, -400), (1950, 900, 2200), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv:
        lit("dark", (30, 38, 56), line=1); glow("white"); art.materials(); h.materials()
        for c, q in RGB.items(): lit("tw_" + c, tuple(int(v * .72) for v in q), line=1, rough=.2); glow("tw_lit_" + c, tuple(v / 255 for v in q))
    g.finish(dict(floors=FLOORS, blocks=BLOCKS, things=THINGS, balls=BALLS, solid=SOLID, lamps=6, low=-300, watch=T["watch"], room=T["room"], desks=T["desks"], lines=LINES), T["spawn_t"], T["spawn_ct"], moon=h.SUN, sun=(52, 128))

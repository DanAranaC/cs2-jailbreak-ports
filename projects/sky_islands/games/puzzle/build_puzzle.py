"""Crystal workshop, own test map: two workshops beside each other, mirrored, of 600 x 600 each. In the south crates and frames, in the middle five tables, in the north cutters, altar and furnaces. Look: heaven.py.
    python build_puzzle.py [--script]      then build.sh puzzle"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, P2
g = Game("puzzle"); R = random.Random(44); CLIP = "materials/tools/toolsplayerclip.vmat"; HAZE = M("la_haze")
GEMS = [(205, 24, 48), (28, 92, 225), (20, 165, 82), (235, 160, 20)]; GEM = [M(f"pz_gem{c}") for c in range(4)]; EDGE = [M(f"pz_edge{c}") for c in range(4)]; COAL, TEAM = M("pz_coal"), [M("pz_red"), M("pz_blue")]
MID, WIDE, DEEP = 40, 600, 300; X, Y = MID + WIDE + 20, DEEP + 20; TOP = 40
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k
def gold(lo, hi): g.b.link(g.cubes([(lo, hi)], GOLD))
# ---------------------------------------------------------------- floor, walls around it
g.block((-X, -Y, -40), (X, Y, 0), PAVE); gold((-X - 6, -Y - 6, -54), (X + 6, Y + 6, -40.4))
def wall(lo, hi, high=30):
    g.block((*lo, 0), (*hi, high), MARBLE); gold((lo[0] - 2, lo[1] - 2, high), (hi[0] + 2, hi[1] + 2, high + 6)); g.block((*lo, high + 6), (*hi, 500), CLIP)
wall((-X, -Y), (X, -Y + 14)); wall((-X, Y - 14), (X, Y)); wall((-X, -Y + 14), (-X + 14, Y - 14)); wall((X - 14, -Y + 14), (X, Y - 14)); wall((-MID + 14, -Y + 14), (MID - 14, Y - 14), 44)
for s in (0, 1): sx = 2 * s - 1; h.disc(g, (sx * (MID + WIDE / 2), 140), 62, -.6, .8, PLAZA, GOLD, 36, True, physics="none"); a, b = sorted((sx * (MID - 8), sx * (MID - 3))); g.b.link(g.cubes([((a, -Y + 20, .2), (b, Y - 20, 1))], TEAM[s]))
for y in (-200, 0, 200): h.column(g, 0, y, 50, 96, 11); h.torus(g, (0, y, 172), 24, 3, (0, 0, 1), SHINE, 28, 8)
art.island(g, art.ring(-X - 30, -Y - 30, X + 30, Y + 30, 40, 4, .03, cut=1.3), -54.5, 760, 21, IVORY, rock=IVORY)
for s in (-1, 1): [h.cloud(g, s * (X + 40), y, -100, 200, R, balls=5) for y in (-260, 0, 260)]
# ---------------------------------------------------------------- places to work. u = away from the middle wall, v = north
STATIONS, GATES, STARTS = [], [], []; SX = lambda s, u: (2 * s - 1) * (MID + u)
def counter(x, y, w=33, d=30): g.block((x - w, y - d, 6), (x + w, y + d, TOP - 6), MARBLE); gold((x - w + 4, y - d + 4, 0), (x + w - 4, y + d - 4, 6)); g.b.link(g.cube((x - w - 2, y - d - 2, TOP - 6), (x + w + 2, y + d + 2, TOP), GOLD)); g.block((x - w, y - d, TOP), (x + w, y + d, 400), CLIP)
def gem(x, y, z, r, c, w):        # raw = a rough block, cut = a pointed crystal, melted = a ball
    if w == 0: Q = random.Random(int(x * 7 + y + c)); art.loft(g, (x, y, z - r * .8), [[(x + q * r * Q.uniform(.86, 1.05) * math.cos(math.pi / 2 * j + .78 + t), y + q * r * Q.uniform(.86, 1.05) * math.sin(math.pi / 2 * j + .78 + t), z + zz * r) for j in range(4)] for q, zz, t in ((.95, -.8, 0), (1.15, -.1, .1), (.9, .75, .2))], (x, y, z + r * .8), [GEM[c], EDGE[c], GEM[c], GEM[c]])
    if w == 1: h.lathe(g, (x, y, z), [(.1, r * 1.5), (r * .62, r * .62), (r * .95, r * .2), (r * .95, -r * .1), (.1, -r * 1.1)], [EDGE[c], GEM[c], EDGE[c], GEM[c]], 6)
    if w == 2: h.lathe(g, (x, y, z), [(max(.1, r * math.sin(math.pi * i / 8)), r * math.cos(math.pi * i / 8)) for i in range(9)], [EDGE[c]] + [GEM[c]] * 7, 14)
def text(name, x, y, z, px=.3): g.text("", (x, y, z), 270, px, "255 255 255 255", name, 64)
for s in (0, 1):
    f = 2 * s - 1
    def place(kind, u, v, **more): x = SX(s, u); STATIONS.append(dict(side=s, kind=kind, x=x, y=v, **more)); return x, v, len(STATIONS) - 1
    for k, u in enumerate((90, 195, 405, 510)):
        x, y, n = place("crate", u, -268, slot=k); counter(x, y); h.lathe(g, (x, y, TOP), [(26, 12), (28, 12), (22, 2), (14, 0)], [GOLD, MARBLE, GOLD], 20)
        for c in range(4): g.brush(f"bowl_{n}_{c}", own(lambda: [gem(x + a, y + b, TOP + z, r, c, 0) for a, b, z, r in ((-10, -8, 14, 8), (9, -10, 14, 7.5), (0, 9, 14, 8), (0, -2, 24, 8), (13, 8, 13, 6), (-13, 7, 13, 6))]), on=c == k, solid=False, at=(x, y, TOP))
    x, y, n = place("frames", 300, -268); counter(x, y); [h.torus(g, (x + 3 * (i % 2), y - 2 * (i % 3), TOP + 3 + 6 * i), 19, 2.6, (0, 0, 1), GOLD, 28, 8) for i in range(4)]
    for i, u in enumerate((164, 232, 300, 368, 436)): x, y, n = place("table", u, 0); counter(x, y, 32)
    x, y, n = place("table", 48, 268); counter(x, y)
    for u in (132, 212):
        x, y, n = place("cut", u, 268); counter(x, y); h.disc(g, (x, y), 24, TOP, TOP + 4, MARBLE, GOLD, 24, physics="none"); text(f"work_{n}", x, y, 92)
        for e in (-1, 1): h.lathe(g, (x + e * 27, y, TOP), [(.1, 44), (4, 38), (2.4, 34), (2.4, 6), (6, 0)], GOLD, 10)
        g.b.link(g.cubes([((x - 27, y - 1.5, TOP + 32), (x + 27, y + 1.5, TOP + 36))], GOLD)); h.torus(g, (x, y, TOP + 34), 9, 1.4, (0, 1, 0), SHINE, 20, 6)
    x, y, n = place("altar", 300, 268); counter(x, y, 36); h.disc(g, (x, y), 28, TOP, TOP + 7, PLAZA, GOLD, 32, True, physics="none"); h.torus(g, (x, y + 24, 118), 34, 4, (0, 1, 0), SHINE, 40, 10); [h.column(g, x + e * 44, y + 26, 0, 118, 8) for e in (-1, 1)]
    for u in (388, 468):
        x, y, n = place("fire", u, 268); counter(x, y); h.lathe(g, (x, y, TOP), [(24, 16), (27, 16), (24, 5), (15, 3), (18, 0)], [GOLD, GOLD, MARBLE, GOLD], 20); text(f"work_{n}", x, y, 104)
        g.brush(f"flame_{n}", own(lambda: [h.lathe(g, (x + 13 * math.cos(a), y + 13 * math.sin(a), TOP + 8), [(.1, 24 + 5 * (i % 2)), (4, 12), (5.5, 5), (.1, 0)], M("pz_fire"), 8) for i, a in enumerate(math.pi / 3 * j for j in range(6))]), on=False, solid=False, at=(x, y, TOP))
    x, y, n = place("trash", 552, 268); g.block((x - 26, y - 28, 0), (x + 30, y + 30, 400), CLIP); h.lathe(g, (x, y, 0), [(17, 36), (22, 44), (25, 44), (21, 30), (18, 8), (22, 0)], [M("dark"), GOLD, MARBLE, MARBLE, GOLD], 20)
    for w, u in enumerate((65, 535)): x = SX(s, u); GATES.append(dict(n=f"gate_{s}_{w}", x=x, y=0, hx=65, hy=8, way=w)); g.brush(f"gate_{s}_{w}", [g.cube((x - 64, -4, 1), (x + 64, 4, 300), CLIP), g.cubes([((x - 62 + 20 * i, -3, 0), (x - 56 + 20 * i, 3, 84)) for i in range(7)] + [((x - 65, -4, 84), (x + 65, 4, 92)), ((x - 65, -4, 30), (x + 65, 4, 34))], SHINE)], on=False)
    STARTS.append([(SX(s, u), 120, 4) for u in (240, 360, 180, 420)])
T = h.terrace(g, -560, R); LINES = h.board(g, 520, R)
# ---------------------------------------------------------------- what is carried around: every shape in every color, the script moves them
LIMIT = 8; POOL = 2 * LIMIT; SHAPES = {}
def pool(kind, n, make): SHAPES[kind] = n; [g.brush(f"{kind}_{i}", own(make), on=False, solid=False, at=(0, 0, 0)) for i in range(n)]
for c in range(4): pool(f"raw{c}", POOL, lambda: gem(0, 0, 0, 7.5, c, 0)); pool(f"cut{c}", POOL, lambda: gem(0, 0, 0, 7.5, c, 1)); pool(f"orb{c}", POOL, lambda: gem(0, 0, 0, 7.5, c, 2))
def frame(): h.torus(g, (0, 0, 0), 21, 2.2, (0, 0, 1), GOLD, 28, 8); h.disc(g, (0, 0), 20, -3, -1.4, MARBLE, GOLD, 24, physics="none"); [h.lathe(g, (21 * math.cos(a), 21 * math.sin(a), 0), [(.1, 7), (2.4, 3), (.1, -2)], GOLD, 6) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
pool("frame", 8, frame); pool("coal", 8, lambda: h.lathe(g, (0, 0, 0), [(.1, 7), (6, 4), (8, -1), (5, -6), (.1, -7)], COAL, 7))
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((-340 if k % 2 else 340, -120 if k < 2 else 120, 300), 280, 900, "255 250 235", f"live_{k}", True)
h.finale(g)
for n, f, far, v, p in (("take", "ui/menu_accept", 700, .5, 1.3), ("put", "ui/menu_accept", 700, .5, .8), ("set", "ui/counter_beep_done", 900, .5, 1.6), ("cut", "ui/armsrace_kill_01", 900, .35, 1.7), ("ready", "ui/counter_beep_done", 1500, .6, 1.2), ("wrong", "ui/armsrace_kill_01", 1500, .7, .6), ("trash", "ui/armsrace_kill_01", 700, .4, .5), ("deliver", "ui/armsrace_level_up_e", 2500, .6, 1.3), ("order", "ui/counter_beep", 1200, .5, 1.4), ("gate", "ui/armsrace_kill_01", 3000, .6, .5)): g.sound(n, f, far, v, p)
order = lambda i: f'<Panel id="o{i}" class="Order Off"><Panel class="Parts">' + "".join(f'<Panel class="Slot"><Panel id="o{i}p{k}" class="Part Off" /></Panel>' for k in range(4)) + f'</Panel>{ui.T(f"s{i}", "Secs")}</Panel>'
extra = f'<Panel id="run" class="Run Off" hittest="false">{ui.T("red", "Red")}{ui.T("clock", "Clock")}{ui.T("blue", "Blue")}</Panel><Panel id="orders" class="Orders Off" hittest="false"><Label class="OrdersHead" text="ORDERS" />{"".join(order(i) for i in range(4))}</Panel><Panel id="act" class="Act Off" hittest="false">{ui.T("acttext", "ActText")}</Panel>'
css = """.Run { horizontal-align: center; margin-top: 96px; padding: 8px 20px; flow-children: right; BOX opacity: 1; }
.Run.Off { opacity: 0; }
.Red { width: 120px; font-size: 38px; font-weight: bold; color: #ff6a7c; }
.Clock { width: 130px; font-size: 32px; font-weight: bold; text-align: center; vertical-align: center; }
.Blue { width: 120px; font-size: 38px; font-weight: bold; color: #6fa8ff; text-align: right; }
.Orders { margin-left: 24px; margin-top: 330px; flow-children: down; }
.Orders.Off { visibility: collapse; }
.OrdersHead { font-size: 22px; font-weight: bold; color: #ffd86a; margin-left: 6px; }
.Order { flow-children: right; margin-top: 8px; padding: 8px 10px; BOX }
.Order.Off { visibility: collapse; }
.Order.Late { background-color: #8c1c2cdd; }
.Parts { flow-children: right; width: 208px; }
.Slot { width: 52px; height: 52px; }
.Part { width: 34px; height: 34px; horizontal-align: center; vertical-align: center; border: 2px solid #ffffffcc; }
.Part.Off { visibility: collapse; }
.Part.w1 { width: 29px; height: 29px; transform: rotateZ( 45deg ); }
.Part.w2 { border-radius: 50%; }
""" + "".join(f".Part.c{c} {{ background-color: #{r:02x}{gg:02x}{b:02x}; }}\n" for c, (r, gg, b) in enumerate(((240, 50, 74), (62, 130, 255), (40, 205, 110), (255, 196, 50)))) + """.Secs { width: 52px; font-size: 26px; font-weight: bold; text-align: right; vertical-align: center; }
.Act { horizontal-align: center; margin-top: 620px; padding: 6px 18px; BOX }
.Act.Off { visibility: collapse; }
.ActText { font-size: 24px; font-weight: bold; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("order", "GIVE ME ORDER 1"), ("fire", "FILL FURNACES"), ("gates", "MOVE GATES"), ("end", "END IN 5 S")); g.hud("puzzle", ui.layout("puzzle", "CRYSTAL WORKSHOP", 4, 4, 4, extra, TESTS, room=True), ui.style(css))
g.b.probe((-840, -1100, -40), (840, 560, 520), 64); g.b.cubemap((0, -200, 300), (-1950, -1250, -400), (1950, 800, 1100), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv:
        for c, q in enumerate(GEMS): lit(f"pz_gem{c}", q, line=1, rough=.12); lit(f"pz_edge{c}", tuple(min(255, int(v * .6 + 100)) for v in q), line=1, rough=.12)
        lit("dark", (30, 38, 56), line=1); lit("pz_coal", (24, 22, 24), line=1); lit("pz_red", (205, 40, 60), line=1); lit("pz_blue", (40, 100, 220), line=1); glow("pz_fire", (1, .55, .12)); glow("la_haze", alpha=.22); art.materials(); h.materials()
    g.finish(dict(x=X, y=Y, stations=STATIONS, gates=GATES, starts=STARTS, shapes=SHAPES, pool=LIMIT, low=-200, watch=T["watch"], room=T["room"], desks=T["desks"], lines=LINES), T["spawn_t"], T["spawn_ct"], moon=h.SUN, sun=(52, 128))

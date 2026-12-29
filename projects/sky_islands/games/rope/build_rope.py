"""Jump rope, own test map: a bridge of 16 slabs over the open sky, along x. One giant rope turns around it, held by two towers. In the south the terrace with waiting room, podium and desk, in the north the board.
The script moves rope, hubs and slabs, here are only the shapes. Look: heaven.py.
    python build_rope.py [--script]      then build.sh rope"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, SOFT, P2
g = Game("rope"); R = random.Random(12); CLIP = "materials/tools/toolsplayerclip.vmat"; WHITE, DARK = M("white"), M("dark")
LONG, SLAB, WIDE = 480, 60, 72; N = 2 * LONG // SLAB; SLABS = [-LONG + SLAB * (i + .5) for i in range(N)]
RADIUS, THICK = 130, 4; AXIS = RADIUS + THICK + 1; HIGH = 56; END = 640        # the rope passes 1 over the floor. HIGH = so much it goes up for the trick "duck"
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k       # shapes for a moving thing instead of the world
def gold(lo, hi): g.b.link(g.cubes([(lo, hi)], GOLD))
# ---------------------------------------------------------------- the rope: straight over the bridge, at both ends it bends to the hub. Its lowest place is turn 0
def radius(x): t = max(0, min(1, (END - 14 - abs(x)) / (END - 14 - LONG - 24))); return RADIUS * math.sin(math.pi / 2 * t) ** .8 if t < 1 else RADIUS
XS = [-(END - 14) + 9 * i for i in range(15)] + [-LONG - 20 + (2 * LONG + 40) * i / 8 for i in range(9)] + [END - 14 - 9 * i for i in range(14, -1, -1)]
def tube(r, mat, xs, n=12):
    loops = []
    for i, x in enumerate(xs):
        a, b = xs[max(0, i - 1)], xs[min(len(xs) - 1, i + 1)]; dx, dz = b - a, -(radius(b) - radius(a)); l = math.hypot(dx, dz); ux, uz = -dz / l, dx / l; z = -radius(x)        # u = across the rope, in the plane x z
        loops.append([(x + ux * r * math.sin(2 * math.pi * j / n), r * math.cos(2 * math.pi * j / n), z + uz * r * math.sin(2 * math.pi * j / n)) for j in range(n)])
    return art.loft(g, (xs[0], 0, -radius(xs[0])), loops, (xs[-1], 0, -radius(xs[-1])), [mat] * (len(xs) + 1))
def beads():
    for i in range(17): x = -LONG + 2 * LONG * i / 16; art.loft(g, (x - 9, 0, -RADIUS), [[(x + dx, q * math.cos(2 * math.pi * j / 14), -RADIUS + q * math.sin(2 * math.pi * j / 14)) for j in range(14)] for dx, q in ((-9, 4.4), (-6, 6), (6, 6), (9, 4.4))], (x + 9, 0, -RADIUS), [GOLD] * 5)
for k in range(2): g.brush(f"rope_{k}", own(lambda: (tube(THICK, WHITE, XS), beads())), solid=False, on=k == 0, at=(0, 0, 0))
def hubs():
    for s in (-1, 1):
        for x0, x1, r, m in ((END - 26, END - 14, 15, GOLD), (END - 14, END - 4, 34, MARBLE), (END - 4, END, 40, GOLD)):
            lo, hi = sorted((s * x0, s * x1)); c = [[(x, r * math.cos(2 * math.pi * j / 32), r * math.sin(2 * math.pi * j / 32)) for j in range(32)] for x in (lo, hi)]; art.loft(g, (lo, 0, 0), c, (hi, 0, 0), [m] * 3)
        h.torus(g, (s * (END - 13), 0, 0), 27, 2.6, (1, 0, 0), SHINE, 32, 6)
g.brush("hubs", own(hubs), solid=False, at=(0, 0, 0))
# ---------------------------------------------------------------- the bridge
for i, x in enumerate(SLABS):
    g.brush(f"slab_{i}", [g.cube((x - SLAB / 2 + .5, -WIDE, -26), (x + SLAB / 2 - .5, WIDE, 0), PAVE), g.cubes([((x - SLAB / 2 + .5, s * WIDE - 3, -28), (x + SLAB / 2 - .5, s * WIDE + 3, -4)) for s in (-1, 1)] + [((x - 20, -WIDE + 8, -34), (x + 20, WIDE - 8, -26.2))], GOLD)], at=(x, 0, 0))
    g.brush(f"glow_{i}", [g.cubes([((x - 25, s * 58 - 5, -.5), (x + 25, s * 58 + 5, .8)) for s in (-1, 1)] + [((x - 25, -52, -.5), (x - 21, 52, .6)), ((x + 21, -52, -.5), (x + 25, 52, .6))], WHITE)], solid=False, at=(x, 0, 0))
# two towers hold the rope
for s in (-1, 1):
    x0, x1 = sorted((s * (END + 1), s * (END + 91))); g.block((x0, -52, -260), (x1, 52, 330), MARBLE); gold((x0 - 6, -58, 330), (x1 + 6, 58, 344)); gold((x0 - 6, -58, -40), (x1 + 6, 58, -28))
    a, b = sorted((s * (END - 2), s * (END + 1))); [gold((a, y - 4, 40), (b, y + 4, 300)) for y in (-46, 46)]; g.block((x0, -52, 344), (x1, 52, 900), CLIP)
    g.model("prism", (s * (END + 46), 0, 344), 90, .95, solid=False); g.turning(f"crown_{s + 1}", "prism_a", (s * (END + 46), 0, 344 + 143), "z", 14, size=.95, back=s > 0)
    art.island(g, [P2(150, 360 / 20 * k + 3, (s * (END + 46), 0)) for k in range(20)], -240, 560, 30 + s, IVORY, rock=IVORY)
    for y in (-110, 110): h.cloud(g, s * (END + 60), y, -262, 190, R, balls=5)
T = h.terrace(g, -400, R); LINES = h.board(g, 470, R, 13, -60)
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((-390 + 260 * k, 0, 330), 280, 900, "255 250 235", f"live_{k}", True)
h.finale(g)
for n, f, far, v, p in (("whip", "weapons/knife/knife_slash1", 2600, .9, .6), ("trick", "ui/counter_beep_done", 5000, .7, 1.5), ("crack", "ui/counter_beep", 3000, .7, .5), ("fall", "ui/armsrace_kill_01", 3000, .5, .45), ("call", "ui/armsrace_level_up_e", 5000, .4, 1.3), ("check", "ui/counter_beep_done", 5000, .6, .8)): g.sound(n, f, far, v, p)
extra, css = ui.survive("PER MINUTE"); extra += f'<Panel id="call" class="Call Off" hittest="false">{ui.T("calltext", "CallText")}</Panel>'
css += """.Call { horizontal-align: center; margin-top: 190px; width: 420px; height: 84px; border-radius: 12px; border: 4px solid white; background-color: #2a3150; }
.Call.Off { visibility: collapse; }
.Call.RED { background-color: #d42a3a; }
.Call.BLUE { background-color: #2a6fe0; }
.Call.GREEN { background-color: #1f9d46; }
.Call.GOLD { background-color: #c9961a; }
.CallText { horizontal-align: center; vertical-align: center; font-size: 46px; font-weight: bold; text-shadow: 0px 0px 8px 3.0 #000000; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("back", "ONLY BACK"), ("stop", "ONLY STOP"), ("double", "ONLY TWO ROPES"), ("high", "ONLY DUCK"), ("fall", "SLAB FALLS")); g.hud("rope", ui.layout("rope", "JUMP ROPE", 6, 8, 4, extra, TESTS, room=True), ui.style(css))
g.b.probe((-760, -920, -40), (760, 540, 560), 72); g.b.cubemap((0, -200, 300), (-960, -1060, -300), (960, 620, 1100), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); art.materials(); h.materials()
    g.finish(dict(long=LONG, slab=SLAB, wide=WIDE, slabs=SLABS, radius=RADIUS, thick=THICK, axis=AXIS, high=HIGH, edge=300, low=-200, watch=T["watch"], room=T["room"], desks=T["desks"], lines=LINES), T["spawn_t"], T["spawn_ct"], moon=h.SUN, sun=(52, 128))

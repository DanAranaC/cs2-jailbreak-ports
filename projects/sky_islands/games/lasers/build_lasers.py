"""Lasers, own test map: a square of glass, 10 x 10 cells, over the open sky. The terrace with waiting room, podium and desk is in the south, the board in the north. The script moves the beams, here are only the shapes. Look: heaven.py.
    python build_lasers.py [--script]      then build.sh lasers"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, P2
g = Game("lasers"); R = random.Random(21); CLIP = "materials/tools/toolsplayerclip.vmat"; WHITE, DARK, HAZE, FIRE = M("white"), M("dark"), M("la_haze"), M("la_fire")
A, N, BARS, GATES, ARMS, HANDS = 400, 10, 8, 4, 4, 3; S = 2 * A / N
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k
def gold(lo, hi): g.b.link(g.cubes([(lo, hi)], GOLD))
# ---------------------------------------------------------------- the square
g.block((-A, -A, -40), (A, A, -6), MARBLE)
g.b.link(g.cubes([((-A, -A, -6), (A, A, -3.5))], GOLD))        # seen between the cells
for i in range(N * N):
    x, y = -A + S * (i % N + .5), -A + S * (i // N + .5); g.brush(f"cell_{i}", [g.cube((x - S / 2 + 1, y - S / 2 + 1, -3.4), (x + S / 2 - 1, y + S / 2 - 1, 0), M("la_cell"))], color="70 90 140", at=(x, y, 0))
    g.brush(f"fire_{i}", [g.cubes([((x - S / 2 + 3, y - S / 2 + 3, .4), (x + S / 2 - 3, y + S / 2 - 3, 88))], FIRE)], on=False, solid=False, color="255 90 50", at=(x, y, 0))
for lo, hi in (((-A - 26, -A - 26), (A + 26, -A)), ((-A - 26, A), (A + 26, A + 26)), ((-A - 26, -A), (-A, A)), ((A, -A), (A + 26, A))): g.block((*lo, -44), (*hi, -.6), MARBLE); gold((lo[0] - 3, lo[1] - 3, -56), (hi[0] + 3, hi[1] + 3, -44.4))
g.brush("fence", [g.cube(lo, hi, CLIP) for lo, hi in (((-A - 26, -A - 26, 0), (A + 26, -A - 16, 500)), ((-A - 26, A + 16, 0), (A + 26, A + 26, 500)), ((-A - 26, -A - 16, 0), (-A - 16, A + 16, 500)), ((A + 16, -A - 16, 0), (A + 26, A + 16, 500)))])
art.island(g, art.ring(-A - 40, -A - 40, A + 40, A + 40, 32, 7, .03, cut=1.3), -56.5, 760, 11, IVORY, rock=IVORY)
# ---------------------------------------------------------------- the beams, made along x around 0 0 0
def rod(half, r, z, mat, n=8): return own(lambda: art.loft(g, (-half, 0, z), [[(x, r * math.cos(2 * math.pi * j / n), z + r * math.sin(2 * math.pi * j / n)) for j in range(n)] for x in (-half, half)], (half, 0, z), [mat] * 3))
def beam(half, zs): return [k for z in zs for k in rod(half, 1.7, z, WHITE) + rod(half, 5.5, z, HAZE, 10)]
NAMES = []
def light(name, meshes): NAMES.append(name); g.brush(name, meshes, on=False, solid=False, color="255 50 60", at=(0, 0, 0))
for i in range(BARS): light(f"bar_{i}", beam(A, (0,)))
for i in range(ARMS): light(f"arm_{i}", beam(A / 2, (0,)))
WALL = (12, 34, 56, 78)
for i in range(GATES):
    for k in range(N): light(f"gate_{i}_{k}", beam(S / 2, WALL))
for i in range(HANDS): light(f"hand_{i}", beam(A / 2, WALL))
# four crystals at the corners send the light
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * (A + 90), sy * (A + 90); h.column(g, x, y, -44, 190, 26); g.model("crystals", (x, y, 146), 45 * sx * sy, 1.5, solid=False); h.torus(g, (x, y, 252), 74, 5, (0, 0, 1), SHINE, 40, 8); g.block((x - 40, y - 40, -90), (x + 40, y + 40, -44), MARBLE); h.cloud(g, x, y, -110, 190, R, balls=5)
T = h.terrace(g, -590, R); LINES = h.board(g, 640, R, 40, 90)
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((-220 if k % 2 else 220, -220 if k < 2 else 220, 260), 280, 900, "255 250 235", f"live_{k}", True)
h.finale(g)
for n, f, far, v, p in (("wave", "ui/armsrace_level_up_e", 5000, .4, 1.2), ("warn", "ui/counter_beep", 5000, .6, .6), ("fire", "ui/counter_beep_done", 5000, .8, .5), ("eye", "ui/counter_beep_done", 5000, .8, .7), ("free", "ui/counter_beep_done", 5000, .5, 1.5)): g.sound(n, f, far, v, p)
extra, css = ui.survive("WAVE")
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("sweep", "SWEEPS"), ("gates", "GATES"), ("spin", "CROSS"), ("clock", "CLOCK"), ("cells", "BURNING FLOOR"), ("freeze", "DO NOT MOVE")); g.hud("lasers", ui.layout("lasers", "LASERS", 6, 8, 4, extra, TESTS, room=True), ui.style(css))
g.b.probe((-840, -1120, -40), (840, 740, 560), 80); g.b.cubemap((0, -200, 300), (-960, -1250, -300), (960, 800, 1100), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); glow("la_haze", alpha=.22); glow("la_fire", alpha=.34); glow("la_cell", (.8, .8, .8)); art.materials(); h.materials()
    g.finish(dict(half=A, cells=N, bars=BARS, gates=GATES, beams=NAMES, low=-200, watch=T["watch"], room=T["room"], desks=T["desks"], lines=LINES), T["spawn_t"], T["spawn_ct"], moon=h.SUN, sun=(52, 128))

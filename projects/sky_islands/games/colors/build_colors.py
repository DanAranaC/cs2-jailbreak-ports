"""Colors, own test map. The floor is a screen of 15 x 15 cells that the script colors, and that can drop away.
    python build_colors.py            map, script, materials, HUD, sounds (close the map in Hammer first)
    python build_colors.py --script   only the script, no build
Then build.sh"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
from colors_ui import COLORS, layout, style
N, S, PIT, RIM = 15, 60, -330, 60; H = N * S / 2                # cells in a row, size of a cell, bottom of the pit, clock lights around the floor
DARK, WALL, PATH, CELL, WHITE, FIELD, BLACK = (M(n) for n in ("dark", "wall", "path", "cell", "white", "field", "black"))
g = Game("colors"); at = lambda c, r: (-H + (c + .5) * S, -H + (r + .5) * S)

# ---------------------------------------------------------------- the floor: cell_0 is south west, then to the east, row by row to the north
def tile(cx, cy, w, d, top, deep, mat=CELL):
    """box whose top shows the picture of one cell exactly once"""
    f = box((cx - w / 2, cy - d / 2, top - deep), (cx + w / 2, cy + d / 2, top)); tx = lambda n: ((1, 0, 0, -(cx - w / 2)), (0, -1, 0, cy + d / 2), w, d) if n[2] else ((0, 1, 0, -(cy - d / 2)), (0, 0, -1, top), d, deep) if n[0] else ((1, 0, 0, -(cx - w / 2)), (0, 0, -1, top), w, deep)
    return g.b.mesh([(*q, tx(q[0])) for q in f], [mat], "convex_single")
for i in range(N * N):
    x, y = at(i % N, i // N); r, gg, bl = COLORS[i % N // 5 + 3 * (i // N // 5)][1]; g.brush(f"cell_{i}", [tile(x, y, S, S, 0, 16)], color=f"{r} {gg} {bl}", at=(x, y, -8))
# the pit. Whoever lands in it is brought out by the script
g.block((-H - 16, -H - 16, PIT - 16), (H + 16, H + 16, PIT), DARK)
for s in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((s * H, s * (H + 16)), (-H - 16, H + 16), (PIT, -16))])], DARK); g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((-H, H), (s * H, s * (H + 16)), (PIT, -16))])], DARK)
# the clock: 60 lights around the floor that go out one after the other, from the north clockwise. The rim is level with the floor
for i in range(RIM):
    k, j = divmod(i, 15); a = -H + (j + .5) * S; x, y, w, d = [(a, H + 8, S, 16), (H + 8, -a, 16, S), (-a, -H - 8, S, 16), (-H - 8, a, 16, S)][k]; g.brush(f"rim_{i}", [tile(x, y, w, d, 0, 16)], color="60 70 110", at=(x, y, -8))
for x in (-1, 1):
    for y in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted((s * H, s * (H + 16))) for s in (x, y)], (-16, 0))], DARK)
# ---------------------------------------------------------------- the island: a ring of 1600 x 1600
A, B = 800, H + 16
for lo, hi in (((-A, B), (A, A)), ((-A, -A), (A, -B)), ((-A, -B), (-B, B)), ((B, -B), (A, B))): g.block((*lo, -64), (*hi, 0), PATH)
for lo, hi in (((-A, A - 8), (A, A)), ((-A, -A), (A, -A + 8)), ((-A, -A + 8), (-A + 8, A - 8)), ((A - 8, -A + 8), (A, A - 8))): g.block((*lo, 0), (*hi, 40), WALL)
# ---------------------------------------------------------------- four towers with a sign each: something to turn to
SIGNS = dict(STAR=("...##...", "...##...", "########", ".######.", "..####..", ".######.", ".##..##.", "##....##"), HEART=(".##..##.", "########", "########", "########", ".######.", "..####..", "...##...", "........"),
             MOON=("..####..", ".###....", "###.....", "###.....", "###.....", "####...#", ".######.", "..####.."), BOLT=("...####.", "..####..", ".####...", "#######.", "...###..", "..###...", ".##.....", "#......."))
SIDES = [("STAR", 0, 1, "255 226 24"), ("HEART", 1, 0, "255 60 90"), ("MOON", 0, -1, "120 200 255"), ("BOLT", -1, 0, "190 90 255")]       # north, east, south, west
PADS = []; SIGN_AT = []       # SIGN_AT = the pivot of each sign: a brush without at= turns and moves around its own middle, not around 0 0 0
for k, (n, sx, sy, color) in enumerate(SIDES):
    D, px = 700, 26; face = {(0, 1): 270, (1, 0): 180, (0, -1): 90, (-1, 0): 0}[sx, sy]; right = (sy, -sx)        # right hand of a player in the middle who looks at the sign
    def slab(u0, u1, z0, z1, d0, d1): p = [(sx * d + right[0] * u, sy * d + right[1] * u) for u in (u0, u1) for d in (d0, d1)]; return (min(q[0] for q in p), min(q[1] for q in p), z0), (max(q[0] for q in p), max(q[1] for q in p), z1)
    g.block(*slab(-190, 190, 0, 420, D, D + 24), DARK)
    q = g.brush(f"sign_{k}", [g.cubes([slab((c - 4) * px + .5, (c - 3) * px - .5, 390 - (r + 1) * px + .5, 390 - r * px - .5, D - 6, D - .5) for r, row in enumerate(SIGNS[n]) for c, q in enumerate(row) if q == "#"], WHITE)], solid=False, color=color); SIGN_AT.append([round(float(v), 3) for v in vec(g.E[q]["a"]["origin"][1])])
    p = lambda z: (sx * (D - 2), sy * (D - 2), z)
    for j in range(3): g.text(("", "COLORS", "")[j], p(152 - 42 * j), face, .6, name=f"screen_{j}", size=64)        # three lines, the script wraps long words
    g.text("press E at the desk", p(26), face, .32, "190 200 230 255", name="screen_info", size=64)
    for j, (u, z, c) in enumerate(((-58, 338, "255 40 40"), (58, 338, "40 90 255"), (-58, 226, "255 220 30"), (58, 226, "40 220 70"))): lo, hi = slab(u - 52, u + 52, z - 52, z + 52, D - 8, D - .5); g.brush(f"pad_{k}_{j}", [g.cube(lo, hi, WHITE)], on=False, color=c); PADS.append([sx * (D - 8) + right[0] * u, sy * (D - 8) + right[1] * u, z, j])     # Simon
# ---------------------------------------------------------------- guard stand in the north west, with the desk
g.block((-790, 520, 0), (-520, 790, 96), WALL)
for i in range(6): g.block((-520, 640, 0), (-520 + 28 * (6 - i), 790, 16 * (i + 1)), WALL)
DESKS = [(-560, 560, 96), (560, -560, 0)]
for i, (x, y, z) in enumerate(DESKS): g.block((x - 16, y - 16, z), (x + 16, y + 16, z + 38), DARK); g.brush(f"desk_{i}", [g.cube((x - 20, y - 20, z + 38), (x + 20, y + 20, z + 46), WHITE)], color="80 255 130", at=(x, y, z + 42))
# parts that wait under the pit until an order needs them: blocks to climb, boxes to hide in (open on top, 48 wide inside), targets for the decoys
PARK = PIT - 200
for i in range(24): g.brush(f"block_{i}", [tile(0, 0, 58, 58, PARK + 20, 40)], on=False, at=(0, 0, PARK))
for i in range(24): z0, z1 = PARK - 23, PARK + 23; g.brush(f"box_{i}", [g.cube((-30, -30, z0), (-24, 30, z1), WHITE), g.cube((24, -30, z0), (30, 30, z1), WHITE), g.cube((-24, -30, z0), (24, -24, z1), WHITE), g.cube((-24, 24, z0), (24, 30, z1), WHITE)], on=False, at=(0, 0, PARK))
for i in range(3): g.brush(f"target_{i}", [tile(0, 0, 64, 64, PARK + 32, 64)], on=False, solid=False, at=(0, 0, PARK))
# a wall of light around the floor while a game runs
g.brush("field", [g.cubes([((-B, s * B - 1, 0), (B, s * B + 1, 90)) for s in (-1, 1)] + [((s * B - 1, -B + 2, 0), (s * B + 1, B - 2, 90)) for s in (-1, 1)], FIELD)], on=False, solid=False, color="120 170 255")
# ---------------------------------------------------------------- light, effects, sounds
for k, (x, y) in enumerate(((-300, -300), (300, -300), (300, 300), (-300, 300))): g.lamp((x, y, 210), 420, 700, "150 170 255", f"live_{k}", True)
for sx in (-1, 1):
    for sy in (-1, 1): g.lamp((sx * 640, sy * 640, 260), 260, 1100, "190 205 255")
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf")
for i in range(8): g.fx(f"spark_{i}", "particles/explosions_fx/bumpmine_detonate_sparks.vpcf")
g.sound("beep", "ui/counter_beep", volume=.8); g.sound("go", "ui/counter_beep_done", volume=1.0); g.sound("order", "ui/armsrace_kill_01", volume=.6); g.sound("good", "ui/xp_star_ticker_01", volume=.6); g.sound("bad", "ui/armsrace_level_down", 1200, .8); g.sound("drop", "physics/glass/glass_sheet_break1", volume=.8)
g.sound("win", "ui/armsrace_level_up_e", volume=.9); g.sound("party", "ui/chickens/photobooth_fx_confetti_01", volume=.7); g.sound("level", "ui/xp_milestone_01", volume=.7); g.sound("shuffle", "ui/armsrace_knife_reached_swish", volume=.8); [g.sound(f"tone{i}", "ui/counter_beep", volume=.9, pitch=q) for i, q in enumerate((.7, .9, 1.15, 1.45))]; g.sound("pop", "ui/armsrace_kill_02", volume=.5); g.sound("click", "ui/menu_accept", 500, .6)
g.hud("colors", layout(), style())
g.b.probe((-900, -900, PIT - 20), (900, 900, 700), 64); g.b.cubemap((0, 0, 120), (-900, -900, -20), (900, 900, 700), 1); g.b.cubemap((0, 0, PIT / 2), (-H, -H, PIT), (H, H, -20), 2)

def materials():
    import numpy as np; from PIL import Image
    lit("dark", (34, 37, 52)); lit("wall", (120, 128, 160)); lit("path", (78, 86, 118)); glow("white"); glow("black", (.02, .02, .03)); glow("field", (.8, .9, 1), alpha=.16)
    # one cell: bright in the middle, softer to the edge, thin dark frame
    y, x = (np.mgrid[:256, :256] + .5) / 128 - 1; m = np.maximum(abs(x), abs(y)); r = np.hypot(x, y); v = np.clip(1.02 - .22 * r ** 2, 0, 1); v = np.where(m > .955, .16, np.where(m > .915, .72 * v, v)); glow("cell", picture=Image.fromarray(np.clip(v[..., None] * 255, 0, 255).astype("u1").repeat(3, 2)))
if __name__ == "__main__":
    if "--script" not in sys.argv: materials()
    T = [(-280 + 80 * (i % 8), -560 - 80 * (i // 8), 4, 90) for i in range(16)]; CT = [(-740 + 60 * (i % 4), 560 + 60 * (i // 4), 100, 315) for i in range(12)]
    g.finish(dict(n=N, size=S, pit=PIT, rim=RIM, colors=[[n, *c] for n, c in COLORS], signs=[n for n, *_ in SIDES], signAt=SIGN_AT, signColors=[[int(q) for q in c.split()] for *_, c in SIDES], pads=PADS, park=PARK, desks=[[x, y, z + 42] for x, y, z in DESKS], out=[[-500 + 100 * i, -640, 4] for i in range(11)]), T, CT)

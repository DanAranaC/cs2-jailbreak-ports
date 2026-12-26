"""Timer deathrace, own test map: 5 lanes over a pit, green and blue blocks take turns.
    python build_deathrace.py [--script]      then build.sh deathrace
All blocks of one color, size and beat are ONE entity: a switch is one input, and everything changes in the same moment."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import ui
A, X, PIT, L, PITCH, HALF, WALLTOP = 800, 620, -330, 1240, 260, 112, 130        # half of the island, end of the blocks, bottom, length of a lane, from lane to lane, half width, height of the light walls
DARK, WALL, PATH, CELL, WHITE, FIELD, GHOST = (M(n) for n in ("dark", "wall", "path", "cell", "white", "field", "ghost"))
COLORS = [("GREEN", (40, 230, 90)), ("BLUE", (50, 110, 255))]; GOLD = "255 196 60"
g = Game("deathrace"); Y = [-520, -260, 0, 260, 520]; WAY = [1, -1, 1, -1, 1]        # middle and direction of each lane
def rect(lane, s0, s1, y0=-HALF, y1=HALF):
    """s = way inside a lane, from its start"""
    a, b = sorted(WAY[lane] * (s - X) for s in (s0, s1)); return [a, Y[lane] + y0, b, Y[lane] + y1]
def tile(r, top, deep, mat=CELL):
    x0, y0, x1, y1 = r; w, d = x1 - x0, y1 - y0; f = box((x0, y0, top - deep), (x1, y1, top)); tx = lambda n: ((1, 0, 0, -x0), (0, -1, 0, y1), w, d) if n[2] else ((0, 1, 0, -y0), (0, 0, -1, top), d, deep) if n[0] else ((1, 0, 0, -x0), (0, 0, -1, top), w, deep)
    return g.b.mesh([(*q, tx(q[0])) for q in f], [mat], "convex_single")
# ---------------------------------------------------------------- the blocks. beat 0 = lanes 1 to 4, 1 2 3 = the three parts of the sprint, each faster. size 0 = big, 1 = small
def track(size):
    out = []; add = lambda lane, s0, s1, beat, color, y0=-HALF, y1=HALF, way=0: out.append(dict(lane=lane, s=[s0, s1], beat=beat, color=color, way=way, r=rect(lane, s0, s1, y0, y1)))
    def slots(lane, n, long, beat=lambda i: 0, color=lambda i: i % 2, side=lambda i: (-HALF, HALF), way=0, a=0, b=L):
        w = (b - a) / n
        for i in range(n): m = a + w * (i + .5); add(lane, m - long / 2, m + long / 2, beat(i), color(i), *side(i), way)
    slots(0, 5, (248, 190)[size])                                                                               # 1: big blocks, learn the beat
    w = (72, 52)[size]; slots(1, 7, (125, 95)[size], side=lambda i: ((-40, 40)[i % 2] - w, (-40, 40)[i % 2] + w))     # 2: gaps, left and right
    slots(2, 7, (177, 138)[size], side=lambda i: (-HALF, -8))                                                   # 3: the long safe way ...
    slots(2, 5, (112, 92)[size], side=lambda i: (16, 108), way=1)                                               # ... or 5 long jumps, two colors faster. (Two small blocks per color can not be done on extreme: simulator)
    for a, b in ((0, 300), (660, 940)): slots(3, 2, (b - a) / 2 - (0, 28)[size], a=a, b=b)                                            # 4: between them the sliding blocks
    for k, a in enumerate((0, 430, 860)): slots(4, 3, (126.66, 100)[size], beat=lambda i: 1 + k, color=lambda i: (i + k) % 2, a=a, b=a + 380)                                                    # 5: sprint
    return out
TRACKS = [track(0), track(1)]
for size, blocks in enumerate(TRACKS):
    for beat in range(4):
        for color in (0, 1):
            mine = [b["r"] for b in blocks if b["beat"] == beat and b["color"] == color]; key = f"{size}_{beat}_{color}"; rgb = "%d %d %d" % COLORS[color][1]; inset = lambda r, d: [r[0] + d, r[1] + d, r[2] - d, r[3] - d]
            g.brush("b_" + key, [tile(r, 0, 16) for r in mine], on=False, color=rgb)
            g.brush("g_" + key, [g.cubes([((q[0], q[1], -15), (q[2], q[3], -1)) for q in (inset(r, 1) for r in mine)], GHOST)], on=not size, solid=False, color=rgb)
            for k, (i, j) in enumerate(((0, 1), (1, 1), (1, 0), (0, 0))):        # the clock: four white fields on every block that go out one after the other
                plates = []
                for r in mine: x0, y0, x1, y1 = inset(r, 12); w, d = (x1 - x0) / 2, (y1 - y0) / 2; plates.append(((x0 + i * w + 2, y0 + j * d + 2, 0), (x0 + (i + 1) * w - 2, y0 + (j + 1) * d - 2, .7)))
                g.brush(f"q_{key}_{k}", [g.cubes(plates, WHITE)], on=False, solid=False, color="235 245 255")
# lane 4: gold ledges that are always solid, and two sliding blocks (trains, they carry people). Waiting for a slider must be safe: on medium two colors take exactly as long as a slider needs to come back, without a ledge it could be impossible for ever (simulator)
LEDGES = [[3, 300, 350], [3, 610, 660], [3, 940, 990], [4, 380, 430], [4, 810, 860]]; g.brush("ledge", [tile(rect(*q), 0, 16) for q in LEDGES], color=GOLD); SLIDERS = []        # lane 5: also between the three parts of the sprint, their beats do not fit together
for i, (a, b) in enumerate(((350, 610), (990, 1240))):
    long = 90; ends = [((lambda r: ((r[0] + r[2]) / 2, Y[3], -8))(rect(3, s, s + long))) for s in (a + 10, b - 10 - long)]; x, y, z = ends[0]
    g.train(f"slider_{i}", [tile([x - long / 2, y - 100, x + long / 2, y + 100], 0, 16)], ends[0], ends, GOLD); SLIDERS.append(dict(ends=[e[0] for e in ends], s=[a, b], long=long))
# ---------------------------------------------------------------- platforms: start, four turns, finish. PLACES = where you are put after a fall, from the end of the lane before to the beginning of the next
PLATFORMS = [(-A, -650, -X, -390), (X, -650, A, -130), (-A, -390, -X, 130), (X, -130, A, 390), (-A, 130, -X, 650), (X, 390, A, 650)]
for i, (x0, y0, x1, y1) in enumerate(PLATFORMS):
    g.block((x0, y0, -64), (x1, y1, 0), PATH); y = Y[min(i, 4)]; x = x1 - 8 if x0 < 0 else x0; g.brush(f"cp_{i}", [g.cube((x, y - 118, 0), (x + 8, y + 118, .8), WHITE)], solid=False, color=GOLD if i == 5 else "70 80 120")      # the line where the next lane starts
g.block((-A - 16, -A, PIT - 16), (A + 16, A, PIT), DARK)
for s in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((s * A, s * (A + 16)), (-A, A), (PIT, WALLTOP))])], DARK)
for s in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((-A, A), (s * 654, s * A), (PIT, 100))])], WALL)       # galleries for guards and for who is ready
fence = lambda x0, y0, x1, y1: g.b.link(g.cube((x0, y0, PIT), (x1, y1, -64), DARK))
glass = []
for k in range(4):        # walls of light between the lanes, open where the lanes turn
    y = (Y[k] + Y[k + 1]) / 2; x0, x1 = (-A, X) if WAY[k] > 0 else (-X, A); glass.append(((x0, y - 3, -64), (x1, y + 3, WALLTOP))); fence(-X, y - 3, X, y + 3)
for s in (-1, 1): glass.append(((-A, s * 652 - 2, -64), (A, s * 652 + 2, WALLTOP)))
for i, q in enumerate(glass): g.brush(f"glass_{i}", [g.cube(*q, FIELD)], color="120 170 255")
g.brush("gate", [g.cube((-X - 4, -648, 0), (-X + 2, -392, 200), FIELD)], on=False, color="255 90 90")
# ---------------------------------------------------------------- boards
for s in (-1, 1): g.block((s * 792 - 8, -230, 150), (s * 792 + 8, 230, 400), DARK)
for i in range(5): g.text(("TIMER DEATHRACE", "", "", "", "")[i], (782, 0, 372 - 46 * i), 180, .5 if i else .6, GOLD + " 255" if not i else "255 255 255 255", f"board_{i}", 64)
for i in range(3): g.text(("TIMER", "DEATHRACE", "green and blue take turns")[i], (-782, 0, (350, 275, 200)[i]), 0, (.9, .9, .45)[i], ("40 230 90 255", "90 150 255 255", "220 225 245 255")[i], f"title_{i}", 64)
for i, y in enumerate(Y): g.text(str(i + 1), (WAY[i] * -790, y, 100), 0 if WAY[i] > 0 else 180, .8, "255 215 90 255", "", 64)
DESKS = [(-500, -720, 100), (500, 720, 100)]
for i, (x, y, z) in enumerate(DESKS): g.block((x - 16, y - 16, z), (x + 16, y + 16, z + 38), DARK); g.brush(f"desk_{i}", [g.cube((x - 20, y - 20, z + 38), (x + 20, y + 20, z + 46), WHITE)], color="80 255 130", at=(x, y, z + 42))
# ---------------------------------------------------------------- light, effects, sounds
for k, (x, y) in enumerate(((-400, -300), (400, -300), (400, 300), (-400, 300))): g.lamp((x, y, 240), 500, 900, "150 170 255", f"live_{k}", True)
for sx in (-1, 1):
    for sy in (-1, 0, 1): g.lamp((sx * 700, sy * 560, 260), 240, 900, "190 205 255")
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf")
for n, f, far, v, p in (("beep", "ui/counter_beep", 2600, .8, 1), ("go", "ui/counter_beep_done", 2600, 1, 1), ("tick", "ui/counter_beep", 2600, .3, 1.5), ("green", "ui/counter_beep", 2600, .55, .9), ("blue", "ui/counter_beep", 2600, .55, 1.2), ("fall", "ui/armsrace_level_down", 700, .5, 1), ("check", "ui/xp_star_ticker_01", 900, .7, 1), ("finish", "ui/armsrace_kill_01", 2000, .9, 1), ("win", "ui/armsrace_level_up_e", 2600, .9, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 2600, .7, 1), ("click", "ui/menu_accept", 500, .6, 1)): g.sound(n, f, far, v, float(p))
SEG = 8; T = ui.T
extra = f'<Panel id="race" class="Race Off" hittest="false"><Panel class="Place">{T("place", "PlaceText")}{T("of", "OfText")}</Panel><Panel class="Beat"><Panel id="now" class="Now">{T("nowtext", "NowText")}</Panel><Panel class="Segs">{"".join(f"""<Panel id="seg{i}" class="Seg" />""" for i in range(SEG))}</Panel></Panel><Panel class="Place">{T("time", "PlaceText")}{T("lane", "OfText")}</Panel></Panel>'
css = """.Race { horizontal-align: center; margin-top: 98px; padding: 8px 18px; flow-children: right; BOX opacity: 1; transform: translateY(0px); SOFT }
.Race.Off { opacity: 0; transform: translateY(-60px); }
.Place { width: 170px; flow-children: down; }
.PlaceText { horizontal-align: center; font-size: 42px; font-weight: bold; }
.OfText { horizontal-align: center; font-size: 19px; color: #b9c0d8; }
.Beat { width: 520px; flow-children: down; }
.Now { horizontal-align: center; width: 500px; height: 44px; border-radius: 8px; background-color: #1f9d46; }
.Now.Blue { background-color: #2f5cf0; }
.NowText { horizontal-align: center; vertical-align: center; font-size: 30px; font-weight: bold; }
.Segs { horizontal-align: center; flow-children: right; margin-top: 6px; }
.Seg { width: 57px; height: 16px; margin: 0px 3px; border-radius: 5px; background-color: #2a3150; }
.Seg.On { background-color: #ffffff; }
"""
PLAY, ADV, MODS = 4, 8, 4; TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("next", "NEXT LANE"), ("begin", "TO THE START"), ("win", "I WIN"))
g.hud("deathrace", ui.layout("deathrace", "DEATHRACE", PLAY, ADV, MODS, extra, TESTS), ui.style(css))
g.b.probe((-A - 20, -A, PIT - 20), (A + 20, A, 700), 64); g.b.cubemap((0, 0, 200), (-A - 20, -A, -20), (A + 20, A, 700), 1); g.b.cubemap((0, -130, PIT / 2), (-A, -A, PIT), (A, A, -20), 2)
def materials():
    import numpy as np; from PIL import Image
    lit("dark", (34, 37, 52)); lit("wall", (120, 128, 160)); lit("path", (78, 86, 118)); glow("white"); glow("field", (.8, .9, 1), alpha=.16); glow("ghost", (1, 1, 1), alpha=.2)
    y, x = (np.mgrid[:256, :256] + .5) / 128 - 1; m = np.maximum(abs(x), abs(y)); r = np.hypot(x, y); v = np.clip(1.02 - .22 * r ** 2, 0, 1); v = np.where(m > .955, .16, np.where(m > .915, .72 * v, v)); glow("cell", picture=Image.fromarray(np.clip(v[..., None] * 255, 0, 255).astype("u1").repeat(3, 2)))       # the same picture as in Colors
if __name__ == "__main__":
    if "--script" not in sys.argv: materials()
    START = [[-780 + 34 * i, -628 + 43 * j, 4] for j in range(6) for i in range(5)]
    g.finish(dict(x=X, half=HALF, long=L, y=Y, way=WAY, pit=PIT, seg=SEG, colors=[[n, *c] for n, c in COLORS], tracks=TRACKS, ledges=LEDGES, sliders=SLIDERS, platforms=PLATFORMS, start=START, ready=[[-300 + 60 * i, 720, 104] for i in range(11)], desks=[[x, y, z + 42] for x, y, z in DESKS]),
        [(*q, 0) for q in START[::2]], [(-420 + 60 * i, s * 720, 104, -90 * s) for s in (-1, 1) for i in range(6)])

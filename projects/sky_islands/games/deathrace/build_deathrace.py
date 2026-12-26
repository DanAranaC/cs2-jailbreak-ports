"""Timer deathrace, own test map: 5 lanes over a pit, every lane has two pieces, the script mixes a new course for every race.
    python build_deathrace.py [--script]      then build.sh deathrace
All blocks of one color, size and beat are ONE entity: a switch is one input, and everything changes in the same moment."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import ui
A, X, PIT, L, PITCH, HALF, WALLTOP = 800, 620, -330, 1240, 260, 112, 130        # half of the island, end of the blocks, bottom, length of a lane, from lane to lane, half width, height of the light walls
DARK, WALL, PATH, CELL, WHITE, FIELD, GHOST, ICE = (M(n) for n in ("dark", "wall", "path", "cell", "white", "field", "ghost", "ice")); CLIP = "materials/tools/toolsplayerclip.vmat"
COLORS = [("GREEN", (40, 230, 90)), ("BLUE", (50, 110, 255)), ("RED", (255, 45, 60))]; GOLD, MACHINE = "255 196 60", "190 80 255"
g = Game("deathrace"); Y = [-520, -260, 0, 260, 520]; WAY = [1, -1, 1, -1, 1]        # middle and direction of each lane
def rect(lane, s0, s1, y0=-HALF, y1=HALF):
    """s = way inside a lane, from its start"""
    a, b = sorted(WAY[lane] * (s - X) for s in (s0, s1)); return [a, Y[lane] + y0, b, Y[lane] + y1]
def tile(r, top, deep, mat=CELL):
    x0, y0, x1, y1 = r; w, d = x1 - x0, y1 - y0; f = box((x0, y0, top - deep), (x1, y1, top)); tx = lambda n: ((1, 0, 0, -x0), (0, -1, 0, y1), w, d) if n[2] else ((0, 1, 0, -y0), (0, 0, -1, top), d, deep) if n[0] else ((1, 0, 0, -x0), (0, 0, -1, top), w, deep)
    return g.b.mesh([(*q, tx(q[0])) for q in f], [mat], "convex_single")
# ---------------------------------------------------------------- the pieces. Every lane has two (a, b), the script shows one of them: a new course in every race
# beat 0 = two colors, 1 2 3 = two colors, the three parts of the sprint, 4 = three colors. size 0 = big (easy, medium), 1 = small. s = way in the lane, u = across, z = height
PIECES = []
class Piece:
    def __init__(self, lane, name, tip):
        self.d = dict(id=f"{lane}{'ab'[sum(p['lane'] == lane for p in PIECES)]}", lane=lane, name=name, tip=tip, blocks=[[], []], solid=[], pads=[], tiles=[], arms=[], fists=[], box=[]); PIECES.append(self.d); self.lane = lane
    def rect(self, a, b, u0, u1): return [round(q, 2) for q in rect(self.lane, a, b, u0, u1)]
    def block(self, size, a, b, color, beat=0, u0=-HALF, u1=HALF, z=0, way=0, row=0): self.d["blocks"][size].append(dict(s=[round(a, 2), round(b, 2)], u=[u0, u1], z=z, beat=beat, color=color, way=way, row=row, r=self.rect(a, b, u0, u1)))
    def part(self, kind, a, b, u0=-HALF, u1=HALF, z=0, **more): self.d[kind].append(dict(s=[round(a, 2), round(b, 2)], u=[u0, u1], z=z, r=self.rect(a, b, u0, u1), **more))
    def box(self, s, u, z=0): r = self.rect(s, s, u, u); self.d["box"].append([r[0], r[1], z + 40])
def slots(n, long, a=0, b=L):
    w = (b - a) / n; return [(a + w * (i + .5) - long / 2, a + w * (i + .5) + long / 2) for i in range(n)]
p = Piece(0, "STAIRS", "up and down with the beat")
for size in (0, 1):
    for i, (a, b) in enumerate(slots(6, (150, 122)[size])): p.block(size, a, b, i % 2, z=(16, 40, 64, 64, 40, 16)[i])
p.box(620, 88, 64)
p = Piece(0, "SNAKE", "left, right, left")
for size in (0, 1):
    w = (72, 52)[size]
    for i, (a, b) in enumerate(slots(7, (125, 95)[size])): m = (-40, 40)[i % 2]; p.block(size, a, b, i % 2, u0=m - w, u1=m + w)
p.box(620, 78)
p = Piece(1, "THREE COLORS", "green, blue, red: find the way")
ROWS = [(0, 1, 2), (2, 0, 1), (0, 1, 2), (1, 2, 0), (2, 0, 1), (0, 1, 2)]       # the next color is never more than one field to the side in the next row
for size in (0, 1):
    for i, (a, b) in enumerate(slots(6, (134, 116)[size])):
        for k in range(3): p.block(size, a, b, ROWS[i][k], beat=4, u0=-111 + 75 * k, u1=-39 + 75 * k, row=i)
p.box(723, 75)
p = Piece(1, "TWO WAYS", "one side: 5 long jumps, other side: longer but safe")
for size in (0, 1):
    for i, (a, b) in enumerate(slots(7, (177, 138)[size])): p.block(size, a, b, i % 2, u0=-HALF, u1=-8)
    for i, (a, b) in enumerate(slots(5, (112, 92)[size])): p.block(size, a, b, i % 2, u0=16, u1=108, way=1)
p.box(620, 62)
p = Piece(2, "GLASS BRIDGE", "one of two panes breaks. Watch the others")
for i, (a, b) in enumerate(slots(7, 122)):
    for k in (0, 1): p.part("tiles", a, b, (-106, 10)[k], (-10, 106)[k], row=i, col=k)
p = Piece(2, "CRUMBLE", "orange breaks under your feet, do not stop")
for i, (a, b) in enumerate(slots(7, 118)):
    for k in range(3):
        if k != (1, 0, 2, 1, 2, 0, 1)[i]: p.part("tiles", a, b, -111 + 75 * k, -39 + 75 * k, z=(0, 14, 28, 42, 28, 14, 0)[i], row=i, col=k)
p.box(620, 75, 42)
LEDGES = [(300, 350), (610, 660), (940, 990)]        # always solid. Waiting for a sliding block must be safe: on medium two colors take exactly as long as a slider needs to come back (simulator)
p = Piece(3, "SLIDERS", "gold blocks slide and carry you")
for size in (0, 1):
    for a, b in ((0, 300), (660, 940)):
        for i, (c, d) in enumerate(slots(2, (b - a) / 2 - (0, 28)[size], a, b)): p.block(size, c, d, i, z=0)
for q in LEDGES: p.part("solid", *q)
p.box(800, 90)
p = Piece(3, "MACHINES", "jump over the arm, run past the walls")
for q in ((0, 350), (610, 990)): p.part("solid", *q)
for s in (165,): r = p.rect(s, s, 0, 0); p.d["arms"].append(dict(at=[r[0], r[1], 0], s=s, long=104))
for i, s in enumerate((730, 870)): r = p.rect(s, s, 0, 0); p.d["fists"].append(dict(at=[r[0], r[1], 0], s=s, half=[28, 42], swing=68, turn=i * .5))
p.box(800, 0)
p = Piece(4, "SPRINT", "faster and faster, rest on gold")
for size in (0, 1):
    for k, a in enumerate((0, 430, 860)):
        for i, (c, d) in enumerate(slots(3, (126.66, 100)[size], a, a + 380)): p.block(size, c, d, (i + k) % 2, beat=1 + k)
for q in ((380, 430), (810, 860)): p.part("solid", *q)      # their beats do not fit together, so there is a place to wait
p.box(620, 90)
p = Piece(4, "LAUNCH", "pink shoots you forward. Which color is there when you land?")
for size in (0, 1):
    long = (150, 124)[size]
    for k, m in enumerate((375, 815)):
        for i in (0, 1): p.block(size, m - long / 2, m + long / 2, (i + k) % 2, u0=(-HALF, 2)[i], u1=(-2, HALF)[i], z=24 + 20 * k, row=k)
for a, b, z, to in ((14, 94, 0, 365), (452, 532, 24, 805), (892, 972, 44, 1300)): p.part("pads", a, b, z=z, to=to)
p.box(590, 0, 90)
SETS = []        # which color brushes exist: id, size, beat, color
for q in PIECES:
    on = q["id"][1] == "a"
    for size in (0, 1):
        for beat, color in sorted({(b["beat"], b["color"]) for b in q["blocks"][size]}):
            mine = [(b["r"], b["z"]) for b in q["blocks"][size] if (b["beat"], b["color"]) == (beat, color)]; key = f"{q['id']}{size}_{beat}_{color}"; SETS.append([q["id"], size, beat, color]); rgb = "%d %d %d" % COLORS[color][1]; inset = lambda r, d: [r[0] + d, r[1] + d, r[2] - d, r[3] - d]
            g.brush("b_" + key, [tile(r, z, 16) for r, z in mine], on=False, color=rgb)
            g.brush("g_" + key, [g.cubes([((i[0], i[1], z - 15), (i[2], i[3], z - 1)) for i, z in ((inset(r, 1), z) for r, z in mine)], GHOST)], on=on and not size, solid=False, color=rgb)
            for k, (i, j) in enumerate(((0, 1), (1, 1), (1, 0), (0, 0))):        # the clock: four white fields on every block that go out one after the other
                plates = []
                for r, z in mine: x0, y0, x1, y1 = inset(r, 10); w, d = (x1 - x0) / 2, (y1 - y0) / 2; plates.append(((x0 + i * w + 2, y0 + j * d + 2, z), (x0 + (i + 1) * w - 2, y0 + (j + 1) * d - 2, z + .7)))
                g.brush(f"q_{key}_{k}", [g.cubes(plates, WHITE)], on=False, solid=False, color="235 245 255")
    if q["solid"]: g.brush("solid_" + q["id"], [tile(b["r"], b["z"], 16) for b in q["solid"]], on=on, color=GOLD)
    for i, b in enumerate(q["pads"]): g.brush(f"pad_{q['id']}_{i}", [tile(b["r"], b["z"], 16)], on=on, color="255 90 200")
    for i, b in enumerate(q["tiles"]): g.brush(f"tile_{q['id']}_{i}", [tile(b["r"], b["z"], 8, ICE if on else CELL)], on=on, color="150 225 255" if on else "255 140 40")
    for i, m in enumerate(q["arms"]):
        x, y, z = m["at"]; n = m["long"]; g.brush(f"arm_{q['id']}_{i}", [g.cubes([((x - n, y - 6, 8), (x + n, y + 6, 24)), ((x - 9, y - 9, 0), (x + 9, y + 9, 46))], CELL)], on=on, solid=False, color=MACHINE, at=(x, y, z))
    for i, m in enumerate(q["fists"]): x, y, z = m["at"]; a, b = m["half"]; g.brush(f"fist_{q['id']}_{i}", [g.cubes([((x - a, y - b, 2), (x + a, y + b, 74))], CELL)], on=on, solid=False, color=MACHINE, at=(x, y, z))
    for x, y, z in q["box"]: g.brush("box_" + q["id"], [g.cubes([((x - 13, y - 13, z - 13), (x + 13, y + 13, z + 13))], CELL)], on=on, solid=False, color=MACHINE, at=(x, y, z))
# lane 4: two sliding blocks (trains, they carry people), in both pieces
SLIDERS = []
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
for (x0, y0, _), (x1, y1, _) in glass: x0, x1 = (-X, X) if abs(y0) > 600 else (x0, x1); g.block((x0, y0, WALLTOP), (x1, y1, 560), CLIP)       # nobody flies over a wall. At the platforms guards can jump down from the gallery
for i, q in enumerate(glass): g.brush(f"glass_{i}", [g.cube(*q, FIELD)], color="120 170 255")
g.brush("gate", [g.cube((-X - 4, -648, 0), (-X + 2, -392, 200), FIELD)], on=False, color="255 90 90")
# ---------------------------------------------------------------- boards
for s in (-1, 1): g.block((s * 792 - 8, -230, 150), (s * 792 + 8, 230, 400), DARK)
for i in range(5): g.text(("TIMER DEATHRACE", "", "", "", "")[i], (782, 0, 372 - 46 * i), 180, .5 if i else .6, GOLD + " 255" if not i else "255 255 255 255", f"board_{i}", 64)
for i in range(3): g.text(("TIMER", "DEATHRACE", "a new course in every race")[i], (-782, 0, (350, 275, 200)[i]), 0, (.9, .9, .45)[i], ("40 230 90 255", "90 150 255 255", "220 225 245 255")[i], f"title_{i}", 64)
for i, y in enumerate(Y): g.text(str(i + 1), (WAY[i] * -790, y, 112), 0 if WAY[i] > 0 else 180, .7, "255 215 90 255", "", 64); g.text(PIECES[2 * i]["name"], (WAY[i] * -790, y, 78), 0 if WAY[i] > 0 else 180, .32, "255 255 255 255", f"name_{i}", 64)
DESKS = [(-500, -720, 100), (500, 720, 100)]
for i, (x, y, z) in enumerate(DESKS): g.block((x - 16, y - 16, z), (x + 16, y + 16, z + 38), DARK); g.brush(f"desk_{i}", [g.cube((x - 20, y - 20, z + 38), (x + 20, y + 20, z + 46), WHITE)], color="80 255 130", at=(x, y, z + 42))
# ---------------------------------------------------------------- light, effects, sounds
for k, (x, y) in enumerate(((-400, -300), (400, -300), (400, 300), (-400, 300))): g.lamp((x, y, 240), 500, 900, "150 170 255", f"live_{k}", True)
for sx in (-1, 1):
    for sy in (-1, 0, 1): g.lamp((sx * 700, sy * 560, 260), 240, 900, "190 205 255")
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf")
for n, f, far, v, p in (("beep", "ui/counter_beep", 2600, .8, 1), ("go", "ui/counter_beep_done", 2600, 1, 1), ("tick", "ui/counter_beep", 2600, .3, 1.5), ("green", "ui/counter_beep", 2600, .55, .9), ("blue", "ui/counter_beep", 2600, .55, 1.2), ("fall", "ui/armsrace_level_down", 700, .5, 1), ("check", "ui/xp_star_ticker_01", 900, .7, 1), ("finish", "ui/armsrace_kill_01", 2000, .9, 1), ("win", "ui/armsrace_level_up_e", 2600, .9, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 2600, .7, 1), ("click", "ui/menu_accept", 500, .6, 1), ("red", "ui/counter_beep", 2600, .55, 1.5), ("glass", "physics/glass/glass_sheet_break1", 1100, .8, 1), ("crumble", "physics/glass/glass_impact_bullet1", 500, .35, .7), ("launch", "ui/armsrace_knife_reached_swish", 800, .7, 1.2), ("hit", "ui/armsrace_kill_02", 900, .8, .8), ("box", "ui/armsrace_kill_03", 700, .7, 1.1)): g.sound(n, f, far, v, float(p))
SEG = 8; T = ui.T
extra = f'<Panel id="race" class="Race Off" hittest="false"><Panel class="Place">{T("place", "PlaceText")}{T("of", "OfText")}</Panel><Panel class="Beat"><Panel id="now" class="Now">{T("nowtext", "NowText")}</Panel><Panel class="Segs">{"".join(f"""<Panel id="seg{i}" class="Seg" />""" for i in range(SEG))}</Panel></Panel><Panel class="Place">{T("time", "PlaceText")}{T("lane", "OfText")}</Panel></Panel><Panel id="powerbox" class="Power Off" hittest="false">{T("power", "PowerText")}</Panel>'
css = """.Race { horizontal-align: center; margin-top: 98px; padding: 8px 18px; flow-children: right; BOX opacity: 1; transform: translateY(0px); SOFT }
.Race.Off { opacity: 0; transform: translateY(-60px); }
.Place { width: 170px; flow-children: down; }
.PlaceText { horizontal-align: center; font-size: 42px; font-weight: bold; }
.OfText { horizontal-align: center; font-size: 19px; color: #b9c0d8; }
.Beat { width: 520px; flow-children: down; }
.Now { horizontal-align: center; width: 500px; height: 44px; border-radius: 8px; background-color: #1f9d46; }
.Now.Blue { background-color: #2f5cf0; }
.Now.Red { background-color: #d8203a; }
.Now.None { background-color: #6b5420; }
.Power { horizontal-align: center; margin-top: 196px; padding: 6px 20px; border-radius: 8px; background-color: #7a2bb8e0; opacity: 1; transform: scale3d(1, 1, 1); SOFT }
.Power.Off { opacity: 0; transform: scale3d(1.6, 1.6, 1); }
.PowerText { font-size: 24px; font-weight: bold; }
.NowText { horizontal-align: center; vertical-align: center; font-size: 30px; font-weight: bold; }
.Segs { horizontal-align: center; flow-children: right; margin-top: 6px; }
.Seg { width: 57px; height: 16px; margin: 0px 3px; border-radius: 5px; background-color: #2a3150; }
.Seg.On { background-color: #ffffff; }
"""
PLAY, ADV, MODS = 5, 10, 4; TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("next", "NEXT LANE"), ("begin", "TO THE START"), ("win", "I WIN"), ("course", "NEW COURSE"), ("power", "POWER-UP"))
g.hud("deathrace", ui.layout("deathrace", "DEATHRACE", PLAY, ADV, MODS, extra, TESTS), ui.style(css))
g.b.probe((-A - 20, -A, PIT - 20), (A + 20, A, 700), 64); g.b.cubemap((0, 0, 200), (-A - 20, -A, -20), (A + 20, A, 700), 1); g.b.cubemap((0, -130, PIT / 2), (-A, -A, PIT), (A, A, -20), 2)
def materials():
    import numpy as np; from PIL import Image
    lit("dark", (34, 37, 52)); lit("wall", (120, 128, 160)); lit("path", (78, 86, 118)); glow("white"); glow("field", (.8, .9, 1), alpha=.16); glow("ghost", (1, 1, 1), alpha=.2); glow("ice", (1, 1, 1), alpha=.45)
    y, x = (np.mgrid[:256, :256] + .5) / 128 - 1; m = np.maximum(abs(x), abs(y)); r = np.hypot(x, y); v = np.clip(1.02 - .22 * r ** 2, 0, 1); v = np.where(m > .955, .16, np.where(m > .915, .72 * v, v)); glow("cell", picture=Image.fromarray(np.clip(v[..., None] * 255, 0, 255).astype("u1").repeat(3, 2)))       # the same picture as in Colors
if __name__ == "__main__":
    if "--script" not in sys.argv: materials()
    START = [[-780 + 34 * i, -628 + 43 * j, 4] for j in range(6) for i in range(5)]
    g.finish(dict(x=X, half=HALF, long=L, y=Y, way=WAY, pit=PIT, seg=SEG, colors=[[n, *c] for n, c in COLORS], pieces=PIECES, sets=SETS, sliders=SLIDERS, platforms=PLATFORMS, start=START, ready=[[-300 + 60 * i, 720, 104] for i in range(11)], desks=[[x, y, z + 42] for x, y, z in DESKS]),
        [(*q, 0) for q in START[::2]], [(-420 + 60 * i, s * 720, 104, -90 * s) for s in (-1, 1) for i in range(6)])

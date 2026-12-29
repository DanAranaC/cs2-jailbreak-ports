"""Volleyball: a sports hall with four squares, a net like a cross, a fence that comes up when the game starts, seats, a score board.
    python build_volleyball.py [--script] [--live]        then build.sh in this folder does the rest
--script = only the script (no map build needed), --live = lamps that need no baking"""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "sky_islands", "games"))
import common
common.CS2 = os.environ.get("CS2_PATH") or common.CS2; common.ADDON = "jail_volleyball"; common.HERE = os.path.join(H, "..")          # CS2_PATH: when Steam is not in its usual place
common.OUT = os.environ.get("VOLLEYBALL_OUT") or os.path.join(common.CS2, "content", "csgo_addons", common.ADDON); common.GAME = os.path.join(common.CS2, "game", "csgo_addons", common.ADDON); common.TEMPLATE = os.environ.get("VOLLEYBALL_TEMPLATE") or os.path.join(common.CS2, "content", "csgo_addons", "addon_template")
if os.environ.get("VOLLEYBALL_OUT"): os.environ["GAMES_OUT"] = common.OUT
from common import *
import art, ui, heaven as h
WOOD, WALL, UPPER, DARK, STEEL, SEAT, WHITE, BLACK = (M(n) for n in ("v_wood", "v_wall", "v_upper", "dark", "v_steel", "v_seat", "white", "v_black")); CLIP = "materials/tools/toolsplayerclip.vmat"; LIVE = "--live" in sys.argv
X, Y0, Y1, TOP = 576, -704, 512, 448              # the hall
HALF, FL, NET, POST, BALL, LOW = 256, 2, 88, 100, 12, 106       # the court: half its width, its floor, top of the net, top of the middle post, radius of the ball, lowest place of the ball in the mode "original"
SQUARES = ((1, -1, -1, "v_red"), (2, 1, -1, "v_blue"), (3, -1, 1, "v_green"), (4, 1, 1, "v_yellow"))

def own(g, make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k       # shapes for a moving thing instead of the world
def looks(g, many, mat): g.b.link(g.cubes(many, mat))

def hall(g):
    g.block((-X, Y0, -16), (X, Y1, 0), WOOD); g.block((-X, Y0, TOP), (X, Y1, TOP + 16), DARK)
    for lo, hi in (((-X - 16, Y0), (-X, Y1)), ((X, Y0), (X + 16, Y1)), ((-X - 16, Y1), (X + 16, Y1 + 16)), ((-X - 16, Y0 - 16), (X + 16, Y0))): g.block((*lo, -16), (*hi, 150), WALL); g.block((*lo, 150), (*hi, TOP + 16), UPPER)
    for y in (-520, -180, 160): looks(g, [((-X, y - 8, TOP - 26), (X, y + 8, TOP))], STEEL)         # beams under the roof
    for s in (-1, 1):       # three steps to sit and look at both sides
        for i in range(3): a, b = sorted((s * (396 + 60 * i), s * (456 + 60 * i if i < 2 else X))); g.block((a, -300, 0), (b, 400, 18 * (i + 1)), SEAT)
def court(g):
    for n, sx, sy, mat in SQUARES: x0, x1 = sorted((0, sx * HALF)); y0, y1 = sorted((0, sy * HALF)); g.block((x0, y0, 0), (x1, y1, FL), M(mat))
    w = HALF - 1; e = FL + .5
    looks(g, [((-w, -w, FL - .5), (w, -w + 5, e)), ((-w, w - 5, FL - .5), (w, w, e)), ((-w, -w + 5.2, FL - .5), (-w + 5, w - 5.2, e)), ((w - 5, -w + 5.2, FL - .5), (w, w - 5.2, e)), ((-2.5, -w + 5.2, FL - .5), (2.5, w - 5.2, e)), ((-w + 5.2, -2.5, FL - .5), (-2.7, 2.5, e)), ((2.7, -2.5, FL - .5), (w - 5.2, 2.5, e))], WHITE)
    # the net: two of them cross in the middle. Players can not pass at any height, the ball flies over it
    ropes = lambda along: [tuple(tuple(p[i] for i in ((0, 1, 2) if along else (1, 0, 2))) for p in b) for b in
        [((-HALF, -.35, z - .35), (HALF, .35, z + .35)) for z in range(42, 82, 10)] + [((x - .3, -.3, 40), (x + .3, .3, 84)) for x in range(-250, 251, 10) if abs(x) > 6]]
    band = lambda along: [tuple(tuple(p[i] for i in ((0, 1, 2) if along else (1, 0, 2))) for p in b) for b in [((-HALF, -1, 83), (-6, 1, NET)), ((6, -1, 83), (HALF, 1, NET)), ((-HALF, -.8, 38), (-6, .8, 40)), ((6, -.8, 38), (HALF, .8, 40))]]
    for a in (True, False): looks(g, ropes(a), STEEL); looks(g, band(a), WHITE)
    for lo, hi in (((-HALF - 8, -2), (HALF + 8, 2)), ((-2, -HALF - 8), (2, HALF + 8))): g.block((*lo, FL), (*hi, TOP), CLIP)
    for x, y in ((0, 0), (HALF + 4, 0), (-HALF - 4, 0), (0, HALF + 4), (0, -HALF - 4)): h.lathe(g, (x, y, 0), [(6, POST), (6, 6), (9, 5), (9, 0)], [STEEL, STEEL, STEEL], 12, "default")
    # the fence: up only while a game runs. One entity to see, one that stops players
    r = HALF + 8; bars = []
    for s in (-1, 1): bars += [((-r, s * r - .6, z - .6), (r, s * r + .6, z + .6)) for z in (20, 44, 68, 92)] + [((s * r - .5, -r, z - .5), (s * r + .5, r, z + .5)) for z in (20, 44, 68, 92)] + [((k * 64 - 1.5, s * r - 1.5, 0), (k * 64 + 1.5, s * r + 1.5, 96)) for k in range(-4, 5) if k] + [((s * r - 1.6, k * 64 - 1.6, 0), (s * r + 1.6, k * 64 + 1.6, 96)) for k in range(-4, 5) if k]
    g.brush("fence", [g.cubes(bars, WHITE)], on=False, solid=False, color="255 220 120")
    g.brush("fence_wall", [g.cube(lo, hi, CLIP) for lo, hi in (((-r - 2, -r - 2, 0), (r + 2, -r + 4, TOP)), ((-r - 2, r - 4, 0), (r + 2, r + 2, TOP)), ((-r - 2, -r + 4, 0), (-r + 4, r - 4, TOP)), ((r - 4, -r + 4, 0), (r + 2, r - 4, TOP)))], on=False)
def things(g):
    """what the script moves: two balls, their shadows, the ring, the ghosts"""
    n = 14; colors = [M("v_ball_w")] * 3 + [M("v_ball_b")] * 3 + [M("v_ball_w")] * 2 + [M("v_ball_y")] * 3 + [M("v_ball_w")] * 3; rows = [(BALL * math.sin(math.pi * k / n), BALL * math.cos(math.pi * k / n)) for k in range(1, n)]
    for i in range(2):
        g.brush(f"ball_{i}", own(g, lambda: art.loft(g, (0, 0, BALL), [[(r * math.cos(2 * math.pi * j / 20), r * math.sin(2 * math.pi * j / 20), z) for j in range(20)] for r, z in rows], (0, 0, -BALL), colors)), solid=False, on=i == 0, at=(0, 0, 0))
        g.brush(f"spot_{i}", own(g, lambda: h.disc(g, (0, 0), 9, -.4, .4, BLACK, BLACK, 20, physics="none")), solid=False, on=False, at=(0, 0, 0))
    g.brush("ring", own(g, lambda: h.torus(g, (0, 0, 0), 30, 2, (0, 0, 1), WHITE, 32, 6)), solid=False, on=False, at=(0, 0, 0))
    for n, sx, sy, _ in SQUARES:        # a white ghost that looks to the middle
        f = (-sx * .7071, -sy * .7071); side = (-f[1], f[0]); eye = lambda s: h.lathe(g, (f[0] * 13.5 + side[0] * 6 * s, f[1] * 13.5 + side[1] * 6 * s, 48), [(1.2, 6), (3.4, 3), (3.4, -3), (1.2, -6)], BLACK, 10)
        g.brush(f"ghost_{n}", own(g, lambda: (h.lathe(g, (0, 0, 0), [(5, 70), (11, 66), (15, 58), (16.5, 46), (16.5, 24), (18, 12), (21, 3), (17, 6)], M("v_ghost"), 20), eye(-1), eye(1))), solid=False, on=False, at=(0, 0, 0))
def desk(g):
    """START, the settings and STOP in front of the court. Returns the place of the two buttons and of the desk"""
    y = -430; g.block((-34, y - 14, 0), (34, y + 14, 38), DARK); g.block((-30, y - 6, 38), (30, y + 6, 72), DARK)
    for t, z, px in (("GAME SETTINGS", 62, .13), ("PRESS E", 50, .13)): g.text(t, (0, y - 6.6, z), 270, px, "255 215 90 255", "", 60)
    at = {}
    for name, x, color in (("start", -120, "70 230 100"), ("stop", 120, "255 80 80")): g.block((x - 14, y - 12, 0), (x + 14, y + 12, 40), DARK); g.brush("button_" + name, [g.cube((x - 9, y - 9, 40), (x + 9, y + 9, 46), WHITE)], solid=False, color=color, at=(x, y, 43)); g.text(name.upper(), (x, y - 12.6, 28), 270, .13, "255 255 255 255", "", 60); at[name] = [x, y, 44]
    return at, [[0, y, 54]]
def board(g):
    g.block((-230, Y1 - 10, 150), (230, Y1, 400), DARK); looks(g, [((-238, Y1 - 13, 400), (238, Y1 - .5, 408)), ((-238, Y1 - 13, 142), (238, Y1 - .5, 150))], STEEL)
    for i in range(6): g.text("", (0, Y1 - 11, 372 - (0 if not i else 12 + 36 * i)), 270, .75 if not i else .45, "255 215 90 255" if not i else "255 255 255 255", f"board_{i}", 60)
    return 6

def sounds():
    """our own sounds, calculated: hands on a ball, a smash, a ball on the floor, a whistle"""
    import wave; import numpy as np; rate = 44100; R = np.random.default_rng(4); d = os.path.join(common.OUT, "sounds", "volleyball"); os.makedirs(d, exist_ok=True); T = lambda s: np.arange(int(rate * s)) / rate
    def save(name, a): a = a / max(1e-9, abs(a).max()) * .8; f = wave.open(os.path.join(d, name + ".wav"), "wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes((a * 32767).astype("<i2").tobytes()); f.close()
    def thump(s, f0, f1, fall, slap): t = T(s); f = f1 + (f0 - f1) * np.exp(-t * 60); return np.sin(2 * np.pi * np.cumsum(f) / rate) * np.exp(-t * fall) + slap * np.convolve(R.normal(size=len(t)), np.ones(6) / 6, "same") * np.exp(-t * 140)
    save("pass", thump(.22, 420, 190, 26, .5)); save("smash", thump(.3, 620, 150, 18, 1.6)); save("land", thump(.35, 210, 85, 15, .7)); t = T(.55); save("whistle", np.sin(2 * np.pi * np.cumsum(2750 + 130 * np.sign(np.sin(2 * np.pi * 34 * t))) / rate) * np.minimum(1, np.minimum(t / .02, (.55 - t) / .06)))
def materials():
    import numpy as np; from PIL import Image
    y, x = np.mgrid[:1024, :1024]; row = y // 64; seam = (y % 64 < 2) | ((x + row * 311) % 512 < 2); tone = 1 + .07 * np.sin(row * 7.3) + .05 * np.sin((x + row * 311) // 512 * 5.1 + row); grain = art.noise(1024, 8, 1.4, (.25, 4))
    lit("v_wood", None, picture=Image.fromarray(np.clip(np.array((186, 128, 74.)) * (tone * (.9 + .2 * grain) * np.where(seam, .72, 1))[..., None], 0, 255).astype("u1")), rough=.35, surface="wood")
    for n, c in (("red", (178, 62, 58)), ("blue", (58, 96, 176)), ("green", (62, 146, 84)), ("yellow", (206, 164, 52))): lit("v_" + n, c, line=1, rough=.5, surface="wood")
    lit("v_wall", (54, 92, 128), line=.85); lit("v_upper", (206, 202, 190), line=.95); lit("dark", (34, 36, 44), line=1); lit("v_steel", (170, 174, 182), line=1, surface="metal"); lit("v_seat", (120, 124, 134), line=.9); glow("white"); glow("v_black", (.01, .01, .015))
    for n, c in (("ball_w", (.95, .95, .92)), ("ball_b", (.12, .3, .85)), ("ball_y", (1., .8, .12)), ("ghost", (.92, .95, 1.))): art.shiny("v_" + n, color=c, illum=.35, rough=.6)
def screens(g):
    extra = f'<Panel id="run" class="Run Off" hittest="false">{ui.T("head", "Head")}{ui.T("keys", "Keys")}</Panel><Panel id="score" class="Score Off" hittest="false">{"".join(ui.T(f"line{i}", "Line" + (" First" if not i else "")) for i in range(6))}</Panel>'
    css = """.Run { horizontal-align: center; margin-top: 96px; padding: 8px 26px; flow-children: down; BOX opacity: 1; transform: translateY(0px); SOFT }
.Run.Off { opacity: 0; transform: translateY(-70px); }
.Head { horizontal-align: center; font-size: 32px; font-weight: bold; color: #ffd86a; }
.Keys { horizontal-align: center; font-size: 21px; color: #b9c0d8; }
.Score { horizontal-align: right; vertical-align: center; margin-right: 30px; width: 380px; padding: 14px 20px; flow-children: down; BOX opacity: 1; SOFT }
.Score.Off { opacity: 0; }
.Line { font-size: 23px; margin-top: 4px; }
.First { font-size: 26px; font-weight: bold; color: #ffd72e; }
"""
    g.hud("volleyball", ui.layout("volleyball", "VOLLEYBALL", 5, 6, 3, extra, (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("original", "PLAY ORIGINAL"), ("crazy", "PLAY CRAZY"))), ui.style(css))

if __name__ == "__main__":
    g = Game("volleyball"); g.watch = (-X + 40, Y0 + 40, 300); hall(g); court(g); things(g); buttons, desks = desk(g); lines = board(g); screens(g)
    for k in range(4): g.lamp(((-1, 1)[k % 2] * 200, (-1, 1)[k // 2] * 200, TOP - 40), 1100, 1300, "255 246 230", f"live_{k}", True)          # over the court: the script can change them
    for x, y in ((-330, -560), (330, -560), (0, -470), (-450, 60), (450, 60)): g.lamp((x, y, TOP - 40), 800, 1200, "255 238 214", "", LIVE)
    g.b.probe((-X, Y0, 0), (X, Y1, TOP), 64); g.b.cubemap((0, -340, 160), (-X, Y0, 0), (X, Y1, TOP), 1); h.finale(g)
    for n, f, far, v, p in (("pass", "volleyball/pass", 2000, .8, 1), ("smash", "volleyball/smash", 2600, .9, 1), ("land", "volleyball/land", 2000, .8, 1), ("whistle", "volleyball/whistle", 5000, .35, 1), ("wind", "ui/armsrace_knife_reached_swish", 2000, .7, 1), ("tick", "ui/counter_beep", 2600, .7, 1.4), ("boom", "physics/concrete/boulder_impact_hard4", 5000, .9, .8)): g.sound(n, f, far, v, p)
    if "--script" not in sys.argv: materials(); sounds()
    watch = [(x, y, 4) for x in (-340, 340) for y in range(-240, 241, 80)] + [(x, -330, 4) for x in range(-240, 241, 80)]; spawns = [(x, y, 4, 90) for y in (-660, -590) for x in range(-300, 301, 60)]
    g.finish(dict(half=HALF, floor=FL, net=NET, post=POST, radius=BALL, low=LOW, watch=watch, slots=[s[:3] for s in spawns], buttons=buttons, desks=desks, lines=lines), spawns[:11], spawns[11:])

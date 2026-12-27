"""The hub of the minigames: one angel island in the middle, eight portals, and every game on its own island around it, all in one map (João, 2026-12-27). `HUB.md`.
    python build_hub.py      then build.sh hub       The games come from their finished maps (../world.py): build a changed game first.      --script: only the scripts
The hub for the jailbreak round (cells, warden, HUD) is ../hub_jail."""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, heaven as h, world
from world import GAMES
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, P2
g = Game("hub"); R = random.Random(8); RP = 800; GATE = 640; HERE = os.path.dirname(os.path.abspath(__file__))        # radius of the plaza, and of the ring of portals
DOORS, HOMES = [], []
def picture(n): return M("p_" + n)
def portal_materials():
    """what you see in a portal: a picture of the place behind it (portal_GAME.jpg, taken in the game). Without one: its color"""
    from PIL import Image, ImageDraw, ImageFilter; colors = dict(colors=(240, 90, 160), arenas=(220, 70, 60), slither=(70, 200, 110), hiderun=(240, 170, 60), deathrace=(90, 120, 240), wipeout=(60, 180, 230), climb=(120, 80, 220), chess=(200, 200, 210), hub=(250, 214, 130))
    for n, c in colors.items():
        p = os.path.join(HERE, f"portal_{n}.jpg"); im = Image.open(p).convert("RGB").resize((512, 512), Image.LANCZOS) if os.path.exists(p) else Image.new("RGB", (512, 512), c)
        edge = Image.new("L", (512, 512), 255); ImageDraw.Draw(edge).ellipse((34, 34, 478, 478), fill=0); edge = edge.filter(ImageFilter.GaussianBlur(20)); glow("p_" + n, picture=Image.composite(Image.new("RGB", (512, 512), (255, 236, 180)), im, edge))        # light at the edge
def portal(x, y, z, yaw, r, pic):
    """standing ring, looks to yaw. The picture is on both sides"""
    a = math.radians(yaw); n = (math.cos(a), math.sin(a), 0); u = (-n[1], n[0], 0); c = (x, y, z + r + r * .1 + 4); N = 32
    P = lambda k, d: tuple(c[i] + u[i] * r * math.cos(2 * math.pi * k / N) + n[i] * d + (r * math.sin(2 * math.pi * k / N) if i == 2 else 0) for i in range(3)); f = []
    for s in (1, -1): ax = [q * s for q in u]; f.append(([q * s for q in n], [P(k, 1.5 * s) for k in range(N)], 0, ((*ax, -sum(p * q for p, q in zip(c, ax)) + r), (0, 0, -1, c[2] + r), 2 * r, 2 * r)))
    for k in range(N): m = 2 * math.pi * (k + .5) / N; f.append(((u[0] * math.cos(m), u[1] * math.cos(m), math.sin(m)), [P(k, -1.5), P(k + 1, -1.5), P(k + 1, 1.5), P(k, 1.5)], 1))
    g.b.link(g.b.mesh(f, [pic, GOLD], "none")); h.torus(g, c, r, r * .085, n, GOLD, 40, 10); h.torus(g, c, r * 1.1, r * .025, n, SHINE, 40, 8); return c
def world_map(only_script=False):
    for n in GAMES: world.script(n)
    if not only_script: [world.place(g, n) for n in GAMES]
# ---------------------------------------------------------------- the plaza
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190", clouds=(11500, 13500))        # behind the islands of the games, not between them
h.disc(g, (0, 0), RP, -40, 0, PLAZA, MARBLE, 48, True); art.island(g, art.ring(-RP * 1.02, -RP * 1.02, RP * 1.02, RP * 1.02, 32, 3, .03, cut=1.0), -38, 1300, 3, IVORY, rock=IVORY)
h.arc(g, RP - 26, RP, 102, 438, 0, 34, MARBLE); h.arc(g, RP - 32, RP + 6, 102, 438, 34, 42, GOLD, MARBLE)
for a in range(135, 406, 45):            # two columns with an arch of light between the portals
    for s in (-5, 5): h.column(g, *P2(RP - 60, a + s), 0, 250, 17)
    h.arc(g, RP - 80, RP - 40, a - 8, a + 8, 250, 272, MARBLE); h.arc(g, RP - 86, RP - 34, a - 9, a + 9, 272, 282, GOLD); h.torus(g, (*P2(RP - 60, a), 330), 38, 4, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0), SHINE, 24, 8)
    art.plant(g, "hosta", (*P2(RP - 60, a), 0), R, (1, 1.3), 1); [art.plant(g, R.choice(("fern", "leaf")), (*P2(RP - 64, a + s), 0), R, (.7, 1.1), 1) for s in (-2.5, 2.5)]
h.lathe(g, (0, 0, 0), [(176, 26), (176, 0)], GOLD, 32, "default"); h.lathe(g, (0, 0, 0), [(168, 30), (190, 30), (196, 24), (196, 0)], MARBLE, 32, "default"); h.disc(g, (0, 0), 160, 30, 32, art.WATER, MARBLE, 24); h.lathe(g, (0, 0, 30), [(52, 120), (60, 112), (44, 100), (38, 24), (58, 10), (66, 0)], [GOLD, GOLD, MARBLE, GOLD, MARBLE], 20, "default")
g.prop(h.ANGEL, (0, 0, 150), 270, 1.6); h.torus(g, (0, 0, 640), 74, 7, (0, -.25, 1), SHINE, 32, 10, "halo_small")
# ---------------------------------------------------------------- the portals. Each one stands in the direction of the island of its game
for n, q in GAMES.items():
    a = q["angle"]; x, y = P2(GATE, a); yaw = (a + 180) % 360; h.lathe(g, (x, y, 0), [(104, 6), (112, 6), (116, 0)], [MARBLE, GOLD], 32, "default"); h.disc(g, (x, y), 104, 5, 6.5, PAVE, MARBLE, 24)
    portal(x, y, 6, yaw, 96, picture(n)); tx, ty = P2(GATE - 6, a); g.text(q["title"], (tx, ty, 262), yaw, .55, "255 214 110 255", "", 64); g.text(q["info"], (tx, ty, 232), yaw, .3, "255 255 255 255", "", 50); g.text("", (tx, ty, 292), yaw, .34, "150 255 170 255", "count_" + n, 50)
    DOORS.append([n, round(x), round(y), 6])
    hx, hy, hz, hyaw = q["home"]; O = q["at"]; p = (hx + O[0], hy + O[1], hz + O[2]); r = q.get("r", 50); portal(*p, hyaw, r, picture("hub")); m = math.radians(hyaw); g.text("BACK TO THE HUB", (p[0] + 4 * math.cos(m), p[1] + 4 * math.sin(m), p[2] + 2.1 * r + 20), hyaw, round(.0042 * r, 3), "255 214 110 255", "", 60); HOMES.append([n, *p])
# ---------------------------------------------------------------- the head of the angel: stairs, a terrace with a view over everything, two standing wings and the halo
HEAD = (0, 1500); HZ = 168
for i in range(14): y = 772 + 21 * i; g.block((-150, y, -40), (150, y + 21 + (0 if i < 13 else 40), 12 * (i + 1) - (i == 13)), MARBLE)
for s in (-1, 1): g.block((s * 150 if s > 0 else -176, 780, -40), (176 if s > 0 else -150, 1090, HZ + 20), MARBLE); g.block((s * 150 - (4 if s > 0 else 26), 776, HZ + 20), (s * 150 + (26 if s > 0 else 4), 1094, HZ + 28), GOLD); g.prop(h.ANGEL, (s * 163, 812, HZ + 28), 270 + s * 10, .62)
h.disc(g, HEAD, 440, HZ - 40, HZ, PLAZA, MARBLE, 40, True); art.island(g, art.ring(-452, HEAD[1] - 452, 452, HEAD[1] + 452, 28, 9, .03, cut=1.0), HZ - 38, 1100, 9, IVORY, rock=IVORY)
for i in range(12):
    a = -60 + i * 300 / 11
    if not 60 < a % 360 < 120: h.column(g, *P2(400, a, HEAD), HZ, 260, 17)
for a0, a1 in ((-62, 58), (122, 242)): h.arc(g, 372, 428, a0, a1, HZ + 260, HZ + 284, MARBLE, c=HEAD); h.arc(g, 366, 434, a0, a1, HZ + 284, HZ + 295, GOLD, c=HEAD)
for a in (20, 90, 160): x, y = P2(250, a, HEAD); h.cloud(g, x, y, HZ + 14, 74, R, .5, 5)        # clouds to sit on
h.wing(g, (60, HEAD[1] + 420, HZ - 60), 1, 1900); h.wing(g, (-60, HEAD[1] + 420, HZ - 60), -1, 1900)
HALO = (0, HEAD[1] + 330, 1560); h.torus(g, HALO, 430, 24, (0, -1, .22), SHINE, 64, 12, "halo_big"); h.torus(g, HALO, 500, 7, (0, -1, .22), GOLD, 64, 8)
for i in range(16): a = math.radians(i * 22.5); u = (math.cos(a), math.sin(a) * .22, math.sin(a) * .976); h.blade(g, tuple(HALO[k] + u[k] * 520 for k in range(3)), u, (-math.sin(a), 0, math.cos(a)), 230 if i % 2 else 380, 46, 0, 8, GOLD)
# ---------------------------------------------------------------- the open wings: from above the island is an angel
for s in (-1, 1):
    for layer, (count, long, wide, z) in enumerate(((11, 1900, 420, -130), (8, 1250, 340, -92))):
        for k in range(count): t = k / (count - 1); a = math.radians(-70 + 105 * t); d = 640; b = (s * d * math.cos(a * .55), d * math.sin(a * .55), z - 6 * (k % 2)); h.blade(g, b, (s * math.cos(a), math.sin(a), .03 + .1 * t), (s * -math.sin(a), math.cos(a), 0), long * (.55 + .45 * math.sin(math.pi * (.15 + .65 * t))), wide, (1 if s > 0 else -1) * 50, 16, physics="default")
# ---------------------------------------------------------------- water, clouds, light
for k, a in enumerate((225, 270, 315)): x, y = P2(RP, a); h.falls(g, f"fall_{k}", x, y, 0, a, 110, 1700)
for pts, z, w in (([P2(RP + 40, a) for a in (180, 203, 247, 292, 338, 0)], -110, 220), ([P2(470, a, HEAD) for a in range(-40, 230, 30)], HZ - 110, 200)): [h.cloud(g, x, y, z + R.uniform(-30, 10), w * R.uniform(.8, 1.25), R, balls=5) for x, y in pts]
for k in range(5):          # light that falls from the halo on the plaza
    a = -44 + 22 * k; x = math.sin(math.radians(a)); top, low, w = (HALO[0] + 300 * x, HALO[1] - 40, HALO[2] - 60), (700 * x, -100 + 100 * abs(x), 0), (90, 210); q = [(top[0] - w[0], *top[1:]), (low[0] - w[1], *low[1:]), (low[0] + w[1], *low[1:]), (top[0] + w[0], *top[1:])]; q = q if normal(q)[1] < 0 else q[::-1]
    d = (low[0] - top[0], low[1] - top[1], low[2] - top[2]); l = math.sqrt(sum(p * p for p in d)); v = [p / l for p in d]; art.sheet(g, f"beam_{k}", q, h.BEAM, (1, 0, 0, -(top[0] + low[0]) / 2 + 230), (*v, -sum(p * w_ for p, w_ in zip(v, top))), 460, l)
for k, (x, y, z, w) in enumerate(((-4600, 4300, -500, 520), (4700, 4600, -600, 560), (100, -4300, -700, 460), (-3900, 200, -800, 420), (3900, -200, -800, 440), (0, 9800, 300, 900))): art.far_island(g, x, y, z, w, 60 + k, 5)
g.fx("sunglow", "particles/environment/env_sun_floating_island.vpcf", (0, 0, 600)); setp(g.E, g.E[g.b.kids[-1]], "start_active", 1)
for k in range(4): g.lamp(P2(300, 90 * k + 45) + (420,), 60, 700, "255 230 180")
g.b.probe((-1100, -1000, -60), (1100, 2100, 700), 72); g.b.probe((-2800, -2600, -400), (2800, 2600, 1500), 192); g.b.cubemap((0, -300, 260), (-2800, -2600, -400), (2800, 2600, 2400), 1)
# silence in the hub and on every island without a song of its own: the song of the sky climb only stops when another soundscape begins (João heard it everywhere, 2026-12-27)
g.b.point(dict(classname="env_soundscape_triggerable", targetname="hub_silence", radius=-1, soundscape="Nothing", enablesoundevent=1, soundevent="climb.silence", StartDisabled=0), (0, 0, 1900))
for n, (lo, hi) in {"hub": ((-3200, -3400, -900), (3200, 3400, 4000)), **{n: tuple(tuple(q["at"][k] + v[k] for k in range(3)) for v in ((*q["box"][:2], -900), (*q["box"][2:], 2500))) for n, q in GAMES.items() if n != "climb"}}.items():
    g.b.link(g.b.brush_entity(dict(classname="trigger_soundscape", targetname="hub_quiet_" + n, soundscape="hub_silence", spawnflags=1, StartDisabled=0), [g.b.mesh([(m, p, 0) for m, p, _ in box(lo, hi)], ["materials/tools/toolstrigger.vmat"], "convex_single")]))
g.sound("portal", "ui/armsrace_level_up", 1400, .5)
if __name__ == "__main__":
    if "--script" not in sys.argv: art.materials(); h.materials(); portal_materials(); world.borrow_chess()
    world_map("--script" in sys.argv); SPAWN = [(*[round(v) for v in P2(r, a)], 8, (90 if r else 0)) for r in (330, 390, 450) for a in range(218, 323, 13)]
    boxes = {n: [q["at"][0] + q["box"][0], q["at"][1] + q["box"][1], q["at"][0] + q["box"][2], q["at"][1] + q["box"][3], q["at"][2] + q["low"], q["at"][2] + q["high"]] for n, q in GAMES.items()}
    if "--script" not in sys.argv: put("maps/scripts/hub_names.json", json.dumps(sorted({name(g.E, g.E[i]) for i in g.b.kids if g.E[i]["t"] == "CMapEntity"} - {""})))        # for the test
    g.finish(dict(doors=DOORS, homes=HOMES, boxes=boxes, arrive={**{n: [[x + q["at"][0], y + q["at"][1], z + q["at"][2], a] for x, y, z, a in q["arrive"]] for n, q in GAMES.items()}, "hub": [list(p) for p in SPAWN]}, low={**{n: q["at"][2] - 1300 for n, q in GAMES.items()}, "hub": -900}), SPAWN[::2], SPAWN[1::2], moon=h.SUN, sun=(40, 128))

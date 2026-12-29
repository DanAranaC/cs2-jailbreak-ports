"""Slither, own test map. A round field like a night sky, sunk into a marble ring. The players stand on the ring and see the field from above, the snakes are small models that slither.js moves.
    python build_slither.py [--script]      then build.sh slither"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wipeout")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import P2, MARBLE, GOLD, PAVE
g = Game("slither"); RND = random.Random(4); CLIP = "materials/tools/toolsplayerclip.vmat"
K, FIELD, WALL, OUTER, TOP = .45, 640, 655, 800, 4        # size of the snake units, radius of the field, inner and outer edge of the ring, height of the ring
PARTS, FOOD, SNAKES, EDGE = 1400, 560, 30, 64               # how many pieces there are. Nothing left: long snakes stop growing
COLORS = [(255, 82, 82), (90, 170, 255), (110, 235, 120), (255, 210, 70), (200, 110, 255), (255, 140, 50), (70, 230, 220), (255, 120, 200), (190, 240, 80), (150, 140, 255), (255, 235, 180), (60, 200, 140)]

# ---------------------------------------------------------------- models: a dome per piece. Domes that go into each other never flicker, flat discs would
MODELDOC = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def model(name, parts):
    """parts = [(material, vertices, uvs, normals, faces)]. The obj reader wants y up: written as y z x"""
    d = os.path.join(OUT, "models", "slither"); os.makedirs(d, exist_ok=True); o, n, mats = ["o piece"], 1, []
    for mat, P, UV, N, F in parts:
        if mat not in mats: mats.append(mat)
        o += ["usemtl " + mat] + [f"v {y:.3f} {z:.3f} {x:.3f}" for x, y, z in P] + [f"vt {u:.4f} {v:.4f}" for u, v in UV] + [f"vn {y:.4f} {z:.4f} {x:.4f}" for x, y, z in N] + ["f " + " ".join(f"{i + n}/{i + n}/{i + n}" for i in f) for f in F]; n += len(P)
    open(os.path.join(d, name + ".obj"), "w", newline="\n").write("\n".join(o) + "\n"); maps = ", ".join(f'{{ from = "{m}.vmat" to = "{M(m)}" }}' for m in mats)
    open(os.path.join(d, name + ".vmdl"), "w", newline="\n").write(MODELDOC + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/slither/{name}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
def dome(mat, r, high, at=(0, 0, 0), n=16, rows=4, stretch=1):
    """half a ball. The picture lies on it from above: its middle is the top"""
    P, UV, N, F = [(at[0], at[1], at[2] + high)], [(.5, .5)], [(0, 0, 1)], []
    for i in range(1, rows + 1):
        t = math.pi / 2 * i / rows; q = math.sin(t)
        for j in range(n): a = 2 * math.pi * j / n; x, y = q * math.cos(a), q * math.sin(a); P.append((at[0] + r * stretch * x, at[1] + r * y, at[2] + high * math.cos(t))); UV.append((.5 + .49 * x, .5 + .49 * y)); N.append((x, y, math.cos(t)))
    for j in range(n):
        k = (j + 1) % n; F.append((0, 1 + j, 1 + k))
        for i in range(rows - 1): a, b = 1 + i * n, 1 + (i + 1) * n; F.append((a + j, b + j, b + k, a + k))
    return mat, P, UV, N, F
def boxed(mat, lo, hi):
    P, UV, N, F = [], [], [], []
    for v, q, *_ in box(lo, hi):
        i = len(P); q = list(q); q = q if sum(a * b for a, b in zip(normal(q), v)) > 0 else q[::-1]; P += q; UV += [(.5, .5)] * len(q); N += [tuple(v)] * len(q); F.append(tuple(range(i, i + len(q))))
    return mat, P, UV, N, F
def star(mat, r0, r1, z, high, points=7):
    """the crown, seen from above: a golden ring with points"""
    P, UV, N, F = [], [], [], []; n = points * 2; out = [(r1 if j % 2 else r0 * 1.25) for j in range(n)]
    for j in range(n): a = 2 * math.pi * j / n; c, s = math.cos(a), math.sin(a); P += [(r0 * .72 * c, r0 * .72 * s, z + high), (out[j] * c, out[j] * s, z)]; UV += [(.5, .5), (.5, .85)]; N += [(0, 0, 1), (c, s, .5)]
    for j in range(n): k = (j + 1) % n; F.append((2 * j, 2 * j + 1, 2 * k + 1, 2 * k))
    return mat, P, UV, N, F
def models():
    model("part", [dome("s_body", 10, 8)]); model("head", [dome("s_body", 10, 8.4, stretch=1.1, n=20)]); model("food", [dome("s_food", 6, 4.5, n=10, rows=3)]); model("edge", [boxed("s_edge", (-3, -33, 0), (3, 33, 7))]); model("crown", [star("s_crown", 5.4, 9.5, 11, 2.5)])
    model("eyes", [dome("s_white", 3.3, 2.4, (5.2, 4.3 * s, 5.4), 12, 3) for s in (-1, 1)] + [dome("s_black", 1.8, 1.6, (6.4, 4.4 * s, 7), 10, 3) for s in (-1, 1)])
def materials():
    import numpy as np; from PIL import Image
    pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1")); n = 256; y, x = (np.mgrid[:n, :n] / (n - 1) - .5) * 2; d = np.hypot(x, y)
    glow("s_body", picture=pic(255 * (1 - .62 * np.clip(d, 0, 1) ** 2.6)[..., None] * np.ones(3))); glow("s_food", picture=pic(255 * (1 - .35 * np.clip(d, 0, 1) ** 2)[..., None] * np.ones(3)))
    glow("s_white", (.95, .95, 1)); glow("s_black", (.02, .02, .05)); glow("s_edge"); glow("s_crown", (1, .74, .22))
    # the floor: night blue, soft nebula, stars, thin honeycomb so that you see how fast you go. Repeats without a seam
    m = 2048; a, b = art.noise(m, 61, 2), art.noise(m, 62, 1.8); c = np.array((9, 12, 30.)) + np.array((14, 14, 40.)) * a[..., None] + np.array((26, 8, 34.)) * (np.clip(b - .55, 0, 1) * 1.6)[..., None]; yy, xx = np.mgrid[:m, :m] / m
    u, v = xx * 12, yy * 12 * 1.0; near = np.full((m, m), 9.); second = near.copy()
    for i in range(-1, 14):
        for j in range(-1, 14): q = np.hypot(u - i - .5 * (j % 2), v - j); second = np.where(q < near, near, np.minimum(second, q)); near = np.minimum(near, q)
    c += np.array((30, 40, 86.)) * np.clip(1 - (second - near) / .045, 0, 1)[..., None] * .55; R = np.random.default_rng(8); far = 1100; sx, sy, light = R.integers(3, m - 3, far), R.integers(3, m - 3, far), R.random(far) ** 3
    for i in range(far):
        for ox in range(-2, 3):
            for oy in range(-2, 3): c[sy[i] + oy, sx[i] + ox] += np.array((150, 165, 210.)) * light[i] * .7 * math.exp(-(ox * ox + oy * oy) / (.35 + light[i]))
    glow("s_floor", picture=pic(c))
def thing(name, kind, at=(0, 0, -200), on=False, color="255 255 255"): g.b.point(dict(classname="prop_dynamic", targetname=name, model=f"models/slither/{kind}.vmdl", solid=0, disableshadows=1, StartDisabled=int(not on), skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor=color, renderamt=255, scales=f"{K} {K} {K}" if kind != "edge" else "1 1 1"), at)
for i in range(PARTS): thing(f"part_{i}", "part")
for i in range(FOOD): thing(f"food_{i}", "food")
for i in range(SNAKES): thing(f"head_{i}", "head"); thing(f"eyes_{i}", "eyes"); k = g.b.text("", (0, 0, -200), (0, 0, 0), .15, "255 255 255 255"); setp(g.E, g.E[k], "targetname", f"name_{i}"); setp(g.E, g.E[k], "font_size", 60)
thing("crown", "crown")
for i in range(EDGE): a = 360 * i / EDGE; x, y = P2(FIELD, a); g.b.point(dict(classname="prop_dynamic", targetname=f"edge_{i}", model="models/slither/edge.vmdl", solid=0, disableshadows=1, StartDisabled=0, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 70 90", renderamt=255), (x, y, 0), (0, a, 0))

# ---------------------------------------------------------------- the field and the ring
N = 60; h.poly(g, [P2(WALL + 6, 360 * i / N) for i in range(N)], -24, 0, M("s_floor"), MARBLE)
h.arc(g, WALL, OUTER, 0, 360, -60, TOP, PAVE, MARBLE, step=6); h.arc(g, WALL - 4, WALL + 14, 0, 360, TOP, TOP + 8, MARBLE, step=6); h.arc(g, WALL - 6, WALL + 16, 0, 360, TOP + 8, TOP + 11, GOLD, step=6, physics="none")
SOUTH = 930        # the place of the guards: the ring goes on to the south
h.poly(g, [(-230, -SOUTH), (230, -SOUTH), (230, -OUTER * .94), (-230, -OUTER * .94)], TOP - 40, TOP - .5, PAVE, MARBLE); gap = 17.5        # half of the opening in degrees
h.arc(g, OUTER - 14, OUTER + 4, -90 + gap, 270 - gap, TOP, TOP + 34, MARBLE, step=6); h.arc(g, OUTER - 16, OUTER + 6, -90 + gap, 270 - gap, TOP + 34, TOP + 39, GOLD, step=6, physics="none")
for lo, hi in (((-242, -SOUTH - 12, TOP - 40), (242, -SOUTH, TOP + 34)), ((-242, -SOUTH, TOP - 40), (-230, -760, TOP + 34)), ((230, -SOUTH, TOP - 40), (242, -760, TOP + 34))): g.block(lo, hi, MARBLE); g.b.link(g.cubes([((lo[0] - 2, lo[1] - 2, TOP + 34), (hi[0] + 2, hi[1] + 2, TOP + 39))], GOLD)); g.block((lo[0], lo[1], TOP + 39), (hi[0], hi[1], TOP + 330), CLIP)
h.arc(g, WALL - 4, WALL + 8, 0, 360, TOP + 11, TOP + 330, CLIP, step=12); h.arc(g, OUTER - 6, OUTER + 4, -90 + gap, 270 - gap, TOP + 39, TOP + 330, CLIP, step=12)
for a in range(0, 360, 30):
    if a not in (90, 270): x, y = P2(OUTER + 40, a); h.column(g, x, y, -260, 260 + TOP + 354, 20); h.lathe(g, (x, y, TOP + 372), [(1, 44), (15, 38), (22, 22), (15, 6), (1, 0)], h.SHINE, 14)
h.torus(g, (0, 0, TOP + 360), OUTER + 40, 7, (0, 0, 1), GOLD, 72, 8)
DESKS = [(0, -870, TOP + 42)]
for i, (x, y, z) in enumerate(DESKS): h.desk(g, x, y, z - 42, 90)
LINES = 8; BY = 850; g.block((-300, BY, TOP + 70), (300, BY + 14, TOP + 340), M("dark")); [g.b.link(g.cubes([q], GOLD)) for q in (((-308, BY - 3, TOP + 62), (308, BY + 17, TOP + 70)), ((-308, BY - 3, TOP + 340), (308, BY + 17, TOP + 348)), ((-308, BY - 3, TOP + 70), (-300, BY + 17, TOP + 340)), ((300, BY - 3, TOP + 70), (308, BY + 17, TOP + 340)))]
for i in range(LINES): g.text("", (0, BY - 2, TOP + 314 - 32 * i), 270, .5 if i else .6, "255 215 90 255" if not i else "255 255 255 255", f"board_{i}", 64)
# our own models (models/set_slither.py), only to look at: nothing solid, nothing over the field. The big serpent has the wings that stood behind the board before
g.turning("ouroboros", "ouroboros", (0, 0, TOP + 446), "z", 3); g.model("serpent", (0, 1100, 120), 270, 1.25, solid=False)
for a in range(0, 360, 60): g.model("column_snake", (*P2(OUTER + 40, a), 0), a + 180, solid=False)
for i, a in enumerate((45, 135, 225, 315)): g.model("apple_tree", (*P2(1240, a), -30 + 26 * (i % 2)), 70 * i, 1.15 + .15 * (i % 2), solid=False)
for s in (-1, 1): g.model("snake_eggs", (s * 236, -SOUTH - 6, TOP + 39), 40 * s, solid=False)
SEATS = [[round(v, 1) for v in P2(728, 90 + 360 * (i + .5) / 36)] + [TOP + 3, round((270 + 360 * (i + .5) / 36) % 360, 1)] for i in range(36)]
CT = [(x, y, TOP + 4, 90) for y in (-905, -835) for x in range(-200, 201, 50) if abs(x) > 40]
for x in range(-900, 901, 360):
    for s in (-1, 1): h.cloud(g, x, s * 1050, -330, 230, RND, balls=5); h.cloud(g, s * 1050, x, -330, 230, RND, balls=5)
for k, (x, y, z, s) in enumerate(((-6200, 3600, 300, 640), (6600, 2300, -300, 760), (-5200, -4800, -500, 700))): art.far_island(g, x, y, z, s, 80 + k, 6)

# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g); g.b.probe((-1000, -1000, -60), (1000, 1000, 640), 96); g.b.probe((-2400, -2500, -400), (2500, 2500, 1300), 192); g.b.cubemap((0, 0, 300), (-1000, -1000, -60), (1000, 1000, 900), 1)
for k in range(4): g.lamp((*P2(728, 45 + 90 * k), TOP + 160), 240, 900, "255 244 220", f"live_{k}", True)
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf"); g.fx(f"spark_{i}", "particles/impact_fx/impact_spark_spray_large.vpcf")
for n, f, far, v, p in (("beep", "ui/counter_beep", 4000, .5, .9), ("go", "ui/counter_beep_done", 4000, .7, 1), ("win", "ui/armsrace_level_up_e", 4000, .8, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 4000, .6, 1), ("click", "ui/menu_accept", 500, .6, 1), ("horn", "slither/horn", 5000, .55, 1), ("die", "slither/die", 2200, .55, 1)): g.sound(n, f, far, v, float(p))
T = ui.T; extra = f"""<Panel id="run" class="Run Off" hittest="false"><Panel class="Box">{T("place", "Place")}{T("of", "Tiny")}</Panel><Panel class="Box Mid">{T("long", "Long")}{T("part", "Tiny")}</Panel><Panel class="Box">{T("clock", "Place")}{T("clocksmall", "Tiny")}</Panel></Panel>
<Panel id="top" class="Top5 Off" hittest="false">{"".join(T(f"top{i}", "TopLine") for i in range(5))}</Panel>
<Panel id="ptr" class="Ptr Off" hittest="false"><Panel class="PtrDot" hittest="false" /></Panel>"""
CSS = """.Run { horizontal-align: center; margin-top: 98px; flow-children: right; opacity: 1; transform: translateY(0px); SOFT }
.Run.Off { opacity: 0; transform: translateY(-60px); }
.Box { width: 170px; padding: 4px 10px; margin: 0px 5px; flow-children: down; BOX }
.Box.Mid { width: 230px; }
.Place { horizontal-align: center; font-size: 40px; font-weight: bold; color: #ffe9b8; }
.Long { horizontal-align: center; font-size: 40px; font-weight: bold; color: #8dffb0; }
.Tiny { horizontal-align: center; font-size: 18px; color: #b9c0d8; }
.Top5 { horizontal-align: right; margin-right: 26px; margin-top: 330px; width: 290px; padding: 10px 16px; flow-children: down; BOX opacity: 1; SOFT }
.Top5.Off { opacity: 0; }
.TopLine { font-size: 21px; font-weight: bold; }
.TopLine.Me { color: #ffd97a; }
.Ptr { width: 100%; height: 100%; }
.Ptr.Off { visibility: collapse; }
.PtrDot { width: 18px; height: 18px; horizontal-align: center; vertical-align: center; border-radius: 50%; border: 3px solid #ffffff; background-color: #ffd97acc; box-shadow: #000000c0 0px 0px 8px 1px; }
"""

TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("full", "30 GIANTS"), ("grow", "I GROW"), ("shrink", "40 S LATER"), ("win", "I WIN")); g.hud("slither", ui.layout("slither", "SLITHER", 5, 9, 6, extra, TESTS), ui.style(CSS).replace(ui.BOX, "background-color: gradient(linear, 0% 0%, 0% 100%, from(#1a2140f2), to(#0c0f1df2)); border: 2px solid #d9a441; border-radius: 10px;"))
def noises(folder):
    import numpy as np, noises as w
    os.makedirs(folder, exist_ok=True); t = np.arange(int(w.R * .7)) / w.R; w.save(folder, "die", np.sin(2 * np.pi * (520 * t - 330 * t ** 2)) * np.exp(-6 * t) * (.7 + .3 * np.sin(2 * np.pi * 28 * t)) * np.minimum(1, t / .005)); w.save(folder, "horn", np.concatenate([sum(w.horn(w.hz(n), .22) for n in (60, 64, 67)), np.zeros(int(w.R * .06)), sum(w.horn(w.hz(n), .8) for n in (60, 64, 67, 72))]))
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); art.materials(); h.materials(); materials(); models(); noises(os.path.join(OUT, "sounds", "slither"))
    g.finish(dict(k=K, r=round(FIELD / K, 1), wall=WALL, top=TOP, out=SOUTH + 15, parts=PARTS, food=FOOD, snakes=SNAKES, edge=EDGE, colors=COLORS, desks=DESKS, seats=SEATS, lines=LINES), [tuple(s) for s in SEATS[::2]], CT, moon=h.SUN, sun=(46, 236))

"""Drawing of the jailbreak map, from the side and from above (true scale, units of the game).   python projects/sky_islands/design/draw.py"""
import os, math, random
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Circle, FancyBboxPatch, Rectangle
D = os.path.dirname(os.path.abspath(__file__)); BG, GOLD, WHITE, RED, BLUE, GREEN, ROCK, PUR, DIM = "#0d1326", "#e8bf5a", "#e9ecf5", "#ff6b5e", "#5aa2ff", "#6fd08c", "#5b6480", "#b48cff", "#8b95b5"
R = random.Random(4)
def rock(a, x, y, w, h, c=ROCK, z=2):
    p = [(x - w / 2, y), (x + w / 2, y)] + [(x + w / 2 * (1 - k / 5) * R.uniform(.75, 1), y - h * k / 5) for k in range(1, 5)] + [(x, y - h)] + [(x - w / 2 * (1 - k / 5) * R.uniform(.75, 1), y - h * k / 5) for k in range(4, 0, -1)]; a.add_patch(Polygon(p, fc=c, ec="none", zorder=z)); a.plot([x - w / 2, x + w / 2], [y, y], color=WHITE, lw=2, zorder=z + 1)
def fig(w, h, xl, yl, title):
    f, a = plt.subplots(figsize=(w, h), facecolor=BG); a.set_facecolor(BG); a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect("equal"); a.axis("off"); a.set_title(title, color=WHITE, fontsize=17, loc="left", pad=10); return f, a
def t(a, x, y, s, c=WHITE, n=10.5, ha="center", **k): a.text(x, y, s, color=c, fontsize=n, ha=ha, va="center", zorder=9, **k)
# ---------------------------------------------------------------- side
f, a = fig(18, 10.6, (-7900, 6100), (-2700, 5000), "From the side: four levels")
for y, s in ((3900, "HEAVEN  +3000"), (1900, "THE HALO  +1700"), (620, "THE ANGEL  0 to +700"), (-1550, "THE DEEP  -1400")): t(a, -7800, y, s, GOLD, 13, "left", weight="bold")
for y in (2700, 1130, -560): a.plot([-7800, 6000], [y, y], color="#26304f", lw=1, ls=(0, (6, 6)))
rock(a, 0, 0, 2700, 900)
for s in (-1, 1):
    rock(a, s * 2350, 230, 1900, 520); rock(a, s * 4450, 700, 1900, 560); a.plot([s * 1350, s * 1400], [0, 230], color=WHITE, lw=2); a.plot([s * 3300, s * 3500], [230, 700], color=WHITE, lw=2)
    for k in range(7): x = s * (1500 + 560 * k); y = 330 + 85 * k; a.add_patch(Polygon([(x, y), (x + s * 520, y + 260 + 45 * k), (x + s * 430, y - 10)], fc="#c9cfe3", ec="none", alpha=.28, zorder=1))
t(a, -2350, 330, "quick games", GREEN); t(a, 2350, 330, "quick games", GREEN); t(a, -4450, 800, "bigger games", GREEN); t(a, 4350, 800, "bigger games", GREEN); t(a, 0, 85, "plaza, yard", WHITE)
a.add_patch(Ellipse((0, 1750), 2700, 330, fill=False, ec=GOLD, lw=5, zorder=4))
for i, (x, w) in enumerate(((-1320, 190), (-900, 260), (-450, 330), (0, 330), (450, 330), (900, 260), (1320, 190))):
    y = 1750 - 165 * math.sqrt(max(0, 1 - (x / 1350) ** 2)); a.plot([x, x], [y, y - 150], color=GOLD, lw=1.2); a.add_patch(FancyBboxPatch((x - w / 2 * .8, y - 150 - w * .8), w * .8, w * .8, boxstyle="round,pad=20", fc=RED, ec="none", zorder=5)); a.annotate("", (x * .97, 160), (x * .97, y - 230 - w * .8), arrowprops=dict(arrowstyle="->", color=RED, lw=1.3, ls="--"))
t(a, 1650, 1850, "12 monster prisons hang from the halo.\nGuards open: they fly down to their dock", RED, 11, "left")
rock(a, -300, 3300, 900, 300); a.add_patch(Circle((1500, 3900), 420, fc="#dfe4f2", ec="none", zorder=3)); t(a, 1500, 3900, "THE MOON\nbig secret", "#1a2036", 11); t(a, -300, 3390, "warday", WHITE)
a.plot([-5000, -5000], [700, 2450], color=GREEN, lw=4, alpha=.6); t(a, -4880, 1900, "Puzzle tower\n(up to +2450)", GREEN, 10.5, "left")
rock(a, -200, -1750, 3400, 600, "#3b3358"); a.plot([-1250, -1650, -1400, -1800], [-60, -600, -1100, -1720], color=PUR, lw=2, ls=":"); a.plot([1250, 1600, 1350], [-60, -800, -1720], color=PUR, lw=2, ls=":")
t(a, -100, -1640, "the monster that was never caught: ruins, chains, secrets", PUR, 11); t(a, 1780, -950, "who falls lands here,\nand has to find a way up", PUR, 10.5, "left")
for _ in range(64):
    x, y = R.uniform(-5900, 5900), R.uniform(-2300, 4700)
    if (abs(x) < 1700 and -1900 < y < 2100) or (abs(x) < 5500 and 0 < y < 1150) or (-6000 < x < -4000 and any(abs(y - q) < 260 for q in (3900, 1900, 620, -1550))) or (1000 < x < 5200 and 1500 < y < 2100) or (1000 < x < 2100 and 3300 < y < 4500) or (1500 < x < 4000 and -1200 < y < -700): continue
    s = R.uniform(70, 260); rock(a, x, y, s, s * .6, "#3d4767", 1); a.annotate("", (x + s * 1.1, y + 60), (x - s * 1.1, y + 60), arrowprops=dict(arrowstyle="->", color="#4d5a82", lw=1, connectionstyle="arc3,rad=-.3"))
t(a, 5950, 4650, "small rocks with arrows = always moving scenery, nobody can stand on it", DIM, 10.5, "right")
a.plot([4900, 5900], [-2450, -2450], color=WHITE, lw=2); t(a, 5400, -2330, "1000 = 4 s of running", WHITE, 9.5); f.savefig(D + "/side.png", dpi=105, bbox_inches="tight", facecolor=BG); plt.close(f)
# ---------------------------------------------------------------- above
f, a = fig(17, 11.5, (-6100, 6100), (-5100, 3300), "From above: the angel stays, the prisons land around the plaza")
a.add_patch(Circle((0, 0), 1550, fc=ROCK, ec="none")); a.add_patch(Circle((0, 0), 800, fc="#7c86a6", ec=WHITE, lw=2)); t(a, 0, -20, "PLAZA\nyard, fountain", WHITE, 12)
K = [("4", 310)] * 4 + [("2", 230)] * 4 + [("1", 170)] * 4; order = [8, 4, 9, 0, 5, 1, 2, 6, 3, 10, 7, 11]
for i, k in enumerate(order):
    n, w = K[k]; g = math.radians(197 - i * 19.5); x, y = 1180 * math.cos(g), 1180 * math.sin(g); a.add_patch(Circle((x, y), w / 2, fc=RED, ec=WHITE, lw=1, zorder=5)); t(a, x, y, n, "#1a0d10", 12, weight="bold")
a.add_patch(Circle((0, 0), 1350, fill=False, ec=GOLD, lw=3, ls="--", zorder=4)); t(a, 0, 1770, "12 docks for 1, 2 or 4\ngold: the halo above", RED, 10)
a.add_patch(FancyBboxPatch((-620, 2130), 1240, 560, boxstyle="round,pad=40", fc="#33507f", ec=BLUE, lw=2)); t(a, 0, 2410, "GUARDS\nterrace, armory under it\nsees plaza and docks", WHITE, 10.5)
P = {(-1, 0, 1): "COLORS", (-1, 0, -1): "WIPEOUT", (1, 0, 1): "JUMP ROPE", (1, 0, -1): "DODGE\nCOURSE", (-1, 1, 1): "SLITHER", (-1, 1, -1): "PUZZLE\nTOWER", (1, 1, 1): "LASERS", (1, 1, -1): "GUEST"}
for (s, k, v), n in P.items():
    x, y = s * (2620 + 2000 * k), v * 1080 + 250 + 260 * k; a.add_patch(FancyBboxPatch((x - 880, y - 880), 1760, 1760, boxstyle="round,pad=20", fc="#31573f" if not k else "#25493f", ec=GREEN, lw=1.6, zorder=3)); t(a, x, y, n, WHITE, 13, weight="bold"); t(a, x, y - 560, "+230" if not k else "+700", DIM, 10)
a.add_patch(FancyBboxPatch((-820, -4900), 1640, 3300, boxstyle="round,pad=20", fc="#25493f", ec=GREEN, lw=1.6)); t(a, 0, -3250, "HIDE\nAND RUN\n(the robe,\ngoes down)", WHITE, 13, weight="bold")
for s in (-1, 1): a.plot([s * x for x in (1500, 1650, 3600, 5650, 5850, 5850, 5600, 3600, 1700, 1300)], [1250, 2300, 2560, 2750, 2300, -1500, -1850, -1950, -1900, -1050], color=PUR, lw=2.2, ls=":", zorder=6)
t(a, -3700, 2980, "purple: the feather path, second way behind all games", PUR, 11); [t(a, s * 3300, -3300, z, GOLD, 11.5) for s, z in ((-1, "portals to own islands:\nArenas, Deathrace, Kart"), (1, "portals to own islands:\nSky climb, board games"))]
a.plot([4900, 5900], [-4850, -4850], color=WHITE, lw=2); t(a, 5400, -4720, "1000 = 4 s of running", WHITE, 9.5); f.savefig(D + "/above.png", dpi=105, bbox_inches="tight", facecolor=BG)

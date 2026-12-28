"""Gallery: all twelve monsters of the prisons in one map, to walk along and judge them. Not a game, not part of the hub. First models.sh (and the Dragon: ../dragon/NOTES.md), then build.sh monsters"""
import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, heaven as h
from heaven import MARBLE, GOLD, PAVE
D = os.path.join(OUT, "materials", "monsters"); f3 = lambda v: "[%.6f %.6f %.6f 0.000000]" % (tuple(v) if isinstance(v, tuple) else (v,) * 3)
SHADE = dict(tooth=((.80, .73, .60), .25, 0, 0), gold=((.90, .58, .20), .24, .6, .08), eye=((1, .50, .05), .06, 0, 1), pupil=((.02, .01, .01), .06, 0, 0), red=((1, .10, .06), .06, 0, 1), black=((.03, .025, .035), .1, 0, 0))
GAIN = dict(hand=.42)        # darker or lighter skin of one monster. After a change delete its _game.png
def looks():
    """materials of teeth, gold and eyes, and the skins a little lighter than in Blender (one place to change it)"""
    import numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
    for n, (c, r, m, g_) in SHADE.items(): k = dict(Shader="csgo_vertexlitgeneric.vfx", TextureColor=f3(c), TextureNormal="[0.501961 0.501961 0.996078 1.000000]", TextureAmbientOcclusion="materials/default/default_ao.tga", TextureRoughness=f3(r), TextureMetalness=f3(m), F_SPECULAR_DIRECT=1, F_SPECULAR_INDIRECT=1, **(dict(F_SELF_ILLUM=1, TextureSelfIllumMask=f3(g_)) if g_ else {})); put(f"materials/monsters/m_{n}.vmat", '"Layer0"\n{\n' + "".join(f'\t"{a}"\t\t"{v}"\n' for a, v in k.items()) + "}\n")
    put("materials/monsters/m_rune.vmat", '"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"TextureColor"\t\t"[0.550000 0.880000 1.000000 1.000000]"\n\t"F_BLEND_MODE"\t\t"0"\n}\n')
    def one(p):
        q = p.replace("_color.png", "_game.png")
        if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(p): a = (np.asarray(Image.open(p).convert("RGB")).astype("f4") / 255) ** 2.2; Image.fromarray((np.clip(a * np.array((1.12, 1.08, 1.05), "f4") * GAIN.get(os.path.basename(p)[:-10], 1), 0, 1) ** (1 / 2.2) * 255).astype("u1")).save(q, compress_level=1)
    with ThreadPoolExecutor(3) as e: list(e.map(one, glob.glob(os.path.join(D, "*_color.png"))))
SUN = dict(brightness="3.2", color="255 226 190", skyintensity=".8")
FOR = dict(eye=1, moth=1, crown=1, mask=1, wolf=2, spider=2, serpent=2, ram=2, dragon=4, hand=4, kraken=4, whale=4); SAY = dict(wolf="Two headed wolf", moth="Lantern moth", hand="Titan hand")
Q = {n: json.load(open(os.path.join(OUT, "models", "monsters", n + ".json"))) for n in FOR if n != "dragon"}; Q["dragon"] = dict(lo=[-299.8, -334.2, -10.4], hi=[113.8, 334.2, 310.8], tris=64820)
g = Game("monsters"); CHECK, VIEWS, AT = [], [], {}; ROW = (["eye", "mask", "wolf", "serpent", "hand", "whale"], ["crown", "moth", "spider", "ram", "kraken", "dragon"]); end = []
for side, row in zip((-1, 1), ROW):
    y = 0
    for n in row:
        q = Q[n]; half = max(abs(q["lo"][1]), abs(q["hi"][1])); y += half + 70; yaw = 0 if side < 0 else 180; front = q["hi"][0]; x = side * (330 + front); z = round(max(0, -q["lo"][2]) + (0 if n == "dragon" else 14), 1) - (10 if n == "dragon" else 0)
        k = g.prop("models/dragon/head.vmdl" if n == "dragon" else f"models/monsters/{n}.vmdl", (x, y, z), yaw, probed=True); setp(g.E, g.E[k], "solid", 6); AT[n] = (x, y, z); CHECK.append([n, x + dict(dragon=20, crown=-36 * side).get(n, 0), y, z + q["hi"][2] + 60, 20])
        g.text(SAY.get(n, n.capitalize()), (side * 262, y, 30), yaw, .42, "255 205 100 255", "", 64); g.text(f"prison for {FOR[n]}", (side * 262, y, 12), yaw, .2, "235 235 245 255", "", 64); mid = z + (q["lo"][2] + q["hi"][2]) / 2; far = max(half * (.62 if n in ("eye", "wolf", "serpent", "ram", "dragon") else .85), (q["hi"][2] - q["lo"][2]) * .72) + 25; VIEWS.append(f"{n} {side * (330 - far * .9):.0f} {y - far * .5:.0f} {mid + 24:.0f} 5 {180 - 29 if side < 0 else 29}")
        for ex, ey, ez, r in q.get("ends", []):        # a post under every chain, a tall one behind it: there the chain comes from below
            px, py, top = x - side * ex, y - side * ey, z + ez; w = 13 if r > 5.5 else 9; k = (w + 1) / max(abs(ex), abs(ey), 1) if top > 45 else 0; px -= side * ex * k; py -= side * ey * k; g.block((px - w, py - w, 0), (px + w, py + w, top), MARBLE); g.block((px - w - 2, py - w - 2, 0), (px + w + 2, py + w + 2, 4), GOLD)
        if n == "dragon": h.torus(g, (x - side * -214, y, 4), 78, 11, (0, 0, 1), GOLD); [h.column(g, x + side * 190, y + s * 330, 0, 280, 26) for s in (-1, 1)]
        y += half + 70
    end.append(y)
X, Y0, Y1 = 760, -420, max(end) + 60
def spread(a, b, most=1000): n = max(1, math.ceil((b - a) / most)); return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
for a, b in spread(-X, X):
    for c, d in spread(Y0, Y1): g.block((a, c, -32), (b, d, 0), PAVE)
for c, d in spread(Y0, Y1, 1300): g.b.probe((-X, c, -10), (X, d, 460), 40); g.b.cubemap((0, (c + d) / 2, 150), (-X - 20, c, -40), (X + 20, d, 900), 1)
for lo, hi in (((-X - 16, Y0 - 16), (-X, Y1 + 16)), ((X, Y0 - 16), (X + 16, Y1 + 16)), ((-X, Y0 - 16), (X, Y0)), ((-X, Y1), (X, Y1 + 16))): g.block((*lo, -32), (*hi, 40), MARBLE); g.block((*lo, 40), (*hi, 900), "materials/tools/toolsplayerclip.vmat")
for side in (-1, 1): g.block((side * 250 - 6, Y0 + 260, 0), (side * 250 + 6, Y1 - 40, 6), GOLD)
S = [(-210 + 60 * (i % 8), Y0 + 70 + 70 * (i // 8), 4, 90) for i in range(16)]; art.sky(g, (0, (Y0 + Y1) / 2), tint="255 236 214", haze="255 226 190"); g.skylight = ".55"
VIEWS = [f"all -20 {Y0 + 60} 190 6 90", f"all2 0 {Y1 - 200:.0f} 330 14 270"] + VIEWS
if __name__ == "__main__":
    if "--script" not in sys.argv: art.materials(); h.materials(); looks()
    with open(os.path.join(HERE, "pictures", "monsters.txt"), "w", newline="\n") as f: f.write("\n".join(VIEWS) + "\n")
    print(f"{sum(q['tris'] for q in Q.values())} triangles, hall {Y1 - Y0:.0f} long"); g.finish(dict(check=CHECK), S[::2], S[1::2], moon=SUN, sun=(42, 100))

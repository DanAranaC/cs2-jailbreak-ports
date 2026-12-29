"""Test map: the sculpted Dragon head with baked textures, to walk around it. Not a game, not part of the hub. First make the model (NOTES.md), then build.sh dragon"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, heaven as h
from heaven import MARBLE, GOLD, PAVE
def skin():
    """the baked color for the light of CS2, a little lighter than in Blender. Change here, no Blender needed"""
    import numpy as np; from PIL import Image
    d = os.path.join(OUT, "materials", "dragon"); a = (np.asarray(Image.open(os.path.join(d, "skin_color.png")).convert("RGB")).astype("f4") / 255) ** 2.2; l = a @ np.array((.3, .6, .1), "f4"); a = np.clip(l[..., None] + (a - l[..., None]) * 1.05, 0, 1) * np.array((1.12, 1.08, 1.05), "f4"); Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype("u1")).save(os.path.join(d, "skin_game.png"), compress_level=1)
SUN = dict(brightness="3.2", color="255 226 190", skyintensity=".8")
g = Game("dragon"); X0, X1, Y = -460, 800, 500; Z = -10
g.block((X0, -Y, -32), (X1, Y, 0), PAVE)
for lo, hi in (((X0 - 16, -Y - 16), (X0, Y + 16)), ((X1, -Y - 16), (X1 + 16, Y + 16)), ((X0, -Y - 16), (X1, -Y)), ((X0, Y), (X1, Y + 16))): g.block((*lo, -32), (*hi, 40), MARBLE); g.block((*lo, 40), (*hi, 900), "materials/tools/toolsplayerclip.vmat")
k = g.prop("models/dragon/head.vmdl", (0, 0, Z), probed=True); setp(g.E, g.E[k], "solid", 6)
h.torus(g, (-214, 0, 4), 78, 11, (0, 0, 1), GOLD); [h.column(g, -190, s * 330, 0, 280, 26) for s in (-1, 1)]
g.block((250, -170, 0), (420, 170, 112), MARBLE); [g.block((420 + 26 * i, -70, 0), (446 + 26 * i, 70, 98 - 14 * i), PAVE) for i in range(7)]        # balcony: here the eyes of a player are as high as the eyes of the Dragon
g.b.probe((X0, -Y, -10), (X1, Y, 420), 32); mid = (150, 0); art.sky(g, mid, tint="255 236 214", haze="255 226 190"); g.skylight = ".55"; g.b.cubemap((200, -230, 150), (X0 - 20, -Y - 20, -40), (X1 + 20, Y + 20, 900), 1)
S = [(560 + 90 * (i % 3), (-1 if i % 2 else 1) * (130 + 40 * (i // 2)), 4, 180) for i in range(16)]; assert all(abs(q[1]) < Y - 30 for q in S)
CHECK = [["skull", 20, 0, 300, 180], ["neck", -170, 0, 300, 100], ["balcony", 330, 0, 300, 111], ["floor", 600, 300, 300, -1]]        # name, x, y, from, at least so high
VIEWS = ["front 215 -185 200 4 140", "side 95 -480 230 6 101", "balcony 330 0 176 0 180", "ground 260 -330 64 -14 140", "mouth 175 -70 120 -8 155", "eye 75 -105 200 0 122"]
if __name__ == "__main__":
    if "--script" not in sys.argv: art.materials(); h.materials(); skin()
    with open(os.path.join(HERE, "pictures", "dragon.txt"), "w", newline="\n") as f: f.write("\n".join(VIEWS) + "\n")
    g.finish(dict(check=CHECK), S[::2], S[1::2], moon=SUN, sun=(38, 140))

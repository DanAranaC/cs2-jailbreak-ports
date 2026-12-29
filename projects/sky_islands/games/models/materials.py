"""Pictures and materials of the models (normal Python, not Blender).   python materials.py CONTENT_FOLDER"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from colors import GRID, SWATCHES
from art import noise
FOLDER = "materials/sky_models"
def make(out):
    d = os.path.join(out, FOLDER); os.makedirs(d, exist_ok=True); pic = lambda a, n: Image.fromarray(np.clip(a, 0, 255).astype("u1")).save(os.path.join(d, n + ".png"))
    n = 512; soft, fine, warp = noise(n, 61, 2), noise(n, 62, 1.3), noise(n, 63, 1.8); white, gold = np.array((228, 223, 216.)), np.array((214, 158, 58.))
    vein = np.exp(-abs(warp - .5) / .012)[..., None]; thin = np.exp(-abs(soft - .5) / .007)[..., None]; stone = white * (.94 + .08 * soft)[..., None]; stone = stone * (1 - .24 * vein) + np.array((150, 146, 150.)) * .24 * vein; stone = stone * (1 - .45 * thin) + gold * .45 * thin; pic(stone, "marble")
    pic(np.array((252, 176, 48.)) * (.86 + .2 * fine)[..., None], "gold")
    m = 512; c = m // GRID; a = np.full((m, m, 3), 128.); y = (np.arange(c) + .5) / c
    for i, col in SWATCHES.values(): k = (1.06 - .30 * np.clip((y - .22) / .56, 0, 1))[:, None, None]; r, q = divmod(i, GRID); a[r * c:(r + 1) * c, q * c:(q + 1) * c] = np.array(col, float) * k        # light above, darker below
    pic(a, "paint")
    f3 = lambda v: "[%.6f %.6f %.6f 0.000000]" % (v, v, v)
    def lit(name, rough, illum): return f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_vertexlitgeneric.vfx"\n\t"TextureColor"\t\t"{FOLDER}/{name}.png"\n\t"TextureNormal"\t\t"[0.501961 0.501961 0.996078 1.000000]"\n\t"TextureAmbientOcclusion"\t\t"materials/default/default_ao.tga"\n\t"TextureMetalness"\t\t"{f3(0)}"\n\t"TextureRoughness"\t\t"{f3(rough)}"\n\t"F_SPECULAR_DIRECT"\t\t"1"\n\t"F_SPECULAR_INDIRECT"\t\t"1"\n\t"TextureSelfIllumMask"\t\t"{f3(illum)}"\n\t"F_SELF_ILLUM"\t\t"1"\n}}\n'
    unlit = lambda extra: f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n{extra}}}\n'
    files = dict(marble=lit("marble", .3, .22), gold=lit("gold", .3, .5), paint=lit("paint", .6, .42), gem=lit("paint", .08, .8), glow=unlit(f'\t"TextureColor"\t\t"{FOLDER}/paint.png"\n\t"F_BLEND_MODE"\t\t"0"\n'), glass=unlit('\t"TextureColor"\t\t"[0.780000 0.900000 1.000000 1.000000]"\n\t"F_BLEND_MODE"\t\t"1"\n\t"TextureTranslucency"\t\t"[0.300000 0.300000 0.300000 0.000000]"\n'))
    for k, t in files.items():
        with open(os.path.join(d, f"m_{k}.vmat"), "w", newline="\n") as f: f.write(t)
if __name__ == "__main__": make(sys.argv[1])

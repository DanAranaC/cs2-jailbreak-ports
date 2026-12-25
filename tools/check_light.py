"""Reads the light that the last build of an addon calculated and looks for broken numbers.
    python -I tools/check_light.py ADDON        exit code 1 = NaN / infinite values or probe volumes without any light
Uses the uncompressed .exr files that vrad3 leaves in CS2/game/csgo_addons/ADDON/_vrad3 (they belong to the map built last)."""
import glob, os, struct, sys
import numpy as np
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"

def read(path):
    d = open(path, "rb").read(); i = 8; h = {}
    while d[i]: j = d.index(0, i); k = d.index(0, j + 1); s = struct.unpack_from("<I", d, k + 1)[0]; h[d[i:j].decode()] = d[k + 5:k + 5 + s]; i = k + 5 + s
    if h["compression"][0]: raise ValueError(path + " is compressed")
    x0, y0, x1, y1 = struct.unpack("<4i", h["dataWindow"]); W, H = x1 - x0 + 1, y1 - y0 + 1; c = h["channels"]; ch = []; q = 0
    while c[q]: z = c.index(0, q); ch.append((c[q:z].decode(), struct.unpack_from("<i", c, z + 1)[0])); q = z + 17
    out = {n: np.zeros((H, W), np.float32) for n, _ in ch}
    for y, o in enumerate(struct.unpack_from(f"<{H}Q", d, i + 1)):
        o += 8
        for n, t in ch: out[n][y] = np.frombuffer(d, "<f2" if t == 1 else "<f4", W, o); o += W * (2 if t == 1 else 4)
    return out

if __name__ == "__main__":
    D = os.path.join(CS2, "game", "csgo_addons", sys.argv[1], "_vrad3"); atlas = os.path.join(D, "lpv_atlas_ambientcube.exr"); newest = os.path.getmtime(atlas); wrong = 0; files = 0
    for f in [os.path.join(D, "irradiance.exr"), os.path.join(D, "directional_irradiance.exr"), atlas] + sorted(glob.glob(os.path.join(D, "lpv_[0-9]*_ambientcube.exr"))):
        if os.path.getmtime(f) < newest - 2400: continue      # left over from an older build
        im = read(f); files += 1; bad = sum(int((~np.isfinite(v)).sum()) for v in im.values()); top = max(float(np.nanmax(np.where(np.isfinite(v), v, 0))) for n, v in im.items() if n != "A")
        if bad or top <= 0: wrong += 1; print("BAD ", os.path.basename(f), "broken numbers", bad, "brightest", round(top, 3))
    print(files, "light files,", wrong, "bad"); sys.exit(bool(wrong))

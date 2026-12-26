"""Compares the light of the last build with the light that is stored in the original map, at the same places on walls and floors.
    python tools/original_light.py ORIGINAL.bsp ADDON MAP
ratio 1 = as bright as the original (exposure is not included). Needs a finished lit build of MAP as the last build of the addon."""
import glob, lzma, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vmap
from check_light import CS2, read
Y = np.array([.2126, .7152, .0722])

def original(bsp, color=False):
    """points, directions and brightness (1 = a white wall is white; color: red, green, blue) of the lightmaps"""
    d = open(bsp, "rb").read()
    def lump(i):
        o, l = struct.unpack_from("<ii", d, 8 + 16 * i); b = d[o:o + l]
        if b[:4] != b"LZMA": return b
        a, c = struct.unpack_from("<II", b, 4); return lzma.decompress(b[12:17] + struct.pack("<Q", a) + b[17:17 + c], format=lzma.FORMAT_ALONE)
    hdr = not len(lump(8)); L = np.frombuffer(lump(53 if hdr else 8), np.uint8); F = lump(58 if hdr else 7);  # some maps only have HDR light
    TI = lump(6); planes = np.frombuffer(lump(1), "<f4").reshape(-1, 5); V = np.frombuffer(lump(3), "<f4").reshape(-1, 3); ed = np.frombuffer(lump(12), "<u2").reshape(-1, 2); se = np.frombuffer(lump(13), "<i4"); out = []
    for i in range(struct.unpack_from("<i", lump(14), 44)[0]):
        pn, _, _, fe, _, ti, disp = struct.unpack_from("<HBBihhh", F, i * 56); lo = struct.unpack_from("<i", F, i * 56 + 20)[0]; mx, my, sx, sy = struct.unpack_from("<4i", F, i * 56 + 28)
        if lo < 0 or disp >= 0: continue
        n = planes[pn, :3]; e = se[fe]; v0 = V[ed[e][0] if e >= 0 else ed[-e][1]]; lv = np.frombuffer(TI, "<f4", 8, ti * 72 + 32).reshape(2, 4); w, h = sx + 1, sy + 1; q = L[lo:lo + 4 * w * h].reshape(-1, 4)
        s, t = np.meshgrid(np.arange(w), np.arange(h)); A = np.vstack([lv[:, :3], n])
        if abs(np.linalg.det(A)) < 1e-9: continue
        P = np.linalg.solve(A, np.stack([s.ravel() + mx - lv[0, 3], t.ravel() + my - lv[1, 3], np.full(w * h, v0 @ n)])).T; out.append(np.hstack([P, np.tile(n, (w * h, 1)), (q[:, :3] * np.exp2(q[:, 3:].astype(np.int8).astype(float)) / 255 @ (np.eye(3) if color else Y[:, None]))]))
    return np.vstack(out)

def grids(addon, name):
    """the probe volumes in map order: box, voxel size, light[block, x, y, z] with blocks +x +y +z -x -y -z"""
    A = os.path.join(CS2, "game", "csgo_addons", addon, "_vrad3"); t = os.path.getmtime(os.path.join(A, "lpv_atlas_ambientcube.exr")); files = [f for f in sorted(glob.glob(A + "/lpv_[0-9]*_ambientcube.exr")) if os.path.getmtime(f) > t - 2400]
    boxes = []
    for E, x in ((E, x) for E in vmap.parts(os.path.join(CS2, "content", "csgo_addons", addon, "maps", name + ".vmap")) for x in E):
        if x["t"] == "CMapEntity" and vmap.cls(E, x) == "env_combined_light_probe_volume": o = np.array(vmap.origin(x)); boxes.append((o + [float(q) for q in vmap.getp(E, x, "box_mins").split()], o + [float(q) for q in vmap.getp(E, x, "box_maxs").split()], float(vmap.getp(E, x, "voxel_size"))))
    assert len(files) == len(boxes), "the light files do not belong to this map"
    for (lo, hi, v), f in zip(boxes, files):
        im = read(f); a = np.stack([im[c] for c in "RGB"], -1); n = np.maximum(np.ceil((hi - lo) / v), 2).astype(int); known = a.shape[:2] == (7 * n[1], n[0] * n[2])
        if not known: print("skipped a very big volume (its grid was made coarser)", lo.round().tolist(), hi.round().tolist()); continue
        yield lo, hi, v, n, a.reshape(7, n[1], n[2], n[0], 3).transpose(0, 3, 1, 2, 4) @ Y

def measure(P, N, G):
    """light of the build at points P that look into direction N, and the volume each point is in (-1 = none)"""
    e = np.full(len(P), np.nan); vol = np.full(len(P), -1)
    for j in sorted(range(len(G)), key=lambda j: np.prod(G[j][1] - G[j][0])):      # small volumes first
        lo, hi, v, n, g = G[j]; q = P + N * v * .6; m = (vol < 0) & np.all((q > lo) & (q < hi), 1); c = np.clip(((q[m] - lo) / (hi - lo) * n).astype(int), 0, n - 1)
        e[m] = sum(N[m, i] ** 2 * g[np.where(N[m, i] > 0, i, i + 3), c[:, 0], c[:, 1], c[:, 2]] for i in range(3)); vol[m] = j
    return e, vol

if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    O = original(sys.argv[1]); O = O[np.random.default_rng(1).permutation(len(O))[:600000]]; P, N, o = O[:, :3], O[:, 3:6], O[:, 6]; G = list(grids(*sys.argv[2:4])); e, vol = measure(P, N, G)
    k = (vol >= 0) & (e > 1e-4) & (o > .02); r = e / np.maximum(o, 1e-4); print("points", k.sum(), "| match", np.corrcoef(np.log(e[k]), np.log(o[k]))[0, 1].round(3), "| mean light original", o[k].mean().round(3), "now", e[k].mean().round(3), "| ratio 10 25 50 75 90 %", np.percentile(r[k], [10, 25, 50, 75, 90]).round(2))
    for j in range(len(G)):
        m = k & (vol == j)
        if m.sum() > 150: print("room at", ((G[j][0] + G[j][1]) / 2).round().astype(int).tolist(), "original", np.median(o[m]).round(3), "now", np.median(e[m]).round(3), "ratio", np.median(r[m]).round(2))

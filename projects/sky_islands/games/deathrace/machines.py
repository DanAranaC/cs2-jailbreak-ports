"""The shapes of the moving walls (rams) and the turning arms. The materials shine by themselves, so the light is painted: every side gets a tone by its direction.
    python machines.py      makes a preview picture machines.png in the TEMP folder, no map needed"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
STEEL = [(26, 28, 40), (44, 48, 66), (66, 71, 94), (92, 99, 126), (128, 137, 168)]; PURPLE = [(92, 24, 150), (128, 40, 205), (168, 66, 250), (206, 120, 255), (236, 190, 255)]; YELLOW = (255, 190, 40)
TONES = {**{f"steel{i}": c for i, c in enumerate(STEEL)}, **{f"purple{i}": c for i, c in enumerate(PURPLE)}}; HAZARD = "hazard"
def hazard():
    """yellow and dark stripes, darker at the bottom"""
    import numpy as np; from PIL import Image
    y, x = np.mgrid[:128, :128]; k = ((x + y) % 64 < 32)[..., None]; return Image.fromarray(np.clip(np.where(k, YELLOW, (24, 22, 30)) * (1.08 - .4 * y / 128)[..., None], 0, 255).astype("u1"))
def materials():
    for n, c in TONES.items(): glow(n, [v / 255 for v in c])
    glow(HAZARD, picture=hazard())
def tone(n):
    """light from above and a bit from one corner"""
    d = .15 + .62 * max(n[2], 0) - .25 * max(-n[2], 0) + .22 * abs(n[0]) + .1 * abs(n[1]); return max(0, min(4, round(d * 4.6)))
def solid(rings, kind):
    """closed body of rings with the same number of points. kind = steel, purple or hazard"""
    n = len(rings[0]); every = [p for r in rings for p in r]; c = [sum(p[i] for p in every) / len(every) for i in range(3)]; faces = []
    quads = [rings[0], rings[-1]] + [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for a, b in zip(rings, rings[1:]) for i in range(n)]
    for pts in quads:
        v = normal(pts); m = [sum(p[i] for p in pts) / len(pts) - c[i] for i in range(3)]; v = v if sum(a * b for a, b in zip(v, m)) > 0 else [-q for q in v]
        if kind == HAZARD and abs(v[2]) < .5: u = (0, 1, 0, 0) if abs(v[0]) > abs(v[1]) else (1, 0, 0, 0); faces.append((v, pts, HAZARD, (u, (0, 0, -1, max(p[2] for p in every)), 30, max(p[2] for p in every) - min(p[2] for p in every))))
        else: faces.append((v, pts, f"{'steel' if kind == HAZARD else kind}{tone(v)}"))
    return faces
def slab(x0, y0, z0, x1, y1, z1, kind, cut=0):
    """box with cut corners, seen from above, and a cut edge around the top"""
    ring = lambda d, z: [(x0 + cut + d, y0 + d, z), (x1 - cut - d, y0 + d, z), (x1 - d, y0 + cut + d, z), (x1 - d, y1 - cut - d, z), (x1 - cut - d, y1 - d, z), (x0 + cut + d, y1 - d, z), (x0 + d, y1 - cut - d, z), (x0 + d, y0 + cut + d, z)] if cut else [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    return solid([ring(0, z0), ring(0, z1 - cut), ring(cut * .8, z1)] if cut else [ring(0, z0), ring(0, z1)], kind)
def tube(axis, centre, parts, kind, n=12):
    """round body along x, y or z. parts = [(place on the axis, radius), ...]"""
    rings = []
    for a, r in parts:
        ring = []
        for k in range(n): t = math.radians(360 / n * (k + .5)); p = [r * math.cos(t), r * math.sin(t)]; p.insert(axis, a); ring.append(tuple(p[i] + centre[i] for i in range(3)))
        rings.append(ring)
    return solid(rings, kind)
def ram():
    """moves along y. 52 x 80 x 74: the script hits with the same size"""
    out = [slab(-25, -31, 9, 25, 31, 66, "steel", 6), slab(-27, -40, 5, 27, -31.2, 70, HAZARD), slab(-27, 31.2, 5, 27, 40, 70, HAZARD), slab(-26.2, -20, 26, 26.2, 20, 50, "purple"), slab(-14, -14, 66.2, 14, 14, 70, "steel", 2)]
    out += [tube(2, (0, 0, 0), [(70.2, 9), (74, 7), (76, 3)], "purple")] + [tube(0, (0, y, 38), [(-28.5, 8), (28.5, 8)], "steel", 10) for y in (-9, 9)]
    out += [tube(0, (x, y, 7), [(-4, 6.5), (4, 6.5)], "steel", 10) for x in (-15, 15) for y in (-20, 20)] + [tube(0, (0, y, z), [(-26, 2.6), (26, 2.6)], "steel", 6) for y in (-26, 26) for z in (16, 58)]
    return out
def rails(long):
    """what the ram runs on, with an end stop on each side"""
    return [slab(x - 3, -long, .2, x + 3, long, 2, "steel") for x in (-15, 15)] + [slab(-22, s * long - 4, -10, 22, s * long + 4, 12, HAZARD) for s in (-1, 1)]
def arm(long):
    """turns around z. Two round beams with a weight at the end, 25 high: jump over"""
    out = [tube(2, (0, 0, 0), [(.2, 24), (3, 24), (6, 19)], "steel", 16), tube(2, (0, 0, 0), [(6.2, 13), (30, 13), (34, 9)], "steel"), tube(2, (0, 0, 0), [(34.2, 8), (42, 8), (47, 3)], "purple")]
    for s in (-1, 1):
        q = lambda *l: [(s * a, r) for a, r in l]; out += [tube(0, (0, 0, 16), q((12.5, 5), (long - 14, 5)), "steel"), tube(0, (0, 0, 16), q((long - 13.8, 7), (long - 11, 9), (long - 3, 9), (long, 6)), "purple")]
        out += [tube(0, (0, 0, 16), q((a, 6.6), (a + 5, 6.6)), "purple" if i % 2 else "steel") for i, a in enumerate(range(18, int(long) - 20, 11))]
    return out
def turned(bodies, along, at):
    """along = the stage goes along x. Else turned by 90 degrees. at = place"""
    t = (lambda p: (p[0], p[1], p[2])) if along else (lambda p: (-p[1], p[0], p[2])); out = []
    for faces in bodies:
        new = []
        for n, pts, m, *tx in faces:
            pts = [tuple(a + b for a, b in zip(t(p), at)) for p in pts]
            if tx: (u, v, w, h) = tx[0]; u = (*t(u[:3]), 0); u = (*u[:3], -sum(a * b for a, b in zip(u, at))); tx = [(u, (*v[:3], v[3] + at[2]), w, h)]
            new.append((t(n), pts, m, *tx))
        out.append(new)
    return out
def meshes(b, bodies):
    out = []
    for faces in bodies: names = sorted({f[2] for f in faces}); out.append(b.mesh([(f[0], f[1], names.index(f[2]), *f[3:]) for f in faces], [M(n) for n in names], "none"))
    return out
def preview(path, bodies, eye, look, size=(1100, 700)):
    import numpy as np; from PIL import Image
    W, H = size; e = np.array(eye, float); f = np.array(look, float) - e; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); up = np.cross(r, f); img = np.full((H, W, 3), (40, 60, 105), "u1"); depth = np.zeros((H, W)); tex = np.asarray(hazard())
    for faces in bodies:
        for n, pts, m, *tx in faces:
            if np.dot(n, np.array(pts[0]) - e) >= 0: continue
            P = np.array(pts, float); d = (P - e) @ f
            if d.min() < 4: continue
            X = W / 2 + 700 * ((P - e) @ r) / d; Y = H / 2 - 700 * ((P - e) @ up) / d; w = 1 / d
            for i in range(1, len(P) - 1):
                k = [0, i, i + 1]; x, y, z = X[k], Y[k], w[k]; x0, x1, y0, y1 = int(max(0, x.min())), int(min(W - 1, x.max() + 1)), int(max(0, y.min())), int(min(H - 1, y.max() + 1)); area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
                if x1 <= x0 or y1 <= y0 or abs(area) < 1e-6: continue
                gy, gx = np.mgrid[y0:y1, x0:x1]; b1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / area; b2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / area; b0 = 1 - b1 - b2; q = b0 * z[0] + b1 * z[1] + b2 * z[2]; mask = (b0 >= 0) & (b1 >= 0) & (b2 >= 0) & (q > depth[y0:y1, x0:x1])
                if tx: pos = (b0[..., None] * P[0] * z[0] + b1[..., None] * P[i] * z[1] + b2[..., None] * P[i + 1] * z[2]) / q[..., None]; (u, v, tw, th) = tx[0]; c = tex[(((pos @ np.array(v[:3])) + v[3]) / th * 128).astype(int) % 128, (((pos @ np.array(u[:3])) + u[3]) / tw * 128).astype(int) % 128]
                else: c = np.broadcast_to(np.array(TONES.get(m, (255, 196, 60))), (*mask.shape, 3))
                img[y0:y1, x0:x1][mask] = c[mask]; depth[y0:y1, x0:x1][mask] = q[mask]
    Image.fromarray(img).save(path)
if __name__ == "__main__":
    floor = [[(n, pts, "floor") for n, pts, *_ in box((0, -72, -16), (420, 72, 0))]]; scene = floor[:]
    for i, s in enumerate((230, 330)): scene += turned(rails(116), True, (s, 0, 0)) + turned(ram(), True, (s, (-30, 45)[i], 0))
    a = math.radians(35); spin = [[((n[0] * math.cos(a) - n[1] * math.sin(a), n[0] * math.sin(a) + n[1] * math.cos(a), n[2]), [(p[0] * math.cos(a) - p[1] * math.sin(a) + 100, p[0] * math.sin(a) + p[1] * math.cos(a), p[2]) for p in pts], m, *tx) for n, pts, m, *tx in f] for f in arm(64)]
    preview(os.path.join(os.environ["TEMP"], "machines.png"), scene + spin, (-60, -70, 110), (190, 0, 15)); print("ok")

"""Sculpting by script (runs in Blender): soft shapes that melt together (distance field), then scales, folds and cracks pushed into millions of points. Used by dragon_head.py."""
import math
import numpy as np
f4 = np.float32
class Clay:
    """a block of clay, y is mirrored. Only y >= 0 is made"""
    def __init__(self, lo, hi, cell): self.lo, self.cell = np.array(lo, f4), cell; self.ax = [np.arange(lo[a], hi[a] + cell, cell, dtype=f4) for a in range(3)]; self.F = np.full([len(a) for a in self.ax], 12, f4)
    def _box(self, P, pad):
        lo, hi = P.min(0) - pad, P.max(0) + pad; s = [slice(max(0, int((lo[a] - self.ax[a][0]) / self.cell)), max(0, min(len(self.ax[a]), int((hi[a] - self.ax[a][0]) / self.cell) + 2))) for a in range(3)]
        return tuple(s), (self.ax[0][s[0]][:, None, None], self.ax[1][s[1]][None, :, None], self.ax[2][s[2]][None, None, :])
    def add(self, d, s, k, cut=False):
        A = self.F[s]
        if cut: d = -d; h = np.maximum(k - np.abs(A - d), 0) / k; self.F[s] = np.maximum(A, d) + h * h * k * .25
        else: h = np.maximum(k - np.abs(A - d), 0) / k; self.F[s] = np.minimum(A, d) - h * h * k * .25
    def rope(self, pts, k=6, cut=False, smooth=True):
        """tapered rope through (x, y, z, radius)"""
        P = spline(pts, 5) if smooth and len(pts) > 2 else np.array(pts, f4)
        for a, b in zip(P[:-1], P[1:]):
            s, (x, y, z) = self._box(np.array([a[:3], b[:3]]), max(a[3], b[3]) + k + 2)
            if min(q.stop - q.start for q in s) <= 0: continue
            self.add(rope_d(x, y, z, a, b), s, k, cut)
    def blob(self, at, r, k=8, cut=False):
        at, r = np.array(at, f4), np.array(r if np.ndim(r) else (r, r, r), f4); s, (x, y, z) = self._box(np.array([at - r, at + r]), k + 2)
        if min(q.stop - q.start for q in s) <= 0: return
        q = np.sqrt(((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((z - at[2]) / r[2]) ** 2); self.add((q - 1) * r.min(), s, k, cut)
    def mesh(self):
        import openvdb as vdb
        F = np.concatenate([self.F[:, :0:-1], self.F], 1).clip(-6, 6); g = vdb.FloatGrid(6.0); g.copyFromArray(F); p, _, q = g.convertToPolygons(0.0, 0.0) if False else (*[None] * 2, None) if False else _poly(g); o = np.array((self.lo[0], -self.ax[1][-1], self.lo[2]), f4); return p * self.cell + o, q
def _poly(g):
    r = g.convertToPolygons(isovalue=0.0, adaptivity=0.0); return (r[0], None, r[-1])
def rope_d(x, y, z, a, b):
    u = b[:3] - a[:3]; L = float((u * u).sum()) + 1e-6; t = np.clip(((x - a[0]) * u[0] + (y - a[1]) * u[1] + (z - a[2]) * u[2]) / L, 0, 1); return np.sqrt((x - a[0] - t * u[0]) ** 2 + (y - a[1] - t * u[1]) ** 2 + (z - a[2] - t * u[2]) ** 2) - (a[3] + t * (b[3] - a[3]))
def spline(P, n):
    """smooth curve through all points, every column"""
    P = np.array(P, f4); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([out, P[-1]]).astype(f4)
from concurrent.futures import ThreadPoolExecutor
def side_by_side(f):
    """long lists of points in parts at the same time, numpy lets threads run"""
    def g(V, *a, **k):
        if len(V) < 60000: return f(V, *a, **k)
        with ThreadPoolExecutor(6) as p: out = list(p.map(lambda q: f(q, *a, **k), np.array_split(V, 18)))
        return tuple(np.concatenate(q) for q in zip(*out)) if isinstance(out[0], tuple) else np.concatenate(out)
    return g
@side_by_side
def near(V, pts, n=5):
    """for many points: distance to the skin of a rope, way along it 0..1"""
    P = spline(pts, n) if len(pts) > 2 else np.array(pts, f4); best = np.full(len(V), 1e9, f4); foot = np.zeros((len(V), 3), f4); way = np.zeros(len(V), f4); m = len(P) - 1
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        u = b[:3] - a[:3]; t = np.clip(((V - a[:3]) @ u) / (float(u @ u) + 1e-6), 0, 1); o = V - a[:3] - t[:, None] * u; d = np.linalg.norm(o, axis=1) - (a[3] + t * (b[3] - a[3])); q = d < best; best[q] = d[q]; way[q] = (i + t[q]) / m; foot[q] = o[q]
    return best, way, foot
def _hash(I, s): n = (I[:, 0] * 374761393 + I[:, 1] * 668265263 + I[:, 2] * 1440662683 + s * 1274126177) & 0xFFFFFFFF; n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF; return ((n ^ (n >> 16)) & 0xFFFFFF).astype(f4) / 0xFFFFFF
@side_by_side
def cells(V, seed=0, jitter=.85):
    """scales: distance to the nearest and the second nearest middle, and a random number of the own scale"""
    F1 = np.full(len(V), 9, f4); F2 = F1.copy(); C = np.zeros(len(V), f4); B = np.floor(V).astype(np.int64)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                I = B + (dx, dy, dz); d = np.sqrt(sum((I[:, a] + .5 + jitter * (_hash(I, seed + a) - .5) - V[:, a]) ** 2 for a in range(3))); c = _hash(I, seed + 9); q = d < F1; F2 = np.where(q, F1, np.minimum(F2, d)); C = np.where(q, c, C); F1 = np.where(q, d, F1)
    return F1, F2, C
@side_by_side
def noise(V, seed=0, octaves=4):
    out = np.zeros(len(V), f4); amp = 1; tot = 0
    for o in range(octaves):
        B = np.floor(V).astype(np.int64); t = (V - B).astype(f4); t = t * t * (3 - 2 * t); s = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): s = s + _hash(B + (dx, dy, dz), seed + o * 17) * (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
        out += amp * (s * 2 - 1); tot += amp; amp *= .5; V = V * 2.03
    return out / tot
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

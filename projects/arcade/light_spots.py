"""Bright circles on walls: a lamp too close to a surface. Light at the wall point nearest to every lamp against the wall around it.
    python projects/arcade/light_spots.py            the installed build (after light_rooms.py style measuring, from the lightmap)
A circle = more than 1.35 times as bright as the ring around it and at least 0.12 brighter."""
import json, sys; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
import fit_light as F, fit_arcade as A
def near(tr, own, L, far=260.):
    """nearest point of a fixed wall for every lamp: distance, point, normal"""
    V = tr[2]; a, e1, e2 = V[:, 0:3], V[:, 3:6], V[:, 6:9]; n = np.cross(e1, e2); ar = np.linalg.norm(n, axis=1); n = n / (ar[:, None] + 1e-12); lo = np.minimum(np.minimum(a, a + e1), a + e2); hi = np.maximum(np.maximum(a, a + e1), a + e2); out = []
    for p in L:
        k = np.flatnonzero(np.all((lo < p + far) & (hi > p - far), 1) & (ar > 1)); best = (1e9, p, np.array([0, 0, 1.]), -1)
        if len(k):
            q = p - a[k]; d = (q * n[k]).sum(1); w = q - d[:, None] * n[k]; d11, d12, d22 = (e1[k] ** 2).sum(1), (e1[k] * e2[k]).sum(1), (e2[k] ** 2).sum(1); p1, p2 = (w * e1[k]).sum(1), (w * e2[k]).sum(1); D = d11 * d22 - d12 ** 2; u, v = (d22 * p1 - d12 * p2) / D, (d11 * p2 - d12 * p1) / D
            ok = (u > -.001) & (v > -.001) & (u + v < 1.001); m = np.where(ok, np.abs(d), 1e9); j = int(m.argmin())       # straight in front of a wall; edges do not make circles
            if m[j] < 1e8: s = np.sign(d[j]) or 1; best = (m[j], p - d[j] * n[k[j]], n[k[j]] * s, own[k[j]])
        out.append(best)
    return np.array([o[0] for o in out]), np.array([o[1] for o in out]), np.array([o[2] for o in out]), np.array([o[3] for o in out])
def ring(p, n, r):
    t = np.cross(n, [1., 0, 0] if abs(n[0]) < .9 else [0, 1., 0]); t /= np.linalg.norm(t); b = np.cross(n, t); return np.array([p + r * (np.cos(w) * t + np.sin(w) * b) for w in np.arange(12) * np.pi / 6])
if __name__ == "__main__":
    from baked_light import Baked
    tr, own, _ = A.tracer(); Q = json.load(open("projects/arcade/data/lamps.json")); L = np.array([q[:3] for q in Q if q[3] > 0], float); lum = np.array([q[3] for q in Q if q[3] > 0]); fill = np.array([q[7] for q in Q if q[3] > 0]); d, P, N, w = near(tr, own, L); b = Baked("jail_arcade"); c = b.at(P, N); R = []
    for i in range(len(L)): e = b.at(ring(P[i], N[i], max(2.2 * d[i], 40)), np.tile(N[i], (12, 1))); R.append(np.nanmedian(e) if np.isfinite(e).sum() > 2 else np.nan)
    R = np.array(R); bad = (c > 1.35 * R) & (c - R > .12); print("lamps", len(L), "measured", int((np.isfinite(c) & np.isfinite(R)).sum()), "| circles", int(bad.sum()), "of old lamps", int((bad & (fill == 0)).sum()), "of fill lamps", int((bad & (fill == 1)).sum()))
    for a, z in ((0, 16), (16, 32), (32, 48), (48, 64), (64, 96), (96, 140), (140, 260)): m = (d >= a) & (d < z); print(f"  {a:3d} to {z:3d} units from a wall: {m.sum():4d} lamps, {int((bad & m).sum()):4d} circles, brightest {np.nanmax(np.where(bad & m, c / R, 0)) if m.any() else 0:.1f} times the wall around it")
    for i in np.argsort(-np.where(bad, c - R, -9))[:14]: print(L[i].round().astype(int).tolist(), "wall", round(d[i]), "lumens", lum[i], "fill" if fill[i] else "old", "light %.2f around %.2f" % (c[i], R[i]))

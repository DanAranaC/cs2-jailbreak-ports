"""Step 1: python projects/arcade/fit_arcade.py prepare   traces the light of all lamps (scratch file C:/Joao/arcade_import/fit.npz)
Step 2: python projects/arcade/fit_arcade.py solve [refine]         data/lamps.json: position -> lumens (fix_light9.py puts them in the map)"""
import os, sys, time; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
import original_light as C, fit_light as F
from shadow_owner import scene, SUN
BSP = "work/arcade/bsp/jb_arcade_b6.bsp"; OUT = "C:/Joao/arcade_import/fit.npz"; SIZE = 16.
def tracer():
    T, own, names, lamps = scene(); k = own <= 0; tr = F.bvh(T[k]); return tr, own[k][tr[3]], lamps
def places(tr, own, cap=52000):
    O = C.original(BSP); g = np.random.default_rng(2); O = O[g.permutation(len(O))]; q = np.round(O[:, 3:6] * 3).astype(int); cell = np.floor(O[:, :3] / 40).astype(int)
    _, i = np.unique(np.hstack([cell, q]), axis=0, return_index=True); O = O[i]; P, N, o = O[:, :3], O[:, 3:6], O[:, 6]
    d, w = F.cast(*tr[:3], P + N, -N, 3.); ok = (w >= 0) & (own[np.maximum(w, 0)] == 0); print("places", len(ok), "on a wall of the port", ok.sum()); P, N, o = P[ok], N[ok], o[ok]
    k = g.permutation(len(P))[:cap]; return P[k], N[k], o[k]
if __name__ == "__main__" and sys.argv[1:] == ["prepare"]:
    t = time.time(); say = lambda *a: print(f"{time.time() - t:5.0f} s", *a, flush=True); tr, own, lamps = tracer(); say("triangles", len(own)); P, N, o = places(tr, own); say("places", len(P))
    # fill lamps: half way between a surface and the one across from it, in open air
    d, w = F.cast(*tr[:3], P + N, N, 700.); Q = P + N * (np.minimum(d, 500) / 2)[:, None]; ok = d > 130; Q = Q[ok]; dirs = np.array([[a, b, c] for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c], float); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    free = np.full(len(Q), 1e9)
    for v in dirs: free = np.minimum(free, F.cast(*tr[:3], Q, np.tile(v, (len(Q), 1)), 400.)[0])
    Q = Q[free > 60]; free = free[free > 60]; Q = Q[np.argsort(-free)]; keep = []; from scipy.spatial import cKDTree
    kd = cKDTree(Q); dead = np.zeros(len(Q), bool); near = np.array([len(x) for x in cKDTree(lamps[:, :3]).query_ball_point(Q, 90)]) > 0; dead |= near
    for i in range(len(Q)):
        if not dead[i]: keep.append(i); dead[kd.query_ball_point(Q[i], 230)] = True
    fill = Q[keep]; L = np.vstack([lamps[:, :3], fill]); say("lamps", len(lamps), "possible fill lamps", len(fill))
    M = F.direct(*tr[:3], P, N, L, SIZE, 6000.); say("light traced", M.nbytes // 2**20, "MB"); G = F.bounce(tr, P, N); say("bounces traced")
    S = np.array(SUN); c = (N @ S).clip(0); _, w = F.cast(*tr[:3], P + N, np.tile(S, (len(P), 1)), 40000.); sun = c * (own[np.maximum(w, 0)] == -1) * (w >= 0)
    from scipy.sparse import save_npz; save_npz(OUT.replace("fit", "fit_bounce"), G); np.savez(OUT, P=P, N=N, o=o, L=L, n=len(lamps), M=M, sun=sun, now=lamps[:, 3], rng=lamps[:, 4]); say("done")

K, RHO, SUNLIT = 5.6, .4, 2.2       # measured on light8 with baked_light.py: light = K * lumens * cos / distance^2, walls give back 40%
def goal(o): return np.where(o > 1, 1 + (o - 1) * .45, o)       # the very bright places (up to 3.5) were cut to white by the old screen; João: "strafe too bright"
def colors(L):       # of the old lamps, in the order of fit.npz
    import json, re; c = {}
    for q in re.findall(r"\nentity\n\{(.*?)\n\}", open("work/arcade/source/jb_arcade_b6.original.vmf", encoding="latin1").read(), re.S):
        if re.search(r'"classname" "light(_spot)?"', q): c[tuple(float(x) for x in re.search(r'"origin" "([^"]*)"', q)[1].split())] = [float(x) for x in re.search(r'"_light" "([^"]*)"', q)[1].split()[:3]]
    from scipy.spatial import cKDTree; k = list(c); d, i = cKDTree(np.array(k)).query(L); print("lamps moved off a wall:", int((d > 1).sum()), "farthest", d.max().round()); return np.array([c[k[j]] for j in i])
if __name__ == "__main__" and sys.argv[1:2] == ["solve"]:
    import json; from scipy.sparse import load_npz; t = time.time()
    z = np.load(OUT); P, N, o, L, M, sun, now, n = [z[k] for k in ("P", "N", "o", "L", "M", "sun", "now", "n")]; G = load_npz(OUT.replace("fit", "fit_bounce")).astype(np.float32); C0 = colors(L[:n])
    lum = lambda c: (c / 255) ** 2.2 @ C.Y; share = M[:, :n] * now; near = np.array([int(np.argmax(share[M[:, j] > 0].sum(0))) if (M[:, j] > 0).any() else 0 for j in range(n, len(L))]); col = np.vstack([C0, C0[near]]); hue = lum(col) / lum(np.array([255., 239, 202]))
    A = M * (K * hue).astype(np.float32); D0 = A; s = (sun * SUNLIT).astype(np.float32); q, qs = A, s; add = np.zeros_like(s)
    for _ in range(3): q = RHO * (G @ q); A = A + q; qs = RHO * (G @ qs); add = add + qs
    print("light with bounces %.0f s" % (time.time() - t)); T = goal(o); T0 = T
    if "refine" in sys.argv:       # the build of the last lamps (light_rooms.py wrote measured.npy) against what was calculated for them. Always starts from the same build, so it can be run again
        y = np.load(OUT.replace("fit.", "solved_light9.")); e = np.load(OUT.replace("fit.npz", "measured.npy")); c = np.where(np.isfinite(e) & (e > .01) & (y["new"] > .01), (y["new"] * 1.08 + .03) / (np.nan_to_num(e) + .03), 1); T = T * np.clip(c, .6, 1.5) / 1.08; print("correction 10 50 90 %", np.percentile(c, [10, 50, 90]).round(2))
    ok = (sun == 0) & (A.max(1) > 0); w = (1 / (T + .12) * ok).astype(np.float32); B = A * w[:, None]; b = ((T - add).clip(0) * w)
    tr, own, _ = tracer(); dirs = np.random.default_rng(0).normal(size=(40, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; free = np.full(len(L), 1e9)
    for v in dirs: free = np.minimum(free, F.cast(*tr[:3], L, np.tile(v, (len(L), 1)), 3000.)[0])
    seen = (M > 0).sum(0); local = (M * T[:, None].astype(np.float32)).sum(0) / np.maximum(M.sum(0), 1e-12); high = np.where(seen > 8, np.maximum(.7, 1.7 * local) * np.maximum(free, 24) ** 2 / K / hue, 0); high[:n] = np.where(seen[:n] > 8, high[:n], 0)
    x = np.zeros(len(L)); high = high.astype(float); m = T > .03
    for turn in range(3):       # weights again after every turn, so that half as bright and twice as bright count the same
        if turn: w = (ok / np.sqrt((T + .06) * (np.clip(A @ x + add, T / 4, T * 4) + .06))).astype(np.float32); B = A * w[:, None]; b = (T - add).clip(0) * w
        H = (B.T @ B).astype(float); r = (B.T @ b.astype(np.float32)).astype(float); d = np.trace(H) / len(H); H[np.diag_indices(len(H))] += d * 1e-3; r[n:] -= .001 * np.sqrt(np.diag(H)[n:]) * len(P) ** .5
        x = F.nnls(H, r, x, np.zeros(len(L)), high, 150); print("  turn", turn, "%.0f s" % (time.time() - t), np.percentile((A @ x + add)[ok & m] / T[ok & m], [10, 25, 50, 75, 90]).round(2), flush=True)
    x[x < 12] = 0; print("lamps on %d of %d, fill lamps %d, lumens 50 90 100 %%" % ((x[:n] > 0).sum(), n, (x[n:] > 0).sum()), np.percentile(x[x > 0], [50, 90, 100]).round())
    x0 = np.concatenate([now, np.zeros(len(L) - n)])
    for name, v in (("now", x0), ("new", x)):
        e = A @ v + add; m = ok & (T > .03); q = e[m] / T[m]; print(name, "match", np.corrcoef(np.log(e[m] + .01), np.log(T[m]))[0, 1].round(3), "ratio 5 10 25 50 75 90 95 %", np.percentile(q, [5, 10, 25, 50, 75, 90, 95]).round(2))
    np.savez(OUT.replace("fit.", "solved."), x=x, new=A @ x + add, old=A @ x0 + add, T=T0, free=free); json.dump([[*L[j].round(2).tolist(), round(float(x[j])), *col[j].astype(int).tolist(), int(j >= n)] for j in range(len(L)) if x[j] > 0 or j < n], open("projects/arcade/data/lamps.json", "w", newline="\n"), separators=(",", ":"))

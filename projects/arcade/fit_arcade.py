"""Step 1: python projects/arcade/fit_arcade.py prepare   traces the light of all lamps (scratch file C:/Joao/arcade_import/fit.npz)
Step 2: python projects/arcade/fit_arcade.py solve [refine]         data/lamps.json: position -> lumens (fix_light9.py puts them in the map)"""
import os, sys, time; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
import original_light as C, fit_light as F
from shadow_owner import scene, SUN
BSP = "work/arcade/bsp/jb_arcade_b6.bsp"; OUT = "C:/Joao/arcade_import/fit.npz"; SIZE = 16.
def tracer():
    T, own, names, lamps = scene(); k = own <= 0; tr = F.bvh(T[k]); return tr, own[k][tr[3]], lamps
OLD = "C:/Joao/arcade_import/fit_light9.npz"      # the lamps of the original as they were before fix_light9.py (the map has the new ones now)
ROOM = 110.      # a lamp nearer to a wall makes a bright circle on it (play test 9: 624 circles, light_spots.py)
def places(tr, own, cap=52000):
    O = C.original(BSP); g = np.random.default_rng(2); O = O[g.permutation(len(O))]; q = np.round(O[:, 3:6] * 3).astype(int); cell = np.floor(O[:, :3] / 40).astype(int)
    _, i = np.unique(np.hstack([cell, q]), axis=0, return_index=True); O = O[i]; P, N, o = O[:, :3], O[:, 3:6], O[:, 6]
    d, w = F.cast(*tr[:3], P + N, -N, 3.); ok = (w >= 0) & (own[np.maximum(w, 0)] == 0); print("places", len(ok), "on a wall of the port", ok.sum()); P, N, o = P[ok], N[ok], o[ok]
    k = g.permutation(len(P))[:cap]; return P[k], N[k], o[k]
if __name__ == "__main__" and sys.argv[1:] == ["prepare"]:
    t = time.time(); say = lambda *a: print(f"{time.time() - t:5.0f} s", *a, flush=True); tr, own, lamps = tracer(); say("triangles", len(own)); P, N, o = places(tr, own); say("places", len(P))
    import light_spots as S; from scipy.spatial import cKDTree; z = np.load(OLD); n = int(z["n"]); first = z["L"][:n].copy(); now, rng = z["now"], z["rng"]
    # old lamps: away from the nearest wall, up to ROOM units or half way to the wall across
    lamps = first.copy()
    for turn in range(3):
        d, q, m, _ = S.near(tr, own, lamps); k = d < ROOM; across = F.cast(*tr[:3], q[k] + m[k], m[k], 2000.)[0] + 1; go = np.minimum(ROOM, across / 2) - d[k]; lamps[k] += m[k] * np.maximum(go, 0)[:, None]
    d = S.near(tr, own, lamps)[0]; say("old lamps moved", int((np.linalg.norm(lamps - first, axis=1) > 1).sum()), "still nearer than 60:", int((d < 60).sum()))
    # fill lamps: half way between a surface and the one across from it, in open air. The true distance to a wall counts: rays from a lamp that stands on a wall do not see that wall
    d, w = F.cast(*tr[:3], P + N, N, 700.); Q = P + N * (np.minimum(d, 500) / 2)[:, None]; Q = Q[d > 160]; cell = np.unique(np.floor(Q / 40).astype(int), axis=0, return_index=True)[1]; Q = Q[cell]; free = S.near(tr, own, Q)[0]; Q, free = Q[free > 76], free[free > 76]; Q = Q[np.argsort(-np.minimum(free, 260))]; keep = []
    kd = cKDTree(Q); dead = np.array([len(x) for x in cKDTree(lamps).query_ball_point(Q, 90)]) > 0
    for i in range(len(Q)):
        if not dead[i]: keep.append(i); dead[kd.query_ball_point(Q[i], 200)] = True
    fill = Q[keep]; L = np.vstack([lamps, fill]); say("lamps", n, "possible fill lamps", len(fill))
    # the wall in front of every lamp is measured too, with the light that the original has there
    d, q, m, w = S.near(tr, own, L); wall = d.copy(); O = C.original(BSP); e, i = cKDTree(np.hstack([O[:, :3], O[:, 3:6] * 100])).query(np.hstack([q, m * 100])); k = (d < 260) & (e < 40) & (w == 0); at = np.full(len(L), -1); at[k] = len(P) + np.arange(k.sum()); P, N, o = np.vstack([P, q[k]]), np.vstack([N, m[k]]), np.concatenate([o, O[i[k], 6]]); say("wall points in front of lamps", int(k.sum()))
    M = F.direct(*tr[:3], P, N, L, SIZE, 6000.); say("light traced", M.nbytes // 2**20, "MB"); G = F.bounce(tr, P, N); say("bounces traced")
    S = np.array(SUN); c = (N @ S).clip(0); _, w = F.cast(*tr[:3], P + N, np.tile(S, (len(P), 1)), 40000.); sun = c * (own[np.maximum(w, 0)] == -1) * (w >= 0)
    from scipy.sparse import save_npz; save_npz(OUT.replace("fit", "fit_bounce"), G); np.savez(OUT, P=P, N=N, o=o, L=L, n=n, M=M, sun=sun, now=now, rng=rng, first=first, wall=wall, at=at); say("done")

K, RHO, SUNLIT = 5.6, .4, 2.2       # measured on light8 with baked_light.py: light = K * lumens * cos / distance^2, walls give back 40%
def goal(o): return np.where(o > 1, 1 + (o - 1) * .45, o)       # the very bright places (up to 3.5) were cut to white by the old screen; João: "strafe too bright"
def colors(L):       # of the old lamps, in the order of fit.npz
    import json, re; c = {}
    for q in re.findall(r"\nentity\n\{(.*?)\n\}", open("work/arcade/source/jb_arcade_b6.original.vmf", encoding="latin1").read(), re.S):
        if re.search(r'"classname" "light(_spot)?"', q): c[tuple(float(x) for x in re.search(r'"origin" "([^"]*)"', q)[1].split())] = [float(x) for x in re.search(r'"_light" "([^"]*)"', q)[1].split()[:3]]
    from scipy.spatial import cKDTree; k = list(c); d, i = cKDTree(np.array(k)).query(L); print("lamps moved off a wall:", int((d > 1).sum()), "farthest", d.max().round()); return np.array([c[k[j]] for j in i])
if __name__ == "__main__" and sys.argv[1:2] == ["solve"]:
    import json; from scipy.sparse import load_npz; t = time.time()
    z = np.load(OUT); P, N, o, L, M, sun, now, n = [z[k] for k in ("P", "N", "o", "L", "M", "sun", "now", "n")]; G = load_npz(OUT.replace("fit", "fit_bounce")).astype(np.float32); C0 = colors(z["first"]); wall, at = z["wall"], z["at"]
    lum = lambda c: (c / 255) ** 2.2 @ C.Y; share = M[:, :n] * now; near = np.array([int(np.argmax(share[M[:, j] > 0].sum(0))) if (M[:, j] > 0).any() else 0 for j in range(n, len(L))]); col = np.vstack([C0, C0[near]]); hue = lum(col) / lum(np.array([255., 239, 202]))
    A = M * (K * hue).astype(np.float32); D0 = A; s = (sun * SUNLIT).astype(np.float32); q, qs = A, s; add = np.zeros_like(s)
    for _ in range(3): q = RHO * (G @ q); A = A + q; qs = RHO * (G @ qs); add = add + qs
    print("light with bounces %.0f s" % (time.time() - t)); T = goal(o); T0 = T
    if "refine" in sys.argv:       # the build of the last lamps (light_rooms.py wrote measured.npy) against what was calculated for them. Always starts from the same build, so it can be run again
        y = np.load(OUT.replace("fit.", "solved_light12.")); e = np.load(OUT.replace("fit.npz", "measured_light12.npy")); c = np.ones(len(T)); m = len(e); c[:m] = np.where(np.isfinite(e) & (e > .01) & (y["new"] > .01), (y["new"] * 1.08 + .03) / (np.nan_to_num(e) + .03), 1); T = T * np.clip(c, .7, 1.3) / 1.08; print("correction 10 50 90 %", np.percentile(c, [10, 50, 90]).round(2))
    ok = (sun == 0) & (A.max(1) > 0); w = (1 / (T + .12) * ok).astype(np.float32); B = A * w[:, None]; b = ((T - add).clip(0) * w)
    tr, own, _ = tracer(); dirs = np.random.default_rng(0).normal(size=(40, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; free = np.full(len(L), 1e9)
    for v in dirs: free = np.minimum(free, F.cast(*tr[:3], L, np.tile(v, (len(L), 1)), 3000.)[0])
    seen = (M > 0).sum(0); local = (M * T[:, None].astype(np.float32)).sum(0) / np.maximum(M.sum(0), 1e-12); high = np.where(seen > 8, np.maximum(.7, 1.7 * local) * np.maximum(free, 24) ** 2 / K / hue, 0); 
    peak = np.interp(wall, [40, 140, 260], [.2, .3, 1.]) * np.where(at >= 0, np.maximum(T[np.maximum(at, 0)], .8 * np.minimum(local, 3 * T[np.maximum(at, 0)] + .1)), local); high = np.minimum(high, np.where(wall < 260, np.maximum(peak, .03) * np.maximum(wall, 16) ** 2 / K / hue, 1e9)); high[:n] = np.where(seen[:n] > 8, high[:n], 0)        # no circles: straight in front of a lamp its own light is at most 20 to 30% of the light there
    x = np.zeros(len(L)); high = high.astype(float); m = T > .03
    for turn in range(3):       # weights again after every turn, so that half as bright and twice as bright count the same
        if turn: w = (ok / np.sqrt((T + .06) * (np.clip(A @ x + add, T / 4, T * 4) + .06))).astype(np.float32); B = A * w[:, None]; b = (T - add).clip(0) * w
        H = (B.T @ B).astype(float); r = (B.T @ b.astype(np.float32)).astype(float); d = np.trace(H) / len(H); H[np.diag_indices(len(H))] += d * 1e-3; r[n:] -= .001 * np.sqrt(np.diag(H)[n:]) * len(P) ** .5
        x = F.nnls(H, r, x, np.zeros(len(L)), high, 150); print("  turn", turn, "%.0f s" % (time.time() - t), np.percentile((A @ x + add)[ok & m] / T[ok & m], [10, 25, 50, 75, 90]).round(2), flush=True)
    x[x < 12] = 0; print("lamps on %d of %d, fill lamps %d, lumens 50 90 100 %%" % ((x[:n] > 0).sum(), n, (x[n:] > 0).sum()), np.percentile(x[x > 0], [50, 90, 100]).round())
    x0 = np.concatenate([now, np.zeros(len(L) - n)])
    for name, v in (("now", x0), ("new", x)):
        e = A @ v + add; m = ok & (T > .03); q = e[m] / T[m]; print(name, "match", np.corrcoef(np.log(e[m] + .01), np.log(T[m]))[0, 1].round(3), "ratio 5 10 25 50 75 90 95 %", np.percentile(q, [5, 10, 25, 50, 75, 90, 95]).round(2))
    np.savez(OUT.replace("fit.", "solved."), x=x, hue=hue, new=A @ x + add, old=A @ x0 + add, T=T0, free=free); json.dump([[*L[j].round(2).tolist(), round(float(x[j])), *col[j].astype(int).tolist(), int(j >= n), *(z["first"][j].round(2).tolist() if j < n else [])] for j in range(len(L)) if x[j] > 0 or j < n], open("projects/arcade/data/lamps.json", "w", newline="\n"), separators=(",", ":"))

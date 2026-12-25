"""Corrects every lamp with the light that is stored in the original map (PC felipe, after a lit build).
    python fit_lamps.py          writes lamps.json next to this file: position of the lamp -> factor. build_full.py uses it
A lamp is judged by the places where it gives a good part of the light. Run it again after the next build: the factors are multiplied, so it gets closer each time."""
import json, os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import original_light as C
BSP, ADDON, MAP, WORK = r"C:\Users\joaoc\Downloads\jb_undertale\bsp\jb_undertale_v1c.bsp", "jail_undertale", "jb_undertale", r"C:\Joao\undertale_import"
STAMP = os.path.join(WORK, "lamps_fitted.txt"); build = str(os.path.getmtime(os.path.join(C.CS2, "game", "csgo_addons", ADDON, "_vrad3", "lpv_atlas_ambientcube.exr")))
if os.path.exists(STAMP) and open(STAMP).read() == build: sys.exit("This build was already used for a correction. A second time would count double: build again first.")
O = C.original(BSP); O = O[np.random.default_rng(1).permutation(len(O))[:350000]]; P, N, o = O[:, :3], O[:, 3:6], O[:, 6]; e, vol = C.measure(P, N, list(C.grids(ADDON, MAP)))
deep = (P[:, 2] > -5000) & (P[:, 2] < -600); e = np.where(deep, e / 1.5, e)     # build_full.py makes these rooms 1.5 times brighter on purpose
k = (vol >= 0) & (o > .03) & (o < .97) & (e > .004); P, N, o, e = P[k], N[k], o[k], e[k]     # .99 and more = faces without any light in the original
K = [x for x in map(dict, pickle.load(open(os.path.join(WORK, "map.pkl"), "rb"))["ents"]) if x["classname"] == "light"]; L = np.array([[float(q) for q in x["origin"].split()[:3]] for x in K]); S = np.array([float(x["_light"].split()[3]) for x in K])
def share(j):
    d = L[j] - P; r2 = (d ** 2).sum(1); return np.where(r2 < 700 ** 2, S[j] * np.maximum(0, (d * N).sum(1)) / np.maximum(r2, 900) ** 1.5, 0)
total = np.full(len(P), 1e-9)
for j in range(len(L)): total += share(j)
path = os.path.join(HERE, "lamps.json"); old = json.load(open(path)) if os.path.exists(path) else {}; new = {}; F = []
for j in range(len(L)):
    w = share(j) / total; m = w > .2; key = " ".join(f"{q:g}" for q in L[j])
    f = 1.0
    if m.sum() >= 40:
        r = np.log(o[m] / e[m]); i = np.argsort(r); cw = np.cumsum(w[m][i]); f = float(np.exp(np.clip(r[i][np.searchsorted(cw, cw[-1] / 2)], np.log(.5), np.log(2))))
    if abs(L[j][0] + 640) < 140 and abs(L[j][1] - 2300) < 140 and abs(L[j][2] - 45.35) < 1: f = 1.0     # the lamps of 9 Colors have their own rule
    F.append(f); new[key] = round(min(3, max(.33, old.get(key, 1) * f ** .85)), 3)
json.dump(new, open(path, "w", newline="\n"), indent=0); open(STAMP, "w").write(build); F = np.array(F); print("lamps", len(F), "not judged", int((F == 1).sum()), "| correction 10 50 90 %", np.percentile(F, [10, 50, 90]).round(2))
for t, a in (("armory", (-3824, 1024, 256)), ("9 colors", (-640, 2300, 45)), ("surf start", (-440, 2904, 112)), ("red tunnel", (-3056, -176, 110)), ("volleyball", (1056, 3544, 478))): j = int(np.argmin(np.linalg.norm(L - a, axis=1))); print(" ", t, round(float(F[j]), 2))

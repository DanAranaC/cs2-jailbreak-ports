"""Finds camera places in a studied map: the cells, the guards, and every group of buttons, doors and teleports (= a game). Looks from where the view is long and free.
    python projects/sky_islands/research/views.py STUDY_FOLDER NAME ...     writes NAME_views.txt, lines for tools/cs2_shots.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../../../tools")]; import source2 as s2; from study import MAPS, vec
import numpy as np
GAMES = {"func_button": 1, "info_teleport_destination": 1, "func_door": .5, "func_rotating": 2, "trigger_push": 1, "func_tracktrain": 1, "func_breakable": .3, "point_worldtext": .5, "trigger_hurt": 1}
def views(out, name, most=11):
    f = s2.files(MAPS[name]); E = json.load(open(f"{out}/{name}_ents.json", encoding="utf8")); T3 = []
    for k, a, p, t in s2.shapes(f):
        if "playerclip" in a[1] and "ladder" not in a[1]: continue
        if t is not None and len(t): T3.append(p[t])
    tri = np.concatenate(T3).astype("f4"); R = np.random.default_rng(5); c = tri.mean(1); half = np.abs(tri - c[:, None]).max((1, 2))
    at = lambda *n: np.array([vec(e["origin"]) for e in E if e.get("classname") in n and e.get("origin")]).reshape(-1, 3); T, G = at("info_player_terrorist"), at("info_player_counterterrorist")
    P = np.array([[*vec(e["origin"]), GAMES[e["classname"]]] for e in E if e.get("classname") in GAMES and e.get("origin")]); goals = [("cells", np.median(T, 0)), ("guards", np.median(G, 0))]; left = P.copy()
    while len(goals) < most and len(left): D = np.linalg.norm((left[:, None, :3] - left[None, :, :3]) * (1, 1, 2), axis=2); w = (np.exp(-(D / 450) ** 2) * left[:, 3]).sum(1); m = int(w.argmax()); q = left[m, :3]; near = np.linalg.norm(left[:, :3] - q, axis=1) < 900; far = min(np.linalg.norm(q - g[1]) for g in goals); far > 500 and goals.append((f"g{len(goals) - 1:02d}", left[near, :3].mean(0) * .5 + q * .5)); left = left[~near]
    lines, cams = [], []
    for n, goal in goals:
        k = np.linalg.norm(c - goal, axis=1) - half < 2600; t = tri[k]; a, e1, e2 = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        def ray(o, d):
            p = np.cross(d, e2); det = (e1 * p).sum(1); ok = np.abs(det) > 1e-6; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - a; u = (s * p).sum(1) * inv; q = np.cross(s, e1); v = (q @ d) * inv; h = (e2 * q).sum(1) * inv; h = h[ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (h > 1)]; return min(2600, h.min()) if len(h) else 2600
        best = (-1, None); real = P[:, :3] if n[0] == "g" else T if n == "cells" else G; near = real[np.argsort(np.linalg.norm(real - goal, axis=1))[:5]]        # begin where something of the game stands: that is surely inside the map
        for o in near:
            o = o + (0, 0, 56)
            for b in np.arange(0, 6.28, .524):
                d = np.array((np.cos(b), np.sin(b), .16)); far = min(ray(o, d) - 40, 950)
                if far < 120: continue
                e = o + d * far
                if any(np.linalg.norm(e - q) < 500 for q in cams): continue
                w0 = np.arctan2(-d[1], -d[0]); free = [ray(e, np.array((np.cos(w0 + q), np.sin(w0 + q), -.14))) for q in (-.6, -.3, 0, .3, .6)]; score = np.minimum(free, 1700).mean() + far * .5
                if score > best[0]: best = (score, (*e, 10, np.degrees(w0)))
        if best[1]: cams.append(np.array(best[1][:3])); lines.append(f"{n} " + " ".join(f"{v:.0f}" for v in best[1]))
    open(f"{out}/{name}_views.txt", "w", newline="\n").write("\n".join(lines) + "\n"); return len(lines)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as p:
        for n, j in [(n, p.submit(views, sys.argv[1], n)) for n in sys.argv[2:]]:
            try: print(n, j.result(), end="  ")
            except Exception as e: print(n, "FAILED", type(e).__name__, str(e)[:150])

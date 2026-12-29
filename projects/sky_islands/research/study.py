"""Measures other jailbreak maps (installed Workshop maps): numbers, and a drawing from above with spawns, buttons, teleports and doors. Ideas and numbers only, nothing is copied.
    python projects/sky_islands/research/study.py OUT_FOLDER [NAME ...]"""
import json, os, re, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../../tools")); import source2 as s2
import numpy as np
from PIL import Image, ImageDraw
MAPS = dict(clouds=3167607235, peanut=3159325908, moti2=3306672714, vipinthemix=3700528976, electric=3693480728, electric_revamp=3862083975, undertale=3863602033, arcade=3863589575, san_palmora=3411227703, oasis=3302389136, overcooked=3393471328, umbrella=3178491871, spy_v_spy=3556036667, quake=3640526260, renegade=3396219716, minecraft=3434437950)
def vec(v): return [float(x) for x in (v if isinstance(v, (list, tuple)) else str(v).split())][:3]
def study(name, out):
    f = s2.files(MAPS[name]); E = s2.entities(f); S = s2.shapes(f); C = Counter(e.get("classname") for e in E); at = lambda *c: [vec(e["origin"]) for e in E if e.get("classname") in c and e.get("origin")]
    T, G = at("info_player_terrorist"), at("info_player_counterterrorist"); mid = np.median(T, 0) if T else np.zeros(3)
    tri = []; walk = lambda a: "sky" not in a[1] and "playerclip" not in a[1] and not (a[1] and set(a[1]) <= {"npcclip", "passbullets"})
    for k, a, p, t in S:
        if k == "mesh" and t is not None and walk(a): tri.append(p[t])
    tri = np.concatenate(tri) if tri else np.zeros((0, 3, 3)); hull = [p for k, a, p, t in S if k == "hull" and walk(a)]
    top = []        # older maps keep every wall as its own convex shape: its outline from above, at its highest point
    for p in hull:
        q = p[np.lexsort((p[:, 1], p[:, 0]))]; H = []
        for part in (q, q[::-1]):
            m = len(H)
            for v in part:
                while len(H) - m > 1 and (H[-1][0] - H[-2][0]) * (v[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (v[0] - H[-2][0]) <= 0: H.pop()
                H.append(v)
            H.pop()
        if len(H) > 2 and np.ptp(p[:, 0]) < 12000: o = np.array(H); o = np.c_[o[:, :2], np.full(len(o), p[:, 2].max())]; top.append(o)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; flat = tri[(n[:, 2] > .7 * 2 * np.maximum(ar, 1e-6)) & (ar > 1)] if len(tri) else tri
    r = dict(map=f["name"], entities=len(E), spawns_t=len(T), spawns_ct=len(G), t_middle=[round(float(v)) for v in mid], t_box=[round(float(v)) for v in np.ptp(T, 0)] if T else None, ct_middle=[round(float(v)) for v in np.median(G, 0)] if G else None, kinds=dict(C.most_common(45)), names={})
    pts = np.concatenate([np.array(q) for q in (T, G, at("func_button", "trigger_teleport", "info_teleport_destination", "func_door")) if q]) if C["func_button"] else np.array([vec(e["origin"]) for e in E if e.get("origin") and "light" not in str(e.get("classname"))]); lo, hi = np.percentile(pts, 1, 0) - 1200, np.percentile(pts, 99, 0) + 1200; r["used_box"] = [[round(float(v)) for v in lo], [round(float(v)) for v in hi]]
    json.dump(E, open(f"{out}/{name}_ents.json", "w", encoding="utf8"), default=lambda o: str(o)[:200], indent=0); json.dump(r, open(f"{out}/{name}.json", "w"), indent=1)
    # from above: height as brightness. ALL = roofs too, CUT = everything over the cells taken away
    for tag, zmin, zmax in (("all", -1e9, 1e9), ("cells", mid[2] - 700, mid[2] + 70)):
        W = 1700; k = W / max(hi[0] - lo[0], hi[1] - lo[1]); w, h = int((hi[0] - lo[0]) * k), int((hi[1] - lo[1]) * k); q = flat[(flat[:, :, 2].max(1) < zmax) & (flat[:, :, 2].min(1) > zmin)]
        q = q[np.argsort(q[:, :, 2].mean(1))]; L = [(float(t[:, 2].mean()), t) for t in q] + [(float(t[0, 2]), t) for t in top if zmin < t[0, 2] < zmax]; L.sort(key=lambda t: t[0]); z = np.array([t[0] for t in L]); im = Image.new("RGB", (w, h), (14, 18, 30)); d = ImageDraw.Draw(im); a, b = (np.percentile(z, 3), np.percentile(z, 97)) if len(z) else (0, 1)
        for v, t in L: u = float(np.clip((v - a) / max(1, b - a), 0, 1)); d.polygon([((x - lo[0]) * k, (hi[1] - y) * k) for x, y, _ in t], fill=(int(45 + 185 * u), int(70 + 150 * u), int(110 + 70 * u)))
        dot = lambda l, c, s: [d.ellipse([(x - lo[0]) * k - s, (hi[1] - y) * k - s, (x - lo[0]) * k + s, (hi[1] - y) * k + s], fill=c) for x, y, zz in l if zmin < zz < zmax + 100]
        dot(at("info_teleport_destination"), (190, 90, 255), 3); dot(at("func_button"), (255, 215, 0), 3); dot(at("func_door", "func_door_rotating"), (255, 120, 40), 3); dot(T, (255, 50, 50), 5); dot(G, (60, 140, 255), 5)
        m = 1000 * k; d.line([20, h - 20, 20 + m, h - 20], fill=(255, 255, 255), width=4); d.text((24, h - 40), "1000 units = 4 s of running", fill=(255, 255, 255)); im.save(f"{out}/{name}_{tag}.png")
    return r
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); names = sys.argv[2:] or list(MAPS)
    with ProcessPoolExecutor(5) as p:
        for n, j in [(n, p.submit(study, n, out)) for n in names]:
            try: r = j.result(); K = r["kinds"]; print(f"{n:15} ents {r['entities']:5} T {r['spawns_t']:3} CT {r['spawns_ct']:3} | buttons {K.get('func_button', 0):3} doors {K.get('func_door', 0) + K.get('func_door_rotating', 0) + K.get('prop_door_rotating', 0):3} teleports {K.get('trigger_teleport', 0):3} hurt {K.get('trigger_hurt', 0):3} | T box {r['t_box']} CT-T {[a - b for a, b in zip(r['ct_middle'] or [0]*3, r['t_middle'])]} used {[b - a for a, b in zip(*r['used_box'])]}")
            except Exception as e: print(n, "FAILED", type(e).__name__, str(e)[:200])

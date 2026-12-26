"""The light of the original map next to ours, from the same camera, without the game. Only light, no textures: white wall.
    python projects/arcade/light_compare.py [new]      OUT/view_N.png: original | installed build | (new) the lamps of the last `fit_arcade.py solve`, before they are built
Also circles: places where the light right in front of a lamp stands out from the wall around it, more than it does in the original."""
import os, sys; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import original_light as C, fit_light as F, fit_arcade as A, light_spots as S
from baked_light import Baked
OUT = "C:/Joao/arcade_import/views"; W, H = 256, 144
VIEWS = [((1700, -1700, -120), (1024, -2250, -40)), ((1500, -2100, -300), (1300, -1500, -512)), ((3000, 600, -100), (3900, 1500, 0)), ((3300, -300, -100), (4500, 300, 0)), ((1200, 1700, -300), (1700, 1100, -450)), ((-900, 3488, -700), (900, 3300, -900)), ((-400, 6144, -4400), (-1900, 6400, -4900)), ((3200, 2200, -200), (4200, 2700, 100))]
class Original:
    def __init__(self): O = C.original(A.BSP); self.v = O[:, 6]; self.k = cKDTree(np.hstack([O[:, :3], O[:, 3:6] * 100]))
    def at(self, P, N): d, i = self.k.query(np.hstack([P, N * 100]), k=4, workers=-1); w = 1 / (d + 2) ** 2; return np.where(d[:, 0] < 60, (self.v[i] * w).sum(1) / w.sum(1), np.nan)
class New:
    """light of lamps x that are not built yet: direct light exactly, the bounced part from the places of the fit"""
    def __init__(self, tr):
        z = np.load(A.OUT); y = np.load(A.OUT.replace("fit.", "solved.")); x = y["x"]; k = x > 0; self.tr = tr; self.L = z["L"][k]; self.p = (x * y["hue"])[k] * A.K * 1.08; direct = z["M"][:, k] @ self.p.astype(np.float32); self.rest = np.maximum(y["new"] * 1.08 - direct, 0); self.k = cKDTree(np.hstack([z["P"], z["N"] * 100]))
    def at(self, P, N): d, i = self.k.query(np.hstack([P, N * 100]), k=8, workers=-1); w = 1 / (d + 20) ** 2; return F.direct(*self.tr[:3], P, N, self.L, A.SIZE, 6000.) @ self.p.astype(np.float32) + (self.rest[i] * w).sum(1) / w.sum(1)
def shoot(tr, eye, to):
    eye = np.array(eye, float); f = np.array(to) - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); a, b = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, 1 - (np.arange(H) + .5) / H * 2); D = f + a.reshape(-1, 1) * r * 1.2 + b.reshape(-1, 1) * u * 1.2 * H / W; D /= np.linalg.norm(D, axis=1)[:, None]
    d, w = F.cast(*tr[:3], np.tile(eye, (len(D), 1)), D, 20000.); V = tr[2][np.maximum(w, 0)]; n = np.cross(V[:, 3:6], V[:, 6:9]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; n *= -np.sign((n * D).sum(1))[:, None]; return eye + D * d[:, None], n, w >= 0
def circles(light, tr, own, L, orig):
    d, p, n, w = S.near(tr, own, L); k = (d < 260) & (w == 0); d, p, n = d[k], p[k], n[k]; c, o = light.at(p, n), orig.at(p, n); r = np.repeat(np.clip(1.5 * d, 40, 160), 8); t = np.cross(n, np.where(np.abs(n[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]])); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(n, t); a = np.tile(np.arange(8) * np.pi / 4, len(p)); R = np.repeat(p, 8, 0) + r[:, None] * (np.cos(a)[:, None] * np.repeat(t, 8, 0) + np.sin(a)[:, None] * np.repeat(b, 8, 0)); NN = np.repeat(n, 8, 0)
    back, w2 = F.cast(*tr[:3], R + NN, -NN, 3.); on = w2 >= 0; q = lambda f: np.nanmedian(np.where(on, f.at(R, NN), np.nan).reshape(-1, 8), 1)
    e, eo = q(light), q(orig); up, upo = c / (e + .03), o / (eo + .03); bad = (up > 1.3) & (up > 1.25 * upo) & (c - e > .1); return bad, up, L[k], c, e, o, eo
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); tr, own, _ = A.tracer(); orig = Original(); ways = [("original", orig), ("installed", Baked("jail_arcade"))]
    import json
    lamps = {"installed": np.array([q[:3] for q in json.load(open("projects/arcade/data/lamps.json")) if q[3] > 0], float)}
    if "painted" in sys.argv: b = Baked("jail_arcade"); b.im = np.load("C:/Joao/arcade_import/painted.npy") @ C.Y; ways.append(("painted", b)); lamps["painted"] = lamps["installed"]
    if "new" in sys.argv: ways.append(("new", New(tr))); lamps["new"] = ways[-1][1].L
    for name, f in ways[1:]:
        bad, up, L, c, e, o, eo = circles(f, tr, own, lamps[name], orig); print(f"{name}: lamps near a wall {len(bad)}, circles that the original does not have {bad.sum()}, stronger than 2 times {(bad & (up > 2)).sum()}, strongest {np.nanmax(up):.1f}")
        for i in np.argsort(-np.where(bad, up, 0))[:5]: print("   ", L[i].round().astype(int).tolist(), f"light {c[i]:.2f} around {e[i]:.2f} | original {o[i]:.2f} around {eo[i]:.2f}")
    last = int(bad.sum())
    for i, (eye, to) in enumerate(VIEWS):
        P, N, ok = shoot(tr, eye, to); row = []
        for name, f in ways: v = np.where(ok, np.nan_to_num(f.at(P, N)), 0); row.append((np.clip(v * .45, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(H, W)); row.append(np.full((H, 4), 255, np.uint8))
        Image.fromarray(np.hstack(row[:-1])).save(f"{OUT}/view_{i}.png")
    G = [np.asarray(Image.open(f"{OUT}/view_{i}.png")) for i in range(len(VIEWS))]; Image.fromarray(np.vstack(G)).save(f"{OUT}/all.png")
    print("circles left:", last); sys.exit(last > 15)

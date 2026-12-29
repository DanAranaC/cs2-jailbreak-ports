"""The small pictures of RESEARCH.md: the chosen game pictures of each map, a 3D overview (drawn from the collision, roofs cut off) of the maps that crash CS2, and the plans.
    python projects/sky_islands/research/sheets.py STUDY_FOLDER"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../../../tools")]; import source2 as s2; from study import MAPS, vec
import numpy as np
from PIL import Image, ImageDraw
PICK = {"peanut": (0, 1, 2, 5, 7, 9), "arcade": (1, 3, 5, 6, 9, 0), "overcooked": (0, 3, 5, 7, 2, 8), "umbrella": (0, 1, 4, 7, 9, 8), "undertale": (0, 2, 3, 4, 5), "electric_revamp": (0, 1, 2, 4, 5, 3), "san_palmora": (0, 1, 2, 3, 4, 9), "vipinthemix": (0, 3, 4, 7, 8, 9), "electric": (0, 1, 2, 7, 10, 4), "minecraft": (0, 1, 2, 5, 6, 8)}
W, H = 480, 300; out = sys.argv[1]; pic = os.path.join(HERE, "pictures"); os.makedirs(pic, exist_ok=True)
for n, idx in PICK.items():
    names = [l.split()[0] for l in open(f"{out}/{n}_views.txt")]; s = Image.new("RGB", (W * 3, H * 2))
    for i, k in enumerate(idx): m = Image.open(f"{out}/shots/{n}/{names[k]}.jpg").convert("RGB").resize((W, H), Image.LANCZOS); s.paste(m, (i % 3 * W, i // 3 * H))
    s.save(f"{pic}/{n}.jpg", quality=78, optimize=True)
def overview(n, cut=200, size=(1440, 900)):
    E = json.load(open(f"{out}/{n}_ents.json", encoding="utf8")); at = lambda c: np.array([vec(e["origin"]) for e in E if e.get("classname") == c and e.get("origin")]); T, G, B = at("info_player_terrorist"), at("info_player_counterterrorist"), at("func_button"); mid = np.median(np.r_[T, B], 0); near = np.r_[T, G, B]; near = near[np.linalg.norm((near - mid)[:, :2], axis=1) < 5200]; lo, hi = near.min(0) - 500, near.max(0) + 500; L = []
    for k, a, p, t in s2.shapes(s2.files(MAPS[n])):
        if "playerclip" in a[1] or t is None or not len(t): continue
        L.append(p[t])
    q = np.concatenate(L); c = q.mean(1); q = q[((c > lo) & (c < hi)).all(1) & (q[:, :, 2].max(1) < np.percentile(T[:, 2], 90) + cut)]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; keep = nn[:, 2] > -.3; q, nn = q[keep], nn[keep]
    a, e = np.radians(35), np.radians(52); R = np.array(((np.cos(a), np.sin(a), 0), (-np.sin(a) * np.sin(e), np.cos(a) * np.sin(e), np.cos(e)), (-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)))); v = q @ R.T; xy = v[:, :, :2]; mn, mx = xy.min((0, 1)), xy.max((0, 1)); k = min((size[0] - 40) / (mx - mn)[0], (size[1] - 40) / (mx - mn)[1]); P = lambda w: ((w[..., 0] - mn[0]) * k + 20, size[1] - 20 - (w[..., 1] - mn[1]) * k)
    im = Image.new("RGB", size, (14, 18, 30)); d = ImageDraw.Draw(im); X, Y = P(xy); light = .35 + .65 * np.clip(nn @ np.array((.35, -.45, .82)), 0, 1)
    for i in np.argsort(-v[:, :, 2].mean(1)): b = light[i]; d.polygon(list(zip(X[i], Y[i])), fill=(int(214 * b), int(208 * b), int(190 * b)))
    for S, col, r in ((T, (255, 60, 60), 4), (G, (60, 140, 255), 4), (B, (255, 215, 40), 2)):
        S = S[((S > lo) & (S < hi)).all(1)] if len(S) else S
        for x, y in zip(*P(S @ R.T)): d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    im = im.crop(Image.fromarray((np.abs(np.asarray(im).astype(int) - (14, 18, 30)).sum(2) > 20).astype("u1")).getbbox()); im.save(f"{pic}/{n}.jpg", quality=80, optimize=True)
for n in ("clouds", "moti2", "oasis"): overview(n)
ALL = ["clouds", "peanut", "moti2", "vipinthemix", "electric", "electric_revamp", "undertale", "arcade", "san_palmora", "oasis", "overcooked", "umbrella", "renegade", "quake", "minecraft", "spy_v_spy"]; s = Image.new("RGB", (2000, 2000)); d = ImageDraw.Draw(s)
for i, n in enumerate(ALL): m = Image.open(f"{out}/{n}_cells.png"); m.thumbnail((490, 480)); x, y = i % 4 * 500, i // 4 * 500; s.paste(m, (x, y + 16)); d.text((x + 6, y + 2), n, fill=(255, 255, 255))
s.save(f"{pic}/plans.jpg", quality=80, optimize=True)
for n in ALL:
    E = json.load(open(f"{out}/{n}_ents.json", encoding="utf8")); at = lambda c: np.array([vec(e["origin"]) for e in E if e.get("classname") == c and e.get("origin")]).reshape(-1, 3); T = np.median(at("info_player_terrorist"), 0); L = at("func_button").tolist(); D = []
    while L: q = np.array(L); m = np.linalg.norm(q - q[0], axis=1) < 450; D.append(np.linalg.norm((q[m].mean(0) - T)[:2])); L = q[~m].tolist()
    D = np.array(D); print(n, "button places: near(<1500)", int((D < 1500).sum()), "middle(<3500)", int(((D >= 1500) & (D < 3500)).sum()), "far", int((D >= 3500).sum()))

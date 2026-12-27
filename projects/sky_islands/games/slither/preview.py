"""A drawing of what a player sees, out of the simulator: sizes, colors, places and what the ring hides. Not the light and look of the game.
    SHOT=FILE.json PART=load node slither.sim.mjs      python preview.py FILE.json OUT.png [X Y]      X Y = pretend that the head is there (map units), to look at the edges"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
d = json.load(open(sys.argv[1], encoding="utf8")); W, H = 1280, 720; BACK = float(os.environ.get("BACK", .78)); E = d["ents"]; eye = np.array(d["look"], float); pitch, yaw = math.radians(d["pitch"]), math.radians(d["yaw"])
if len(sys.argv) > 4: eye = np.array([float(sys.argv[3]), float(sys.argv[4]) - BACK * eye[2], eye[2]]); pitch, yaw = math.atan2(1, BACK), math.pi / 2
fw = np.array([math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), -math.sin(pitch)]); rt = np.array([math.sin(yaw), -math.cos(yaw), 0]); up = np.cross(rt, fw); F = (H / 2) / math.tan(math.radians(73.74 / 2))        # 90 degrees at 4:3
jj, ii = np.meshgrid(np.arange(W), np.arange(H)); D = fw + ((jj - W / 2) / F)[..., None] * rt + ((H / 2 - ii) / F)[..., None] * up
floor = np.asarray(Image.open(os.path.join(os.environ.get("GAMES_OUT", ""), "materials/sky_games/s_floor_color.png")).convert("RGB")); n = floor.shape[0]; pic = np.full((H, W, 3), (150, 185, 225), float); deep = np.full((H, W), 1e9)
def put(t, ok, c): ok = ok & (t > 1) & (t < deep); pic[ok] = c[ok] if isinstance(c, np.ndarray) else c; deep[ok] = t[ok]
def level(z, a, b, c=None): t = np.where(D[..., 2] < -1e-6, (z - eye[2]) / np.minimum(D[..., 2], -1e-6), 1e9); x, y = eye[0] + t * D[..., 0], eye[1] + t * D[..., 1]; r = np.hypot(x, y); put(t, (r >= a) & (r < b), c if c else floor[((-y / 512 * n) % n).astype(int) % n, ((x / 512 * n) % n).astype(int) % n].astype(float))
def wall(r, lo, hi, c):
    A, B, C = D[..., 0] ** 2 + D[..., 1] ** 2, eye[0] * D[..., 0] + eye[1] * D[..., 1], eye[0] ** 2 + eye[1] ** 2 - r * r; q = np.sqrt(np.maximum(B * B - A * C, 0))
    for s in (-1, 1): t = (-B + s * q) / A; z = eye[2] + t * D[..., 2]; put(t, (B * B - A * C > 0) & (z > lo) & (z < hi), c)
level(0, 0, 655); level(4, 655, 800, (222, 214, 200)); wall(651, 0, 12, (240, 235, 225)); wall(669, 4, 12, (225, 220, 210)); level(15, 649, 671, (214, 168, 70)); wall(649, 12, 15, (190, 145, 55)); wall(788, 4, 43, (235, 230, 220))
for k in range(36): a = math.radians(5 + 10 * k); c = np.array([728 * math.cos(a), 728 * math.sin(a)]); b = c - eye[:2]; t = (b[0] * D[..., 0] + b[1] * D[..., 1]) / (D[..., 0] ** 2 + D[..., 1] ** 2); x, y, z = (eye[i] + t * D[..., i] for i in range(3)); put(t, (np.hypot(x - c[0], y - c[1]) < 13) & (z > 7) & (z < 79), (95, 115, 85))        # players on the ring
kinds = ("edge", "food", "part", "head", "eyes")
def ball(p, r, c, flat=1): v = np.array(p, float) - eye; t = v @ fw; u = Image.new("L", (W, H)); return t, W / 2 + v @ rt / max(t, 1) * F, H / 2 - v @ up / max(t, 1) * F, r / max(t, 1) * F, c
L = []
for e in E:
    k = e["n"].split("_")[0]; m = e["size"]; c = e.get("color") or (255, 70, 90); a = math.radians(e["yaw"])
    if k == "edge": L += [ball((e["at"][0] - math.sin(a) * o, e["at"][1] + math.cos(a) * o, 4), 4, (255, 70, 90)) for o in range(-32, 33, 8)]
    if k == "food": L.append(ball(e["at"], 6 * m, c))
    if k in ("part", "head"): L.append(ball((*e["at"][:2], e["at"][2] + 3 * m), 10 * m, c))
    if k == "eyes": L += [ball((e["at"][0] + m * (x * math.cos(a) - o * math.sin(a)), e["at"][1] + m * (x * math.sin(a) + o * math.cos(a)), z * m), r * m, q) for o in (-4.3, 4.3) for x, z, r, q in ((5.2, 6.5, 3.3, (245, 245, 255)), (6.4, 9, 1.8, (5, 5, 12)))]
for t, x, y, r, c in sorted(L, key=lambda q: -q[0]):
    if t < 5 or x < -r or x > W + r or y < -r or y > H + r: continue
    x0, x1, y0, y1 = max(0, int(x - r)), min(W, int(x + r) + 2), max(0, int(y - r)), min(H, int(y + r) + 2); v, u = np.mgrid[y0:y1, x0:x1]; q = np.hypot(u - x, v - y) / max(r, .5); near = (q < 1) & (deep[y0:y1, x0:x1] > t - 8); pic[y0:y1, x0:x1][near] = (np.array(c, float) * (1 - .5 * np.clip(q, 0, 1) ** 2.5)[..., None])[near]
im = Image.fromarray(np.clip(pic, 0, 255).astype("u1")); w = ImageDraw.Draw(im)
for e in E:
    if e["n"].startswith("name") and e.get("text"): t, x, y, *_ = ball(e["at"], 1, None); t > 5 and w.text((x, y), e["text"], (255, 255, 255), ImageFont.truetype("arialbd.ttf", max(6, round(9 * F / t * .72))), "mm")
w.ellipse([W / 2 - 8, H / 2 - 8, W / 2 + 8, H / 2 + 8], (255, 217, 122), (255, 255, 255), 2); im.save(sys.argv[2])

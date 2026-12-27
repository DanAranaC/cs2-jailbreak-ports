"""Materials, model files and pictures of the chess game. Everything is calculated, nothing is copied.
    python assets.py FOLDER [preview.png]      (build_chess.py calls make())"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import shapes as S
MODELDOC = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
SIDES = "wb"; COLORS = dict(azure=(.07, .20, .60), ruby=(.80, .06, .05), main_w=(.93, .89, .82), main_b=(.085, .09, .125), trim_w=(1., .72, .28), trim_b=(.95, .52, .36), skin_w=(.95, .92, .88), skin_b=(.075, .075, .10), hot=(1., .55, .15))       # the rough colors, for icons and previews
def noise(n, seed, power=1.9, low=1, aspect=1):
    """soft noise that repeats without a seam, about -1 to 1"""
    r = np.random.default_rng(seed); y, x = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n * aspect) * n * aspect, indexing="ij"); f = np.hypot(y, x); f[f < low] = 1e9; z = np.fft.ifft2(np.exp(2j * math.pi * r.random(f.shape)) / f ** power).real; return z / z.std() / 2
mix = lambda a, b, k: np.asarray(a, float) * (1 - k[..., None]) + np.asarray(b, float) * k[..., None]
save = lambda a, path: Image.fromarray(np.clip(a * 255, 0, 255).astype("u1")).save(path)
def stone(kind, n=512):
    """color, metal and roughness of a stone with thin gold veins"""
    s = dict(main_w=1, main_b=2, skin_w=3, skin_b=4)[kind]; a, b, c = noise(n, s), noise(n, s + 10, 2.4), noise(n, s + 20, 1.6, 3); line = lambda q, w: np.clip(1 - abs(q) / w, 0, 1); base = np.array(COLORS[kind])
    col = mix(base, base * ((.62, .62, .68) if kind[-1] == "w" else (2.1, 2.2, 2.6)), np.clip(line(a + .25 * c, .16) ** 2 * .7 + np.clip(b, 0, 1) * .25, 0, 1)); gold = line(b + .12 * c, .03 if kind.startswith("skin") else .022) * (a > (.05 if kind.startswith("skin") else .35)); gold = np.clip(gold * 2, 0, 1)
    return mix(col, (1., .70, .25), gold), gold, (.16 if kind[-1] == "b" else .24) + .05 * np.clip(c, -1, 1) + .06 * gold
def sky(n=1024):
    """nebula with stars. Twice as wide as high"""
    y, x = np.mgrid[:n, :2 * n]; a, b, c = noise(n, 31, 2, 1, 2), noise(n, 32, 1.7, 2, 2), noise(n, 33, 2.2, 1, 2); h = np.sin(np.pi * y / n); band = np.exp(-(((y / n - .5) + .12 * np.sin(2 * np.pi * x / (2 * n)) + .05 * a) / .16) ** 2); k = np.clip(band * (1 + .7 * b) + .25 * a, 0, 1.4)
    col = np.array([.012, .014, .045]) + k[..., None] * mix((.10, .10, .42), (.52, .12, .46), np.clip(.5 + .7 * c, 0, 1)) + (np.clip(k - .75, 0, 1) ** 1.5)[..., None] * np.array([1.1, .55, .38]); col *= (1 - .75 * np.clip(b * 1.6 - .55, 0, 1) * band)[..., None]
    r = np.random.default_rng(5); m = 5200; sy = (np.arccos(r.uniform(-1, 1, m)) / np.pi * n).astype(int) % n; sx = r.integers(0, 2 * n, m); p = r.random(m) ** 5; tone = mix((.7, .8, 1), (1, .85, .65), r.random(m)); col[sy, sx] += tone * (.25 + 1.2 * p)[:, None]
    for q in np.argsort(p)[-160:]:
        for d in range(1, 4):
            for oy, ox in ((0, d), (0, -d), (d, 0), (-d, 0)): col[(sy[q] + oy) % n, (sx[q] + ox) % (2 * n)] += tone[q] * p[q] * .55 / d
    fade = np.clip(h * 4, 0, 1)[..., None]; return np.clip(col * fade + np.array([.012, .014, .045]) * (1 - fade), 0, 1)

def vmat(out, name, shader, **k):
    os.makedirs(f"{out}/materials/chess", exist_ok=True); open(f"{out}/materials/chess/{name}.vmat", "w", newline="\n").write(f'"Layer0"\n{{\n\t"Shader"\t\t"{shader}.vfx"\n' + "".join(f'\t"{a}"\t\t"{b}"\n' for a, b in k.items()) + "}\n")
def materials(out):
    os.makedirs(f"{out}/materials/chess", exist_ok=True); T = lambda n: f"materials/chess/{n}.png"; P = lambda n: f"{out}/materials/chess/{n}.png"; flat = lambda v: "[%.4f %.4f %.4f 0.0000]" % (v, v, v)
    for k in ("main_w", "main_b", "skin_w", "skin_b"):
        col, metal, rough = stone(k); save(col ** (1 / 2.2) if k[-1] == "b" else col, P(k + "_color")); save(np.repeat(metal[..., None], 3, 2), P(k + "_metal")); save(np.repeat(rough[..., None], 3, 2), P(k + "_rough")); vmat(out, k, "csgo_complex", TextureColor=T(k + "_color"), F_METALNESS_TEXTURE=1, TextureMetalness=T(k + "_metal"), TextureRoughness=T(k + "_rough"))
    for k in ("trim_w", "trim_b"): save(np.ones((16, 16, 3)) * COLORS[k], P(k + "_color")); vmat(out, k, "csgo_complex", TextureColor=T(k + "_color"), g_flMetalness="1.000", TextureRoughness=flat(.22))
    for k, c in (("hot", COLORS["hot"]), ("hot_w", (1, .85, .5)), ("hot_b", (1, .3, .2))): save(np.ones((16, 16, 3)) * c, P(k + "_color")); vmat(out, k, "csgo_unlitgeneric", TextureColor=T(k + "_color"))
    for k in ("azure", "ruby"): save(np.ones((16, 16, 3)) * COLORS[k], P(k + "_color")); vmat(out, k, "csgo_complex", TextureColor=T(k + "_color"), TextureRoughness=flat(.2))
    save(sky(), P("sky_color")); vmat(out, "sky", "csgo_unlitgeneric", TextureColor=T("sky_color"), F_RENDER_BACKFACES=1)

def write_model(out, name, parts, side="w"):
    """obj files are read with y up: written as y z x"""
    os.makedirs(f"{out}/models/chess", exist_ok=True); o = ["o piece"]; n = 1; mats = []; byname = {}
    for p in parts: byname.setdefault(p["mat"], []).append(p)
    for mat, ps in byname.items():
        real = {"main": "main_" + side, "trim": "trim_" + side, "skin": "skin_" + side}.get(mat, mat); mats.append((mat, real)); o.append("usemtl " + mat)
        for p in ps:
            o += [f"v {y:.3f} {z:.3f} {x:.3f}" for x, y, z in p["V"]] + [f"vt {u:.4f} {v:.4f}" for u, v in p["UV"]] + [f"vn {y:.4f} {z:.4f} {x:.4f}" for x, y, z in p["N"]] + ["f " + " ".join(f"{i + n}/{i + n}/{i + n}" for i in f) for f in p["F"]]; n += len(p["V"])
    open(f"{out}/models/chess/{name}.obj", "w", newline="\n").write("\n".join(o) + "\n")
    maps = ", ".join(f'{{ from = "{a}.vmat" to = "materials/chess/{b}.vmat" }}' for a, b in mats)
    open(f"{out}/models/chess/{name}.vmdl", "w", newline="\n").write(MODELDOC + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/chess/{name}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
def models():
    """name: (parts, side)"""
    out = {}; hand = S.hand_parts()
    for k, f in S.PIECES.items():
        m = f(); half = S.sliced(m, S.CUT[k]) if k in S.CUT else None
        for s in SIDES:
            out[f"{k}_{s}"] = m, s
            if half: out[f"{k}_{s}_up"], out[f"{k}_{s}_low"] = (half[0], s), (half[1], s)
    for s in SIDES:
        for k, m in hand.items(): out[f"hand_{s}_{k}"] = [{**p, "mat": "hot_" + s} if p["mat"] == "hot" else p for p in m], s
        for k in range(4): out[f"shard_{s}_{k}"] = S.shard(k), s
    for s in SIDES: out[f"coin_{s}"] = S.coin(), s
    out["chip"] = S.coin("ruby", "ruby"), "w"; out["flip"] = S.coin("main_w", "main_b"), "w"; out["frame4"] = S.frame4(), "w"
    out["dome"] = S.dome(), "w"; return out

# ---------------------------------------------------------------- a small renderer: icons for the screens and previews
def render(things, size, eye, look, zoom, ortho=False, light=(-.45, -.6, .75), back=None):
    """things = [(parts, side, 3x3, place)]. zoom = pixels per unit (ortho) or focal length. Returns color, alpha"""
    w, h = size; f = np.array(look, float) - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); L = np.array(light) / np.linalg.norm(light); L2 = np.array([.7, .5, .35]) / np.linalg.norm([.7, .5, .35]); depth = np.full((h, w), 1e9); img = np.zeros((h, w, 3)) if back is None else back.copy(); al = np.zeros((h, w))
    for parts, side, m, at in things:
        for p in parts:
            V = p["V"] @ np.asarray(m).T + at - eye; N = p["N"] @ np.asarray(m).T; q = np.c_[V @ r, V @ u, V @ f]; z = q[:, 2]; k = zoom / (1 if ortho else np.maximum(z, 1))
            X, Y = w / 2 + q[:, 0] * k, h / 2 - q[:, 1] * k; name = p["mat"] if p["mat"] in COLORS else p["mat"] + "_" + side; base = np.array(COLORS.get(name, (1, .8, .4))); metal = name.startswith("trim"); view = -(V / np.linalg.norm(V, axis=1)[:, None]) if not ortho else np.broadcast_to(-f, V.shape); d = np.clip(N @ L, 0, 1); d2 = np.clip(N @ L2, 0, 1); H = view + L; H /= np.linalg.norm(H, axis=1)[:, None]; sp = np.clip((N * H).sum(1), 0, 1); rim = (1 - np.clip((N * view).sum(1), 0, 1)) ** 3; up = .5 + .5 * N[:, 2]
            if name == "hot": C = np.broadcast_to(base * 1.4, V.shape)
            elif metal: C = base * (.25 + .35 * up + .5 * d)[:, None] + base * (sp ** 24)[:, None] * 1.2 + rim[:, None] * .25
            else: C = base * (.22 + .22 * up + .75 * d)[:, None] + base * d2[:, None] * np.array([.18, .2, .35]) + (sp ** 60 * .5)[:, None] + rim[:, None] * np.array([.16, .17, .28])
            for face in p["F"]:
                for a, b, c in ((face[0], face[i], face[i + 1]) for i in range(1, len(face) - 1)):
                    x, y = X[[a, b, c]], Y[[a, b, c]]; D = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
                    if D >= 0 or min(z[a], z[b], z[c]) < 1: continue
                    x0, x1, y0, y1 = max(int(x.min()), 0), min(int(x.max()) + 1, w - 1), max(int(y.min()), 0), min(int(y.max()) + 1, h - 1)
                    if x0 > x1 or y0 > y1: continue
                    gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; gx = gx + .5; gy = gy + .5; b1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / D; b2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / D; b0 = 1 - b1 - b2; zz = b0 * z[a] + b1 * z[b] + b2 * z[c]; s = (slice(y0, y1 + 1), slice(x0, x1 + 1)); on = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6) & (zz < depth[s])
                    if on.any(): depth[s][on] = zz[on]; img[s][on] = (b0[..., None] * C[a] + b1[..., None] * C[b] + b2[..., None] * C[c])[on]; al[s][on] = 1
    return np.clip(img, 0, 1) ** (1 / 1.8), al
def icons(out):
    """the pieces from the side with a clear edge, 12 pictures"""
    d = f"{out}/panorama/images/custom_game/chess"; os.makedirs(d, exist_ok=True); n = 384
    for k, f in S.PIECES.items():
        m = f(); tall = S.HEIGHT[k]; grow = dict(p=2.7, r=2.62, n=2.5, b=2.3, q=2.13, k=2.02)[k]
        for s in SIDES:
            keep = COLORS["main_b"]; COLORS["main_b"] = (.13, .13, .16); c, a = render([(m, s, S.rot(0, 90 if k == "k" else 0, 0), (0, 0, 0))], (n, n), np.array([0, -900., tall / 2 + 40]), (0, 0, tall / 2), grow, True, (-.5, -.8, .7)); COLORS["main_b"] = keep
            A = Image.fromarray((a * 255).astype("u1")); rim = A.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.5)); edge = Image.new("RGB", (n, n), (58, 46, 34) if s == "w" else (214, 206, 192)); edge.paste(Image.fromarray((c * 255).astype("u1")), mask=A); edge.putalpha(rim); edge.resize((128, 128), Image.LANCZOS).save(f"{d}/{k}{s}.png")
    assert not set(S.PIECES) & set("deov"), "a disc would take the picture of a piece"
    for s in SIDES:       # d = coin, e = king (two coins), o = disc of reversi, v = disc of four in a row (it was r once and took the place of the rook)
        for k, l in (("d", [(S.coin(), 0)]), ("e", [(S.coin(), -9), (S.coin(), 9)]), ("o", [(S.coin(), 0)]), ("v", [(S.coin(*["main" if s == "w" else "ruby"] * 2), 0)])):
            keep = COLORS["main_b"]; COLORS["main_b"] = (.13, .13, .16); up = k in "ov"; c, a = render([(m, s, np.eye(3), (0, 0, z)) for m, z in l], (n, n), np.array([0, -300. if up else -640., 900.]), (0, 0, 0), 4.3 if not up else 4.5, True, (-.5, -.8, .9)); COLORS["main_b"] = keep
            A = Image.fromarray((a * 255).astype("u1")); rim = A.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.5)); edge = Image.new("RGB", (n, n), (58, 46, 34) if s == "w" else (214, 206, 192)); edge.paste(Image.fromarray((c * 255).astype("u1")), mask=A); edge.putalpha(rim); edge.resize((128, 128), Image.LANCZOS).save(f"{d}/{k}{s}.png")
def make(out):
    materials(out); [write_model(out, n, *m) for n, m in models().items()]; icons(out)

def scene(path):
    """a picture to judge the shapes: a row of pieces, the hand that holds a queen, a cut rook"""
    G = S.poses()[0]; things = []; h = S.hand_parts(); E = np.eye(3)
    for s, y in (("w", -110), ("b", 110)):
        for i, k in enumerate("rnbqkp"): things.append((S.PIECES[k](), s, S.rot(0, 25 if k == "n" else 0, 0), (-240 + 96 * i, y, 0)))
    def hand(side, pose, m, at):
        out = [(h["palm"], side, m, at)]
        for i, (o, L, r) in enumerate(S.FINGERS):
            a = pose[i]; q = m @ S.rot(a[1], a[0], 0); p = at + m @ np.array(o, float)
            for j, b in enumerate((0, a[2], a[2] * .62)): q = q @ S.rot(b, 0, 0); out.append((h[f"f{i}{j}"], side, q, p)); p = p + q @ np.array([L[j], 0, 0.])
        a = pose[4]; q = m @ S.rot(*a[:3]); p = at + m @ np.array(S.THUMB[0], float); out += [(h["t0"], side, q, p)]; p = p + q @ np.array([S.THUMB[1][0], 0, 0.]); return out + [(h["t1"], side, q @ S.rot(a[3], 0, 0), p)]
    m = S.rot(S.LEAN, 90, 0); q = np.array([350., 0, 60]); things.append((S.PIECES["q"](), "w", E, q)); things += hand("w", G["g16"], m, q + np.array([0, 0, S.GRIP["q"][0]]) - m @ S.HOLD); things += hand("b", G["rest"], S.rot(8, -60, 0), np.array([-480., 60, 70]))
    up, low = S.sliced(S.rook(), S.CUT["r"]); things += [(low, "b", E, (-430, -110, 0)), (up, "b", S.rot(30, 0, 20), (-395, -120, 22))]
    c, a = render(things, (1500, 800), np.array([-60., -760, 420]), (-40, 0, 50), 900, back=np.ones((800, 1500, 3)) * (.05, .055, .09)); Image.fromarray((c * 255).astype("u1")).save(path)
if __name__ == "__main__":
    if len(sys.argv) > 2: scene(sys.argv[2])
    else: make(sys.argv[1])

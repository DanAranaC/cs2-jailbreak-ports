"""One web page with the real script, the real models and the real screen, to look at the game without the game.   python preview.py FOLDER_OF_GAMES_OUT page.html
Light and sound are only alike, the places and movements are the same."""
import base64, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); OUT, PAGE = sys.argv[1:3]; os.environ["GAMES_OUT"] = OUT; sys.argv = sys.argv[:1]
sys.path[:0] = [H, os.path.join(H, "..", "..", "..", "..", "tools")]
import numpy as np; from PIL import Image; import meshgen
MESH, ENT, POINT = {}, [], []; _m, _e, _p = meshgen.Builder.mesh, meshgen.Builder.brush_entity, meshgen.Builder.point
def mesh(self, faces, materials, *a, **k): i = _m(self, faces, materials, *a, **k); MESH[i] = (faces, materials); return i
def brush(self, kv, meshes): ENT.append((kv, list(meshes))); return _e(self, kv, meshes)
def point(self, kv, pos, ang=(0, 0, 0)): POINT.append((kv, pos)); return _p(self, kv, pos, ang)
meshgen.Builder.mesh, meshgen.Builder.brush_entity, meshgen.Builder.point = mesh, brush, point
import build_chess as B, assets, shapes
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
def pack(V, N, U, F):
    V = np.asarray(V, float); s = max(abs(V).max(), 1e-6); q = np.zeros((len(V), 4), "<i2"); q[:, :3] = np.round(V / s * 32767); n = np.zeros((len(V), 4), "i1"); n[:, :3] = np.round(np.asarray(N, float) * 127); tri = [(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]
    return dict(s=float(s), v=b64(q), n=b64(n), u=b64(np.asarray(U, "<f4")), i=b64(np.asarray(tri, "<u2" if len(V) < 65536 else "<u4")), big=len(V) >= 65536)
def boxes(ids):
    by = {}
    for i in ids:
        for n, pts, k, *_ in MESH[i][0]: by.setdefault(MESH[i][1][k], []).append((n, pts))
    out = []
    for mat, fs in by.items():
        if "tools" in mat: continue
        V, N, U, F = [], [], [], []
        for n, pts in fs:
            a = max(range(3), key=lambda j: abs(n[j])); F.append(range(len(V), len(V) + len(pts))); V += pts; N += [n] * len(pts); U += [[p[j] / 128 for j in range(3) if j != a] for p in pts]
        out.append((os.path.basename(mat)[:-5], pack(V, N, U, F)))
    return out
used = {i for _, l in ENT for i in l}; geo, things, share = {}, [], {}
geo["world"] = boxes([i for i in MESH if i not in used])
def origin(l): v = np.array([p for i in l for _, pts, *_ in MESH[i][0] for p in pts], float); return v
for kv, l in ENT: geo["b_" + kv["targetname"]] = boxes(l); things.append(dict(name=kv["targetname"], geo="b_" + kv["targetname"], on=not int(kv["StartDisabled"]), color=[int(x) for x in kv["rendercolor"].split()], brush=1))
for name, (parts, s) in assets.models().items():
    key = re.sub(r"_[wb](?=_|$)", "_?", name, count=1)
    if key not in geo: geo[key] = [(p["mat"], pack(p["V"], p["N"], p["UV"], p["F"])) for p in parts]
    share[name] = [key, s]
for kv, pos in POINT:
    if kv["classname"] == "prop_dynamic": m = os.path.basename(kv["model"])[:-5]; things.append(dict(name=kv["targetname"], model=m, on=not int(kv["StartDisabled"]), at=list(pos), size=float(kv["scales"].split()[0])))
def pic(path, size=None, q=88):
    im = Image.open(path).convert("RGB"); im = im.resize(size) if size else im; f = io.BytesIO(); im.save(f, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(f.getvalue()).decode()
m = f"{OUT}/materials/chess/"; tex = {}
for k in ("azure", "ruby"): tex[k] = pic(m + k + "_color.png")
for k in ("main_w", "main_b", "skin_w", "skin_b"):
    tex[k] = pic(m + k + "_color.png"); a, r = (np.asarray(Image.open(m + k + e + ".png").convert("L")) for e in ("_metal", "_rough")); f = io.BytesIO(); Image.fromarray(np.dstack([a, r, r * 0])).resize((256, 256)).save(f, "JPEG", quality=90); tex[k + "_mr"] = "data:image/jpeg;base64," + base64.b64encode(f.getvalue()).decode()
tex["sky"] = pic(m + "sky_color.png", None, 85); tex["slab"] = pic(m + "slab_color.png"); tex["cell"] = pic(m + "cell_color.png", (256, 256)); icons = {n[:-4]: "data:image/png;base64," + base64.b64encode(open(f"{OUT}/panorama/images/custom_game/chess/{n}", "rb").read()).decode() for n in os.listdir(f"{OUT}/panorama/images/custom_game/chess")}
read = lambda p: open(p, encoding="utf8").read(); xml = read(f"{OUT}/panorama/layout/custom_game/chess.xml"); css = re.sub(r'file://\{images\}/custom_game/chess/(\w+)\.png', lambda q: icons[q[1]], read(f"{OUT}/panorama/styles/custom_game/chess.css"))
snd = {n[:-4]: base64.b64encode(open(f"{OUT}/sounds/chess/{n}", "rb").read()).decode() for n in os.listdir(f"{OUT}/sounds/chess")}
data = json.dumps(dict(sounds=snd, geo=geo, things=things, share=share, tex=tex, colors={k: list(map(float, v)) for k, v in assets.COLORS.items()}, xml=xml, css=css, src=read(f"{OUT}/maps/scripts/chess.js"))).replace("</", "<\\/")
page = read(os.path.join(H, "preview.html")).replace("/*FAKE*/", read(os.path.join(H, "fake.js")).replace("export function", "function")).replace("/*DATA*/null", data); open(PAGE, "w", encoding="utf8").write(page); print("page", len(page) // 1000, "kB")

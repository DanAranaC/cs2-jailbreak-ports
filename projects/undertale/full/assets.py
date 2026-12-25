"""Converts the textures, models and sounds packed in the original map into addon jail_undertale (CS2 formats, not compiled yet).
    python assets.py      reads PAK, writes materials, models, sounds and WORK/assets.json"""
import collections, io, json, math, os, re, struct, sys, zipfile
import numpy as np
from PIL import Image
PAK = r"C:\Users\joaoc\Downloads\jb_undertale\info\pak.zip"; WORK = r"C:\Joao\undertale_import"
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON = "jail_undertale"; OUT = os.path.join(CS2, "content", "csgo_addons", ADDON)
Z = zipfile.ZipFile(PAK); NAMES = {n.lower().replace("\\", "/"): n for n in Z.namelist()}; read = lambda n: Z.read(NAMES[n])
def put(rel, data):
    p = os.path.join(OUT, *rel.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
    if isinstance(data, str): data = data.encode("utf8")
    if not os.path.exists(p) or open(p, "rb").read() != data: open(p, "wb").write(data)
clean = lambda n: n.replace(" ", "_").replace("{", "x_")

# ---------------------------------------------------------------- VTF
def dxt(data, w, h, kind):
    bw, bh = max(1, (w + 3) // 4), max(1, (h + 3) // 4); size = 8 if kind == 1 else 16; b = np.frombuffer(data[:bw * bh * size], np.uint8).reshape(-1, size); c = b[:, -8:]
    c0, c1 = (c[:, 2 * i].astype(int) | c[:, 2 * i + 1].astype(int) << 8 for i in (0, 1)); rgb = lambda v: np.stack([(v >> 11 & 31) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31], 1)
    A, B = rgb(c0), rgb(c1); four = ((c0 > c1) | (kind != 1))[:, None]; pal = np.stack([A, B, np.where(four, (2 * A + B) // 3, (A + B) // 2), np.where(four, (A + 2 * B) // 3, 0)], 1)
    bits = c[:, 4].astype(np.int64) | c[:, 5].astype(np.int64) << 8 | c[:, 6].astype(np.int64) << 16 | c[:, 7].astype(np.int64) << 24; ix = np.stack([bits >> 2 * i & 3 for i in range(16)], 1); n = len(b)
    out = np.empty((n, 16, 4), np.uint8); out[..., :3] = pal[np.arange(n)[:, None], ix]; out[..., 3] = 255
    if kind == 1: out[..., 3] = np.where(~four & (ix == 3), 0, 255)
    elif kind == 3: out[..., 3] = np.stack([(b[:, i // 2] >> 4 * (i % 2) & 15) * 17 for i in range(16)], 1)
    else:
        a0, a1 = b[:, 0].astype(int), b[:, 1].astype(int); big = a0 > a1; t = [a0, a1] + [np.where(big, ((7 - k) * a0 + k * a1) // 7, ((5 - k) * a0 + k * a1) // 5 if k < 5 else (0 if k == 5 else 255)) for k in range(1, 7)]
        ab = sum(b[:, 2 + i].astype(np.int64) << 8 * i for i in range(6)); out[..., 3] = np.stack(t, 1)[np.arange(n)[:, None], np.stack([ab >> 3 * i & 7 for i in range(16)], 1)]
    return out.reshape(bh, bw, 4, 4, 4).swapaxes(1, 2).reshape(bh * 4, bw * 4, 4)[:h, :w]
def vtf(name):
    """(frames as RGBA arrays, flags)"""
    d = read(name); w, h, flags, frames = struct.unpack_from("<HHIH", d, 16); fmt = struct.unpack_from("<I", d, 52)[0]
    size = {13: max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 8, 14: max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 16, 15: max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 16, 0: w * h * 4, 1: w * h * 4, 12: w * h * 4, 2: w * h * 3, 3: w * h * 3}[fmt]
    big = d[len(d) - size * frames:]; out = []
    for i in range(frames):
        x = big[i * size:(i + 1) * size]
        if fmt in (13, 14, 15): a = dxt(x, w, h, {13: 1, 14: 3, 15: 5}[fmt])
        else:
            a = np.frombuffer(x, np.uint8).reshape(h, w, -1); order = {0: (0, 1, 2, 3), 1: (3, 2, 1, 0), 12: (2, 1, 0, 3), 2: (0, 1, 2), 3: (2, 1, 0)}[fmt]; a = a[..., list(order)]
            if a.shape[2] == 3: a = np.dstack([a, np.full((h, w), 255, np.uint8)])
        out.append(a)
    return out, flags
def png(a, crisp):
    if crisp:       # the original was drawn with hard pixels: CS2 always smooths, so every pixel becomes a block
        k = max(1, min(16, 1024 // max(a.shape[:2]))); a = a.repeat(k, 0).repeat(k, 1)
    f = io.BytesIO(); Image.fromarray(a).save(f, "PNG", compress_level=4); return f.getvalue()

# ---------------------------------------------------------------- materials
def parse(name):
    t = re.sub(r"//.*", "", read(name).decode("latin1")); d = {a.lower(): b.strip().strip('"') for a, b in re.findall(r'"?([$%]?[\w$%]+)"?[ \t]+"?([^"\r\n{}]+)"?', t)}; return (re.search(r"\w+", t) or [""])[0].lower(), d
SURF = dict(metal="metal", metalgrate="metalgrate", glass="glass", wood="wood", brick="brick", tile="tile", carpet="carpet", grass="grass", dirt="dirt", rock="rock", concrete="concrete", gravel="gravel", cloth="cloth", paper="paper", plastic="plastic", default="default", water="water")
def vmat(shader, color, trans, mode, surface, glow, cutoff=.5):
    L = [f'"Shader"\t\t"{shader}"']; lm = shader == "csgo_lightmappedgeneric.vfx"; T = "TextureLayer1" if lm else "Texture"
    if glow: L += ['"F_UNLIT"\t\t"1"', f'"F_BLEND_MODE"\t\t"{dict(solid=0, blend=1, test=2)[mode]}"']
    else:
        rough = "[0.900000 0.900000 0.900000 0.000000]"; L += [f'"{T}Roughness"\t\t"{rough}"', f'"{T}AmbientOcclusion"\t\t"materials/default/default_ao.tga"']
        if lm: L += ['"F_LAYERS"\t\t"0"', '"g_vLayer1Tint"\t\t"[1.000000 1.000000 1.000000]"', '"F_TEXTURETRANSFORMS"\t\t"0"']
        else: L += ['"TextureNormal"\t\t"materials/default/default_normal.tga"', '"TextureMetalness"\t\t"[0.000000 0.000000 0.000000]"']
        if mode == "test": L += ['"F_ALPHA_TEST"\t\t"1"', f'"g_flAlphaTestReference"\t\t"{cutoff:.6f}"']
        if mode == "blend": L += ['"F_TRANSLUCENT"\t\t"1"']
    L.append(f'"{T}Color"\t\t"{color}"')
    if mode != "solid": L.append(f'"{T}Translucency"\t\t"{trans}"')
    if surface: L.append('"SystemAttributes"\n\t{\n\t\t"PhysicsSurfaceProperties"\t\t"%s"\n\t}' % surface)
    return '"Layer0"\n{\n' + "".join("\t" + x + "\n" for x in L) + "}\n"
MATS = {}
def materials():
    for n in sorted(NAMES):
        if not n.endswith(".vmt"): continue
        key = n[10:-4]; shader, d = parse(n); base = d.get("$basetexture", "").lower().replace("\\", "/").replace(".vtf", "").strip("/"); src = f"materials/{base}.vtf"
        if src not in NAMES or "/overlays/" in key or key.startswith("effects/"): continue
        frames, flags = vtf(src); test, blend = d.get("$alphatest") == "1", d.get("$translucent") == "1" or "$alpha" in d; model = shader == "vertexlitgeneric"; out = clean(key); many = len(frames) if "toggletexturevar" in d else 1
        info = MATS[key] = dict(frames=many, mode="solid", w=frames[0].shape[1], h=frames[0].shape[0])
        for i, a in enumerate(frames[:many]):
            alpha = a[..., 3]; hard = ((alpha < 9) | (alpha > 246)).mean() > .95; mode = "test" if test or blend and hard and "$alpha" not in d else "blend" if blend else "solid"
            if mode != "solid" and alpha.min() > 250 and "$alpha" not in d: mode = "solid"
            info["mode"] = mode; crisp = bool(flags & 1) or max(a.shape[:2]) <= 32; f = f"materials/{out}" + (f"__f{i}" if many > 1 else ""); put(f + "_color.png", png(np.dstack([a[..., :3]]), crisp))
            if mode != "solid": put(f + "_trans.png", png(np.full_like(alpha, round(255 * float(d["$alpha"]))) if "$alpha" in d else alpha, crisp))
            s = SURF.get(d.get("$surfaceprop", "").lower(), "")
            put(f + ".vmat", vmat("csgo_vertexlitgeneric.vfx" if model else "csgo_lightmappedgeneric.vfx", f + "_color.png", f + "_trans.png", mode, s, False))
            if not model: put(f + "_glow.vmat", vmat("csgo_unlitgeneric.vfx", f + "_color.png", f + "_trans.png", mode, s, True))
    key = "effects/combineshield/comshieldwall3"; MATS[key] = dict(frames=1, mode="blend", w=256, h=256); f = f"materials/{key}"     # 31 frames of moving noise: a plain see-through purple instead
    put(f + "_color.png", png(np.full((16, 16, 3), (170, 80, 200), np.uint8), False)); put(f + "_trans.png", png(np.full((16, 16), 90, np.uint8), False))
    for g in (False, True): put(f"{f}{'_glow' if g else ''}.vmat", vmat("csgo_unlitgeneric.vfx" if g else "csgo_lightmappedgeneric.vfx", f + "_color.png", f + "_trans.png", "blend", "", g))
    for key, c in {"cs_italy/black": (.004,) * 3, "cs_havana/white": (.8,) * 3}.items():
        MATS[key] = dict(frames=1, mode="solid", w=64, h=64); a = np.full((16, 16, 3), round(255 * c[0] ** (1 / 2.2)), np.uint8); put(f"materials/{key}_color.png", png(a, False))
        for g in (False, True): put(f"materials/{key}{'_glow' if g else ''}.vmat", vmat("csgo_unlitgeneric.vfx" if g else "csgo_lightmappedgeneric.vfx", f"materials/{key}_color.png", "", "solid", "", g))

# ---------------------------------------------------------------- models
def quat_m(q):
    x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def euler_m(r):
    (cx, cy, cz), (sx, sy, sz) = np.cos(r), np.sin(r); return np.array([[cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz], [cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz], [-sy, sx * cy, cx * cy]])
def mdl(path):
    """Mesh of the first animation frame: {(bodypart, model): [(material name, [((x,y,z),(nx,ny,nz),(u,v)) * 3])]}, skins"""
    m = read(path); stem = path[:-4]; v = read(stem + ".vvd"); x = read(next(stem + e for e in (".dx90.vtx", ".vtx", ".dx80.vtx") if stem + e in NAMES)); g = lambda o, b=m: struct.unpack_from("<i", b, o)[0]; zs = lambda o: m[o:m.index(b"\0", o)].decode()
    nb, bo = g(156), g(160); bones = []
    for i in range(nb):
        o = bo + 216 * i; bones.append(dict(parent=g(o + 4), pos=np.array(struct.unpack_from("<3f", m, o + 32)), quat=struct.unpack_from("<4f", m, o + 44), rot=np.array(struct.unpack_from("<3f", m, o + 60)), ps=np.array(struct.unpack_from("<3f", m, o + 72)), rs=np.array(struct.unpack_from("<3f", m, o + 84)), inv=np.array(struct.unpack_from("<12f", m, o + 96)).reshape(3, 4)))
    pose = [(quat_m(b["quat"]), b["pos"]) for b in bones]; ad = g(184); start = ad + g(ad + 56) if g(180) and g(ad + 52) == 0 and g(ad + 56) else 0
    if start and struct.unpack_from("<i", m, ad + 84)[0]: start = ad + g(ad + g(ad + 80) + 4)
    def first(o, axis):
        off = struct.unpack_from("<h", m, o + 2 * axis)[0]; return struct.unpack_from("<h", m, o + off + 2)[0] if off else 0
    while start:
        bone, fl, nxt = struct.unpack_from("<BBh", m, start); o = start + 4
        if bone == 255: break
        b = bones[bone]; R, T = pose[bone]
        if fl & 2: q = struct.unpack_from("<3H", m, o); a = (q[0] / 32768 - 1, q[1] / 32768 - 1, (q[2] & 0x7fff) / 16384 - 1); w = math.sqrt(max(0, 1 - sum(c * c for c in a))); R = quat_m((*a, -w if q[2] & 0x8000 else w)); o += 6
        elif fl & 32: q = struct.unpack_from("<Q", m, o)[0]; a = [((q >> s & 0x1fffff) - 1048576) / 1048576.5 for s in (0, 21, 42)]; w = math.sqrt(max(0, 1 - sum(c * c for c in a))); R = quat_m((*a, -w if q >> 63 else w)); o += 8
        elif fl & 8: R = euler_m(b["rot"] * (0 if fl & 16 else 1) + b["rs"] * [first(o, k) for k in range(3)]); o += 6
        if fl & 1: h = np.frombuffer(m[o:o + 6], np.float16).astype(float); T = h
        elif fl & 4: T = b["pos"] * (0 if fl & 16 else 1) + b["ps"] * [first(o, k) for k in range(3)]
        pose[bone] = R, T
        if not nxt: break
        start += nxt
    world = []
    for b, (R, T) in zip(bones, pose):
        if b["parent"] >= 0: PR, PT = world[b["parent"]]; R, T = PR @ R, PR @ T + PT
        world.append((R, T))
    skin = [(R @ b["inv"][:, :3], R @ b["inv"][:, 3] + T) for b, (R, T) in zip(bones, world)]
    vs = g(56, v); raw = v[vs:g(60, v) if g(60, v) else None]; nf, fo = g(48, v), g(52, v); idx = np.arange(g(16, v)) if not nf else np.concatenate([np.arange(s, s + c) for l, s, c in (struct.unpack_from("<3i", v, fo + 12 * i) for i in range(nf))])
    def vert(i):
        o = 48 * int(idx[i]); w = struct.unpack_from("<3f", raw, o); bn = raw[o + 12:o + 16]; p, n = np.array(struct.unpack_from("<3f", raw, o + 16)), np.array(struct.unpack_from("<3f", raw, o + 28)); k = max(1, bn[3])
        return sum(w[j] * (skin[bn[j]][0] @ p + skin[bn[j]][1]) for j in range(k)), sum(w[j] * (skin[bn[j]][0] @ n) for j in range(k)), struct.unpack_from("<2f", raw, o + 40)
    tex = [zs(g(208) + 64 * i + g(g(208) + 64 * i)) for i in range(g(204))]; dirs = [zs(g(g(216) + 4 * i)) for i in range(g(212))]
    def mat(i): return next((clean(c) for d in dirs for c in [(d + tex[i]).lower().replace("\\", "/").strip("/")] if c in MATS), "cs_havana/white")
    nr, fam, so = g(220), g(224), g(228); skins = [[mat(struct.unpack_from("<h", m, so + 2 * (f * nr + r))[0]) for r in range(nr)] for f in range(fam)]; out = {}; start = 0
    for bp in range(g(232)):
        o = g(236) + 16 * bp; vb = g(32, x) + 8 * bp
        for k in range(g(o + 4)):
            mo = o + g(o + 12) + 148 * k; vm = vb + g(vb + 4, x) + 8 * k; lod = vm + g(vm + 4, x); tris = []
            for q in range(g(mo + 72)):
                me = mo + g(mo + 76) + 116 * q; vh = lod + g(lod + 4, x) + 9 * q
                for sg in range(g(vh, x)):
                    s = vh + g(vh + 4, x) + 25 * sg; nv, vo, ni, io_ = struct.unpack_from("<4i", x, s); ids = struct.unpack_from(f"<{ni}H", x, s + io_); base = g(mo + 84) // 48 + g(me + 12)
                    for t in range(0, ni, 3): tris.append((g(me), [vert(base + struct.unpack_from("<H", x, s + vo + 9 * i + 4)[0]) for i in ids[t:t + 3]]))
            out[bp, k] = tris
    return out, skins
MODELS = {}
def model(path, name, choose, solid=False):
    parts, skins = mdl(path); tris = [t for bp in sorted({b for b, _ in parts}) for t in parts[bp, choose.get(bp, 0)]]; o = ["o piece"]; F = collections.defaultdict(list); k = 1; lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for ref, t in tris:
        P = [p for p, _, _ in t]; face = np.cross(P[1] - P[0], P[2] - P[0])
        if np.dot(face, sum(n for _, n, _ in t)) < 0: t = t[::-1]
        for (x, y, z), (nx, ny, nz), (u, w) in t: o += [f"v {y:.4f} {z:.4f} {x:.4f}", f"vt {u:.5f} {1 - w:.5f}", f"vn {ny:.4f} {nz:.4f} {nx:.4f}"]; lo, hi = np.minimum(lo, (x, y, z)), np.maximum(hi, (x, y, z))
        F[ref].append(f"f {k}/{k}/{k} {k + 1}/{k + 1}/{k + 1} {k + 2}/{k + 2}/{k + 2}"); k += 3
    for r in sorted(F): o += [f"usemtl m{r}"] + F[r]
    put(f"models/undertale/{name}.obj", "\n".join(o) + "\n"); full = lambda s: f"materials/{s}.vmat"
    groups = '{ _class = "DefaultMaterialGroup" remaps = [ ' + "".join(f'{{ from = "m{r}.vmat" to = "{full(skins[0][r])}" }}, ' for r in sorted(F)) + '] use_global_default = false global_default_material = "" },\n'
    for i, s in enumerate(skins[1:], 1): groups += f'{{ _class = "MaterialGroup" name = "skin{i}" remaps = [ ' + "".join(f'{{ from = "{full(a)}" to = "{full(b)}" }}, ' for a, b in dict((skins[0][r], s[r]) for r in sorted(F)).items() if a != b) + "] },\n"
    phys = '   { _class = "PhysicsShapeList" children = [ { _class = "PhysicsHullFromRender" parent_bone = "" surface_prop = "default" collision_prop = "default" recenter_on_parent_bone = false offset_origin = [ 0.0, 0.0, 0.0 ] offset_angles = [ 0.0, 0.0, 0.0 ] faceMergeAngle = 10.0 maxHullVertices = 32 } ] },\n' if solid else ""
    put(f"models/undertale/{name}.vmdl", '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n{\n rootNode =\n {\n  _class = "RootNode"\n  children =\n  [\n   { _class = "MaterialGroupList" children = [\n' + groups + f' ] }},\n{phys}   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/undertale/{name}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
    MODELS[name] = dict(src=path, tris=len(tris), skins=len(skins), lo=[round(float(a), 1) for a in lo], hi=[round(float(a), 1) for a in hi])

if __name__ == "__main__":
    materials(); print(len(MATS), "materials", collections.Counter(m["mode"] for m in MATS.values()), {k: m["frames"] for k, m in MATS.items() if m["frames"] > 1})
    for p, n, ch, s in [("brewstersmodels/undertale/napstablook", "napstablook", {}, 0), ("fn_gooddummy", "gooddummy", {}, 1), ("fn_maddummy", "maddummy", {}, 1), ("humin/snowdin/annoyingdog/standing", "dog_standing", {}, 1), ("humin/snowdin/annoyingdog/sleeping", "dog_sleeping", {}, 1),
                        ("props/jb_undertale/mettaton", "mettaton", {}, 1), ("undertale/flowey_bodygroups", "flowey", {}, 1), ("undertale/flowey_bodygroups", "flowey_face1", {0: 1}, 1)] + [(f"props/jb_undertale/pillar{i}", f"pillar{i}", {}, 1) for i in ("", 2, 3, 4)]: model(f"models/{p}.mdl", n, ch, bool(s))
    for n, m in MODELS.items(): print(n, m)
    S = [n for n in NAMES if n.startswith("sound/")]
    for n in S: put("sounds/" + n[6:], read(n))
    json.dump(dict(mats=MATS, models=MODELS, sounds=[n[6:] for n in S]), open(os.path.join(WORK, "assets.json"), "w")); print(len(S), "sounds")

"""One smooth light for all surf ramps, painted into their picture.
Before: fixed pieces had one lightmap patch each, pieces per difficulty only the coarse light points. So every joint was a visible step.
Now the light is a smooth function of place and direction, calculated from the light stored in the original map, so two pieces that meet have the same value there.
build_full.py calls paint(): it writes materials/undertale_ramps/ and gives every ramp face its own part of a picture (ground texture x light, 1 texel = 1 unit)."""
import lzma, os, struct
import numpy as np
from PIL import Image
SIZE, PAD, STEP, BLUR, FLOOR = 4096, 12, 16, 90., .015
VMAT = '"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"F_BLEND_MODE"\t\t"0"\n\t"TextureColor"\t\t"materials/undertale_ramps/%s.vtex"\n\t"SystemAttributes"\n\t{\n\t\t"PhysicsSurfaceProperties"\t\t"gravel"\n\t}\n}\n'

# BC7 instead of the usual DXT1: DXT1 made reddish and greenish patches in the dark colors (error 0.6 of 255, BC7 0.07). The compiler makes it 2048 in both cases
NONE = '"CDmeImageProcessor" { "m_algorithm" "string" "%s" "m_stringArg" "string" "" "m_vFloat4Arg" "vector4" "0 0 0 0" }'
VTEX = """<!-- dmx encoding keyvalues2_noids 1 format vtex 1 -->
"CDmeVtex"
{
	"m_inputTextureArray" "element_array" [ "CDmeInputTexture" { "m_name" "string" "InputTexture0" "m_fileName" "string" "materials/undertale_ramps/@_color.png" "m_colorSpace" "string" "srgb" "m_typeString" "string" "2D" "m_imageProcessorArray" "element_array" [ """ + NONE % "None" + """ ] } ]
	"m_outputTypeString" "string" "2D"
	"m_outputFormat" "string" "BC7"
	"m_outputClearColor" "vector4" "0 0 0 0"
	"m_nOutputMinDimension" "int" "0"
	"m_nOutputMaxDimension" "int" "0"
	"m_textureOutputChannelArray" "element_array" [ "CDmeTextureOutputChannel" { "m_inputTextureArray" "string_array" [ "InputTexture0" ] "m_srcChannels" "string" "rgba" "m_dstChannels" "string" "rgba" "m_mipAlgorithm" """ + NONE % "Box" + """ "m_outputColorSpace" "string" "srgb" } ]
	"m_vClamp" "vector3" "0 0 0"
	"m_bNoLod" "bool" "0"
}
"""
def material_files(folder, k):
    for end, t in (("vtex", VTEX.replace("@", f"ramp{k}")), ("vmat", VMAT % f"ramp{k}")): open(os.path.join(folder, f"ramp{k}.{end}"), "w", newline="\n").write(t)

def original(bsp, models):
    """light samples of the original: place, direction, red green blue (linear, 1 = a white wall is white). models = {number: origin}, 0 = the world"""
    d = open(bsp, "rb").read()
    def lump(i):
        o, l = struct.unpack_from("<ii", d, 8 + 16 * i); b = d[o:o + l]
        if b[:4] != b"LZMA": return b
        a, c = struct.unpack_from("<II", b, 4); return lzma.decompress(b[12:17] + struct.pack("<Q", a) + b[17:17 + c], format=lzma.FORMAT_ALONE)
    hdr = not len(lump(8)); L = np.frombuffer(lump(53 if hdr else 8), np.uint8); F = lump(58 if hdr else 7); TI = lump(6); M = lump(14); out = []
    planes = np.frombuffer(lump(1), "<f4").reshape(-1, 5); V = np.frombuffer(lump(3), "<f4").reshape(-1, 3); ed = np.frombuffer(lump(12), "<u2").reshape(-1, 2); se = np.frombuffer(lump(13), "<i4")
    for m, move in models.items():
        first, count = struct.unpack_from("<2i", M, m * 48 + 40)
        for i in range(first, first + count):
            pn, _, _, fe, _, ti, disp = struct.unpack_from("<HBBihhh", F, i * 56); lo = struct.unpack_from("<i", F, i * 56 + 20)[0]; mx, my, sx, sy = struct.unpack_from("<4i", F, i * 56 + 28)
            if lo < 0 or disp >= 0: continue
            n = planes[pn, :3]; e = se[fe]; v0 = V[ed[e][0] if e >= 0 else ed[-e][1]]; lv = np.frombuffer(TI, "<f4", 8, ti * 72 + 32).reshape(2, 4); w, h = sx + 1, sy + 1; A = np.vstack([lv[:, :3], n])
            if abs(np.linalg.det(A)) < 1e-9: continue
            s, t = np.meshgrid(np.arange(w), np.arange(h)); q = L[lo:lo + 4 * w * h].reshape(-1, 4); P = np.linalg.solve(A, np.stack([s.ravel() + mx - lv[0, 3], t.ravel() + my - lv[1, 3], np.full(w * h, v0 @ n)])).T + move
            out.append(np.hstack([P, np.tile(n, (w * h, 1)), q[:, :3] * np.exp2(q[:, 3:].astype(np.int8).astype(float)) / 255]))
    return np.vstack(out)

def samples(O, F, cell=24):
    """only the samples that lie on a ramp face (not the ones in the margin of a lightmap), averaged per cell"""
    keep = []
    for f in F:
        n = np.array(f["n"]); p = np.array(f["p"]); c = p.mean(0); k = O[(np.abs((O[:, :3] - p[0]) @ n) < 2) & (O[:, 3:6] @ n > .999) & (O[:, :3] > p.min(0) - 1).all(1) & (O[:, :3] < p.max(0) + 1).all(1)]
        for a, b in zip(p, np.roll(p, -1, 0)): s = np.cross(n, b - a); s /= np.linalg.norm(s) + 1e-9; s *= np.sign((c - a) @ s); k = k[(k[:, :3] - a) @ s > 1]
        if len(k): keep.append(k)
    K = np.vstack(keep); _, inv = np.unique(np.hstack([np.floor(K[:, :3] / cell), np.round(K[:, 3:6] * 4)]).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); c = np.bincount(inv)
    return np.stack([np.bincount(inv, K[:, q]) / c for q in range(9)], 1).astype(np.float32)

def light(S, P, n):
    """smooth light at places P of a face with direction n. Near samples count by distance, far ones (S[1], coarse) only where nothing is near"""
    P = np.asarray(P, np.float32); n = np.asarray(n, np.float32); lo, hi = P.min(0) - 5 * BLUR, P.max(0) + 5 * BLUR; near = S[0][((S[0][:, :3] > lo) & (S[0][:, :3] < hi)).all(1) & (S[0][:, 3:6] @ n > .3)]; out = []
    for Q in np.array_split(P, len(P) // 1500 + 1):
        top = bot = 0
        for K, far in ((near, False), (S[1], True)):
            d = np.maximum((Q ** 2).sum(1)[:, None] + (K[:, :3] ** 2).sum(1) - 2 * Q @ K[:, :3].T, 0) / BLUR ** 2; w = (1e-3 / (1 + d) ** 2 if far else np.exp(-d / 2)) * (np.maximum(K[:, 3:6] @ n, 0) ** 6 + 1e-6); top = top + w @ K[:, 6:9]; bot = bot + w.sum(1)[:, None]
        out.append(top / bot)
    return np.vstack(out) + FLOOR

def paint(brushes, texture, bsp, models, out, mats):
    """changes the faces of the brushes: picture and place in it. mats = list of known materials of build_full.py"""
    F = [f for x in brushes for f in x["f"] if not f["m"].startswith("tools/")]; O = original(bsp, models); G = [f for f in F if .3 < f["n"][2] < .95]; O = O[((O[:, :3] > np.min([np.min(f["p"], 0) for f in G], 0) - 2) & (O[:, :3] < np.max([np.max(f["p"], 0) for f in G], 0) + 2)).all(1) & (O[:, 5] > .3) & (O[:, 5] < .95)]; S = samples(O, G, 40), samples(O, G, 200); src = np.asarray(Image.open(texture).convert("RGB")).astype(np.float32) / 255; src = src[::src.shape[0] // F[0]["th"], ::src.shape[1] // F[0]["tw"]] ** 2.2
    os.makedirs(os.path.join(out, "materials", "undertale_ramps"), exist_ok=True); C = []
    for f in F:
        n = np.array(f["n"], float); p = np.array(f["p"], float); a = np.cross((0, 0, 1), n) if abs(n[2]) < .98 else np.array((1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); s, t = p @ a, p @ b
        if np.ptp(t) > np.ptp(s): a, b = b, -a; s, t = p @ a, p @ b
        r = 1 if .3 < n[2] < .95 else .25      # texels per unit: the sides you do not surf on need less
        C.append((f, n, a, b, s.min(), t.min(), r, int(np.ceil(np.ptp(s) * r)) + 2 * PAD, int(np.ceil(np.ptp(t) * r)) + 2 * PAD))
    C.sort(key=lambda c: (-c[8], -c[7])); x = y = row = 0; pages = [np.zeros((SIZE, SIZE, 3), np.float32)]; rng = np.random.default_rng(1)
    for f, n, a, b, s0, t0, r, w, h in C:
        if x + w > SIZE: x, y, row = 0, y + row, 0
        if y + h > SIZE: pages.append(np.zeros((SIZE, SIZE, 3), np.float32)); x = y = row = 0
        o = n * (np.array(f["p"][0]) @ n); at = lambda i, j: o + ((i - PAD) / r + s0).reshape(-1, 1) * a + ((j - PAD) / r + t0).reshape(-1, 1) * b
        g = STEP * r; nx, ny = int(np.ceil(w / g)) + 1, int(np.ceil(h / g)) + 1; gx, gy = np.meshgrid(np.arange(nx) * g, np.arange(ny) * g); G = light(S, at(gx, gy), n).reshape(ny, nx, 3)
        u, v = (np.arange(w) + .5) / g, (np.arange(h) + .5) / g; i, j = u.astype(int), v.astype(int); u, v = (u - i)[None, :, None], (v - j)[:, None, None]; L = (G[j][:, i] * (1 - u) + G[j][:, i + 1] * u) * (1 - v) + (G[j + 1][:, i] * (1 - u) + G[j + 1][:, i + 1] * u) * v
        T = 0; X, Y = np.meshgrid(np.arange(w), np.arange(h))
        for dx in (.25, .75):
            for dy in (.25, .75): P = at(X + dx, Y + dy); T = T + src[np.floor(P @ f["v"][:3] + f["v"][3]).astype(int) % src.shape[0], np.floor(P @ f["u"][:3] + f["u"][3]).astype(int) % src.shape[1]] / 4
        pages[-1][y:y + h, x:x + w] = T.reshape(h, w, 3) * L
        k = len(pages) - 1; f.update(m=f"undertale_ramps/ramp{k}", u=(*map(float, a * r), float(x + PAD - s0 * r)), v=(*map(float, b * r), float(y + PAD - t0 * r)), tw=SIZE, th=SIZE); x += w; row = max(row, h)
    for k, page in enumerate(pages):
        im = 255 * np.clip(page, 0, 1) ** (1 / 2.2); Image.fromarray(np.clip(im + rng.random(im.shape[:2])[..., None] * (page.sum(2, keepdims=True) > 0), 0, 255).astype(np.uint8)).save(os.path.join(out, "materials", "undertale_ramps", f"ramp{k}_color.png"))
        material_files(os.path.join(out, "materials", "undertale_ramps"), k); mats[f"undertale_ramps/ramp{k}"] = dict(frames=1)
    print("ramp light: faces", len(F), "| original samples", len(S[0]), len(S[1]), "| pictures", len(pages)); return S

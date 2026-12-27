"""The look of our own map: floating islands in the sun, above the clouds. Shapes, materials and plants for all games.
    import art;  art.materials();  art.sky(g);  art.island(g, outline, top, deep);  art.plant(g, points)
Every model and the water come with CS2, so they cost no download and can be published. Until 2026-12-27 palms and water were borrowed from jb_san_palmora: 33 MB per map, and not ours."""
import math, os, random, sys
from common import *
ROCK, CLOUD, CLOUDS, PUFF, FALL, GRASS, LIME = (M(n) for n in ("rock", "cloud", "clouds", "puff", "fall", "grass", "lime"))
SAND, WOOD, TILES, STONE, WATER, NODRAW = "materials/de_anubis/hr_sand_ground01_beach.vmat", "materials/de_anubis/anubis_wood_planks01.vmat", LIME, LIME, M("lagoon"), "materials/tools/toolsnodraw.vmat"
DUST = "models/props/de_dust/hr_dust/foliage/"
FAR = dict(high=[DUST + n + ".vmdl" for n in ("palm_tree_card_01", "palm_tree_card_02", "palm_tree_skybox_01", "palm_tree_skybox_02")], low=[DUST + "fan_palm_03.vmdl", DUST + "fan_palm_02.vmdl", DUST + "banana_plant_03.vmdl"])        # for islands nobody reaches: flat palms of 4 KB instead of 150 KB
MODEL = dict(tall=DUST + "palm_tree_02.vmdl", tall2=DUST + "palm_tree_04.vmdl", sago=DUST + "fan_palm_01.vmdl", banana=DUST + "banana_plant_01.vmdl", palm="models/de_anubis/foliage/palm_tree_hr_01.vmdl", palm2="models/de_anubis/foliage/palm_tree_01.vmdl", small="models/de_anubis/foliage/palm_tree_small_01.vmdl", leaf="models/cs_italy/foliage/generic/generic_leaf_plant_1.vmdl", fern="models/cs_italy/foliage/fern/fern_plant_1.vmdl", hosta="models/cs_italy/foliage/hosta/hosta_plant_1.vmdl", stone="models/props/de_inferno/hr_i/rock_collection/rock_collection_b.vmdl", ivy="models/de_anubis/foliage/ivy02a_flowers01.vmdl", tree="models/cs_italy/foliage/tree/generic_tree_large_1.vmdl")

# ---------------------------------------------------------------- pictures, all made here
def noise(n, seed, power=2.0, stretch=(1, 1)):
    """soft random picture 0..1 that repeats without a seam"""
    import numpy as np
    R = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(n)[:, None] * n * stretch[1], np.fft.fftfreq(n)[None] * n * stretch[0]; k = np.hypot(fx, fy); k[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(R.normal(size=(n, n))) / k ** power * (k > .5)).real; lo, hi = np.percentile(a, (1, 99)); return np.clip((a - lo) / (hi - lo), 0, 1)
def bumps(h, strength):
    import numpy as np; from PIL import Image
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength; l = np.sqrt(dx * dx + dy * dy + 1); return Image.fromarray((np.dstack((-dx / l, dy / l, 1 / l)) * 127.5 + 127.5).astype("u1"))
def materials():
    import numpy as np; from PIL import Image
    pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1")); n = 1024; y = np.mgrid[:n, :n][0] / n; soft, fine, flat = noise(n, 1), noise(n, 2, 1.2), noise(n, 3, 1.7, (1, .25))
    # rock: warm layers, orange to brown (PLAN.md part 11)
    t = (y * 9 + (soft - .5) * 1.6 + (flat - .5) * 1.2) % 9; k = np.floor(t).astype(int) % 9; part = t - np.floor(t); tones = np.array([(196, 124, 72), (170, 98, 56), (212, 146, 90), (150, 84, 50), (188, 112, 62), (222, 160, 104), (162, 92, 54), (200, 130, 78), (138, 78, 48)], float)
    edge = np.clip(part / .12, 0, 1); shade = .72 + .28 * edge; body = tones[k] * (1 - .25 * part[..., None]) + tones[(k + 1) % 9] * .25 * part[..., None]; h = (1 - part) * .6 + fine * .5 + soft * .4
    lit("rock", None, picture=pic(body * (shade * (.82 + .36 * fine))[..., None]), normal=bumps(h, 5), rough=.9)
    # grass: fresh green with darker and yellow patches. limestone: big cream blocks
    q = noise(n, 11, .9); p = noise(n, 12, 2.2)[..., None]; lit("grass", None, picture=pic((np.array((92, 148, 48.)) * (1 - p) + np.array((158, 178, 74.)) * p) * (.62 + .62 * q)[..., None]), normal=bumps(q, 3), rough=.95, surface="grass")
    yy, xx = np.mgrid[:n, :n]; row = yy // 256; bx = (xx + 256 * (row % 2)) % 512; seam = np.minimum(np.minimum(bx, 511 - bx), np.minimum(yy % 256, 255 - yy % 256)); cut = np.clip(seam / 9, 0, 1); one = np.array([.96, 1.03, .93, 1., 1.05, .97, 1.01, .94])[(row * 2 + ((xx + 256 * (row % 2)) // 512) % 2) % 8]
    lit("lime", None, picture=pic(np.array((226, 206, 170.)) * (one * (.55 + .45 * cut) * (.88 + .2 * fine) * (.93 + .12 * soft))[..., None]), normal=bumps(cut * .5 + fine * .25, 5), rough=.8)
    # clouds: a floor of cloud, a thin layer over it, and single ones that stand far away
    a = noise(n, 4, 1.9); base = np.array((112, 158, 214.)) + (np.array((226, 238, 250.)) - np.array((112, 158, 214.))) * (np.clip(a * 1.15, 0, 1) ** 1.1)[..., None]; glow("cloud", picture=pic(base))
    b = noise(n, 5, 1.8); glow("clouds", picture=pic(np.full((n, n, 3), 240.)), mask=pic(np.clip((b - .45) * 2.2, 0, .85) * 255))
    R = np.random.default_rng(6); m = 512; yy, xx = np.mgrid[:m, :m] / m; see = np.zeros((m, m)); light = np.zeros((m, m))
    for i in range(46):
        cx = .5 + R.normal() * .17; r = R.uniform(.05, .13) * (1.25 - 1.5 * abs(cx - .5)); cy = .66 - R.random() ** 1.5 * .34 * max(0, 1 - (abs(cx - .5) / .36) ** 2); d = np.hypot(xx - cx, (yy - cy) * 1.05) / r; f = np.clip(1.25 - d, 0, 1); up = np.clip(.62 - .5 * (yy - cy) / r - .15 * (xx - cx) / r, 0, 1); w = f * (1 - see * .35); light = light * (1 - w) + up * w; see = np.maximum(see, f)
    wob = noise(m, 7, 1.6); see = np.clip(see * 1.5 - (1 - wob) * .75, 0, 1) * np.clip((.76 - yy) / .1, 0, 1) * np.clip(np.minimum(xx, 1 - xx) / .06, 0, 1); glow("puff", picture=pic(np.array((186, 204, 230.)) + (np.array((255, 254, 250.)) - np.array((186, 204, 230.))) * np.clip(light * 1.15, 0, 1)[..., None]), mask=pic(see * 255))
    # the lagoon: clear turquoise with thin lines of light, the sand below can be seen. Valve's water shader costs more and was dark blue here
    w = np.clip(sum(np.exp(-abs(noise(n, 40 + i, 1.9) - .5) / t) * k for i, t, k in ((0, .016, 1), (1, .012, .7))), 0, 1); sea = np.array((30, 168, 176.)) + (np.array((96, 214, 206.)) - np.array((30, 168, 176.))) * noise(n, 42, 2.2)[..., None]; glow("lagoon", picture=pic(sea + (np.array((214, 255, 246.)) - sea) * (w * .6)[..., None]), mask=pic(255 * (.46 + .3 * w)))
    s = noise(m, 8, 1.3, (.3, 5)); glow("fall", picture=pic(np.array((176, 226, 240.)) + (np.array((255, 255, 255.)) - np.array((176, 226, 240.))) * s[..., None]), mask=pic((.45 + .5 * s) * 255 * np.clip(np.minimum(xx, 1 - xx) / .12, 0, 1)))
def shiny(name, picture=None, illum=.35, rough=.35, color=(1, 1, 1)):
    """gets light and shadow, shines a bit by itself (illum), takes the color of SetColor"""
    c = "[%.6f %.6f %.6f 1.000000]" % tuple(color)
    if picture is not None: d = os.path.join(OUT, "materials", "sky_games"); os.makedirs(d, exist_ok=True); picture.save(os.path.join(d, name + "_color.png")); c = f"materials/sky_games/{name}_color.png"
    put(M(name), f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_vertexlitgeneric.vfx"\n\t"TextureColor"\t\t"{c}"\n\t"TextureNormal"\t\t"[0.501961 0.501961 0.996078 1.000000]"\n\t"TextureAmbientOcclusion"\t\t"materials/default/default_ao.tga"\n\t"TextureMetalness"\t\t"[0.000000 0.000000 0.000000 0.000000]"\n\t"TextureRoughness"\t\t"[{rough:.6f} {rough:.6f} {rough:.6f} 0.000000]"\n\t"F_SPECULAR_DIRECT"\t\t"1"\n\t"F_SPECULAR_INDIRECT"\t\t"1"\n\t"TextureSelfIllumMask"\t\t"[{illum:.6f} {illum:.6f} {illum:.6f} 0.000000]"\n\t"F_SELF_ILLUM"\t\t"1"\n}}\n')

# ---------------------------------------------------------------- shapes
def wrap(n, size):
    """texture from the side the face looks to, so neighbours fit together"""
    a = max(range(3), key=lambda i: abs(n[i])); return ((((0, 1, 0, 0), (0, 0, -1, 0)), ((1, 0, 0, 0), (0, 0, -1, 0)), ((1, 0, 0, 0), (0, -1, 0, 0)))[a]) + (size, size)
def flat_(w): n = normal(w); d = [sum(a * b for a, b in zip(n, p)) for p in w]; return max(d) - min(d) < .01 and len({tuple(round(v, 2) for v in p) for p in w}) == 4
def loft(g, start, loops, end, mats, physics="none", size=512):
    """closed body: a fan from start to the first loop, bands from loop to loop, a fan to the end. Loops go around counterclockwise, same number of points. mats = one per fan and band"""
    n = len(loops[0]); names = list(dict.fromkeys(mats)); f = [([start, loops[0][j], loops[0][(j + 1) % n]], mats[0]) for j in range(n)]
    for i, (p, q) in enumerate(zip(loops, loops[1:])):
        for j in range(n): k = (j + 1) % n; w = [p[j], q[j], q[k], p[k]]; f += [(w, mats[i + 1])] if flat_(w) else [([p[j], q[j], q[k]], mats[i + 1]), ([p[j], q[k], p[k]], mats[i + 1])]        # a flat side stays one piece: cut in two, the baked shadow has steps along the cut
    f += [([end, loops[-1][(j + 1) % n], loops[-1][j]], mats[-1]) for j in range(n)]
    return g.b.link(g.b.mesh([(normal(p), p, names.index(m), wrap(normal(p), size if m in (ROCK, M("h_ivory")) else 256)) for p, m in f], names, physics, smooth=.5))
def under(outline, top, deep, seed=0, rings=6, cliff=0, point=(0, 0)):
    """the loops of the rock below an island. cliff = how far it goes straight down first"""
    R = random.Random(seed); n = len(outline); cx, cy = sum(p[0] for p in outline) / n + point[0], sum(p[1] for p in outline) / n + point[1]; lump = [1 + .2 * math.sin(k * 2.4 + seed) * R.uniform(.4, 1) for k in range(n)]; out = []
    if cliff: out = [[(cx + (x - cx) * m, cy + (y - cy) * m, top - cliff * t) for x, y in outline for m in [w * R.uniform(.985, 1.02)]] for t, w in ((.3, 1.02), (.65, .985), (1, 1))]
    for i in range(1, rings + 1):
        t = i / rings; k = (1 - t * .94) ** .8 * (1 + .1 * math.sin(i * 2.1 + seed)); ring = []
        for j, (x, y) in enumerate(outline): m = max(.03, min(1.03, k * (1 + (lump[j] - 1) * min(1, 2 * t)) * R.uniform(.92, 1.07))); ring.append((cx + (x - cx) * m, cy + (y - cy) * m, top - cliff - (deep - cliff) * t ** 1.2 * R.uniform(.94, 1.04)))
        out.append(ring)
    return out, (cx, cy, min(p[2] for p in out[-1]) - (deep - cliff) * .07)
def island(g, outline, top, deep, seed=0, ground=GRASS, bump=0, physics="none", rings=6, rock=ROCK):
    R = random.Random(seed + 50); low, tip = under(outline, top, deep, seed, rings); n = len(outline); cx, cy = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
    inner = [(cx + (x - cx) * .55, cy + (y - cy) * .55, top + bump * R.uniform(.5, .9)) for x, y in outline]; return loft(g, (cx, cy, top + bump), [inner, [(x, y, top) for x, y in outline], *low], tip, [ground, ground] + [rock] * (len(low) + 1), physics)
def ring(x0, y0, x1, y1, n=28, seed=0, rough=0, grow=(0, 0, 0, 0), cut=1.42):
    """n points around a rectangle, counterclockwise. rough = how irregular, grow = more on the side of -x, -y, +x, +y, cut = how round the corners are (1.42 = not)"""
    R = random.Random(seed); cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; out = []
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / 4; c, s = math.cos(a), math.sin(a); k = min(1 / max(abs(c), abs(s)), cut); m = 1 + rough * R.random(); q = R.uniform(.75, 1.2) if rough else 1; x, y = c * k, s * k
        out.append((cx + x * w * m + (max(0, x) * grow[2] - max(0, -x) * grow[0]) * q, cy + y * h * m + (max(0, y) * grow[3] - max(0, -y) * grow[1]) * q))
    return out
def beveled(r, z, deep, mats, e=2):
    """block with a cut edge around the top. mats = [side, top]"""
    x0, y0, x1, y1 = r; A = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; B = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]; lo, mi, hi = [(*p, z - deep) for p in A], [(*p, z - e) for p in A], [(*p, z) for p in B]; w, d = x1 - x0, y1 - y0; f = [((0, 0, -1), lo[::-1], 0), ((0, 0, 1), hi, 1, ((1, 0, 0, -x0), (0, -1, 0, y1), w, d))]
    for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): j = (i + 1) % 4; f += [(n, [lo[i], lo[j], mi[j], mi[i]], 0), ((n[0], n[1], 1), [mi[i], mi[j], hi[j], hi[i]], 0)]
    return f, mats
def sheet(g, name, pts, mat, u, v, w, h, color="255 255 255"):
    """thin flat thing: 4 corners, picture axes (x, y, z, move) and size"""
    n = normal(pts); q = [tuple(a - 2 * b for a, b in zip(p, n)) for p in pts]; f = [(n, pts, 0, (u, v, w, h)), ([-a for a in n], q[::-1], 1)]
    for i in range(4): j = (i + 1) % 4; s = [pts[i], q[i], q[j], pts[j]]; f.append((normal(s), s, 1))
    return g.brush(name, [g.b.mesh(f, [mat, NODRAW], "none")], solid=False, color=color)
def cloud_floor(g, middle, half=15000, z=-2100, color="255 255 255"):
    x, y = middle; q = lambda h: [(x - half, y - half, h), (x + half, y - half, h), (x + half, y + half, h), (x - half, y + half, h)]
    sheet(g, "sky_floor", q(z), CLOUD, (1, 0, 0, 0), (0, -1, 0, 0), 9000, 9000, color); sheet(g, "sky_layer", q(z + 330), CLOUDS, (.9, .43, 0, 0), (.43, -.9, 0, 0), 5200, 5200, color)
def puffs(g, middle, count=14, far=(5200, 8600), seed=3, color="255 255 255"):
    R = random.Random(seed)
    for i in range(count):
        a = 2 * math.pi * (i + R.uniform(-.3, .3)) / count; d = R.uniform(*far); w = d * R.uniform(.22, .42); h = w * .8; x, y, z = middle[0] + d * math.cos(a), middle[1] + d * math.sin(a), R.uniform(-1500, 900); s, c = math.sin(a), -math.cos(a); P = lambda k, up: (x + s * k * w, y + c * k * w, z + up)
        pts = [P(1, -h), P(-1, -h), P(-1, h), P(1, h)]; u = (-s, -c, 0); mv = -sum(p * q for p, q in zip(pts[0], u)); pts = pts if sum(q * r for q, r in zip(normal(pts), (-math.cos(a), -math.sin(a), 0))) > 0 else pts[::-1]
        sheet(g, f"sky_puff_{i}", pts, PUFF, (*u, mv), (0, 0, -1, z + h), 2 * w, 2 * h, color)
def sky(g, middle=(0, 0), look="sky_de_vertigo", tint="255 255 255", haze="196 220 250", clouds=(5200, 8600)):
    g.sky = f"materials/skybox/{look}.vmat"; g.skylight = ".8"; cloud_floor(g, middle, color=tint); puffs(g, middle, far=clouds, color=tint)
    g.b.point(dict(classname="env_gradient_fog", targetname="haze", StartDisabled=0, fogcolor=haze, fogstrength="1", fogmaxopacity=".55", fogstart=2500, fogend=15000, fogfalloffexponent="1.4", heightfog=0, fadetime=1, farz=-1), (0, 0, 400))
SUN = dict(brightness="2.6", color="255 238 210", skyintensity="1.7")
def plant(g, kind, pos, R, size=(.8, 1.25), sink=2, lean=4): g.prop(MODEL[kind], (pos[0], pos[1], pos[2] - sink), R.uniform(0, 360), round(R.uniform(*size), 2), (R.uniform(-lean, lean), R.uniform(-lean, lean)), probed=True)
def far_island(g, x, y, z, w, seed, trees=5):
    """an island only to look at"""
    R = random.Random(seed); o = ring(x - w, y - w * R.uniform(.6, 1), x + w, y + w * R.uniform(.6, 1), 18, seed, .35, cut=1.05); island(g, o, z, w * R.uniform(1.5, 2.1), seed, bump=w * .12)
    def put_(model, a, d, up, size, sink): g.prop(model, (x + d * math.cos(a), y + d * math.sin(a) * .7, z + w * up - sink), R.uniform(0, 360), round(size, 2), (R.uniform(-6, 6), R.uniform(-6, 6)))
    for i in range(trees): put_(R.choice(FAR["high"]), R.uniform(0, 6.28), w * math.sqrt(R.random()) * .75, .05, R.uniform(1.5, 2.6), 10)        # the flat palms are small models, measured in pictures against the old ones
    for i in range(trees): k = R.random() < .25; put_(MODEL["stone"] if k else R.choice(FAR["low"]), R.uniform(0, 6.28), w * math.sqrt(R.random()) * .8, .04, R.uniform(1, 1.9), 6)

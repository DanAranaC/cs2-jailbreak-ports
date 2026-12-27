"""The heavenly look: white marble, gold, feathers, halos, soft clouds. For the hub and every game that wants it.   import art, heaven;  art.materials();  heaven.materials()
Everything here is calculated by us, only the small angel statue (heaven.ANGEL) is a model of CS2."""
import math, os, random
import art
from common import *
MARBLE, GOLD, FEATHER, SOFT, IVORY, PLAZA, PAVE, SHINE, BEAM = (M(n) for n in ("h_marble", "h_gold", "h_feather", "h_soft", "h_ivory", "h_plaza", "h_pave", "h_shine", "h_beam"))
ANGEL = "models/de_cbble/statue/statue_angel_1.vmdl"
def materials():
    import numpy as np; from PIL import Image, ImageDraw
    pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1")); n = 1024; soft, fine, warp = art.noise(n, 21, 2), art.noise(n, 22, 1.2), art.noise(n, 23, 1.8); y, x = np.mgrid[:n, :n] / n; white, gold = np.array((219, 214, 208.)), np.array((214, 158, 58.))
    # white marble: soft clouds in it, thin veins of grey and gold (where a noise crosses its middle)
    vein = np.exp(-(abs(warp - .5) / .012) ** 1.0); vein2 = np.exp(-(abs(soft - .5) / .007) ** 1.0); stone = white * (.93 + .09 * soft)[..., None]; stone = stone * (1 - .28 * vein[..., None]) + np.array((150, 146, 150.)) * .28 * vein[..., None]; stone = stone * (1 - .5 * vein2[..., None]) + gold * .5 * vein2[..., None]; lit("h_marble", None, picture=pic(stone), rough=.32)
    # paving: marble plates of 128 with thin gold lines
    q = np.minimum(np.minimum(x * 4 % 1, 1 - x * 4 % 1), np.minimum(y * 4 % 1, 1 - y * 4 % 1)); one = (np.floor(x * 4) + np.floor(y * 4)) % 2; f = stone * (1 - .06 * one)[..., None]; f = np.where(q[..., None] < .014, gold * .92, f); lit("h_pave", None, picture=pic(f), rough=.35)
    # the rock below: cream, rose and light gold layers
    rock = np.asarray(Image.open(os.path.join(OUT, "materials", "sky_games", "rock_color.png"))).astype(float); g_ = rock.mean(2, keepdims=True) / 255; lit("h_ivory", None, picture=pic(np.array((252, 226, 190.)) * (.42 + 1.05 * g_) * np.array((1, .985, .97))), normal=Image.open(os.path.join(OUT, "materials", "sky_games", "rock_normal.png")), rough=.85)
    # gold: painted, no real metal: metal is black until buildcubemaps has run
    art.shiny("h_gold", pic(np.array((255, 196, 84.)) * (.86 + .2 * fine)[..., None]), .5, .22); art.shiny("h_soft", pic(np.array((236, 232, 230.)) * (.95 + .06 * soft)[..., None]), .4, .95); glow("h_shine", (1., .86, .48))
    # a feather: quill in gold, slanted barbs, gold tip. Picture: left - right = across, top = tip
    m = 1024; yy, xx = np.mgrid[:m, :m] / m; d = abs(xx - .5) * 2; barb = .5 + .5 * np.sin((yy * 90 + d * 26) * 2 * np.pi / 2); rag = art.noise(m, 25, 1.5, (1, .4)); v = 1 - .13 * barb * (.3 + d) - .10 * d ** 2 - .05 * rag; c = np.array((232, 228, 223.)) * v[..., None]; t = np.clip((.2 - yy + .05 * (rag - .5)) / .16, 0, 1)[..., None] * .75; c = c * (1 - t) + gold * 1.05 * v[..., None] * t; c = np.where((d < .035)[..., None], gold, c); c = np.where((abs(d - .97) < .03)[..., None], c * .55 + gold * .5, c); lit("h_feather", None, picture=pic(c), rough=.6)
    # the floor of the plaza: a sun with rays, rings, and twelve pairs of feathers around it
    k = 2048; im = Image.new("RGB", (k * 2, k * 2), (240, 236, 228)); w = ImageDraw.Draw(im); C = k; P = lambda r, a: (C + r * k * math.cos(math.radians(a)), C - r * k * math.sin(math.radians(a))); G, L, B = (226, 172, 68), (250, 226, 160), (112, 158, 206)
    disc = lambda r, col: w.ellipse((C - r * k, C - r * k, C + r * k, C + r * k), fill=col); disc(1, (232, 226, 214)); disc(.985, G); disc(.965, (244, 240, 233))
    for i in range(72): w.line([P(.88, i * 5), P(.965, i * 5)], fill=G, width=6)
    disc(.88, G); disc(.868, (206, 222, 238)); disc(.80, G); disc(.79, (246, 242, 235))
    for i in range(24):
        a = i * 15
        if i % 2: w.polygon([P(.34, a - 3.4), P(.60, a - 5.4), P(.77, a), P(.60, a + 5.4), P(.34, a + 3.4)], fill=(222, 232, 243), outline=G, width=5); w.line([P(.34, a), P(.77, a)], fill=G, width=6); [w.line([P(.36 + .04 * j, a), P(.385 + .04 * j, a + s * (3.2 + 1.3 * min(j, 9 - j) * .35))], fill=(190, 206, 226), width=4) for j in range(9) for s in (-1, 1)]
        else: w.polygon([P(.30, a - 4), P(.79, a), P(.30, a + 4)], fill=G); w.polygon([P(.30, a - 2), P(.72, a), P(.30, a + 2)], fill=L)
    disc(.32, G); disc(.305, (246, 242, 235)); disc(.27, B); disc(.26, (206, 222, 238)); disc(.17, G); disc(.155, L)
    im = np.asarray(im.resize((k, k), Image.LANCZOS)).astype(float); shade = np.asarray(pic(255 * (.94 + .08 * soft)).resize((k, k))).astype(float) / 255; lit("h_plaza", None, picture=pic(im * .92 * shade[..., None]), rough=.3)
    s = np.mgrid[:256, :256] / 255.; side, down = np.sin(np.pi * s[1]) ** 1.5, np.clip(1 - s[0], 0, 1) ** 1.2; glow("h_beam", picture=pic(np.ones((256, 256, 3)) * (255, 238, 196)), mask=pic(255 * .34 * side * down))

# ---------------------------------------------------------------- shapes
P2 = lambda r, a, c=(0, 0): (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
def poly(g, pts, z0, z1, top, side=None, tx=None, physics="default"):
    """convex plate. pts = corners counterclockwise"""
    n = len(pts); f = [((0, 0, 1), [(*p, z1) for p in pts], 0, tx or ((1, 0, 0, 0), (0, -1, 0, 0), 512, 512)), ((0, 0, -1), [(*p, z0) for p in pts], 1, ((1, 0, 0, 0), (0, -1, 0, 0), 512, 512))]
    for i in range(n): a, b = pts[i], pts[(i + 1) % n]; q = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; v = normal(q); f.append((v, q, 1, art.wrap(v, 512)))
    return g.b.link(g.b.mesh(f, [top, side or top], physics))
def disc(g, c, r, z0, z1, top, side, n=48, picture=False): return poly(g, [P2(r, 360 * i / n, c) for i in range(n)], z0, z1, top, side, ((1, 0, 0, r - c[0]), (0, -1, 0, r + c[1]), 2 * r, 2 * r) if picture else None)
def arc(g, r0, r1, a0, a1, z0, z1, mat, side=None, c=(0, 0), step=7.5, physics="default"):
    n = max(1, round((a1 - a0) / step))
    for i in range(n): a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; poly(g, [P2(r0, a, c), P2(r1, a, c), P2(r1, b, c), P2(r0, b, c)], z0, z1, mat, side, physics=physics)
def lathe(g, at, rows, mats, n=16, physics="none", squash=(1, 1)):
    """turned body. rows = [(radius, height), ...] from the top down. mats = one per ring between rows, one for both ends"""
    x, y, z = at; loops = [[(x + r * math.cos(2 * math.pi * i / n) * squash[0], y + r * math.sin(2 * math.pi * i / n) * squash[1], z + h) for i in range(n)] for r, h in rows]; m = mats if isinstance(mats, list) else [mats] * (len(rows) - 1)
    return art.loft(g, (x, y, z + rows[0][1]), loops, (x, y, z + rows[-1][1]), [m[0], *m, m[-1]], physics)
def column(g, x, y, z, h, r=20):
    """marble column with golden ring, foot and head"""
    k = r / 20; lathe(g, (x, y, z), [(30 * k, h), (30 * k, h - 8 * k), (22 * k, h - 24 * k), (19 * k, h - 26 * k), (17 * k, h - 30 * k), (20 * k, 26 * k), (23 * k, 24 * k), (23 * k, 18 * k), (28 * k, 16 * k), (28 * k, 0)], [MARBLE, GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD, MARBLE, MARBLE], 14, "default")
def torus(g, c, R, r, axis, mat, n=48, m=12, name=None):
    """ring. axis = the direction it looks to"""
    l = math.sqrt(sum(a * a for a in axis)); w = [a / l for a in axis]; u = (1, 0, 0) if abs(w[0]) < .8 else (0, 1, 0); d = sum(a * b for a, b in zip(u, w)); u = [a - d * b for a, b in zip(u, w)]; l = math.sqrt(sum(a * a for a in u)); u = [a / l for a in u]; v = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]]
    def p(i, j): a, b = 2 * math.pi * i / n, 2 * math.pi * j / m; q = R + r * math.cos(b); return tuple(c[k] + q * (math.cos(a) * u[k] + math.sin(a) * v[k]) + r * math.sin(b) * w[k] for k in range(3))
    f = []
    for i in range(n):
        o = p(i + .5, 0); mid = tuple(c[k] + R * (math.cos(2 * math.pi * (i + .5) / n) * u[k] + math.sin(2 * math.pi * (i + .5) / n) * v[k]) for k in range(3))
        for j in range(m): q = [p(i, j), p((i + 1) % n, j), p((i + 1) % n, (j + 1) % m), p(i, (j + 1) % m)]; e = [sum(s[k] for s in q) / 4 - mid[k] for k in range(3)]; t = normal(q); t = t if sum(a * b for a, b in zip(t, e)) > 0 else [-a for a in t]; f.append((t, q, 0, art.wrap(t, 256)))
    k = g.b.mesh(f, [mat], "none", smooth=.5); return g.brush(name, [k], solid=False) if name else g.b.link(k)
def blade(g, base, along, across, long, wide, bend=0, thick=14, mat=FEATHER, physics="none", n=9):
    """one big feather. along = direction of the quill, across = to its side, bend = so far the tip goes to the side of the third direction"""
    unit = lambda a: [q / math.sqrt(sum(p * p for p in a)) for q in a]; a = unit(along); d = sum(p * q for p, q in zip(across, a)); s = unit([p - d * q for p, q in zip(across, a)]); up = [s[1] * a[2] - s[2] * a[1], s[2] * a[0] - s[0] * a[2], s[0] * a[1] - s[1] * a[0]]; rows = []
    for i in range(n + 1):
        t = i / n; w = wide / 2 * max(.03, min(1, .32 + 2.6 * t) * math.sqrt(max(0, 1 - max(0, (t - .55) / .45) ** 2.4))); b = bend * t * t; q = [base[k] + a[k] * long * t + up[k] * b for k in range(3)]; h = thick * (1 - .7 * t); lift = w * .12
        rows.append([tuple(q[k] + s[k] * e * w + up[k] * v for k in range(3)) for e, v in ((-1, 0), (0, lift + h), (1, 0), (0, lift - h * .4))])
    f = []; ax = lambda v, m: (*v, m); o = -sum(p * q for p, q in zip(base, s)) + wide / 2; tip = sum((base[k] + a[k] * long) * a[k] for k in range(3)); tx = ((*s, o), (*[-p for p in a], tip), wide, long)
    for p, q in zip(rows, rows[1:]):
        for i, want in enumerate((1, 1, -1, -1)): j = (i + 1) % 4; z = [p[i], p[j], q[j], q[i]]; v = normal(z); v = v if sum(x * y for x, y in zip(v, up)) * want > 0 else [-x for x in v]; f.append((v, [z[0], z[1], z[2]], 0, tx)); f.append((v, [z[0], z[2], z[3]], 0, tx))
    for r, want in ((rows[0], -1), (rows[-1], 1)): f.append(([x * want for x in a], r, 0, tx))
    return g.b.link(g.b.mesh(f, [mat], physics, smooth=.8))
def cloud(g, x, y, z, w, R, flat=.55, balls=7):
    """soft white heap: balls that go into each other"""
    for i in range(balls):
        a, d = R.uniform(0, 6.28), w * R.uniform(.25, .75) * (i > 0); r = w * R.uniform(.34, .52) * (1.25 if i == 0 else 1); n = 14; rows = [(r * math.sin(math.pi * k / 8), r * flat * math.cos(math.pi * k / 8)) for k in range(1, 8)]; cx, cy, cz = x + d * math.cos(a), y + d * math.sin(a), z + R.uniform(-.1, .12) * w - r * flat * .35 * (i > 0)
        art.loft(g, (cx, cy, cz + r * flat), [[(cx + q * math.cos(2 * math.pi * j / n), cy + q * math.sin(2 * math.pi * j / n), cz + h) for j in range(n)] for q, h in rows], (cx, cy, cz - r * flat), [SOFT] * 8)
def wing(g, base, side, size, z_lean=.16, layers=((9, 1, .0), (8, .66, 46), (6, .4, 84)), face=-1):
    """a wing that stands upright. base = its root, side = +1 to +x or -1, face = its front looks to -y (-1) or +y"""
    for count, long, front in layers:
        for i in range(count):
            t = i / (count - 1); a = math.radians(84 - 92 * t ** .9); r = size * .26 * t; root = (base[0] + side * r * 1.15, base[1] + face * front * size / 1200, base[2] + size * (.20 + .24 * math.sin(math.pi * min(1, t * 1.1)) * (1 - .3 * t)))
            l = size * long * (1 - .42 * t ** 1.3); blade(g, root, (side * math.cos(a), -face * z_lean * (1 - t), math.sin(a)), (side * math.sin(a), 0, -math.cos(a)), l, l * .21 + size * .03, -side * face * size * .05, 12 * size / 1200)
def falls(g, name, x, y, z, yaw, wide, deep, out=30):
    """water over an edge at (x, y, z), yaw = away from the land"""
    ox, oy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); ux, uy = -oy, ox; path = [(-70, 3), (out - 10, 1), (out + 12, -26), (out + 26, -140), (out + 40, -deep)]
    for (d0, z0), (d1, z1) in zip(path, path[1:]):
        P = lambda s, d, h: (x + ux * s * wide / 2 + ox * d, y + uy * s * wide / 2 + oy * d, z + h); q = [P(-1, d0, z0), P(-1, d1, z1), P(1, d1, z1), P(1, d0, z0)]; q = q if sum(a * b for a, b in zip(normal(q), (ox, oy, .5))) > 0 else q[::-1]; art.sheet(g, name, q, art.FALL, (ux, uy, 0, -(x * ux + y * uy) + wide / 2), (0, 0, -1, z), wide, 420)
SUN = dict(brightness="2.0", color="255 220 164", skyintensity="1.35")

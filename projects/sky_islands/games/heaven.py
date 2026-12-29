"""The heavenly look: white marble, gold, feathers, halos, soft clouds. For the hub and every game that wants it.   import art, heaven;  art.materials();  heaven.materials()
Everything here is calculated by us, only the small angel statue (heaven.ANGEL) is a model of CS2."""
import math, os, random
import art
from common import *
MARBLE, GOLD, FEATHER, SOFT, IVORY, PLAZA, PAVE, SHINE, BEAM, DESK = (M(n) for n in ("h_marble", "h_gold", "h_feather", "h_soft", "h_ivory", "h_plaza", "h_pave", "h_shine", "h_beam", "h_desk"))
ANGEL = "models/de_cbble/statue/statue_angel_1.vmdl"
PAD = .03        # so far the quarter of h_plaza goes over its edges, so that no line shows where two quarters meet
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
    # only the quarter north east is kept, disc() mirrors it: twice as sharp for the same size
    # the floor of the plaza: a sun with rays, rings, and twelve pairs of feathers around it
    k = 4096; pad_ = round(k * PAD); C = k + pad_; im = Image.new("RGB", (C * 2, C * 2), (232, 226, 214)); w = ImageDraw.Draw(im); P = lambda r, a: (C + r * k * math.cos(math.radians(a)), C - r * k * math.sin(math.radians(a))); G, L, B = (226, 172, 68), (250, 226, 160), (112, 158, 206)
    disc = lambda r, col: w.ellipse((C - r * k, C - r * k, C + r * k, C + r * k), fill=col); disc(1, (232, 226, 214)); disc(.985, G); disc(.965, (244, 240, 233))
    for i in range(72): w.line([P(.88, i * 5), P(.965, i * 5)], fill=G, width=12)
    disc(.88, G); disc(.868, (206, 222, 238)); disc(.80, G); disc(.79, (246, 242, 235))
    broad = lambda r: math.degrees(math.atan((.0202 + (r - .34) / .26 * .0362 if r < .6 else .0564 * (.77 - r) / .17) / r))        # half of the feather at this radius, in degrees: its lines end before its edge
    for i in range(24):
        a = i * 15
        if i % 2: w.polygon([P(.34, a - 3.4), P(.60, a - 5.4), P(.77, a), P(.60, a + 5.4), P(.34, a + 3.4)], fill=(222, 232, 243), outline=G, width=10); w.line([P(.34, a), P(.77, a)], fill=G, width=12); [w.line([P(.36 + .04 * j, a), P(.385 + .04 * j, a + s * min(3.2 + .455 * min(j, 9 - j), .86 * broad(.385 + .04 * j)))], fill=(190, 206, 226), width=8) for j in range(9) for s in (-1, 1)]
        else: w.polygon([P(.30, a - 4), P(.79, a), P(.30, a + 4)], fill=G); w.polygon([P(.30, a - 2), P(.72, a), P(.30, a + 2)], fill=L)
    disc(.32, G); disc(.305, (246, 242, 235)); disc(.27, B); disc(.26, (206, 222, 238)); disc(.17, G); disc(.155, L)
    im = np.asarray(im.crop((C - pad_, 0, 2 * C, C + pad_)).resize((2048, 2048), Image.LANCZOS)).astype(float); shade = np.asarray(pic(255 * (.94 + .08 * soft)).resize((2048, 2048))).astype(float) / 255; lit("h_plaza", None, picture=pic(im * .92 * shade[..., None]), rough=.3)
    s = np.mgrid[:256, :256] / 255.; side, down = np.sin(np.pi * s[1]) ** 1.5, np.clip(1 - s[0], 0, 1) ** 1.2; glow("h_beam", picture=pic(np.ones((256, 256, 3)) * (255, 238, 196)), mask=pic(255 * .34 * side * down))

    glow("h_desk", picture=desk_picture())
def desk_picture(w=1024, h=640):
    """the screen of the guard desk: a gear, three sliders, which key"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (w, h), (16, 24, 58)); d = ImageDraw.Draw(im); G, L, B = (255, 200, 84), (255, 240, 205), (54, 78, 140); font = lambda s: ImageFont.truetype("arialbd.ttf", s); mid = lambda y, t, s, c: d.text((w / 2, y), t, c, font(s), anchor="mm")
    for y in range(h): d.line([(0, y), (w, y)], fill=tuple(round(a + (b - a) * y / h) for a, b in zip((34, 52, 112), (12, 18, 46))))
    d.rounded_rectangle((18, 18, w - 18, h - 18), 40, outline=G, width=8); mid(100, "GAME SETTINGS", 92, L)
    cx, cy, a = 230, 330, lambda r, t: (230 + r * math.cos(math.radians(t)), 330 + r * math.sin(math.radians(t)))
    for i in range(8): t = 45 * i; d.polygon([a(90, t - 16), a(142, t - 10), a(142, t + 10), a(90, t + 16)], fill=G)
    for r, c in ((108, G), (52, (22, 34, 78))): d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    for y, part, c in ((230, .72, (90, 225, 130)), (330, .35, (95, 175, 255)), (430, .55, (255, 120, 150))):
        x0, x1 = 430, 940; x = x0 + (x1 - x0) * part; d.rounded_rectangle((x0, y - 13, x1, y + 13), 13, fill=B); d.rounded_rectangle((x0, y - 13, x, y + 13), 13, fill=c); d.ellipse((x - 32, y - 32, x + 32, y + 32), fill=L, outline=G, width=7)
    d.rounded_rectangle((330, 504, 694, 596), 28, fill=G); mid(550, "PRESS  E", 62, (22, 30, 62)); return im

# ---------------------------------------------------------------- shapes
P2 = lambda r, a, c=(0, 0): (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
def poly(g, pts, z0, z1, top, side=None, tx=None, physics="default"):
    """convex plate. pts = corners counterclockwise"""
    n = len(pts); f = [((0, 0, 1), [(*p, z1) for p in pts], 0, tx or ((1, 0, 0, 0), (0, -1, 0, 0), 512, 512)), ((0, 0, -1), [(*p, z0) for p in pts], 1, ((1, 0, 0, 0), (0, -1, 0, 0), 512, 512))]
    for i in range(n): a, b = pts[i], pts[(i + 1) % n]; q = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; v = normal(q); f.append((v, q, 1, art.wrap(v, 512)))
    return g.b.link(g.b.mesh(f, [top, side or top], physics))
def disc(g, c, r, z0, z1, top, side, n=48, picture=False, physics="default"):
    """round plate. picture = h_plaza: four quarters that mirror one quarter of the picture. n must be a multiple of 4"""
    pts = [P2(r, 360 * i / n, c) for i in range(n)]
    if not picture: return poly(g, pts, z0, z1, top, side, physics=physics)
    f = [((0, 0, -1), [(*p, z0) for p in pts], 1, ((1, 0, 0, 0), (0, -1, 0, 0), 512, 512))]; m = r * PAD; q = n // 4
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): f.append(((0, 0, 1), [(*c, z1)] + [(*pts[(i * q + j) % n], z1) for j in range(q + 1)], 0, ((sx, 0, 0, m - sx * c[0]), (0, -sy, 0, r + m + sy * c[1]), r + 2 * m, r + 2 * m)))
    for i in range(n): a, b = pts[i], pts[(i + 1) % n]; w = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; v = normal(w); f.append((v, w, 1, art.wrap(v, 512)))
    return g.b.link(g.b.mesh(f, [top, side], physics))
def arc(g, r0, r1, a0, a1, z0, z1, mat, side=None, c=(0, 0), step=7.5, physics="default"):
    n = max(1, round((a1 - a0) / step))
    for i in range(n): a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; poly(g, [P2(r0, a, c), P2(r1, a, c), P2(r1, b, c), P2(r0, b, c)], z0, z1, mat, side, physics=physics)
def lathe(g, at, rows, mats, n=16, physics="none", squash=(1, 1)):
    """turned body. rows = [(radius, height), ...] from the top down. mats = one per ring between rows, one for both ends"""
    if max(r for r, _ in rows) > 14: n = max(n, 24)        # fewer sides look low resolution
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
def blade(g, base, along, across, long, wide, bend=0, thick=14, mat=FEATHER, physics="none", n=16):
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
def desk(g, x, y, z, look):
    """the desk where guards change the settings: a leaning screen in gold and marble on a turned foot, small wings. z = floor, look = the way a player looks who uses it.
    The middle of the screen is at z + 42, that is what MAP.desks needs"""
    f = (math.cos(math.radians(look)), math.sin(math.radians(look))); r = (f[1], -f[0]); c, s = math.cos(math.radians(28)), math.sin(math.radians(28)); turn = lambda u, v, n: (r[0] * u + f[0] * (v * c - n * s), r[1] * u + f[1] * (v * c - n * s), v * s + n * c)       # u = to the right, v = up the screen, n = out of it
    P = lambda u, v, n: tuple(a + b for a, b in zip((x, y, z + 42), turn(u, v, n)))
    def plate(lo, hi, mat, physics="none", tx=None): return g.b.link(g.b.mesh([(turn(*n), [P(*p) for p in pts], 0, *([tx] if tx else [])) for n, pts, _ in box(lo, hi)], [mat], physics))
    plate((-28, -20, -5), (28, 20, -1.6), GOLD, "convex_single"); plate((-26, -18, -2), (26, 18, .6), MARBLE, "convex_single")
    U, V, o = turn(1, 0, 0), turn(0, -1, 0), (x, y, z + 42); at = lambda a, m: -sum(p * q for p, q in zip(a, o)) + m
    plate((-22, -13.75, .2), (22, 13.75, 1.2), DESK, tx=((*U, at(U, 22)), (*V, at(V, 13.75)), 44, 27.5))
    for e in (-1, 1): plate((-24, min(e * 13.6, e * 15.6), .3), (24, max(e * 13.6, e * 15.6), 2.2), GOLD); plate((min(e * 21.8, e * 23.7), -13.9, .4), (max(e * 21.8, e * 23.7), 13.9, 2), GOLD)
    n = 16; ring = lambda rad, h: [(x + rad * math.cos(2 * math.pi * i / n), y + rad * math.sin(2 * math.pi * i / n), z + h) for i in range(n)]
    def lean(rad, drop):        # a ring that lies under the leaning plate
        q = []
        for a, b, _ in ring(rad, 0): d = (a - x) * f[0] + (b - y) * f[1]; q.append((a, b, z + 42 - 3.4 / c - drop + d * s / c))
        return q
    art.loft(g, (x, y, z + 42 - 3.4 / c), [lean(15, 0), lean(14, 4), ring(9, 22), ring(11.5, 21), ring(11.5, 18), ring(8, 17), ring(10, 8), ring(19, 5), ring(22, 4), ring(22, 0)], (x, y, z), [GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD, MARBLE, GOLD, GOLD, GOLD, GOLD], "default")
    for e in (-1, 1):
        for k, a in enumerate((58, 30, 4)): t = math.radians(a); along = [e * r[i] * math.cos(t) for i in (0, 1)] + [math.sin(t)]; blade(g, P(e * 26, 4 - 4 * k, -2.6), along, [e * r[i] * math.sin(t) for i in (0, 1)] + [-math.cos(t)], 25 - 4 * k, 9, 2, 1.8, n=5)
def cloud(g, x, y, z, w, R, flat=.55, balls=7):
    """soft white heap: balls that go into each other"""
    for i in range(balls):
        a, d = R.uniform(0, 6.28), w * R.uniform(.25, .75) * (i > 0); r = w * R.uniform(.34, .52) * (1.25 if i == 0 else 1); n = 24; rows = [(r * math.sin(math.pi * k / 12), r * flat * math.cos(math.pi * k / 12)) for k in range(1, 12)]; cx, cy, cz = x + d * math.cos(a), y + d * math.sin(a), z + R.uniform(-.1, .12) * w - r * flat * .35 * (i > 0)
        art.loft(g, (cx, cy, cz + r * flat), [[(cx + q * math.cos(2 * math.pi * j / n), cy + q * math.sin(2 * math.pi * j / n), cz + h) for j in range(n)] for q, h in rows], (cx, cy, cz - r * flat), [SOFT] * 12)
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
def lobby(g, room, podium, z, halo=True):
    """waiting room and podium, the same for every game (core.js: lobby). Everything looks to the north (+y): the gate of the room, the front of the podium. z = floor, it must already be there.
    room = (x0, y0, x1, y1), at least 400 x 300. podium = (x, y) of its middle, free space of 500 x 330 in front. halo = the ring over the podium, not when a showpiece stands behind it. Returns MAP.room"""
    CLIP = "materials/tools/toolsplayerclip.vmat"; x0, y0, x1, y1 = room; cx = (x0 + x1) / 2; D = 60; W = 10
    for a, b, c, d in ((x0, y0, x1, y0 + W), (x0, y0 + W, x0 + W, y1 - W), (x1 - W, y0 + W, x1, y1 - W), (x0, y1 - W, cx - D, y1), (cx + D, y1 - W, x1, y1)):       # low walls, everybody can look in and out. Over them it is closed for players
        g.block((a, b, z), (c, d, z + 40), MARBLE); g.b.link(g.cubes([((a - 2, b - 2, z + 40), (c + 2, d + 2, z + 46))], GOLD)); g.block((a + 1, b + 1, z + 46), (c - 1, d - 1, z + 420), CLIP)
    g.block((cx - D, y1 - W + 1, z + 128), (cx + D, y1 - 1, z + 420), CLIP)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), (cx - D - 8, y1), (cx + D + 8, y1)): column(g, x, y, z, 150, 13)
    for a, b, c, d in ((x0 - 12, y0 - 12, x1 + 12, y0 + 12), (x0 - 12, y1 - 12, x1 + 12, y1 + 12), (x0 - 12, y0 + 12, x0 + 12, y1 - 12), (x1 - 12, y0 + 12, x1 + 12, y1 - 12)): g.b.link(g.cubes([((a, b, z + 150), (c, d, z + 162))], GOLD))
    g.brush("room_gate", [g.cube((cx - D + 5 + 18 * i, y1 - 7, z + 1), (cx - D + 11 + 18 * i, y1 - 2, z + 126), GOLD) for i in range(7)], on=False)
    g.block((cx - 190, y1 - 5, z + 163), (cx + 190, y1 + 5, z + 275), M("dark")); g.b.link(g.cubes([((cx - 196, y1 - 8, z + 275), (cx + 196, y1 + 8, z + 283))], GOLD))
    for i, (h_, px, col) in enumerate(((252, .5, "255 205 100 255"), (223, .32, "150 255 170 255"), (199, .25, "255 255 255 255"), (178, .25, "255 255 255 255"))): g.text("", (cx, y1 + 6.5, z + h_), 90, px, col, f"room_{i}", 64)
    px, py = podium; steps = ((px, 60), (px + 95, 40), (px - 95, 24))
    for i, (x, high) in enumerate(steps): g.block((x - 46, py - 40, z), (x + 46, py + 40, z + high), MARBLE); g.b.link(g.cubes([((x - 47.4, py - 41.4, z + high - 7), (x + 47.4, py + 41.4, z + high + .6))], GOLD)); g.text(str(i + 1), (x, py + 42.5, z + (high - 7) / 2), 90, (.62, .42, .24)[i], "196 138 40 255", "", 64)
    if halo: torus(g, (px, py - 62, z + 190), 86, 7, (0, 1, 0), SHINE, 40, 10)
    [column(g, px + s * 170, py - 50, z, 200, 14) for s in (-1, 1)]
    slots = [(round(x0 + 50 + (x1 - x0 - 100) * i / 7), round(y0 + 50 + (y1 - y0 - 120) * j / 3), z + 4) for j in range(4) for i in range(8)]
    return dict(box=[x0, y0, x1, y1, z], gate=[cx, y1 - 5, z], slots=slots, podium=[(x, py, z + high + 4) for x, high in steps], front=[(px - 240 + 60 * i, py + 120 + 60 * j, z + 4) for j in range(3) for i in range(9)])
def terrace(g, y1, R, X=820, deep=520):
    """the place in the south of a game of survive.js: waiting room, podium, desk at the rail in the north (y1). Returns dict(room, desks, watch, spawn_t, spawn_ct)"""
    CLIP = "materials/tools/toolsplayerclip.vmat"; y0 = y1 - deep; gold = lambda lo, hi: g.b.link(g.cubes([(lo, hi)], GOLD)); g.block((-X, y0, -50), (X, y1, 0), PAVE); gold((-X - 5, y0 - 5, -62), (X + 5, y1 + 5, -50.4))
    for lo, hi in (((-X, y1 - 14), (X, y1)), ((-X, y0), (X, y0 + 14)), ((-X, y0 + 14), (-X + 14, y1 - 14)), ((X - 14, y0 + 14), (X, y1 - 14))): g.block((*lo, 0), (*hi, 34), MARBLE); gold((lo[0] - 3, lo[1] - 3, 34), (hi[0] + 3, hi[1] + 3, 40)); g.block((*lo, 40), (*hi, 700), CLIP)
    room = lobby(g, (-740, y0 + 40, -300, y0 + 360), (440, y0 + 90), 0); disc(g, (0, y0 + 230), 118, -.5, 1.2, PLAZA, GOLD, 40, True); art.island(g, art.ring(-X - 30, y0 - 40, X + 30, y1 + 20, 36, 4, .03, cut=1.3), -62.5, 900, 6, IVORY, rock=IVORY)
    for x in range(-780, 781, 260): cloud(g, x, y0 - 50, -110, 190, R, balls=4)
    for s in (-1, 1): column(g, s * (X + 34), y1 - 20, -62, 400, 22); torus(g, (s * (X + 34), y1 - 20, 356), 38, 4, (0, 0, 1), SHINE, 28, 8); cloud(g, s * (X + 60), y0 + 280, -110, 200, R, balls=5)
    desk(g, 0, y1 - 70, 0, 90); return dict(room=room, desks=[(0, y1 - 70, 42)], watch=[(x, y1 - 40, 4) for x in range(-760, 761, 80) if abs(x) > 70], spawn_t=[(*p, 90) for p in room["slots"][:16]], spawn_ct=[(x, y0 + 280, 4, 90) for x in range(-180, 181, 40)])
def board(g, y, R, rock=40, clouds=90):
    """the board of survive.js in the north on its own rock, looks to the south. Returns how many lines it has"""
    gold = lambda lo, hi: g.b.link(g.cubes([(lo, hi)], GOLD)); g.block((-300, y, 110), (300, y + 26, 420), M("dark")); gold((-308, y - 5, 420), (308, y + 31, 434)); gold((-308, y - 5, 98), (308, y + 31, 110))
    for s in (-1, 1): column(g, s * 326, y + 13, -140, 590, 26); torus(g, (s * 326, y + 13, 486), 42, 5, (0, 0, 1), SHINE, 28, 8)
    for i in range(7): g.text("", (0, y - 1.5, 376 - (0 if not i else 22 + 34 * i)), 270, 1.0 if not i else .5, "255 205 100 255" if not i else "255 255 255 255", f"board_{i}", 64)
    art.island(g, [(x, y + rock + q * .42) for x, q in [P2(430, 360 / 28 * k) for k in range(28)]], -140, 620, 9, IVORY, rock=IVORY)
    for x in (-300, -100, 100, 300): cloud(g, x, y + clouds, -165, 170, R, balls=4)
    return 7
def finale(g):
    """effects and the sounds that every game of survive.js has"""
    for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf"); g.fx(f"spark_{i}", "particles/impact_fx/impact_spark_spray_large.vpcf")
    for n, f, far, v, p in (("beep", "ui/counter_beep", 5000, .5, .9), ("go", "ui/counter_beep_done", 5000, .7, 1), ("hit", "ui/armsrace_kill_01", 1500, .7, 1), ("out", "ui/armsrace_kill_01", 3000, .8, .7), ("win", "ui/armsrace_level_up_e", 5000, .8, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 5000, .6, 1), ("click", "ui/menu_accept", 500, .6, 1)): g.sound(n, f, far, v, p)
SUN = dict(brightness="2.0", color="255 220 164", skyintensity="1.35")

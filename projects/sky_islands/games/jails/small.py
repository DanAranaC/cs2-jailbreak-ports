"""The jails for one person: Eye, Moth, Crown, Mask. See frame.py"""
from frame import *
def eye():
    """Astrolabe: a fixed ring stands through the platform, two leaning rings turn around the Eye, the cell is under it"""
    j = Jail("eye", 1); b, it, R_ = j.main, j.things, j.R; C = ngon(8, 140); P = oval(222, 222, 32); platform(b, P, 230); inlay(b, C, (-24, 2), (-30, 1), (40, 2.5), (47, 1.2)); bridge(b, 205, 350)
    [pillar(b, p) for p in C]; E = edges(C); door(b, 140, 58)
    for i, (p, q) in enumerate(E[1:], 1): wall(b, p, q) if i in (3, 5) else bars(b, p, q, style="ring", gap=20)
    rim(b, C); m = j.monster("eye", (-34, 0, 322), 1.2, move="look", pitch=44); tor(b, (0, 0, 191), 104, 4, n=48); lid(b, C, 188, 196)
    for i in range(8): a = 2 * PI * i / 8; b.tube([polar(104, a, 191), polar(126, a, 191)], 3, "gold", 8); flame(b, v3(C[i], 198), .8)
    for e in j.ends():
        if math.hypot(*e[:2]) < 100: hook(b, e, 6)
        else: a = math.atan2(e[1], e[0]); arm(b, polar(146, a, 194), e, 5, 6)
    halo(b, (0, 0, 300), 372, 17, 11, (1, 0, 0), 36); [b.hull([(x, 372 * math.cos(a) * k, 300 + 372 * math.sin(a) * k) for x in (-11, 11) for a in (t, t + 2 * PI / 20) for k in (.955, 1.045)]) for t in 2 * PI * np.arange(20) / 20]
    for z, s in ((672, 1), ): b.lathe((0, 0, z + 12), [(16, 0), (20, 8), (11, 18), (15, 28), (6, 46), (0, 84)], "gold", 16)
    for s in (-1, 1): b.lathe((0, s * 372, 300), [(26, -14), (30, -9), (30, 9), (26, 14), (0, 14)], "gold", 24, axis=(1, 0, 0)); eyeball(b, (12, s * 372, 300), (1, 0, 0), 15)
    r0 = j.part("ring_0", (0, 0, 312), move="spin 16"); a0 = unit((math.sin(.38), 0, math.cos(.38))); halo(r0, (0, 0, 0), 322, 12, 7, a0, 32); r1 = j.part("ring_1", (0, 0, 312), move="spin -23"); a1 = unit((0, math.sin(.6), math.cos(.6))); halo(r1, (0, 0, 0), 268, 10, 6, a1, 28)
    for r, ax, R in ((r0, a0, 322), (r1, a1, 268)):          # planets on the rings
        _, u, v = r.frame(ax)
        for t, s, m_ in ((.6, 17, "gold"), (2.9, 11, "rune"), (4.6, 14, "marble")): c = (u * math.cos(t) + v * math.sin(t)) * R; r.lathe(c, [(s * math.sin(x), -s * math.cos(x)) for x in np.linspace(0, PI, 9)], m_, 16); tor(r, c, s * 1.5, 1.4, "gold", 24, 6, ax)
    # inside: telescope, small astrolabe, eyes on the walls, candles, bed
    t = np.array((52., -78, 0)); d = unit((.62, -.72, .33)); it.lathe(t, [(20, 0), (20, 4), (8, 9), (6, 34), (9, 40), (0, 44)], "marble", 16); it.hull([t + polar(16, k * PI / 4, z) for k in range(8) for z in (0, 60)]); c = t + (0, 0, 54); [it.lathe(c + d * a, [(0, 0), (r, 0), (r * 1.12, 2), (r * 1.12, 5), (r, 7), (r, l), (r * 1.2, l), (r * 1.2, l + 3), (0, l + 2)], "gold", 16, axis=d) for a, r, l in ((-34, 4.4, 22), (-12, 6.4, 26), (14, 8.6, 28))]; it.lathe(c + d * 45.5, [(8, 0), (0, 2)], "rune", 16, axis=d); it.tube([t + (0, 0, 40), c], 4, "gold", 8); tor(it, c, 11, 1.8, "gold", 20, 6, np.cross(d, (0, 0, 1)))
    q = (-82, 0, 0); pedestal(it, q, 40, 14); [tor(it, (-82, 0, 58), r, 1.1, "gold", 32, 6, x) for r, x in ((15, (1, 0, 0)), (13, (.3, 1, .2)), (11, (0, .4, 1)))]; eyeball(it, (-82, 0, 58), (1, 0, .1), 6)
    for i in (3, 5):
        p, q = E[i]; d_ = (q - p) / np.linalg.norm(q - p); n_ = np.array((-d_[1], d_[0]))
        for u, z, r in ((.5, 104, 15), (.27, 128, 8), (.74, 132, 7), (.25, 76, 7), (.76, 72, 9), (.5, 144, 6), (.5, 62, 6)): eyeball(it, v3(p + (q - p) * u + n_ * 10, z), v3(n_), r, "ember" if r in (15, 6) else "gold")
    bed(it, (-20, 100, 0), 0.); candles(it, (-92, 78, 0), R_, 6, 9); candles(it, (-96, -74, 0), R_, 6, 9); books(it, (32, 98, 0), R_, 4); rug(it, (0, 0, 0), 44, 56, .0, "scale")
    j.d.update(door=140, front=350, cell=[128, 128], spawn=[[0, 20]], use=dict(telescope=[52, -78, 54]), lamp=[0, 0, 150], side=390, check=[["floor", 100, 0, 60, -2, 2], ["bridge", 300, 0, 60, -2, 2]]); j.views = dict(front=((1350, -900, 420), (0, 0, 230), 32), inside=((112, 40, 66), (-60, -14, 88), 15)); return j
def moth():
    """A lantern that hangs under a marble arch, the Moth is nailed to its back"""
    j = Jail("moth", 1); b, it, R_ = j.main, j.things, j.R; C = ngon(6, 124); P = oval(222, 372, 40, (-20, 0)); platform(b, P, 170); inlay(b, C, (-20, 2), (30, 2.5), (37, 1.2)); bridge(b, 185, 330); E = edges(C); [pillar(b, p, r=.8) for p in C]; door(b, 124, 71)
    for i, (p, q) in enumerate(E[1:], 1): fence(b, p, q, 50) if i in (2, 3, 4) else bars(b, p, q, style="lattice")          # the Moth is the back wall
    rim(b, C, out=22, skip=(2, 3, 4)); [b.tube([v3(p, 194), v3(q, 194)], 2.6, "gold", 8) for p, q in (E[2], E[4])]; lid(b, C, 192, 200); M = miter(C)
    for i in range(6):          # roof of the lantern: six curved ribs, panes of warm glass between them, a second small lantern on top
        T = np.linspace(0, 1, 9); prof = [(1 - t * .8, 198 + 92 * math.sin(t * PI / 2) ** 1.3) for t in T]; A_, B_ = C[i - 1], C[i]; b.tube([v3(C[i] * 1.05 * k, z) for k, z in prof], 4.4, "gold", 8); flame(b, v3(C[i] + M[i] * 12, 198), .7)
        for k0, k1 in ((0, 1), (2, 3), (4, 5), (6, 7)) if i in (0, 1, 5) else ((6, 7),): b.tube([v3(A_ * prof[k1][0] * 1.05, prof[k1][1]), v3(B_ * prof[k1][0] * 1.05, prof[k1][1])], 2, "gold", 6)
        i in (0, 1, 5) and b.add([v3(c * 1.03 * prof[k][0], prof[k][1]) for k in range(1, 9) for c in (A_, B_)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(7)], "honey")
    b.lathe((0, 0, 288), [(38, 0), (40, 6), (30, 12), (27, 16), (27, 20), (34, 26), (34, 32), (24, 38), (10, 58), (9, 66), (0, 68)], "gold", 24); chain(b, (0, 0, 356), (0, 0, 476), 13); hook(b, (0, 0, 480), 12)
    x = -4; b.arch((x, -300), (x, 300), 60, 480, 64, "marble", 0, 44, 40); [b.tube([(x + e, R_y * math.cos(a), 60 + R_z * math.sin(a)) for a in np.linspace(0, PI, 41)], 3.4, "gold", 8) for e in (-32, 32) for R_y, R_z in ((301, 419), (343, 462))]          # the arch and its feet
    for s in (-1, 1): y = s * 322; b.box((x - 44, y - 40, 0), (x + 44, y + 40, 16), "marble"); b.box((x - 38, y - 34, 16), (x + 38, y + 34, 20), "gold", solid=False); b.box((x - 36, y - 30, 20), (x + 36, y + 30, 66), "marble"); b.box((x - 41, y - 35, 60), (x + 41, y + 35, 66), "gold", solid=False)
    T = np.linspace(0, PI, 13); [b.hull([(x + e, 322 * k * math.cos(a), 60 + 442 * k * math.sin(a)) for e in (-32, 32) for a in (t0, t1) for k in (.93, 1.07)]) for t0, t1 in zip(T, T[1:])]
    for i in range(1, 12): a = PI * i / 12; [gem(b, (x + s * 32, 321 * math.cos(a), 60 + 440 * math.sin(a)), (s, 0, 0), (0, math.sin(a), 0) if abs(math.sin(a)) > .3 else (0, 1, 0), 9, 17, 4, "rune" if i % 2 else "gold") for s in (-1, 1)]
    b.lathe((x + 34, 0, 503), [(0, 14), (18, 11), (30, 2), (30, -4)][::-1], "gold", 24, axis=(1, 0, 0)); b.lathe((x + 40, 0, 503), [(17, 1), (13, 7), (0, 11)], "amber", 20, axis=(1, 0, 0))
    j.monster("moth", (-170, 0, 156), 1.24, move="shiver"); halo(b, (-212, 0, 164), 158, 15, 7, (1, 0, 0), 24); [b.tube([(-212, 0, 164) + np.array((0, 146 * math.cos(a), 146 * math.sin(a))), (-212, 0, 164)], 6, "gold", 8) for a in PI / 6 + PI * np.arange(6) / 3]; b.lathe((-212, 0, 164), [(22, -8), (22, 8), (0, 14)], "gold", 20, axis=(1, 0, 0)); [b.box((-219, s * 60 - 12, -8), (-205, s * 60 + 12, 76), "marble") for s in (-1, 1)]
    # inside: the lamp with its lever, hammock, cases with small moths, cocoons
    l = np.array((-52., 0, 0)); it.lathe(l, [(24, 0), (24, 5), (16, 10), (12, 16), (12, 34), (19, 40), (19, 44), (0, 44)], "marble", 20); it.hull([l + polar(20, k * PI / 4, z) for k in range(8) for z in (0, 86)]); [it.tube([l + polar(15, a, 44), l + polar(19, a, 62), l + polar(13, a, 84), l + (0, 0, 92)], 1.7, "gold", 6) for a in 2 * PI * np.arange(6) / 6]; tor(it, l + (0, 0, 45), 16, 2.4, n=24, k=6); it.lathe(l + (0, 0, 90), [(9, 0), (5, 4), (5, 8), (0, 12)], "gold", 14)
    g = j.part("glow", l + (0, 0, 64)); g.lathe((0, 0, 0), [(0, -18), (8, -12), (12, 0), (8, 12), (0, 20)], "amber", 8); w = j.part("lever", l + (0, 32, 38)); w.tube([(0, 0, -1), (0, 9, 24)], 2, "gold", 8); w.lathe((0, 10, 26), [(0, -5), (5, 0), (0, 5)], "red", 10); it.box((-7, 25, 0), (7, 39, 38), "marble", 0, l)
    a, c = v3(C[1] * .9, 84), v3(C[2] * .9, 84); n = 14; H = [a + (c - a) * t + np.array((0, 0, -34 * math.sin(t * PI))) for t in np.linspace(0, 1, n)]; side = unit(np.cross(c - a, (0, 0, 1))); wide = lambda t: 21 * math.sin(t * PI) ** .5; G = [h + side * wide(i / (n - 1)) * s + np.array((0, 0, 7 * s * s)) for i, h in enumerate(H) for s in (-1, -.5, 0, .5, 1)]; f = [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for i in range(n - 1) for k in range(4)]; it.add(G, f, "red"); it.add([p - np.array((0, 0, .8)) for p in G], [q[::-1] for q in f], "red"); cushion(it, H[4] + (0, 0, 2), 11, "silk", .3, 7)
    for i in (4, 5):          # three glass cases on a shelf, a small moth of gold in each
        p, q = E[i]; d_ = (q - p) / np.linalg.norm(q - p); n_ = np.array((-d_[1], d_[0])); yaw = math.atan2(d_[1], d_[0]); o = v3((p + q) / 2 + n_ * 20); it.box((-46, -10, 40), (46, 10, 44), "wood", yaw, o, solid=False); [it.box((x_ - 2, -9, 0), (x_ + 2, 9, 40), "gold", yaw, o, solid=False) for x_ in (-42, 42)]; it.hull([o + np.array((d_[0] * u + n_[0] * v, d_[1] * u + n_[1] * v, z)) for u in (-46, 46) for v in (-10, 10) for z in (0, 66)])
        for u in (-28, 0, 28):
            c = o + v3(d_ * u, 44); it.box((-11, -6, 0), (11, 6, 1.6), "gold", yaw, c, solid=False, bevel=.3); it.box((-10, -5, 1.6), (10, 5, 21), "glass", yaw, c, solid=False, bevel=.3)
            for s in (-1, 1): it.add([c + v3(d_ * s * a_ + n_ * .4, z_) for a_, z_ in ((.6, 12), (8, 18), (8.6, 12), (4, 9.5), (5.6, 4), (.8, 7))], [(0, 1, 2, 3), (3, 4, 5, 0)] if s < 0 else [(3, 2, 1, 0), (0, 5, 4, 3)], "amber" if u else "purple")
            it.lathe(c + (0, 0, 4), [(0, 0), (1.3, 3), (1.3, 9), (0, 12)], "dark", 6)
    for a_, z in ((.95, 150), (1.45, 141), (5.2, 146)): c = polar(96, a_, z); it.tube([c + (0, 0, 42), c], .8, "silk", 4); it.lathe(c, [(0, -30), (7, -22), (9.5, -10), (6, 1), (0, 4)], "silk", 10); [tor(it, c + (0, 0, z_), r_, .9, "straw", 10, 4) for z_, r_ in ((-20, 7.8), (-12, 9.4), (-4, 7.8))]
    candles(it, (-84, -58, 0), R_, 5, 8); rug(it, (30, 0, 0), 30, 44, 0., "wood")
    j.d.update(door=124, front=330, cell=[112, 112], spawn=[[40, 0]], use=dict(lever=[-52, 32, 60]), lamp=[-52, 0, 110], side=400, check=[["floor", 80, 0, 60, -2, 2], ["bridge", 290, 0, 60, -2, 2]]); j.views = dict(front=((1150, -820, 330), (0, 0, 210), 32), inside=((100, 34, 66), (-60, -8, 92), 15)); return j
def crown():
    """A tower of three turning crowns, the empty king floats in it above the cell"""
    j = Jail("crown", 1); b, it, R_ = j.main, j.things, j.R; C = ngon(6, 126); P = ngon(12, 250); platform(b, P, 260); bridge(b, 225, 380); E = edges(C); inlay(b, C, (-20, 2), (34, 3), (42, 1.2), (66, 1.2)); [pillar(b, p, r=1.05) for p in C]; door(b, 126, 72.7)
    for p, q in E[1:]: bars(b, p, q, style="spear", gap=16)
    rim(b, C, out=20); lid(b, C, 186, 196)
    bead(b, [p * .8 for p in C], 0, 192, 3); [b.tube([v3(p * .8, 192), v3(p * .95, 192)], 3.2, "gold", 8) for p in C]; TOPZ = 560          # open in the middle: the king looks down
    for i, p in enumerate(C):          # six slender columns up to the top crown
        q = p * 1.02; b.lathe(v3(q, 198), [(15, 0), (15, 8), (10, 13), (7, 20), (6.4, TOPZ - 232), (9, TOPZ - 224), (13, TOPZ - 212), (13, TOPZ - 198), (0, TOPZ - 198)], "marble", 14); [tor(b, v3(q, z), r, 2, "gold", 14, 6) for z, r in ((218, 9), (TOPZ - 28, 9), (300, 7.6), (420, 7.4))]; b.hull([v3(q, z) + polar(11, a, 0) for a in PI / 3 * np.arange(6) for z in (198, TOPZ)])
    rim(b, C, TOPZ, 14, 14, 18)
    for i in range(24):          # the top is a crown itself
        p, q = E[i % 6]; t = (i // 6 + .5) / 4; c = v3(p + (q - p) * t, TOPZ + 18); h = (74, 46)[(i // 6) in (0, 3)]; b.lathe(c, [(9, 0), (11, 7), (6, 14), (5, h * .5), (0, h)], "gold", 8); h > 50 and b.lathe(c + (0, 0, 20), [(0, -9), (8, 0), (0, 9)], "red", 8)
    for a_ in range(6): b.tube([v3(C[a_] * t, TOPZ + 24 + 70 * (1 - t ** 2.2)) for t in np.linspace(1, 0, 9)], 4, "gold", 8)
    b.lathe((0, 0, TOPZ + 94), [(12, -6), (18, 4), (12, 14), (17, 26), (7, 44), (0, 80)], "gold", 16); j.monster("crown", (-14, 0, 338), 1.08, move="float", pitch=40)
    for i, (z, R, s) in enumerate(((262, 190, 22), (384, 206, -15), (500, 190, 27))):
        r = j.part(f"ring_{i}", (0, 0, z), move=f"spin {s}"); halo(r, (0, 0, 0), R, 9, 6, (0, 0, 1), 0, "marble", 72)
        for k in range(18): a = 2 * PI * k / 18; c = polar(R, a); r.lathe(c + (0, 0, 5), [(5, 0), (6.4, 5), (3, 10), (0, 34 if k % 3 == 0 else 20)], "gold", 8); gem(r, c + polar(9.4, a), polar(1, a), polar(1, a + PI / 2), 7, 5, 3, "rune" if k % 3 == 0 else "gold")
    for i in range(6):          # stones with swords stand around the tower
        a = PI / 6 + PI * i / 3
        if i in (0, 5): continue
        c = polar(206, a); b.box((-13, -13, 0), (13, 13, 20), "marble", a, c); b.box((-15, -15, 16), (15, 15, 20), "gold", a, c, solid=False); b.lathe(c + (0, 0, 20), [(4, 0), (4, 60), (2, 64)], "iron", 4, turn=a); b.box((-3, -15, 82), (3, 15, 87), "gold", a, c, solid=False); b.lathe(c + (0, 0, 86), [(2.4, 0), (2.4, 16), (5, 19), (0, 25)], "gold", 8)
    # inside: throne, torn banners, broken crowns, cups, candles
    t = (-78, 0, 0); it.box((-34, -44, 0), (40, 44, 8), "marble", 0, t); it.box((-28, -36, 8), (30, 36, 14), "marble", 0, t); it.box((-22, -24, 14), (18, 24, 32), "marble", 0, t); cushion(it, (-80, 0, 31), 19, "red", 0., 8); it.box((-30, -25, 14), (-20, 25, 104), "marble", 0, t); it.box((-20.6, -18, 40), (-18.6, 18, 96), "red", 0, t, solid=False, bevel=1); it.hull([np.array(t) + (x, y, z) for x in (-30, 0) for y in (-26, 26) for z in (0, 110)])
    for s in (-1, 1): it.box((-22, s * 26 - 5, 14), (18, s * 26 + 5, 52), "marble", 0, t, solid=False); it.lathe((t[0] + 18, s * 26, 50), [(0, -7), (7, 0), (0, 7)], "gold", 12); it.lathe((t[0] - 25, s * 24, 104), [(5, 0), (7, 6), (3, 12), (0, 34)], "gold", 10)
    for y, h in ((-14, 24), (0, 38), (14, 24)): it.lathe((t[0] - 25, y, 104), [(4, 0), (5, 5), (2, 10), (0, h)], "gold", 8)
    it.lathe((t[0] - 19, 0, 86), [(8, 0), (6, 4), (0, 6)], "purple", 6, axis=(1, 0, 0)); it.box((40, -26, .1), (196, 26, 1), "red", 0, t, solid=False, bevel=.3); [it.box((42, s * 23 - 1, .9), (194, s * 23 + 1, 1.4), "gold", 0, t, solid=False, bevel=.1) for s in (-1, 1)]
    for i in (1, 5, 2, 4): p, q = E[i]; d_ = (q - p) / np.linalg.norm(q - p); n_ = np.array((-d_[1], d_[0])); banner(it, v3((p + q) / 2 + n_ * 10, 158), v3(n_), 24, 96, R_)
    for x, y, r, a in ((30, 84, 11, .5), (62, -70, 9, 1.1), (-10, -98, 12, -.4), (8, 96, 8, .9)): ax = unit((math.sin(a) * .7, math.cos(a) * .3, 1)); c = np.array((x, y, 5.)); it.lathe(c, [(r, -3), (r * 1.08, -3), (r * 1.08, 3), (r, 3), (r, -3)], "gold", 18, axis=ax); _, u, v = it.frame(ax); [it.lathe(c + (u * math.cos(g) + v * math.sin(g)) * r * 1.04 + ax * 3, [(2.6, 0), (0, 9)], "gold", 5, axis=ax) for g in 2 * PI * np.arange(8) / 8 if R_.uniform() > .25]
    candles(it, (-112, 58, 0), R_, 7, 9); candles(it, (-112, -58, 0), R_, 7, 9)
    for x, y in ((-34, 66), (-40, -64)): it.lathe((x, y, 0), [(5, 0), (5, 1.2), (1.4, 3), (1.2, 8), (5.6, 12), (7, 20), (6.2, 20), (4, 12), (0, 11)], "gold", 12)
    j.d.update(door=126, front=380, cell=[114, 114], spawn=[[50, 0]], use=dict(throne=[-60, 0, 50]), lamp=[0, 0, 150], side=290, check=[["floor", 95, 0, 60, -2, 2], ["bridge", 330, 0, 60, -2, 2]]); j.views = dict(front=((1330, -900, 470), (0, 0, 260), 32), inside=((106, 36, 66), (-60, -6, 88), 15)); return j
def tinymask(b, p, n_, s=1., kind=0):
    """a small mask on a wall: face with two horns. kind = which small thing is wrong (ODD), 0 = nothing"""
    horn_ = {1: .72, 2: 1.0}.get(kind, 1.); only = lambda q, *k: q > 0 and kind in k
    p, n_ = np.array(p, float), unit(n_); t = np.cross((0, 0, 1), n_); W = lambda x, y, z: p + t * x * s + np.array((0, 0, y * s)) + n_ * z * s; k = 14; ring_ = lambda r, d, e=0: [W(math.sin(a) * 9 * r, (math.cos(a) * 12 - (3 if math.cos(a) < 0 else 0) * abs(math.cos(a)) + e) * r, d) for a in 2 * PI * np.arange(k) / k]; Q = [ring_(1, 0), ring_(1.02, 2.5), ring_(.8, 5.4), ring_(.42, 7.4)]; b.add([x for r in Q for x in r], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(3) for j in range(k)] + [tuple(range(3 * k, 4 * k)), tuple(range(k))[::-1]], "mask")
    for q in (-1, 1): b.tube([W(q * 6, 8, 3), W(q * 9, 8 + 6 * (.62 if only(q, 1) else 1), 4), W(q * 10, 8 + 13 * (.62 if only(q, 1) else 1), 3), W(q * (13 if only(q, 2) else 7.4), 8 + 19 * (.62 if only(q, 1) else 1), 2)], [2.2 * s, 1.9 * s, 1.2 * s, .2 * s], "red", 7); b.add([W(q * x, y, z) for x, y, z in ((1.6, 1, 7.7), (6.6, 4.4, 6.2), (6.2, .8, 6.4), (3, -.6, 7.4))], [(0, 1, 2, 3)] if q < 0 else [(3, 2, 1, 0)], "dark" if only(q, 3) else "ember"); b.tube([W(q * 1.2, 2.6, 8), W(q * 7.4, 6.6, 6)] if not only(q, 4) else [W(q * 1.2, 6.2, 8), W(q * 7.4, 4.6, 6)], .9 * s, "dark", 5)
    b.tube([W(x, -7 + (-1 if kind != 5 else .15) * (x * x) * .09, 6.6 - abs(x) * .14) for x in (-5, -2.5, 0, 2.5, 5)], 1.1 * s, "dark", 5); b.tube([W(0, 3, 7), W(0, -2.4, 9.4)], [.8 * s, 1.7 * s], "mask", 6)
def mask():
    """The Mask hangs on a giant slab, its face is the back wall of the cell"""
    j = Jail("mask", 1); b, it, R_ = j.main, j.things, j.R; C = rect(-122, -122, 122, 122); P = rect(-372, -228, 214, 228); platform(b, P, 230); bridge(b, 195, 340); inlay(b, C, (-22, 2.5), (-30, 1), (40, 2.5), (47, 1.2)); [pillar(b, p, r=1.1) for p in C]; E = edges(C); door(b, 122, 122, style="lattice")
    wall(b, *E[1]); wall(b, *E[3]); fence(b, *E[2], 46); rim(b, C, skip=(2,)); lid(b, C, 186, 196); [b.box((x - 3, -122, 184), (x + 3, 122, 190), "gold", solid=False) for x in (14, 50, 86)]; [b.box((14, y - 3, 189), (122, y + 3, 195), "gold", solid=False) for y in (-61, 0, 61)];          # the Mask is the back wall
    [flame(b, v3(p, 198), .9) for p in C]
    S = [(-168, 0), (168, 0), (196, 130), (196, 330), (150, 420), (84, 452), (52, 520), (0, 566), (-52, 520), (-84, 452), (-150, 420), (-196, 330), (-196, 130)]; n = len(S)          # the slab
    for g_, x0, x1, m in ((1, -352, -312, "marble"), (.93, -313, -307, "gold"), (.90, -308, -304, "marble")): Q = [(y * g_, 270 + (z - 270) * g_ if z else 0) for y, z in S]; b.add([(x, y, z) for x in (x0, x1) for y, z in Q], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
    b.hull([(x, y, z) for x in (-352, -306) for y, z in S]); halo(b, (-300, 0, 186), 150, 13, 6, (1, 0, 0), 24, n=72)
    for a in 2 * PI * np.arange(16) / 16: L = 34 if round(a * 8 / PI) % 2 else 58; c = np.array((-300, 163 * math.cos(a), 186 + 163 * math.sin(a))); d = np.array((0, math.cos(a), math.sin(a))); b.tube([c, c + d * L * .5, c + d * L], [6, 5, .4], "gold", 6)
    m = j.monster("mask", (-246, 0, 150), 1.6, move="glare")
    for s in (-1, 1):          # two tall lamps hold the slab, chains lead from it to the cell
        c = np.array((-250, s * 188, 0)); pedestal(b, c, 60, 24); b.lathe(c + (0, 0, 60), [(12, 0), (8, 8), (7, 90), (13, 96), (22, 108), (26, 122), (20, 122), (0, 112)], "gold", 18); b.lathe(c + (0, 0, 172), [(17, 0), (13, 14), (7, 26), (0, 46)], "ember", 10); chain(b, (-306, s * 150, 400), (-122, s * 118, 214), 9); hook(b, (-122, s * 118, 214), 9)
    # inside: masks on both walls (own models, one of them is wrong), carpets, incense, mirror
    A_ = j.part("small", place=False); tinymask(A_, (0, 0, 0), (0, 1, 0)); [tinymask(j.part(f"odd{k}", place=False), (0, 0, 0), (0, 1, 0), 1., k + 1) for k in range(5)];          # a shorter horn, a bent horn, a dead eye, a friendly brow, a straight mouth
    Z = [[x, s * -112, z, 0 if s > 0 else 180] for s in (1, -1) for z in (62, 116) for x in (-62, 0, 62)]
    rug(it, (6, 0, 0), 52, 74); [cushion(it, (x, y, 1), 17, m_, a) for x, y, m_, a in ((-82, 74, "red", .3), (-86, -76, "purple_", .7), (-52, 92, "straw", .1), (80, -92, "red", .5))]
    c = np.array((-88., 0, 0)); pedestal(it, c, 34, 14); bowl(it, c + (0, 0, 34), 13, "gold", "ember"); [it.tube([c + polar(6, a, 40), c + polar(9, a, 62)], .5, "wood", 4) for a in (0, 2, 4)]
    q = np.array((84., 88, 0)); it.box((-3, -22, 6), (3, 22, 96), "gold", 2.45, q, solid=False, bevel=2); it.box((2.4, -18, 11), (3.6, 18, 91), "rune_", 2.45, q, solid=False, bevel=.2); it.lathe(q + (0, 0, 96), [(6, 0), (8, 5), (0, 22)], "gold", 8); candles(it, (-96, 104, 0), R_, 5, 7); candles(it, (92, -104, 0), R_, 5, 7)
    for x, y in ((-104, -104), (-90, -108)): it.lathe((x, y, 0), [(6, 0), (10, 8), (10, 16), (5, 24), (7, 28), (5.6, 28), (0, 20)], "warm", 14)
    j.d.update(door=122, front=340, cell=[112, 112], spawn=[[20, 0]], masks=Z, odd=5, fires=[[-250, s * 188, 182] for s in (-1, 1)], lamp=[0, 0, 150], side=245, check=[["floor", 60, 0, 60, -2, 2], ["bridge", 300, 0, 60, -2, 2]]); j.views = dict(front=((1080, -860, 430), (-110, 0, 200), 32), inside=((102, 24, 66), (-90, -6, 98), 15)); return j

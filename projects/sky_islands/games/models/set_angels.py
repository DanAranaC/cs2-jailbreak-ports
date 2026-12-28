"""Angels in different styles, João chooses (2026-12-27). All look to +x and are about 230 high."""
from kit import *
from set_show import pedestal

def drape(k, arm, r, cloth, trim, s):
    """the wide end of a sleeve that hangs down from the lower arm: cloth with folds and a hem, no spike"""
    long = [0, 5, 10, 15, 19, 22, 24, 25]; A = arm[-len(long):]; low = []; rings = []
    for i, (p, l) in enumerate(zip(A, long)):
        d = (A[min(i + 1, len(A) - 1)] - A[max(i - 1, 0)]); n = Vector((d.y, -d.x, 0)).normalized(); wave = lambda v: n * (math.sin(i * .95) * 1.3 * v * v); put = lambda v, o: p + Vector((0, 0, -r * .35 - l * v)) + wave(v) + n * o
        V = (0, .3, .55, .8, 1); rings.append([put(v, 1.4 + .7 * v) for v in V] + [put(v, -1.4 - .7 * v) for v in V[::-1]]); low.append(put(1, 0))
    k.loft(rings, cloth); k.tube(curve([p + Vector((0, 0, .5)) for p in low], 14), [.8] + [2.35] * 14, trim, 8)        # hem
    e = [A[-1] + Vector((0, 0, -r * .35 - long[-1] * v)) for v in (.1, .5, 1)]; k.tube(e, [2.2, 2.2, 2.35], trim, 8)
def robed(k, cloth="marble", trim="gold", skin="gold", brow="gem:ice", face=True, light=("glow:warm", "gem:sun")):
    """a standing figure in a long robe with a hood, open hands carry a star"""
    N, F = 84, 13; rows = [(30, 27, 27, .16, 2), (34, 25.5, 25, .16, 1.6), (50, 20, 19.5, .15, 1.1), (75, 15, 15.5, .12, .6), (98, 10.6, 12.6, .07, .2), (108, 9, 11.2, .03, 0), (122, 10.6, 13.4, .035, 0), (136, 10.4, 15.6, .03, 0), (143, 7.5, 13, .02, 0), (147, 4.2, 6, 0, 0), (152, 3.4, 3.6, 0, 0)]
    def fold(a, rx, ry, z, amp, sway): w = amp * (math.cos(F * a + sway) + .45 * math.cos(5 * a - sway * 1.7)); return Vector(((rx * (1 + w)) * math.cos(a) - sway * 2.2, ry * (1 + w) * math.sin(a), z))
    rings = [[fold(2 * math.pi * j / N, rx, ry, z, amp, sway) for j in range(N)] for z, rx, ry, amp, sway in rows]; k.loft(rings, cloth)
    k.tube([p + Vector((0, 0, 1)) for p in rings[0]], 1, trim, 5, closed=True); k.tube(rings[5][::2], 1.5, trim, 6, closed=True); k.tube([p + Vector((0, 0, .4)) for p in rings[8][::2]], 1, trim, 5, closed=True)
    for s in (-1, 1):
        k.loft([[(10.5 + x + q + s * .12, s * (1.6 + 2.6 * v) + y, 107 - 48 * v) for x, y in ((0, -2 - v), (.9, 0), (0, 2 + v), (-.9, 0))] for v, q in ((0, 0), (.25, 1.2), (.5, 3.2), (.75, 6.2), (1, 10))], trim)
        arm = curve([(-1, s * 13, 138), (4, s * 19.5, 126), (13, s * 17, 117), (20, s * 9.5, 119)], 12); k.tube(arm, [4.4, 4.8, 4.9, 4.9, 4.8, 4.7, 4.6, 4.6, 4.7, 4.8, 4.9, 5, 5.2], cloth, 14); k.cuff(arm[-1], arm[-1] - arm[-2], 6.2, 4.6, 4, trim); drape(k, arm, 5, cloth, trim, s)
        e = arm[-1]; d = (arm[-1] - arm[-2]).normalized(); f = Vector((d.y * -s, d.x * s, 0)).normalized(); f = f if f.x > 0 else -f; palm = e + d * 3.4 + Vector((0, 0, .4))
        k.tube([e - d, palm, palm + d * 2.6], [2.5, 3, 2], skin, 10); [k.tube(curve([palm + f * o, palm + d * 3.4 + f * (o * 1.1) + Vector((0, 0, .9)), palm + d * 5.4 + f * (o * 1.1) + Vector((0, 0, 3.6 - abs(o) * .3))], 5), [1.05, 1, .95, .85, .7, .45], skin, 6) for o in (-2.1, -.7, .7, 2.1)]
        k.tube(curve([palm - f * 1.6, palm - f * 3 + Vector((0, 0, 2)), palm - f * 2.6 + d * 1.4 + Vector((0, 0, 4.4))], 4), [1.1, 1.05, .95, .8, .5], skin, 6)
    hood = [(150, 6, 6.4, -1), (156, 7.6, 7.4, -.6), (163, 8.4, 7.6, .2), (170, 7.4, 6.4, .4), (175, 4.6, 4, -.8)]
    k.loft([[(rx * math.cos(2 * math.pi * j / 24) + c, ry * math.sin(2 * math.pi * j / 24), z) for j in range(24)] for z, rx, ry, c in hood] + [[(-3, 0, 178)]], cloth); k.ball((4.6, 0, 162), 6.4, skin, 24, 14, size=(.95, .86, 1.16))
    k.tube([(7 + 1.2 * math.cos(a), 6.5 * math.sin(a), 162.6 + 9 * math.cos(a)) for a in [2 * math.pi * i / 24 for i in range(24)]], 1.1, cloth if face else trim, 6, closed=True)
    if face:
        k.lathe([(1.1, 0), (.75, 2.6), (.4, 5)], skin, 6, at=(10.3, 0, 159.6), turn=(0, -6, 0)); k.tube([(9.9, -1.3, 157.2), (10.3, 0, 156.9), (9.9, 1.3, 157.2)], .3, "wine", 5); k.crystal((9.9, 0, 165.4), .9, 2.6, brow)
        for s in (-1, 1): k.tube([(10.5, s * 1.4, 162.1), (10.1, s * 2.7, 161.5), (9.2, s * 4.1, 162.3)], .36, "ink", 5)
    k.plate(star(7.4, 3, 8), 2.4, light[0], 1, at=(26, 0, 134), turn=(0, 90, 0)); k.ball((27.2, 0, 134), 3.4, light[1], 10, 6)
def stand(k): k.hull_cyl((0, 0, 0), 39, 12, 12); k.hull_cyl((0, 0, 12), 32, 18, 12); k.hull_cyl((0, 0, 30), 26, 60, 10, 13); k.hull_cyl((0, 0, 90), 15, 88, 8, 9)

@model("angel", "angels", note="1 CLASSIC: marble robe, gold, sun halo", budget=24000)
def angel(k):
    pedestal(k); robed(k); k.ring((-7, 0, 172), 19, .9, "gold", 48, 6, turn=(0, 90, 0)); k.ring((-7, 0, 172), 15.4, .5, "glow:warm", 40, 5, turn=(0, 90, 0))
    for i in range(24): a = 15 * i; l = 9 if i % 2 == 0 else 5; k.lathe([(1.1, 0), (0, l)], "gold", 4, at=(-7, 19.6 * math.sin(math.radians(a)), 172 + 19.6 * math.cos(math.radians(a))), turn=(-a, 0, 0))
    for s in (-1, 1): k.wing((-8, s * 5, 128), 112, "cloud", s, turn=(0, -8, -s * 16), count=15)
    stand(k)

@model("angel_night", "angels", note="2 NIGHT: dark blue robe with stars, moon halo, no face, only two lights", budget=26000)
def angel_night(k):
    pedestal(k, stone="ink", trim="glow:ice"); robed(k, "night", "snow", "ink", face=False, light=("glow:ice", "gem:ice"))
    for s in (-1, 1): k.ball((10.6, s * 2.6, 162.6), .95, "glow:ice", 8, 5, size=(.5, 1.3, .55)); k.wing((-8, s * 5, 128), 112, "night", s, turn=(0, -8, -s * 16), count=15, tip="gem:violet", shaft="glow:ice", down="blue")
    out = arc(22, 137.3, 402.7, 30); inn = arc(18, 386.1, 153.9, 26, (0, 7))       # a real crescent: both arcs meet at the two horns
    inn = inn[1:-1]
    k.plate(out + inn, 2, "glow:warm", 0, at=(-9, 0, 168), turn=(90, 0, 90))
    for i in range(46):       # stars on the robe: on the skin of the cone, more of them low
        a = 2.39996 * i; z = 38 + 62 * (i / 46) ** 1.3; r = 25.5 - (z - 34) * .235; r += .16 * r * math.cos(13 * a + 1.2) * max(0, 1 - (z - 34) / 70) + 1.2; k.plate(star(1.9 if i % 4 else 3.2, .7 if i % 4 else 1.1, 4), .8, "glow:ice" if i % 3 else "glow:warm", 0, at=(r * math.cos(a) - 1.6, r * math.sin(a), z), turn=(90, 0, 90 + math.degrees(a)))
    stand(k)

@model("angel_crystal", "angels", note="3 CRYSTAL: grown from crystals, wings of shards", budget=12000, sharp=4)
def angel_crystal(k):
    pedestal(k); C = ["gem:ice", "gem:sky", "gem:lilac", "gem:ice", "gem:aqua"]; R = k.R
    for i in range(12): k.crystal((21 * math.cos(math.radians(30 * i)), 21 * math.sin(math.radians(30 * i)), 28), 6.6, 82, C[i % 3], turn=(0, -11.5, 30 * i))
    for i in range(12): a = 30 * i + 15; k.crystal((25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a)), 28), 5.4, R.uniform(34, 52), C[(i * 2 + 1) % 5], turn=(0, R.uniform(-6, 3), a))
    body = lambda z, rx, ry: [(rx * math.cos(math.pi * i / 4 + .39), ry * math.sin(math.pi * i / 4 + .39), z) for i in range(8)]
    k.loft([body(96, 8, 8.5), body(106, 6.4, 7.6), body(124, 9.6, 12.5), body(137, 8.4, 16), body(146, 4, 5), body(153, 3.2, 3.2)], "gem:sky"); k.ring((0, 0, 106), 8, 1.2, "gold", 8, 4); k.ball((0, 0, 163), 9, "gem:ice", 8, 6, size=(.86, .76, 1.2))
    k.ring((0, 0, 168), 7.6, 1, "gold", 12, 4, turn=(0, 8, 0)); [k.crystal((7.4 * math.cos(math.radians(a)), 7.4 * math.sin(math.radians(a)), 167.5), 1.7, 14 - 6 * abs(((a + 180) % 360) - 180) / 180, "gem:lilac", turn=(0, 14, a), n=5) for a in range(0, 360, 36)]
    for s in (-1, 1):
        k.ball((0, s * 15.5, 136), 5, "gem:lilac", 6, 4); k.loft([[Vector(p) + Vector((a, b, 0)) for a, b in circle(r, 6)] for p, r in (((0, s * 16, 136), 3.6), ((4, s * 20, 122), 4.4), ((7, s * 20, 115), 3.6))], "gem:sky")
        k.loft([[Vector(p) + Vector((0, a, b)) for a, b in circle(r, 6)] for p, r in (((4, s * 20, 116), 3.8), ((12, s * 16, 118), 4.2), ((21, s * 8, 122), 2.4), ((25, s * 5, 126), .6))], "gem:ice"); k.ring((19, s * 10, 121), 4, .8, "gold", 8, 4, turn=(0, 90, -s * 40))
        def shards():
            arm = curve([(0, 0, 0), (0, 18, 24), (0, 42, 34)], 12)
            for n, long, front in ((13, 112, 0), (9, 60, 4), (6, 34, 7.5)):
                for i in range(n):
                    t = i / (n - 1); p = arm[round(12 * t)]; l = long * (.48 + .52 * t ** .8); w = l * .05 + 2.6; k.loft([[(q * .34 * w * x, q * w * y, l * z) for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0))] for q, z in ((.35, 0), (1, .42), (.8, .78))] + [[(0, w * .3, l)]], C[(i + n) % 3] if long > 40 else "gem:aqua").turn(-(126 - 112 * t ** .85), 0, 0).move(front, p.y, p.z)
            k.tube([p + Vector((6, 0, 0)) for p in arm[::2]], [2, 3.4, 3.6, 3.4, 3, 2.4, 1], "gold", 6)
        for p in k.group(shards):
            if s < 0: p.m = Matrix.Diagonal((1, -1, 1, 1)) @ p.m
            p.turn(0, -8, -s * 16).move(-8, s * 5, 128)
    k.crystal((27, 0, 121), 3.6, 13, "glow:warm"); stand(k)

@model("angel_seraph", "angels", note="4 SERAPH, João loves it: six wings, one big eye, it floats. Its three wheels are own parts that turn: g.seraph() places all", budget=36000)
def angel_seraph(k):
    pedestal(k, 26, 22); Z = 138
    for i in range(10): a = 36 * i; k.scroll((15 * math.cos(math.radians(a)), 15 * math.sin(math.radians(a)), 22), 13, "gold", turn=(0, 0, a + 180), n=18)
    k.ball((0, 0, Z), 19, "cloud", 32, 18); k.ball((9.5, 0, Z), 11.5, "gem:sky", 28, 14, size=(1, 1, 1)); k.ball((15.6, 0, Z), 6.2, "ink", 20, 10); k.ball((20.4, -2.4, Z + 2.8), 1.5, "glow:ice", 8, 5)
    for s in (-1, 1): k.tube(curve([(6.6, -20, Z - 2), (17, -11, Z + s * 11), (20.6, 0, Z + s * 14), (17, 11, Z + s * 11), (6.6, 20, Z - 2)], 16), [.6, 1.2, 1.7, 2, 2.2, 2.3, 2.4, 2.4, 2.4, 2.4, 2.4, 2.3, 2.2, 2, 1.7, 1.2, .6], "gold", 8)
    for i in range(9): a = -52 + 13 * i; k.tube(curve([(18.5, 15 * math.sin(math.radians(a)), Z + 14.4 * math.cos(math.radians(a))), (22, 19 * math.sin(math.radians(a)), Z + 19 * math.cos(math.radians(a))), (22.5, 24 * math.sin(math.radians(a)), Z + 25 * math.cos(math.radians(a)))], 4), [1.1, 1, .8, .5, .15], "gold", 5)
    for s in (-1, 1):
        k.wing((-14, s * 9, Z + 8), 104, "cloud", s, turn=(0, -8, 0), count=12); k.wing((-18, s * 12, Z), 96, "cream", s, turn=(-s * 58, 0, 0), count=11); k.wing((-12, s * 8, Z - 10), 84, "cloud", s, turn=(-s * 116, 0, 0), count=11)
    k.ring((-6, 0, Z + 46), 15, 1.1, "glow:warm", 40, 6, turn=(0, 14, 0)); k.lathe([(0, 0), (3.4, 9), (0, 34)], "glow:warm", 8, at=(0, 0, 24)); k.hull_cyl((0, 0, 0), 34, 9, 12); k.hull_cyl((0, 0, 9), 28, 13, 12); k.hull_cyl((0, 0, 112), 20, 48, 10)

def wheel(k, R, eyes, n=72):
    """a wheel full of eyes. Its axis is x: a func_rotating turns it around its own middle line, whatever way it leans"""
    k.loft([[(z, (R + x) * math.cos(b), (R + x) * math.sin(b)) for x, z in ((-1.6, -2.6), (0, -3.4), (1.6, -2.6), (1.6, 2.6), (0, 3.4), (-1.6, 2.6))] for b in [2 * math.pi * i / n for i in range(n)]], "gold", closed=True)
    for i in range(eyes):
        a = 360 * i / eyes; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.ball((0, (R + 1.4) * c, (R + 1.4) * s), 2.7, "cloud", 10, 6, turn=(a, 0, 0), size=(1, .6, 1.5)); k.ball((0, (R + 2.6) * c, (R + 2.6) * s), 1.6, "gem:sky", 8, 5, turn=(a, 0, 0), size=(1, .6, 1)); k.ball((0, (R + 3.5) * c, (R + 3.5) * s), .8, "ink", 6, 4)
        b = a + 180 / eyes; c, s = math.cos(math.radians(b)), math.sin(math.radians(b)); k.lathe([(1.5, 0), (.9, 2.4), (0, 6.5)], "gold", 6, at=(0, (R + 1.2) * c, (R + 1.2) * s), turn=(b - 90, 0, 0))
@model("seraph_a", "part", note="inner wheel of the seraph", budget=4500)
def seraph_a(k): wheel(k, 38, 10)
@model("seraph_b", "part", note="middle wheel", budget=4500)
def seraph_b(k): wheel(k, 46, 12)
@model("seraph_c", "part", note="outer wheel", budget=5500)
def seraph_c(k): wheel(k, 55, 14)

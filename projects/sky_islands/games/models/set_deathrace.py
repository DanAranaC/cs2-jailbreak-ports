"""Deathrace: time and music. A winged hourglass with an eye, clock rings that turn around it, and things that make a beat."""
from kit import *
from set_show import pedestal

C, S = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))
def almond(k, at, w, h, deep, iris="gem:sky"):
    """an eye that looks to +x: lids of gold, white ball, iris, pupil"""
    x, y, z = at; k.ball((x, y, z), h, "snow", 24, 14, size=(.62, w / h * .86, .8)); k.ball((x + h * .36, y, z), h * .52, iris, 22, 12, size=(.62, 1, 1)); k.ball((x + h * .56, y, z), h * .27, "ink", 16, 8, size=(.6, 1, 1)); k.ball((x + h * .7, y - h * .14, z + h * .18), h * .07, "glow:snow", 8, 5)
    for s in (-1, 1): k.tube(curve([(x + deep * .1, y - w * 1.12, z), (x + deep * .7, y - w * .5, z + s * h * .74), (x + deep * .85, y, z + s * h * .98), (x + deep * .7, y + w * .5, z + s * h * .74), (x + deep * .1, y + w * 1.12, z)], 20), [h * (.05 + .12 * math.sin(math.pi * i / 20)) for i in range(21)], "gold", 8)

@model("hourglass", "deathrace", note="showpiece behind the title board. Its two clock rings turn (hour_ring, minute_ring), middle at z 150", budget=42000, sharp=30)
def hourglass(k):
    pedestal(k, 52, 26); M_ = 150
    cap = [(0, 0), (54, 0), (58, 3), (58, 7), (52, 10), (50, 14), (55, 17), (55, 21), (44, 25), (0, 25)]; k.lathe(cap, "gold", 48, at=(0, 0, 26)); k.lathe([(r, 25 - z) for r, z in cap][::-1], "gold", 48, at=(0, 0, 249))
    for z in (39, 261): k.ring((0, 0, z), 53, 1.3, "marble", 48, 6); [k.crystal((54 * C(a), 54 * S(a), z), 2.4, 7, "gem:aqua" if a % 60 else "gem:lilac", turn=(0, 90, a), n=6) for a in range(0, 360, 30)]
    half = [(5.5, 0), (7, 5), (13, 14), (25, 27), (35, 42), (39.5, 58), (39, 74), (34, 88), (27, 98)]      # one bulb, from the waist to the cap
    k.lathe([(0, -98)] + [(r, -z) for r, z in half[::-1]] + half[1:] + [(0, 98)], "glass", 40, at=(0, 0, M_))
    sand = lambda rows, m, n=30: k.lathe(rows, m, n, at=(0, 0, M_)); sand([(0, 3), (4, 5), (10.5, 15), (22, 28), (31.5, 43), (35, 54), (22, 49), (8, 42), (0, 39)], "glow:warm"); k.tube([(0, 0, M_ + 5), (0, 0, M_ - 40), (0, 0, M_ - 72)], [1.7, 1.1, 1.5], "glow:warm", 8)
    sand([(0, -96), (26, -96), (33, -88), (36, -78), (25, -70), (11, -60), (0, -54)], "glow:warm")
    for i in range(22): a = 137.5 * i; r = 5 + 24 * k.R.random(); k.crystal((r * C(a), r * S(a), M_ - 67 - r * .32 + 2), k.R.uniform(1.2, 2.2), k.R.uniform(5, 11), ("gem:sun", "gem:orange", "gem:warm")[i % 3], turn=(0, k.R.uniform(0, 40), a))
    for i in range(6):        # twisted columns, two strands around each other
        for q in (0, 180): k.tube([((48 + 2.7 * C(q + 26 * j)) * C(60 * i + 30 + 40 * math.sin(math.pi * j / 36) * 0) - 2.7 * S(q + 26 * j) * S(60 * i + 30), (48 + 2.7 * C(q + 26 * j)) * S(60 * i + 30) + 2.7 * S(q + 26 * j) * C(60 * i + 30), 48 + 204 * j / 36) for j in range(37)], 2.3, "gold" if q else "marble", 7)
        a = 60 * i + 30; [k.ball((48 * C(a), 48 * S(a), z), 6, "gold", 14, 8, size=(1, 1, .7)) for z in (53, 247)]
    k.ring((0, 0, M_), 8.5, 3, "gold", 28, 8); almond(k, (45, 0, M_), 38, 21, 18); k.tube([(6, 0, M_), (38, 0, M_)], 5, "gold", 8)
    for i in range(-4, 5): k.feather((48, 7.6 * i, M_ + 20 - .75 * abs(i)), 30 - 2.4 * abs(i), 8.5, "cloud", "gold", turn=(-9 * i, -9, 0), fine=0, bend=-.1)
    for s in (-1, 1): k.wing((-34, s * 28, 176), 255, "cloud", s, turn=(-s * 16, -4, -s * 14), count=15)
    k.lathe([(20, 0), (16, 5), (18, 9), (8, 18), (4, 26), (0, 44)], "gold", 24, at=(0, 0, 274)); k.ring((0, 0, 330), 34, 2.4, "gold", 48, 8); k.ring((0, 0, 330), 27.5, 1.2, "glow:warm", 40, 6)
    for i in range(16): k.lathe([(2.3, 0), (0, 16 if i % 2 else 9)], "gold", 5, at=(35 * C(22.5 * i), 35 * S(22.5 * i), 330), turn=(0, 90, 22.5 * i))
    k.hull_cyl((0, 0, 0), 66, 26, 12); k.hull_cyl((0, 0, 26), 56, 250, 12)
def dial(k, r, wide, marks, color, small):
    """a flat clock ring around x. Hour marks are crystals, minutes small bars"""
    band = lambda q, w, t, m: k.loft([[(x, (q + y) * C(b), (q + y) * S(b)) for x, y in ((-t, -w), (t, -w), (t, w), (-t, w))] for b in [360 * i / 96 for i in range(96)]], m, closed=True)
    band(r - wide, 1.6, 2.6, "gold"); band(r + wide, 2.2, 3.2, "gold"); band(r, wide - .4, 1, "marble")
    for i in range(marks):
        a = 360 * i / marks; big = i % (marks // 12) == 0
        if big: [k.box((s * 1.5, (r + d) * C(a) - e * S(a), (r + d) * S(a) + e * C(a)), (1.5, wide * 1.15, 1.5), "gold", turn=(a, 0, 0)) for s in (-1, 1) for d, e in (((0, -2.8), (0, 0), (0, 2.8)) if i % (marks // 4) == 0 else ((0, 0),))]; k.crystal((0, (r + wide + 1) * C(a), (r + wide + 1) * S(a)), 3, 13, color, turn=(90 - a if False else a - 90, 0, 0))
        elif small: [k.box((s * 1.2, (r + wide * .45) * C(a), (r + wide * .45) * S(a)), (1, wide * .4, .8), "ink", turn=(a, 0, 0)) for s in (-1, 1)]
@model("hour_ring", "part", note="big clock ring of the hourglass, turns around x", budget=12000)
def hour_ring(k): dial(k, 128, 11, 60, "gem:aqua", True)
@model("minute_ring", "part", note="inner clock ring of the hourglass, turns the other way", budget=9000)
def minute_ring(k): dial(k, 98, 7, 24, "gem:lilac", True)

@model("metronome", "deathrace", note="beats for the lanes, as big as a player", budget=9000)
def metronome(k):
    for s in (0,): k.loft([[(x * w, y * w * .86, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, z in ((22, 8), (21, 12), (10, 70), (8, 74), (4, 82), (0.6, 86))], "night"); k.box((0, 0, 4), (52, 46, 8), "gold", bevel=2)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k.ball((x * 22, y * 19, 1.6), 3.4, "gold", 12, 8); k.tube([(x * 21.4, y * 18.4, 11), (x * 10.2, y * 8.8, 70), (x * 8.2, y * 7.1, 74)], 1.2, "gold", 7)
    tilt = lambda z: 22 - 11 * (z - 12) / 58
    k.loft([[(tilt(z) + .5, y * w, z) for y in (-1, 1)] + [(tilt(z) - 2, y * w, z) for y in (1, -1)] for w, z in ((11, 17), (5.4, 66))], "paper")
    for i in range(11): z = 21 + 4 * i; k.box((tilt(z) + .9, 0, z), (.9, 7 - .4 * i if i % 2 else 13 - .8 * i, .7), "ink", turn=(0, -10.7, 0))
    k.group(lambda: (k.tube([(0, 0, 0), (0, 0, 66)], .9, "gold", 8), k.ball((0, 0, 0), 4, "gold", 16, 10), k.lathe([(0, -5), (4.5, -4), (6.2, 0), (4.5, 5), (0, 6)], "gem:aqua", 8, at=(0, 0, 38)), k.lathe([(1.6, 0), (0, 7)], "gold", 8, at=(0, 0, 65)))); [p.turn(24, 0, 0).move(26, 0, 17) for p in k.parts[-4:]]
    for s in (-1, 1): k.scroll((19, s * 15, 12), 9, "gold", turn=(0, 0, 90), side=s)
    k.crystal((0, 0, 84), 2.6, 12, "gem:aqua"); k.hull([(x * w, y * w * .9, z) for w, z in ((25, 0), (21, 12), (8, 76)) for x in (-1, 1) for y in (-1, 1)])

@model("gramophone", "deathrace", note="horn like a flower, the record is a golden sun", budget=12000, sharp=30)
def gramophone(k):
    k.box((0, 0, 3), (50, 50, 6), "gold", bevel=2); k.box((0, 0, 14), (43, 43, 17), "night", bevel=1.5); k.box((0, 0, 25), (48, 48, 5), "gold", bevel=1.6)
    for a in range(0, 360, 90): k.ball((21.6 * C(a), 21.6 * S(a), 14), 5.4, "gem:sky", 16, 8, size=(.4 if a % 180 == 0 else 1, 1 if a % 180 == 0 else .4, 1)); k.ring((21.8 * C(a), 21.8 * S(a), 14), 6.4, .9, "gold", 22, 6, turn=(90 if a % 180 else 0, 0 if a % 180 else 90, 0)); [k.scroll((22.2 * C(a) - s * 10 * S(a), 22.2 * S(a) + s * 10 * C(a), 13), 7, "gold", turn=(0, 0, a + 90), side=s, n=14) for s in (-1, 1)]
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k.lathe([(4, 0), (2.8, 3), (2.2, 9), (2.8, 15), (4, 19)], "gold", 12, at=(x * 20.6, y * 20.6, 5))
    k.cyl((0, 0, 27.8), 20, 1.8, "black", 48, bevel=.4); [k.ring((0, 0, 29.6), r, .35, "ink", 48, 4) for r in (18, 15.6, 13.2, 10.8)]; k.cyl((0, 0, 29.4), 7, .7, "gold", 24); k.lathe([(1, 0), (.8, 3), (0, 4)], "gold", 10, at=(0, 0, 29.9))
    path = curve([(10, -9, 33), (-4, -20, 36), (-24, -14, 42), (-27, 0, 58), (-20, 0, 76), (-4, 0, 88)], 18); k.tube(path, [1.4 + .16 * i for i in range(19)], "gold", 12); k.cyl((10, -9, 31.2), 3, 3, "gold", 16, bevel=.6)
    def horn():        # eight petals: the edge of the horn waves and bends back
        def ring(r, z, w, off): return [((r - off) * (1 + w * math.cos(8 * b)) * math.cos(b), (r - off) * (1 + w * math.cos(8 * b)) * math.sin(b), z - w * r * .5 * math.cos(8 * b)) for b in [2 * math.pi * i / 64 for i in range(64)]]
        R = [(4.6, 0, 0), (6.5, 10, .02), (11, 22, .05), (19, 33, .08), (29, 40, .11), (37, 41, .13)]; k.loft([ring(r, z, w, 0) for r, z, w in R] + [ring(r, z + 1.6, w, .8) for r, z, w in R[::-1][:-1]] + [ring(3, 6, 0, 0)], "gold"); k.ball((0, 0, 12), 5, "glow:warm", 14, 8)
        for i in range(8): b = 45 * i; k.tube(curve([(6.8 * C(b), 6.8 * S(b), 11.6), (11.7 * C(b), 11.7 * S(b), 23), (21 * C(b), 21 * S(b), 33.2), (32.4 * C(b), 32.4 * S(b), 39.6)], 8), .7, "cream", 5)
    for p in k.group(horn): p.turn(0, 58, 0).move(-5, 0, 87)
    k.tube(curve([(0, 25, 13), (0, 34, 13), (0, 36, 20), (0, 36, 25)], 6), 1.3, "gold", 8); k.ball((0, 36, 28), 3, "gem:red", 12, 8)
    k.hull_box((0, 0, 14), (48, 48, 28)); k.hull_box((-6, 0, 66), (44, 40, 76))

@model("stopwatch", "deathrace", note="its clockwork stands out behind it, at the end of the sky climb", budget=16000)
def stopwatch(k):
    face = lambda: (k.lathe([(0, -9), (34, -9), (43, -5), (45, 0), (43, 5), (38, 7), (36, 3), (0, 3)], "gold", 56), k.cyl((0, 0, 2.6), 35.6, 1.4, "paper", 48), [k.box(((31 if i % 5 else 29) * C(6 * i), (31 if i % 5 else 29) * S(6 * i), 4.3), (4 if i % 5 else 7, .6 if i % 5 else 1.8, .7), "ink" if i % 5 else "gold", turn=(0, 0, 6 * i)) for i in range(60)],
        k.ring((-13, 0, 4.2), 7.5, .7, "gold", 28, 6), k.box((-13, 2, 4.8), (.8, 5, .6), "red"), k.loft([[(24, 0, 4.9), (0, 1.3, 4.9), (-9, 0, 4.9), (0, -1.3, 4.9)], [(24, 0, 5.8), (0, 1.3, 5.8), (-9, 0, 5.8), (0, -1.3, 5.8)]], "night"), k.loft([[(9, 16, 6), (.8, -1, 6), (-1, .8, 6)], [(9, 16, 6.8), (.8, -1, 6.8), (-1, .8, 6.8)]], "red"), k.cyl((0, 0, 3.8), 2.8, 3.8, "gold", 16, bevel=.6),
        [k.crystal((44.6 * C(30 * i), 44.6 * S(30 * i), 0), 2.2, 8, "gem:aqua" if i % 3 else "gem:sun", turn=(0, 90, 30 * i)) for i in range(1, 12)])
    for p in k.group(face): p.turn(0, 0, 0); p.m = Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 60), (0, 0, 0, 1))) @ p.m
    k.lathe([(6, 0), (7, 3), (5, 5), (5, 12), (9, 14), (9, 20), (0, 22)], "gold", 24, at=(0, 0, 103)); k.ring((0, 0, 136), 13, 2, "gold", 32, 8, turn=(90, 0, 0))
    for s in (-1, 1): k.lathe([(3.4, 0), (4.4, 6), (0, 10)], "gold", 14, at=(0, s * 30, 92), turn=(-s * 40, 0, 0))
    for y, z, r, n, x in ((-46, 34, 27, 16, -15), (50, 44, 21, 12, -18), (38, 88, 15, 10, -14), (-40, 88, 19, 12, -19)):       # its clockwork stands out behind it
        k.plate(gear(r, n, r * .17), 4, "gold", bevel=.6, at=(x, y, z), turn=(0, 90, 0)); k.ring((x + 4.4, y, z), r * .6, 1, "gold", 32, 6, turn=(0, 90, 0)); k.ball((x + 4, y, z), r * .2, "gem:aqua" if n > 11 else "gem:lilac", 14, 8)
    k.hull_box((0, 0, 60), (18, 88, 90))

@model("notes", "deathrace", note="notes of gold and crystal on a band that floats in the air", budget=16000)
def notes(k):
    band = lambda t, off: Vector((14 * math.sin(t * 6.3), -150 + 300 * t, 34 * math.sin(t * 7.5) + off))
    for i in range(5): k.tube([band(j / 40, 9 * (i - 2)) for j in range(41)], [.35 + .75 * math.sin(math.pi * j / 40) for j in range(41)], "gold", 6)
    def one(t, up, m, double=False, flag=True):
        p = band(t, up); k.ball(p, 6.4, m, 18, 10, turn=(24, 0, 0), size=(.62, 1.16, .84)); q = p + Vector((0, 6, 1.6)); k.tube([q, q + Vector((0, 0, 34))], .95, "gold", 7)
        if double:
            p2 = band(t + .075, up); q2 = p2 + Vector((0, 6, 1.6)); k.ball(p2, 6.4, m, 18, 10, turn=(24, 0, 0), size=(.62, 1.16, .84)); k.tube([q2, q2 + Vector((0, 0, 34))], .95, "gold", 7)
            for d in (34, 27): k.loft([[a + Vector((x, 0, d + z)) for x, z in ((-1.6, -2), (1.6, -2), (1.6, 2), (-1.6, 2))] for a in (q, q2)], "gold")
        elif flag: k.feather(tuple(q + Vector((0, 0, 34))), 24, 8, "cloud", "gold", turn=(-132, 0, 0), fine=1, bend=.15)
    one(.13, -8, "gem:aqua"); one(.27, 4, "gem:lilac", True); one(.47, -12, "gem:sun"); one(.6, 6, "gem:pink", True); one(.8, -6, "gem:mint"); one(.92, 8, "gem:sky")
    c = band(.045, 0); k.tube(curve([c + Vector((0, y, z)) for y, z in ((-2, -30), (-7, -25), (-3, -21), (1, -26), (0, -6), (-4, 26), (2, 37), (6, 26), (-8, 6), (-11, -7), (0, -16), (9, -7), (2, 3), (-4, -5))], 60), [.8 + 1.5 * math.sin(math.pi * j / 60) for j in range(61)], "gold", 8)

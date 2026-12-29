"""Showpieces: the big things that a player stops for. Many triangles, so only a few of them in one view."""
from kit import *

def pedestal(k, r=30, h=30, stone="marble", trim="gold"):
    k.lathe([(r * 1.3, 0), (r * 1.3, 4), (r * 1.18, 6), (r * 1.1, 9), (r * .92, 12), (r * .88, h - 8), (r * 1.02, h - 5), (r * 1.08, h - 3), (r * 1.08, h), (0, h)], stone, 40)
    for z, q in ((6.4, 1.17), (11.6, .94), (h - 7, .93)): k.ring((0, 0, z), r * q, .8, trim, 40, 6)
    for i in range(12):
        a = 30 * i; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); [k.scroll((r * .9 * c, r * .9 * s, 13), 5.4, trim, turn=(0, 0, a + 90), side=q, n=14) for q in (1, -1)]

@model("crystals", "show", note="grow out of islands and walls, one color per game", budget=3200, sharp=20)
def crystals(k):
    R = k.R
    for i in range(9): a = 40 * i; k.ball((21 * math.cos(math.radians(a)), 19 * math.sin(math.radians(a)), 1.5), R.uniform(7, 11), "marble", 7, 5, turn=(R.uniform(0, 90), R.uniform(0, 90), 0), size=(1, .9, .7))
    k.crystal((0, 0, 0), 10, 82, "gem:ice"); C = ["gem:sky", "gem:lilac", "gem:aqua", "gem:ice", "gem:violet"]
    for i in range(6): a = 60 * i + R.uniform(-14, 14); k.crystal((9 * math.cos(math.radians(a)), 9 * math.sin(math.radians(a)), 0), R.uniform(5, 7), R.uniform(38, 62), C[i % 5], turn=(0, R.uniform(16, 30), a))
    for i in range(11): a = 33 * i + 10; k.crystal((17 * math.cos(math.radians(a)), 17 * math.sin(math.radians(a)), 0), R.uniform(2, 3.6), R.uniform(14, 30), C[(i * 2 + 1) % 5], turn=(0, R.uniform(28, 52), a))
    for i in range(7): a = 51 * i; k.scroll((25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a)), 1), 9, "gold", turn=(0, 0, a), n=16)
    k.hull_cyl((0, 0, 0), 25, 12); k.hull_cyl((0, 0, 12), 18, 62, 8, 7)

@model("sphere_stand", "show", note="holds the star sphere, whose rings turn (parts sphere_a, b, c, star)", budget=11000)
def sphere_stand(k):
    pedestal(k, 26, 22); k.fluted((0, 0, 22), 9, 20); k.lathe([(9, 0), (12, 3), (12, 5), (7, 8), (5, 13), (0, 13)], "gold", 24, at=(0, 0, 40))
    for i in range(12): a = 30 * i; k.feather((7 * math.cos(math.radians(a)), 7 * math.sin(math.radians(a)), 32), 14, 6, "gold", None, turn=(0, 14, a), bend=-.42, sweep=0, fine=0)
    path = [(-46 * math.cos(math.radians(a)), 0, 100 - 46 * math.sin(math.radians(a))) for a in range(0, 181, 9)]; k.tube(path, 2, "gold", 10); k.tube([(x * 1.09, 0, 100 + (z - 100) * 1.09) for x, y, z in path], .8, "gold", 6)
    for s in (-1, 1): k.ball((s * 46, 0, 100), 4, "gold", 14, 8); k.lathe([(3, 0), (1.6, 3), (2.2, 5), (0, 11)], "gold", 10, at=(s * 46, 0, 103)); k.scroll((s * 50, 0, 92), 14, "gold", side=s)
    k.hull_cyl((0, 0, 0), 34, 9, 12); k.hull_cyl((0, 0, 9), 28, 13, 12); k.hull_cyl((0, 0, 22), 12, 32)
def orbit(k, r, color, planet, a):
    """a ring around the middle, with marks like a compass and one planet"""
    k.loft([[((r + x) * math.cos(b), (r + x) * math.sin(b), z) for x, z in ((-1.4, -2.2), (0, -2.8), (1.4, -2.2), (1.4, 2.2), (0, 2.8), (-1.4, 2.2))] for b in [2 * math.pi * i / 64 for i in range(64)]], "gold", closed=True)
    for i in range(36): b = 10 * i; c, s = math.cos(math.radians(b)), math.sin(math.radians(b)); k.box(((r + 1.4) * c, (r + 1.4) * s, 0), (.8, .5, 3.4 if i % 3 == 0 else 1.8), color, turn=(0, 0, b))
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); k.ball((r * c, r * s, 0), planet, "gem:" + color.split(":")[-1], 18, 10); k.ring((r * c, r * s, 0), planet * 1.6, .5, "gold", 24, 5, turn=(24, 12, 0), flat=.6)
@model("sphere_a", "part", note="outer ring of the star sphere")
def sphere_a(k): orbit(k, 41, "glow:ice", 5, 30)
@model("sphere_b", "part", note="middle ring")
def sphere_b(k): orbit(k, 32, "glow:pink", 4, 150)
@model("sphere_c", "part", note="inner ring")
def sphere_c(k): orbit(k, 23, "glow:aqua", 3.2, 270)
@model("sphere_star", "part", note="the light in the middle")
def sphere_star(k):
    k.ball((0, 0, 0), 7, "glow:warm", 20, 12)
    for i in range(14): z = 1 - 2 * (i + .5) / 14; a = math.degrees(2.39996 * i); k.lathe([(2.2, 0), (0, 13 if i % 2 else 9)], "gem:sun", 5, at=tuple(5.5 * v for v in (math.sqrt(1 - z * z) * math.cos(math.radians(a)), math.sqrt(1 - z * z) * math.sin(math.radians(a)), z)), turn=(0, math.degrees(math.acos(z)), a))

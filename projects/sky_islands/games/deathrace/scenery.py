"""Everything around the two tracks that is only to look at: one big island with a lagoon under the classic track, small islands under the platforms of the sky climb, plants, far islands, clouds, sky.
Nothing here changes where you can walk, except the green edge around the platforms of the sky climb (14 lower, solid)."""
import math, random
import art
from common import *
FALLS = (art.FALL, "materials/models/props/de_aztec/hr_aztec/aztec_water/aztec_water_cascades_02.vmat")
def make(g, Q, A, frames, plats, gallery):
    R = random.Random(12); art.sky(g, (Q / 2, 0))
    # ---- classic: land around the track, the pit is a lagoon
    n = 40; hole, wall, edge = art.ring(-640, -660, 640, 660, n), art.ring(-811, -797, 811, 797, n), art.ring(-1040, -1020, 1010, 1030, n, 4, .16, cut=1.24); at = lambda q, z: [(x, y, z) for x, y in q]; mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(wall, edge)]
    small = [(x * .93, y * .93) for x, y in hole]; low, tip = art.under(edge, 30, 1250, 5, 7, 380); hill = [(x, y, 74 + R.uniform(-14, 22)) for x, y in mid]
    art.loft(g, (0, 0, -330), [at(small, -330), at(hole, -190), at(hole, -62), at(wall, -62), at(wall, 62), hill, at(edge, 30), *low], tip, [art.SAND, art.SAND, art.ROCK, art.GRASS, art.GRASS, art.GRASS, art.GRASS] + [art.ROCK] * (len(low) + 1))
    g.b.link(g.b.mesh([(q[0], q[1], 0, art.wrap(q[0], 512)) for q in box((-650, -670, -212), (650, 670, -204))], [art.WATER], "none"))
    for s in (-1, 1): g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((s * A, s * (A + 16)), (-A, A), (130, 700))])], "materials/tools/toolsplayerclip.vmat"); g.block(*[tuple(q) for q in zip(*[sorted(p) for p in ((-A, A), (s * A, s * (A + 16)), (100, 700))])], "materials/tools/toolsplayerclip.vmat")
    # waterfalls: three streams over the edge of the land, into the clouds
    for i, j in enumerate((3, 17, 25)):
        (ax, ay), (bx, by) = edge[j], edge[j + 1]; mx, my = (ax + bx) / 2, (ay + by) / 2; d = math.hypot(mx, my); ox, oy = mx / d, my / d; w = math.hypot(ax - bx, ay - by) * .36; ux, uy = (bx - ax) / (2 * w / .72), (by - ay) / (2 * w / .72); l = math.hypot(ux, uy); ux, uy = ux / l, uy / l
        for k, (out, wide, far) in enumerate(((34, 1, 1500), (46, .6, 1350))):
            path = [(-60, 46), (out - 12, 40), (out + 8, 14), (out + 22, -90), (out + 34, -far)]
            for (d0, z0), (d1, z1) in zip(path, path[1:]):
                P = lambda s, dd, z: (mx + ux * s * w * wide + ox * dd, my + uy * s * w * wide + oy * dd, z); pts = [P(-1, d0, z0), P(-1, d1, z1), P(1, d1, z1), P(1, d0, z0)]; pts = pts if sum(a * b for a, b in zip(normal(pts), (ox, oy, .5))) > 0 else pts[::-1]
                art.sheet(g, f"fall_{i}", pts, FALLS[k], (ux, uy, 0, -(mx * ux + my * uy) + w * wide), (0, 0, -1, 60), 2 * w * wide, 420)
    def on_land(j, t):
        a, b, c = wall[j], (hill[j][0], hill[j][1]), edge[j]; p = (a, b, 62, hill[j][2], t * 2) if t < .5 else (b, c, hill[j][2], 30, t * 2 - 1); x, y, z = (p[0][0] + (p[1][0] - p[0][0]) * p[4], p[0][1] + (p[1][1] - p[0][1]) * p[4], p[2] + (p[3] - p[2]) * p[4])
        if abs(abs(x) - 640) < 170 and abs(y) > 800: x += math.copysign(170 - abs(abs(x) - 640), abs(x) - 640) * math.copysign(1, x)        # here stand the metronomes and gramophones: plants move aside
        return x, y, z
    for j in range(n):
        x, y, _ = on_land(j, .6); shady = x + y > 250           # the sun comes from +x +y: only low plants there, or the shadows of the palms lie on the lanes
        if j % 7 == 0 and not shady: art.plant(g, R.choice(("tall", "tall2", "palm", "palm2", "palm")), on_land(j, R.uniform(.4, .75)), R, (.75, 1.1), 8, 7)
        if shady and j % 9 == 0: art.plant(g, R.choice(("palm", "palm2")), on_land(j, .85), R, (.7, .9), 8, 7)
        for k in range(j % 2): art.plant(g, R.choice(("leaf", "fern", "hosta", "sago", "small", "banana", "leaf")), on_land(j, R.uniform(.2, .85)), R, (1, 1.8), 4)
        if j % 13 == 2: art.plant(g, "stone", on_land(j, R.uniform(.45, .7)), R, (.7, 1.2), 14)
    # ---- sky climb: every platform is the top of its own little island. It grows only to the sides where nobody runs
    def busy(r, z):         # is a stage in the way of this piece of land?
        for f in frames:
            q = f.rect(0, f.long, -150, 150)
            if r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] and min(f.z0, f.z1) - 60 < z < max(f.z0, f.z1) + 230: return True
        return False
    def room(r, z):         # how far down may the rock go: a stage or a platform below needs air
        deep = 460
        for q, a, b in [(f.rect(0, f.long, -130, 130), min(f.z0, f.z1), max(f.z0, f.z1)) for f in frames] + [([Q + p[0], p[1], Q + p[2], p[3]], p[4], p[4]) for p in plats]:
            if r[0] - 40 < q[2] and r[2] + 40 > q[0] and r[1] - 40 < q[3] and r[3] + 40 > q[1] and b < z - 40: deep = min(deep, z - b - 190)
        return max(60, deep)
    for i, (x0, y0, x1, y1, z) in enumerate([*[(Q + p[0], p[1], Q + p[2], p[3], p[4]) for p in plats], gallery]):
        w = 92; free = [not busy(r, z) for r in ((x0 - w, y0, x0 - 2, y1), (x0, y0 - w, x1, y0 - 2), (x1 + 2, y0, x1 + w, y1), (x0, y1 + 2, x1, y1 + w))]; o = art.ring(x0, y0, x1, y1, 24, i + 20, .015, [w * .8 * f for f in free]); deep = room((x0, y0, x1, y1), z); art.island(g, o, z - 14, deep, i + 3, physics="default", rings=5)
        c = ((x0 + x1) / 2, (y0 + y1) / 2); far = [p for p in o if not (x0 - 22 < p[0] < x1 + 22 and y0 - 22 < p[1] < y1 + 22)]
        for k, p in enumerate(far):
            t = R.uniform(.05, .35); x, y = p[0] + (min(max(p[0], x0), x1) - p[0]) * t, p[1] + (min(max(p[1], y0), y1) - p[1]) * t
            if k == 2: art.plant(g, R.choice(("palm", "tall", "palm2")), (x, y, z - 14), R, (.8, 1.05), 8, 8)
            elif k % 5 == 0: art.plant(g, R.choice(("leaf", "fern", "sago", "small", "hosta")), (x, y, z - 14), R, (.8, 1.3), 3)
    # ---- far away
    for k, (x, y, z, w) in enumerate(((-2900, 1500, -420, 620), (-2300, -2300, 260, 420), (900, 3400, -200, 760), (3300, 3000, 420, 380), (5600, 900, -350, 700))): art.far_island(g, x, y, z, w, 40 + k, 4 + w // 90)

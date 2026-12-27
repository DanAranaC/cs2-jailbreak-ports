# The second climb: THE MOON. Part of build_climb.py (exec). It starts on the terrace over the globe and winds around a crystal spire up to a crescent moon.
# TS = how far around each section goes. No terrace may stand over another one and nothing over a jump: crowded() in build_climb.py stops the build (João saw signs inside the cones, 2026-12-27).
# Difficulty: LONG JUMPS, HOP and STRAFES exist more than once, step["lv"] = the difficulties it is there for (0 normal, 1 hard, 2 insane, 3 impossible). The script shows one.
MOON, CRYSTAL, WIND, GLASS, PLATE = (M(n) for n in ("m_moon", "m_crystal", "m_wind", "m_glass", "m_plate")); NAMES = ["LADDERS", "LONG JUMPS", "HOP", "CLOCK HANDS", "WIND", "STRAFES"]
W2 = dict(name="THE MOON", at=270, color=[205, 180, 255]); TS = [180, 190, 240, 190, 180, 200]; AT2 = [sum(TS[:k]) for k in range(7)]; UP = [480, 0, 280, 0, 560, 0];
Z2 = [TOP + sum(UP[:k]) for k in range(7)]; TOP2 = Z2[6] + 300; ladder_ = "materials/tools/toolsinvisibleladder.vmat"
deg = lambda s: math.degrees(s / RAD); HANDS = []; STREAMS = []; WALLS = []; BULGE = {}; from numpy import interp as np_interp; GROUPS = []; n_shapes = lambda: len(SHAPES); q0 = n_shapes(); first = terrace(0, 0, TOP, W2, False, NAMES[0]); GROUPS.append(("terrace 0", q0, n_shapes())); first["a"] %= 360; rests = [first]; sections = []
SOLID.append(["globe terrace", 0, 0, 330, TOP - 30, TOP])
def group(name, make): a = n_shapes(); r = make(); GROUPS.append((name, a, n_shapes())); return r
def plate_(part, a, b, z, r0=335, r1=465, **q):        # a piece of a ring with a golden edge
    h.arc(g, r0, r1, a, b, z - 22, z, PAVE, MARBLE, step=8); SOLID.append([part, r0, r1, a, z - 22, z, b]); n = max(3, round((b - a) / 4))
    for r in (r0 - 1, r1 + 1): show(w.tube([(*P2(r, a + (b - a) * i / n), z - 5) for i in range(n + 1)], 4, (0, 0, 1), "yellow", 8))
    for t in (a, b): show(w.tube([(*P2(r0 - 1, t), z - 5), (*P2(r1 + 1, t), z - 5)], 4, (0, 0, 1), "yellow", 8))
    m = P2((r0 + r1) / 2, (a + b) / 2); h.lathe(g, (*m, z - 22), [(34, 0), (24, -20), (3, -70)], [GOLD, CRYSTAL], 8); return dict(x=round(m[0], 1), y=round(m[1], 1), z=z, r=60, arc=[round(a % 360, 2), round(b - a, 2), r0, r1], **q)
def level_set(name, lv, make):        # one thing of the map that is there for one difficulty only, solid as a whole
    def all_(): made = own(make); MOVES.update({m: name for m in made}); g.brush(f"{name.split()[0].lower()}_{lv}", made, on=lv == 0, solid=True, at=(0, 0, Z2[1]))
    group(f"{name}@{lv}", all_)
for k, part in enumerate(NAMES):
    T2 = TS[k]; A, z0, z1 = W2["at"] + AT2[k], Z2[k], Z2[k + 1]; lo, hi = A + HALF, A + T2 - HALF; LONG2 = math.radians(T2 - 2 * HALF) * RAD; q0 = n_shapes(); steps = []; edge = lambda a, r=RAD, z=0: (*P2(r, a), z)
    if part == "LADDERS":        # a real ladder climb, no floor at all: climb, let go of W, jump, catch the next one (idea: jb_mreow, 21 small ladders). Measured in CS2: up 150 with W, 224 looking up, 300 with W + D turned sideways and looking up (João's trick), a jump throws 270 away from the ladder and 0 up, with W held he sticks to it
        n = 17; GOLD_ = 11; s_ = [84 + 886 * j / (n - 1) for j in range(n)]; at2 = [P2(490 if j % 2 == 0 else 335, lo + deg(v)) for j, v in enumerate(s_)]; goal = [*at2[1:], P2(370, hi + deg(10))]
        face = []; far_ = []; aim = goal[-1]        # every ladder looks at the place where he takes the next one (24 in front of it): counted from the last to the first
        for q in at2[::-1]: v = w.unit([aim[0] - q[0], aim[1] - q[1], 0])[:2]; far_.insert(0, math.dist(aim, q) - 27); face.insert(0, v); aim = (q[0] + v[0] * 24, q[1] + v[1] * 24)
        far_[-1] = 106; drop = [400 * (v / 270) ** 2 for v in far_]; t0, t1 = z0 + 108, z1 + 8 + drop[-1] + 16; tops = [t0 + (t1 - t0) * j / (n - 1) for j in range(n)]
        come = [w.unit([a - b for a, b in zip(at2[0], P2(350, lo - deg(10)))] + [0])[:2], *face[:-1]]; turn_ = [round(a[0] * b[0] + a[1] * b[1], 2) for a, b in zip(come, face)]; print("ladders: seen from the front (1 = straight)", [-v for v in turn_], "falls", [round(v) for v in drop], "high", [round(b - a) for a, b in zip([t0 - 94] + [tops[j] - 8 - drop[j] for j in range(n - 1)], tops)]); assert max(turn_) < -.38, "a ladder shows its side to who comes"
        for j, (c, (nx, ny), z) in enumerate(zip(at2, face, tops)):
            foot = z0 + 14 if j == 0 else tops[j - 1] - 8 - drop[j - 1] + (12 if j < GOLD_ else 26); half = 18 if j < GOLD_ else 15; ux, uy = -ny, nx; at3 = lambda s, d, zz: (c[0] + ux * s + nx * d, c[1] + uy * s + ny * d, zz); steps.append(dict(x=round(c[0], 1), y=round(c[1], 1), z=round(z, 1), r=0, ladder=[round(foot, 1), round(nx, 4), round(ny, 4), half], **({"hold": 2.0} if j >= GOLD_ else {}))); SOLID.append([f"ladder {j}", *c, half, foot, z])
            q = [[at3(-half, -3, foot), at3(half, -3, foot), at3(half, 3, foot), at3(-half, 3, foot)], [at3(-half, -3, z), at3(half, -3, z), at3(half, 3, z), at3(-half, 3, z)]]; q += [[q[0][i], q[0][(i + 1) % 4], q[1][(i + 1) % 4], q[1][i]] for i in range(4)]; m = (*c, (foot + z) / 2); g.brush(f"ladder_{j}", [g.b.mesh([(outward(f, m), f, 0) for f in q], [ladder_], "convex_single")])
            first_ = len(g.b.kids)        # the violet ones fall: their picture is a thing of its own
            for s in (-half, half): show(w.tube([at3(s, 0, foot - 4), at3(s, 0, z + 5)], 2.6, (nx, ny, 0), "yellow", 10)); show(w.tube([at3(s, 0, z + 5), at3(s * .15, 0, z + 62)], .8, (nx, ny, 0), M("c_line"), 6))
            rungs = max(5, round((z - foot) / 14)); rz = [foot + 5 + (z - foot - 9) * i / (rungs - 1) for i in range(rungs)]
            for zz in rz: show(w.tube([at3(-half, 0, zz), at3(half, 0, zz)], 1.7, (0, 0, 1), "white" if j < GOLD_ else PLATE, 8))
            thing(f"lit_{j}", [w.solid(g, w.tube([at3(-half + 1, 0, zz), at3(half - 1, 0, zz)], 2.5, (0, 0, 1), SHINE, 8)) for zz in rz], (*c, z), on=False)        # shines while somebody is on it
            show([(outward(p, at3(0, 0, z + 68)), p, m_) for _, p0, m_ in w.turn(star(8, -2, 2, M("c_starside"), M("c_star")), 90, 0) for p in [[at3(a, b, zz + z + 68) for a, b, zz in p0]]])
            tt = [math.radians(200 + 140 * i / 14) for i in range(15)]; show(w.tube([at3((half + 5) * math.cos(t), 0, foot - 3 + (half + 5) * math.sin(t)) for t in tt], [.8 + 4.4 * math.sin(math.pi * i / 14) for i in range(15)], (nx, ny, 0), MOON, 10))        # a small moon at the foot
            if j >= GOLD_: new = g.b.kids[first_:]; look = [i for i in new if g.E[i]["t"] == "CMapMesh"]; g.b.kids[first_:] = [i for i in new if i not in look]; thing(f"lad_{j}", look, (*c, z))
            body = lambda zz: (*[c[i] + (nx, ny)[i] * 27 for i in (0, 1)], zz); stay = {f"ladder {j}", f"ladder {j + 1}", "globe terrace"}; FLIGHTS.append((f"ladder {j}", [body(foot + (z - 8 - foot) * i / 12) for i in range(13)], stay, 0, 1))
            p = body(z - 8); fly(f"ladder {j} jump", p, (p[0] + nx * far_[j], p[1] + ny * far_[j], p[2] - drop[j]), None, 0, skip=(*stay, *(["terrace"] if j == n - 1 else [])))
        p = P2(350, lo - deg(6)); fly("onto the ladders", (*p, z0), (*[at2[0][i] + face[0][i] * 27 for i in (0, 1)], z0 + 16), 90, skip=("ladder 0", "globe terrace"))
    elif part == "LONG JUMPS":        # flat, every gap a little longer. The ring lies outside and gaps are measured at its inner edge, the shortest way (before, that way was 40 shorter)
        r0, r1 = 440, 540; turn = lambda gap: math.degrees(2 * math.asin(gap / 2 / r0))
        for lv, gaps in enumerate(((175, 184, 192, 198), (199, 205, 210, 214), (212, 217, 221, 225), (228, 234, 239, 244))):
            long = (hi - lo - sum(map(turn, gaps))) / 3; a = lo; name = f"{part}@{lv}"; spans = []
            for j, gap in enumerate(gaps):
                over = math.degrees(15 / (r0 + 10)); fly(name, edge(a + over, r0 + 10, z0), edge(a + turn(gap) - over, r0 + 10, z0), math.radians(long) * r0 + 16 if j else 130, skip=(name,), air=AIR[lv]); a += turn(gap)
                if j < 3: spans.append((a, a + long)); a += long
            level_set(part, lv, lambda: steps.extend(plate_(name, *q, z0, r0, r1, lv=[lv]) for q in spans)); print(f"long jumps {lv}: gaps {gaps}, plates {math.radians(long) * r0:.0f} long")
    elif part == "HOP":        # small plates of light: they hold for a moment. They swing outwards, around the wind and the terrace over them
        hold = .7; bow = lambda f: float(np_interp(f, (0, .12, .25, .84, 1), (455, 545, 592, 592, 468))); way_ = [(lo + (hi - lo) * i / 400, bow(i / 400)) for i in range(401)]; dist = [0]
        for p, q in zip(way_, way_[1:]): dist.append(dist[-1] + math.dist(P2(p[1], p[0]), P2(q[1], q[0])))
        for part_, (r, n, lvs, swings) in enumerate(((34, 9, [0], (5,)), (34, 9, [1], (3, 6)), (33, 9, [2], (3, 6)), (31, 8, [3], (2, 4, 6)))):
            gap = (dist[-1] - 2 * r * n) / (n + 1); name = f"{part}@{'+'.join(map(str, lvs))}"; pos = []
            for j in range(n): i = min(range(401), key=lambda i: abs(dist[i] - gap * (j + 1) - r * (2 * j + 1))); pos.append((*(round(v, 1) for v in P2(way_[i][1], way_[i][0])), z0 + round((z1 - z0) * (j + 1) / (n + 1), 1)))
            def make_():
                for j, (x, y, z) in enumerate(pos):
                    e = f"hop_{part_}_{j}"; steps.append(dict(x=x, y=y, z=z, r=r, e=e, fea=1, hold=hold, lv=lvs, n=j)); g.brush("solid_" + e, [cyl(x, y, r, z - 12, z)], on=0 in lvs, at=(x, y, z)); SOLID.append([name, x, y, r, z - 12, z])
                    thing(e, [w.solid(g, w.shift(f, (x, y, z))) for f in (w.pad(w.circle((0, 0), r, 8), -10, 0, "dark", 3, 2), w.pad(w.circle((0, 0), r - 8, 8), -3, .8, "halo", 1, 2))] + own(lambda: (h.torus(g, (x, y, z - 5), r + 1, 3, (0, 0, 1), GOLD, 24, 8), h.lathe(g, (x, y, z - 10), [(r - 8, 0), (r * .5, -22), (2, -74)], [CRYSTAL, CRYSTAL], 8))), (x, y, z), on=0 in lvs)
            def hang_():        # golden pendulums over some gaps. They swing like a wave: who keeps the beat (land, two steps, jump) meets all of them at the same moment of their swing
                up_ = (z1 - z0) / (n + 1); beat = (302 + math.sqrt(302 ** 2 - 1600 * up_)) / 800 + .14; fixed = []
                for i in swings:
                    p, q = pos[i - 1], pos[i]; x, y, zm = [(a + b) / 2 for a, b in zip(p, q)]; o_ = 1 + 40 / math.hypot(x, y); x, y = x * o_, y * o_; top = zm + 226; a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90; pend(1, x, y, top, a, -beat * i / 2.6, lvs)
                    fixed += own(lambda: (show(w.ball((x, y, top), 12, "yellow", 14, 8)), h.torus(g, (x, y, top), 20, 2.6, (math.cos(math.radians(a - 90)), math.sin(math.radians(a - 90)), 0), SHINE, 28, 6), h.lathe(g, (x, y, top + 46), [(2, 0), (10, -14), (5, -34)], [CRYSTAL, GOLD], 8)))
                MOVES.update({m: f"hophang_{part_}" for m in fixed}); g.brush(f"hophang_{part_}", fixed, on=0 in lvs, solid=False, at=(0, 0, z0)); ONLY.append([f"hophang_{part_}", lvs])
            group(name, make_); group(name, hang_); ends = [(*P2(bow(0), lo), z0), *pos, (*P2(bow(1), hi), z1)]; print(f"hop {lvs}: {n} plates, gaps {gap:.0f}, every one {(z1 - z0) / (n + 1):.0f} higher")
            for i, (p, q) in enumerate(zip(ends, ends[1:])): d = math.dist(p[:2], q[:2]); u = [(q[c] - p[c]) / d for c in (0, 1)]; s0, s1 = (r + 10 if i else 10), (r + 8 if i < n else 8); fly(name, (p[0] + u[0] * s0, p[1] + u[1] * s0, p[2]), (q[0] - u[0] * s1, q[1] - u[1] * s1, q[2]), 2 * r + 20 if i else 120, skip=(name, "terrace") if i in (0, n) else (name,), air=AIR[lvs[0]])
    elif part == "CLOCK HANDS":        # half a clock, its hands sweep over it: over the golden, under the silver ones
        steps.append(plate_(part, lo - .5, hi + .5, z0, 318, 482)); SOLID[-1][0] = "clock floor"
        for i in range(13): a = lo + (hi - lo) * i / 12; big_ = i % 3 == 0; show(w.shift(w.turn(boxes((436 if big_ else 454, -5 if big_ else -2.5, 0), (474, 5 if big_ else 2.5, 1.2), GOLD), a), (0, 0, z0)))
        for i, kind in enumerate(("low", "low", "high", "low")):
            e = f"hand_{i}"; HANDS.append([kind, 62 * i]); zz = 17 if kind == "low" else 66; mat = "yellow" if kind == "low" else "halo"
            thing(e, [w.solid(g, f) for f in (w.tube([(110, 0, zz), (330, 0, zz), (470, 0, zz), (500, 0, zz)], [8, 8, 7, 2], (0, 0, 1), mat, 10), w.shift(w.ball((0, 0, 0), 14, mat, 12, 8), (300, 0, zz)))] + own(lambda: h.torus(g, (420, 0, zz), 20, 4, (0, 1, 0) if kind == "low" else (0, 0, 1), GOLD if kind == "low" else SHINE, 24, 8)), (0, 0, 0))
        h.torus(g, (0, 0, z0 + 40), 118, 10, (0, 0, 1), GOLD, 48, 10)
    elif part == "WIND":        # streams that carry up, from one to the next
        r = 78; gap = (LONG2 - 6 * r) / 4
        for j, (d0, d1) in enumerate(((-60, 250), (30, 470), (230, 760))):
            a = lo + deg(gap * (j + 1) + r * (2 * j + 1)); x, y = at_(a); steps.append(dict(x=x, y=y, z=z0 + d0, r=r, wind=1, top=z0 + d1)); STREAMS.append([x, y, z0 + d0, z0 + d1, r])
            for q in range(4): t = 45 * q; dx, dy = r * math.cos(math.radians(t)), r * math.sin(math.radians(t)); art.sheet(g, "wind", [(x - dx, y - dy, z0 + d0), (x + dx, y + dy, z0 + d0), (x + dx, y + dy, z0 + d1), (x - dx, y - dy, z0 + d1)], WIND, (dx / r, dy / r, 0, r - (x * dx + y * dy) / r), (0, 0, -1, z0 + d1), 2 * r, 512)
            h.torus(g, (x, y, z0 + d0), r + 8, 7, (0, 0, 1), GOLD, 40, 10); h.lathe(g, (x, y, z0 + d0 - 8), [(r, 0), (r * .5, -30), (4, -90)], [CRYSTAL, GOLD], 8); h.torus(g, (x, y, z0 + d1), r + 4, 3.5, (0, 0, 1), SHINE, 40, 8)
            for q in range(3): thing(f"gust_{j}_{q}", own(lambda: h.torus(g, (0, 0, 0), r - 8, 2.2, (0, 0, 1), SHINE, 36, 6)), (0, 0, 0))
    else:        # STRAFES: a wall of glass in every gap, fly around it: outside, inside, outside, inside
        for lv, (gap, speed_) in enumerate(((118, 215), (124, 236), (130, 256), (138, 285))):        # speed_ = so fast he must be to get around the end of the wall (250 = without any strafing). From it: how long the wall is
            wide_ = gap; long = (LONG2 - 4.8 * gap) / 3; name = f"{part}@{lv}"        # inside the circle is small: there the gap is wider
            def make_():
                a = lo
                for j in range(4):
                    out = j % 2 == 0; gap = wide_ * (1 if out else 1.4); m = a + deg(gap / 2); d = 490 if out else 310; over = math.degrees(12 / d); side = 1 if out else -1; q_ = [math.radians((deg(gap) - 2 * over)) * i / 24 for i in range(25)]; path = lambda e: [((d + side * e * 4 * i / 24 * (1 - i / 24)) * math.cos(v), (d + side * e * 4 * i / 24 * (1 - i / 24)) * math.sin(v)) for i, v in enumerate(q_)]; e_ = max((e for e in range(10, 140)), key=lambda e: -abs(sum(map(math.dist, path(e), path(e)[1:])) / .755 - speed_)); free_ = min(e_ * 4 * i / 24 * (1 - i / 24) for i, v in enumerate(q_) if abs(v - q_[24] / 2) * (d + side * e_ * 4 * i / 24 * (1 - i / 24)) < 27 or abs(v - q_[24] / 2) < math.radians(deg(8) + 2.6)) - 18; r0, r1 = (150, round(d + free_)) if out else (round(d - free_), 640); t = deg(8); SOLID.append([f"glass@{lv}", r0, r1, m - t, z0 - 40, z0 + 190, m + t]); WALLS.append([round(m % 360, 2), r0, r1])
                    f = w.turn(boxes((r0, -7, z0 - 40), (r1, 7, z0 + 190), 0), m); g.b.link(g.b.mesh([(n_, p, 0, art.wrap(n_, 512)) for n_, p, _ in f], [GLASS], "convex_single"))
                    show(w.tube([(*P2(q, m), zz) for q, zz in ((r0, z0 - 40), (r1, z0 - 40), (r1, z0 + 190), (r0, z0 + 190))], 8, (-math.sin(math.radians(m)), math.cos(math.radians(m)), 0), "yellow", 10, True))
                    fly(name, edge(a + math.degrees(12 / d), d, z0), edge(a + deg(gap) - math.degrees(12 / d), d, z0), 120, bulge=e_ * side, skip=(name,), air=AIR[lv]); BULGE[f"{lv}{'io'[out]}"] = e_ * side; a += deg(gap)
                    if j < 3: steps.append(plate_(name, a, a + deg(long), z0, 318, 482, lv=[lv])); a += deg(long)
            level_set(part, lv, make_); print(f"strafes {lv}: walls", WALLS[-4:])
    sections.append(dict(kind=part.lower().split()[0], steps=steps)); q1 = n_shapes()
    if part in ("LADDERS", "CLOCK HANDS", "WIND"): GROUPS.append((part, q0, q1))
    rests.append(group(f"terrace {k + 1}", lambda: terrace(k + 1, AT2[k + 1], z1, W2, k == 5, NAMES[k + 1] if k < 5 else None)))
x, y = rests[6]["x"], rests[6]["y"]; h.torus(g, (x, y, Z2[6] + 3), 40, 4, (0, 0, 1), SHINE, 36, 8)
for q in range(4): a = 45 * q; dx, dy = 34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a)); art.sheet(g, "beam", [(x - dx, y - dy, Z2[6]), (x + dx, y + dy, Z2[6]), (x + dx, y + dy, TOP2 + 60), (x - dx, y - dy, TOP2 + 60)], M("c_beam"), (dx / 34, dy / 34, 0, 34 - (x * dx + y * dy) / 34), (0, 0, -1, TOP2 + 60), 68, TOP2 + 60 - Z2[6])
sign([("THE MOON", .46, "205 180 255 255", 6, ""), ("", .22, "255 90 90 255", -20, "door_1")], P2(300, W2["at"] - 30), TOP + 60, 270, 176, 62); show(w.tube([(*P2(300, W2["at"] - 30), TOP), (*P2(300, W2["at"] - 30), TOP + 30)], 7, (1, 0, 0), "white", 10))
# the spire, on it the terrace of the moon, the crescent and its stars
h.lathe(g, (0, 0, 0), [(150, TOP2 - 30), (92, TOP2 - 130), (74, TOP2 - 420), (108, TOP2 - 760), (60, TOP + 480), (4, TOP + 372)], [GOLD, CRYSTAL, CRYSTAL, CRYSTAL, CRYSTAL], 8, "default"); [h.torus(g, (0, 0, z), r, 7, (0, 0, 1), GOLD, 48, 8) for z, r in ((TOP2 - 130, 96), (TOP2 - 420, 82), (TOP + 480, 66))]
SOLID.append(["spire", 0, 0, 112, TOP + 372, TOP2 - 100]); SOLID.append(["moon terrace", 0, 0, 240, TOP2 - 30, TOP2])
h.disc(g, (0, 0), 240, TOP2 - 30, TOP2, M("h_plaza"), MARBLE, 48, True); h.torus(g, (0, 0, TOP2 - 8), 242, 8, (0, 0, 1), GOLD, 56, 8); C2 = (0, 170, TOP2 + 330); arc_ = [math.radians(150 + 250 * i / 40) for i in range(41)]
show(w.tube([(C2[0] + 330 * math.cos(t), C2[1], C2[2] + 330 * math.sin(t)) for t in arc_], [3 + 92 * math.sin(math.pi * i / 40) ** .8 for i in range(41)], (0, 1, 0), MOON, 28))
for i, (dx, up, size) in enumerate(((-120, 90, 26), (-20, 10, 34), (90, 120, 22), (170, 30, 28))): show(w.tube([(dx, 170, C2[2] + 250), (dx, 170, C2[2] + up + size)], 1.2, (0, 1, 0), M("c_line"), 6)); show(w.shift(w.turn(star(size, -4, 4, M("c_star"), M("c_star")), 90, 0), (dx, 170, C2[2] + up)))
for i in range(7): a = 51 * i + 20; x, y = P2(R.uniform(620, 1100), a); h.cloud(g, x, y, R.uniform(TOP + 200, TOP2), R.uniform(90, 180), R, balls=6)
g.lamp((0, -120, TOP2 + 200), 900, 700, "220 205 255"); [g.lamp((*P2(230, 60 + 120 * k), TOP + 420 + 330 * k), 700, 600, "200 180 255") for k in range(3)]
SEATS2 = [[round(v, 1) for v in P2(rr, a)] + [TOP + 3, 270] for rr in (215, 285) for a in range(182, 359, 11)]; ROUTES.append(dict(name=W2["name"], color=W2["color"], at=W2["at"], rests=rests, parts=sections, names=NAMES, top=[TOP2, 240]))
def moon_materials():
    import numpy as np; from PIL import Image
    pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1")); n = 1024; a, b = art.noise(n, 91, 2.0), art.noise(n, 92, 1.4); art.shiny("m_crystal", pic(np.array((150, 120, 226.)) * (.72 + .5 * a)[..., None] + np.array((90, 90, 60.)) * np.exp(-(abs(b - .5) / .012))[..., None]), .5, .16)
    s = .955 + .05 * (a - .5);        # nearly even: every face has its own piece of the picture, craters looked like tiles
    rng = np.random.default_rng(4)
    glow("m_moon", picture=pic(np.array((250, 240, 214.)) * s[..., None])); im = np.array((44, 40, 112.)) * (.7 + .6 * a)[..., None] + np.array((120, 70, 170.)) * np.clip(b - .5, 0, 1)[..., None]; im[rng.integers(0, n, 900), rng.integers(0, n, 900)] = 255; art.shiny("m_glass", pic(im), .45, .12)
    u = np.mgrid[:512, :256]; streak = np.clip(art.noise(512, 95, 1.6)[:, :1] * 0 + np.interp(np.arange(256), np.arange(0, 256, 8), rng.uniform(0, 1, 32))[None], 0, 1); wave = .6 + .4 * np.sin(2 * np.pi * (u[0] / 256 + streak)); glow("m_wind", picture=pic(np.ones((512, 256, 3)) * (222, 236, 255)), mask=pic(255 * .30 * streak * wave * np.sin(np.pi * (u[1] + .5) / 256))); glow("m_plate", (.8, .7, 1))

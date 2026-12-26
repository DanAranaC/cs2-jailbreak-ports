"""The surf ramps of Arcade: pieces of the original map, riding directions, closed steps, and the launches for the test in the real engine.
    python projects/arcade/surf.py extract       C:\\Joao\\arcade_import\\bsp_data\\map.pkl (tools/bsp_extract.py) -> data/surf_ramps.json
    python projects/arcade/surf.py               list of joints and steps
    python projects/arcade/surf.py test [old] [near]    tests/engine_surf_now.js for tests/engine_test.sh    old = the steps are still there
Method: docs/7-surf-and-movement.md (found with Undertale)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data", "surf_ramps.json"); sys.path.append(os.path.join(HERE, "..", "..", "tools"))
from vmap import normal
MODES = {"": 7, "surf_easybrush": 1, "surf_mediumbrush": 2, "surf_hardbrush": 4}
JAIL = {951, 952, 953, 954, 955, 956, 957, 958, 960, 961, 962}       # the surf in the jail (rock), one version for all difficulties
NOT_A_RAMP = 1021       # part of the finish wall with the same texture
# riding direction (axis, sign), by the number of the piece in the original
RIDE = {(0, -1): [*range(951, 959), 960, 1011, *range(1065, 1072), 1017, 2216, 2170, 2233, *range(1057, 1065), 2217, 2232, 2173, *range(1039, 1047), *range(2241, 2247), 2174, 2237],
        (0, 1): [1012, 2214, 1013, *range(1049, 1057), 1019, 1020, 2220, 2223, 2239, 2240, 2171, 2172, 2224, 2228, 2235, 2236, 2168, 2169, 2219, 2221, 2225, 2229, 1015],
        (1, 1): [2213, 2238, 2175, 2215, 1014, 1016, 1018, 2218, 2226, 2227], (1, -1): [961, 962, 2222, 2230, 2231]}
# steps of 1 and 2 units between a difficulty piece and the ramp behind it: (units up at the lower end of x or y, at the higher end). Undertale's steps felt "not connected"
CLOSE = {2217: (1, 1), 2214: (-1, -1), 2215: (-1, -1), 2171: (-1, -1), 2239: (-1, -1), 2172: (-2, -2), 2240: (-2, -2), 2218: (1, 1), 2219: (1, 1), 2221: (1, 1), 2222: (1, 1), 2220: (1, -1), 2223: (1, -1)}

REPORTED = [(-937, 6343, -3765), (-2409, 5401, -3805), (-311, 6223, -3651), (-523, 6076, -4757)]   # setpos of play test 6 (old ramps)

def lift(b, p):
    if b["id"] not in CLOSE: return 0
    lo, hi = CLOSE[b["id"]]; return lo + (hi - lo) * (p[0] - b["lo"][0]) / (b["hi"][0] - b["lo"][0])

def pieces(close=True):
    ride = {i: d for d, ids in RIDE.items() for i in ids}; out = json.load(open(DATA))
    for b in out:
        P = [p for f in b["faces"] for p in f["p"]]; b["lo"], b["hi"] = ([g(p[a] for p in P) for a in range(3)] for g in (min, max)); b["mask"] = 1 if b["id"] in JAIL else MODES[b["name"]]; b["ride"] = ride.get(b["id"])
        if close and b["id"] in CLOSE:
            for f in b["faces"]:
                f["p"] = [[p[0], p[1], p[2] + lift(b, p)] for p in f["p"]]; n = normal([tuple(p) for p in f["p"]]); f["n"] = list(n) if sum(x * y for x, y in zip(n, f["n"])) > 0 else [-x for x in n]
    # the slope before the jail's surf was two pieces with a joint that took the fall speed away: one hull over both, half a unit higher
    top = lambda x, y: [x, y, -1216 + (x + 1152) * 4 / 3 + .5]; T = [top(-1464, -160), top(-768, -160), top(-768, 96), top(-1464, 96)]; B = [[x + 32, y, z - 24] for x, y, z in T]
    F = [T, B[::-1]] + [[T[i], B[i], B[(i + 1) % 4], T[(i + 1) % 4]] for i in range(4)]; mid = [sum(p[a] for p in T + B) / 8 for a in range(3)]; faces = []
    for P in F:
        n = list(normal([tuple(p) for p in P])); faces.append(dict(n=n if sum(k * (p - m) for k, p, m in zip(n, P[0], mid)) > 0 else [-k for k in n], p=P))
    out.append(dict(id=9640, name="", faces=faces, lo=[-1464, -160, min(p[2] for p in T + B)], hi=[-736, 96, max(p[2] for p in T + B)], mask=1, ride=None))
    if close:       # last easy ramp: two flat pieces in one line, but the seam between them took 20% of the speed at 500 units per second. One long piece
        a, b = (next(x for x in out if x["id"] == i) for i in (2246, 2245)); end = b["hi"][0]; b["hi"][0] = a["hi"][0]; out.remove(a)
        for f in b["faces"]: f["p"] = [[a["hi"][0] if abs(p[0] - end) < .1 else p[0], *p[1:]] for p in f["p"]]
    return out + bends(out) if close else out

def bends(R):
    """The curved ramps are flat pieces that turn 5 degrees at every joint: at 1000 units per second each joint is a kick ("bumpy"). They are all valleys, so layers with the angles between
    (every degree) can lie over the joints: the ride is a curve, about 1 unit above the old joint, and the ends of every layer are below its neighbours."""
    C = [b for b in R if b["ride"] and b["ride"][0] == 0 and b["id"] not in JAIL and len(slopes(b)) == 2 and b["hi"][0] - b["lo"][0] < 1300]; out = []
    def ridge(b): top = sorted({tuple(round(x, 1) for x in p) for f in slopes(b) for p in f["p"]}, key=lambda p: -abs(p[1] - b["lo"][1]) - abs(p[1] - b["hi"][1])); m = (b["lo"][1] + b["hi"][1]) / 2; r = sorted(p for f in slopes(b) for p in f["p"] if abs(p[1] - m) < 2); return r[0], r[-1]
    for a in C:
        for b in C:
            if a is b or a["name"] != b["name"] or abs(a["lo"][1] - b["lo"][1]) > 2: continue
            (a0, a1), (b0, b1) = ridge(a), ridge(b)
            if math.dist(a1, b0) > 40: continue       # they overlap by about 20 units
            u, v = (math.atan2(q[2] - p[2], q[0] - p[0]) for p, q in ((a0, a1), (b0, b1)))
            if not math.radians(1.5) < v - u < math.radians(8): continue
            t = 48; r = t / math.tan((v - u) / 2); n = round(math.degrees(v - u)); x = (b0[2] - a0[2] + a0[0] * math.tan(u) - b0[0] * math.tan(v)) / (math.tan(u) - math.tan(v)); mid = [x, 0, a0[2] + (x - a0[0]) * math.tan(u)]; cx, cz = mid[0] - t * math.cos(u) - r * math.sin(u), mid[2] - t * math.sin(u) + r * math.cos(u)
            for k in range(1, n):
                w = u + (v - u) * k / n; c, s = math.cos(w), math.sin(w); px, pz = cx + r * s, cz - r * c; h = r * math.tan((v - u) / n / 2) + 3; W = (a["hi"][1] - a["lo"][1]) / 2; y = a1[1]; drop = W * 224 / 192     # section of the ramps: 192 wide, 224 high on each side
                S = [(0, 0), (W, -drop), (W, -drop - 20), (-W, -drop - 20), (-W, -drop)]; at = lambda e, q: [px + e * c - q[1] * s, y + q[0], pz + e * s + q[1] * c]; A, B = [at(-h, q) for q in S], [at(h, q) for q in S]; faces = []; o = [px + 60 * s, y, pz - 60 * c]
                for P in [A, B] + [[A[i], B[i], B[(i + 1) % 5], A[(i + 1) % 5]] for i in range(5)]:
                    m = list(normal([tuple(p) for p in P])); faces.append(dict(n=m if sum(k * (p - q) for k, p, q in zip(m, P[0], o)) > 0 else [-k for k in m], p=P))
                Q = A + B; out.append(dict(id=20000 + len(out), name=a["name"], faces=faces, lo=[min(p[i] for p in Q) for i in range(3)], hi=[max(p[i] for p in Q) for i in range(3)], mask=a["mask"], ride=None, bend=(a["id"], b["id"])))
    return out

def slopes(b):
    """Faces a player slides on, seen in the riding direction."""
    s = 1 - b["ride"][0]; return [f for f in b["faces"] if .3 < f["n"][2] < .7 and abs(f["n"][s]) > .5]

def height(R, x, y, bit, near, side=None):
    best = None
    for b, s, f in R:
        if not b["mask"] & bit or side and f["n"][side[0]] * side[1] < .5: continue
        P = f["p"]; c = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in zip(P, P[1:] + P[:1])]
        if min(c) < -1 and max(c) > 1: continue
        o, m = P[0], f["n"]; z = o[2] - (m[0] * (x - o[0]) + m[1] * (y - o[1])) / m[2]
        if abs(z - near) < 260 and (best is None or z > best): best = z
    return best

def launches(R, heights=(.3, .6, .9)):
    """One start before every joint, on each side of the ramp. 60 units before its end, 3 above the ramp."""
    S = [(b, i, f) for b in R if b["ride"] for i, f in enumerate(b["faces"]) if .3 < f["n"][2] < .7]; out = []; joints = []
    for b in R:
        a, sg = b["ride"] or (0, 1)
        for f in slopes(b) if b["ride"] else []:
            s = 1 - a; k = 1 if f["n"][s] > 0 else -1; Q = sorted(f["p"], key=lambda p: -p[2] if 0 else k * p[s])     # first half = ridge side
            ridge, edge = (sorted(q, key=lambda p: p[a] * sg) for q in (Q[:2], Q[-2:]))
            for h in heights:
                p0, p1 = ([u + (v - u) * h for u, v in zip(ridge[i], edge[i])] for i in (0, -1)); l = math.dist(p0, p1)
                if l < 20: continue
                d = [(v - u) / l for u, v in zip(p0, p1)]; far = [u + 30 * v for u, v in zip(p1, d)]; near = [u + 2 * v for u, v in zip(p1, d)]; back = min(60, l * .6); p = [u - back * v for u, v in zip(p1, d)]
                for bit in (1, 2, 4):
                    z = height(S, far[0], far[1], bit, far[2], (s, k)) if b["mask"] & bit else None
                    if z is None or abs(z - far[2]) > 25: continue
                    n = height(S, near[0], near[1], bit, near[2], (s, k)); joints.append((b["id"], bit, h, round((n if n is not None else z) - near[2], 2)))
                    top = [z for i in range(9) for j in range(9) if (z := height(S, p[0] - 16 + 4 * i, p[1] - 16 + 4 * j, bit, p[2])) is not None]
                    u = [0, 0]; u[s] = -30 * k; out.append(dict(id=b["id"], m=bit, h=h, p=[round(p[0], 2), round(p[1], 2), round(max(top) + 3, 1)], d=[round(v, 4) for v in d], u=u))
    return out, joints

if __name__ == "__main__":
    if "extract" in sys.argv:
        import pickle; m = pickle.load(open(r"C:\Joao\arcade_import\bsp_data\map.pkl", "rb")); ents = [dict(e) for e in m["ents"]]
        out = [dict(id=b["id"], name=ents[b["ent"]].get("targetname", ""), faces=[dict(n=[round(float(x), 6) for x in f["n"]], p=[[round(float(x), 3) for x in p] for p in f["p"]]) for f in b["f"] if len(f["p"]) > 2])
               for b in m["brushes"] if b["id"] != NOT_A_RAMP and (b["id"] in JAIL or any("surf_ramp" in f["m"].lower() for f in b["f"]))]
        json.dump(out, open(DATA, "w"), separators=(",", ":")); print(len(out), "pieces")
    R = pieces("old" not in sys.argv); L, J = launches(R); print(len(L), "launches", {b: sum(q["m"] == b for q in L) for b in (1, 2, 4)}, "| pieces without direction:", [b["id"] for b in R if not b["ride"]])
    print("steps at joints:", sorted({(i, bit, s) for i, bit, h, s in J if h == .6 and abs(s) > .3}))
    L += [dict(id=2246, m=1, h=h, p=[-1284, 6144 + k * 192 * h, round(-4800 - 224 * h + 21.7, 1)], d=[-1, 0, 0], u=[0, -30 * k]) for h in (.3, .6, .9) for k in (1, -1)]       # over the old seam of the last easy ramp
    if "near" in sys.argv:       # only around the places that Joao reported, with more heights
        L = [q for q in launches(R, (.12, .25, .38, .5, .62, .75, .88))[0] if any(math.dist(q["p"], w) < 330 for w in REPORTED)]; print(len(L), "launches near the reported places")
    if "jail" in sys.argv:       # only the surf in the jail, more heights, and straight down the slope before it (across its joint at x -1152)
        L = [q for q in launches(R, (.12, .25, .38, .5, .62, .75, .88))[0] if q["id"] in JAIL]
        L += [dict(id=964, m=1, h=y, p=[x, y, round(-1216 + (x + 1152) * 4 / 3 + 26, 1)], d=[-.6, 0, -.8], u=[0, 0]) for y in (-130, -80, -32, 20, 70) for x in (-1050, -1100, -1130)]; print(len(L), "launches in the jail")
    if "test" in sys.argv:
        t = open(os.path.join(HERE, "tests", "engine_surf.js"), encoding="utf8").read(); assert t.count("/*LAUNCHES*/[]") == 1
        open(os.path.join(HERE, "tests", "engine_surf_now.js"), "w", encoding="utf8", newline="\n").write(t.replace("/*LAUNCHES*/[]", json.dumps(L, separators=(",", ":"))))

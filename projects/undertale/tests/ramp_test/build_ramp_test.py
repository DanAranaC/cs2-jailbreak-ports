"""Creates the map ramp_test2 in the addon jail_ramp_test: one curved surf ramp of jb_undertale (super easy version) five times.
    python build_ramp_test.py
Lane 1  original 11 pieces, world mesh, physicsType default (what an import gives)
Lane 2  one welded clip mesh without steps, original 5 degree curve, physicsType mesh
Lane 3  original 11 pieces, convex hulls inside a func_brush (CS2KZ advice)
Lane 4  like lane 2, but the curve turns 1 degree at a time
Lane 5  like lane 4, but convex hulls inside a func_brush
Rewrites the .vmap: close the map in Hammer first."""
import json, math, os, shutil, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "tools"))
from vmap import *
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"
ADDON, MAP = "jail_ramp_test", "ramp_test2"
SRC = os.path.join(CS2, "content", "csgo_addons", "addon_template"); C = os.path.join(CS2, "content", "csgo_addons", ADDON); G = os.path.join(CS2, "game", "csgo_addons", ADDON)
LANES = (1800, 900, 0, -900, -1800); DZ = 900; YMID = 4832
RAMP, FLOOR, CLIP, TRIG = "materials/dev/reflectivity_50.vmat", "materials/dev/dev_measuregeneric01.vmat", "materials/tools/toolsplayerclip.vmat", "materials/tools/toolstrigger.vmat"
i4 = lambda n: struct.pack("<i", n)

m = load(os.path.join(SRC, "maps", "xxx_mapname_xxx.vmap")); E = m["E"]; W = world(E); kids = W["a"]["children"][1]
TPL = clone(E, next(i for i, e in enumerate(E) if e["t"] == "CMapMesh" and i in set(kids)))   # structure donor, never linked
TRG = clone(E, next(i for i, e in entities(E) if cls(E, e) == "func_bomb_target"))

def make_mesh(faces, material, physics="default"):
    """Closed mesh from [(normal, [world points])]. Points closer than 0.1 are welded. Every edge must have exactly two faces."""
    k = clone(E, TPL); node = E[k]["a"]; me = mesh_of(E, E[k]); V = []; F = []
    def vid(p):
        for j, q in enumerate(V):
            if max(abs(a - b) for a, b in zip(p, q)) < .1: return j
        V.append(tuple(p)); return len(V) - 1
    for n, pts in faces:
        if sum(a * b for a, b in zip(normal(list(pts)), n)) < 0: pts = pts[::-1]
        L = [vid(p) for p in pts]; L = [a for a, b in zip(L, L[-1:] + L[:-1]) if a != b]; assert len(L) > 2; F.append(L)
    half = {}; pair = []
    for L in F:
        for a, b in zip(L, L[1:] + L[:1]):
            assert (a, b) not in half, "edge used twice in the same direction"
            if (b, a) in half: half[a, b] = half[b, a] + 1
            else: half[a, b] = 2 * len(pair); pair.append((a, b))
    assert len(half) == 2 * len(pair), "mesh is not closed"
    n = len(half); dest = [0] * n; nxt = [0] * n; fac = [0] * n; first = []; lead = {}
    for (a, b), h in half.items(): dest[h] = b; lead[a] = h
    for f, L in enumerate(F):
        hs = [half[a, b] for a, b in zip(L, L[1:] + L[:1])]; first.append(hs[0])
        for x, y in zip(hs, hs[1:] + hs[:1]): nxt[x] = y; fac[x] = f
    c = [(min(p[q] for p in V) + max(p[q] for p in V)) / 2 for q in range(3)]; node["origin"][1] = pvec(*c); node["angles"][1] = pvec(0, 0, 0)
    seq = lambda xs: [i4(x) for x in xs]
    # vertexEdgeIndices: half edge that LEAVES the vertex (checked on Valve's template)
    for key, val in dict(vertexEdgeIndices=[lead[v] for v in range(len(V))], vertexDataIndices=range(len(V)), edgeVertexIndices=dest, edgeOppositeIndices=[h ^ 1 for h in range(n)],
                         edgeNextIndices=nxt, edgeFaceIndices=fac, edgeDataIndices=[h // 2 for h in range(n)], edgeVertexDataIndices=range(n), faceEdgeIndices=first, faceDataIndices=range(len(F))).items(): me[key][1] = seq(val)
    me["materials"][1] = [material]
    for which, count in (("vertexData", len(V)), ("faceVertexData", n), ("edgeData", len(pair)), ("faceData", len(F))):
        d = E[me[which][1]]["a"]; d["size"][1] = i4(count)
        for s in d["streams"][1]:
            v = E[s]["a"]["data"]; v[1] = [v[1][0]] * count
    E[me["subdivisionData"][1]]["a"]["subdivisionLevels"][1] = [i4(0)] * n
    stream(E, me, "vertexData", "position")[:] = [pvec(*[a - b for a, b in zip(p, c)]) for p in V]
    stream(E, me, "faceData", "materialindex")[:] = [i4(0)] * len(F)
    U, N, T = (stream(E, me, "faceVertexData", s) for s in ("texcoord", "normal", "tangent"))
    AU, AV, SC = (stream(E, me, "faceData", s) for s in ("textureAxisU", "textureAxisV", "textureScale"))
    for f, L in enumerate(F):
        nn = normal([V[v] for v in L]); t = (0., 1., 0.) if abs(nn[0]) > .8 else (1., 0., 0.); d = sum(a * b for a, b in zip(t, nn)); t = [a - d * b for a, b in zip(t, nn)]; l = sum(x * x for x in t) ** .5; t = [x / l for x in t]
        b = [t[1] * nn[2] - t[2] * nn[1], t[2] * nn[0] - t[0] * nn[2], t[0] * nn[1] - t[1] * nn[0]]
        AU[f] = struct.pack("<4f", *t, 0); AV[f] = struct.pack("<4f", *b, 0); SC[f] = struct.pack("<2f", .25, .25)
        for a, v in zip(L, L[1:] + L[:1]):
            h = half[a, v]; p = V[v]; U[h] = struct.pack("<2f", *(sum(x * y for x, y in zip(p, ax)) / 128 for ax in (t, b))); N[h] = pvec(*nn); T[h] = struct.pack("<4f", *t, -1)
    node["physicsType"][1] = physics; return k

def box(lo, hi):
    out = []
    for a in range(3):
        for s, v in ((-1, lo[a]), (1, hi[a])):
            b, c = (a + 1) % 3, (a + 2) % 3; pts = []
            for x, y in ((lo[b], lo[c]), (hi[b], lo[c]), (hi[b], hi[c]), (lo[b], hi[c])): q = [0, 0, 0]; q[a], q[b], q[c] = v, x, y; pts.append(tuple(q))
            n = [0, 0, 0]; n[a] = s; out.append((n, pts))
    return out

PIECES = json.load(open(os.path.join(HERE, "original_ramp_pieces.json")))
def piece(j, y): return [(f["n"], [(p[0], p[1] - YMID + y, p[2] + DZ) for p in f["p"]]) for f in PIECES[j]["faces"]]

def smooth(y):
    """The 11 pieces as one body: neighbouring straight lines are cut at their crossing point. The two 8 unit steps become a drop of 16 over 1120 units."""
    def line(j, kind):
        want = {"ridge": lambda f: f["n"][1] < -.7 and f["n"][2] > .4, "edge": lambda f: f["n"][1] < -.7 and f["n"][2] > .4, "under": lambda f: f["n"][1] < -.99}[kind]
        ps = next(f for f in PIECES[j]["faces"] if want(f))["p"]
        if kind == "ridge": ps = [p for p in ps if p[1] > 4800]
        elif kind == "edge": ps = [p for p in ps if p[1] < 4700]
        else: ps = sorted(ps, key=lambda p: p[2] - (p[0] * -s_dir[j]))[:2]
        return sorted((p[0], p[2]) for p in ps)
    s_dir = {}
    for j in range(8): a, b = line(j, "ridge"); s_dir[j] = (a[1] - b[1]) / (b[0] - a[0])
    def path(kind):
        L = [line(j, kind) for j in range(8)]; out = [L[0][0]]
        for (a, b), (c, d) in zip(L, L[1:]):
            m1, m2 = (b[1] - a[1]) / (b[0] - a[0]), (d[1] - c[1]) / (d[0] - c[0]); x = (c[1] - a[1] + m1 * a[0] - m2 * c[0]) / (m1 - m2); out.append((x, a[1] + m1 * (x - a[0])))
        z = L[-1][1][1]; return out + [(928., z), (2048., z - 16)]
    R, D, B = path("ridge"), path("edge"), path("under"); st = []
    for r, d, b in zip(R, D, B):
        P = lambda q, o: (q[0], y + o, q[1] + DZ)
        st.append((P(r, 0), P(d, -192), P(b, -192), P(b, 192), P(d, 192)))
    return st

def fine(coarse, step=1):
    """Same curve as concentric arcs that touch the middle of the original segments, turning `step` degrees at a time."""
    lines = []
    for q in range(5):
        P = [(s[q][0], s[q][2]) for s in coarse]; y = coarse[0][q][1]
        L = sum(math.dist(P[j], P[j + 1]) for j in range(1, 7)) / 6; R = L / (2 * math.tan(math.radians(2.5)))
        x, z = P[7][0] + L / 2, P[7][1]; pts = [P[9], P[8], (x - R * math.tan(math.radians(step / 2)), z)]; x, z = pts[-1]
        for a in range(step, 36, step):
            l = 2 * R * math.tan(math.radians(step / 2)) if a < 35 else R * math.tan(math.radians(step / 2)) + L / 2
            x, z = x - l * math.cos(math.radians(a)), z + l * math.sin(math.radians(a)); pts.append((x, z))
        lines.append([(px, y, pz) for px, pz in reversed(pts)])
    return [tuple(l[i] for l in lines) for i in range(len(lines[0]))]

def body(st):
    faces = []; mid = lambda ps: [sum(p[q] for p in ps) / len(ps) for q in range(3)]
    def add(ps, inside): n = normal(ps); o = [a - b for a, b in zip(mid(ps), inside)]; faces.append((n if sum(a * b for a, b in zip(n, o)) > 0 else [-x for x in n], ps))
    for a, b in zip(st, st[1:]):
        inside = mid(list(a) + list(b))
        for q in range(5): w = (q + 1) % 5; add([a[q], a[w], b[w], b[q]], inside)
    c = mid(list(st[0]) + list(st[1])); add(list(st[0]), c); c = mid(list(st[-1]) + list(st[-2])); add(list(st[-1]), c)
    return faces

# ---- keep only what the test needs from Valve's template
KEEP = {"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match", "info_player_terrorist", "info_player_counterterrorist"}
probe = next(i for i, e in entities(E) if cls(E, e) == "env_combined_light_probe_volume"); text = next(i for i, e in entities(E) if cls(E, e) == "point_worldtext")
PROBE, TEXT = clone(E, probe), clone(E, text)
drop = {i for i in kids if not (E[i]["t"] == "CMapEntity" and cls(E, E[i]) in KEEP)}; drop_nodes(m, drop); kids = W["a"]["children"][1]
link = kids.append

TOP = 560                                                    # platform floor. The ramp ridge starts 76 units lower
link(make_mesh(box((-1100, -2250, TOP - 32), (-500, 2250, TOP)), FLOOR))
link(make_mesh(box((-1400, -2300, -720), (4400, 2300, -688)), FLOOR))
stations = None
def hulls(lane, bodies):
    k = clone(E, TRG); e = E[k]; p = props(E, e); p.clear(); p.update({a: [5, b] for a, b in dict(classname="func_brush", targetname=f"lane{lane}_ramp", Solidity="2", spawnflags="2", StartDisabled="0", rendercolor="255 255 255", renderamt="255").items()})
    h = [make_mesh(f, RAMP, "convex_single") for f in bodies]; e["a"]["children"][1] = h; e["a"]["origin"][1] = E[h[-1]]["a"]["origin"][1]; link(k)
for lane, y in enumerate(LANES, 1):
    if lane == 1:
        for j in range(len(PIECES)): link(make_mesh(piece(j, y), RAMP))
    elif lane == 3: hulls(3, [piece(j, y) for j in range(len(PIECES))])
    else:
        st = smooth(y)
        if lane == 2: stations = st
        else: st = fine(st); finest = st
        if lane == 5: hulls(5, [body([a, b]) for a, b in zip(st, st[1:])])
        else: link(make_mesh(body(st), RAMP, "none")); link(make_mesh(body(st), CLIP, "mesh"))
    # safety net: the script brings the player back earlier than this
    k = clone(E, TRG); e = E[k]; p = props(E, e); p.clear(); p.update({a: [5, b] for a, b in dict(classname="trigger_teleport", targetname="", spawnflags="4097", StartDisabled="0", target=f"lane{lane}_start").items()})
    t = make_mesh(box((-1400, y - 450, -688), (4400, y + 450, -500)), TRIG); e["a"]["children"][1] = [t]; e["a"]["origin"][1] = E[t]["a"]["origin"][1]; link(k)
    add_point_entity(E, dict(classname="info_teleport_destination", targetname=f"lane{lane}_start"), (-640, y, TOP + 4))

def label(msg, pos, ang, px=".5"):
    k = clone(E, TEXT); e = E[k]; set_origin(e, *pos); set_angles(e, *ang)
    for a, b in dict(message=msg, fullbright="1", color="255 220 60 255", world_units_per_pixel=px, font_size="60", justify_horizontal="1", justify_vertical="1").items(): setp(E, e, a, b)
    link(k)
for lane, (y, n) in enumerate(zip(LANES, ("ORIGINAL PIECES", "ONE SMOOTH CLIP", "CONVEX HULLS", "FINE CURVE CLIP", "FINE CURVE HULLS")), 1): label(f"LANE {lane}\n{n}", (-560, y, TOP + 1), (0, -90, 0))
add_point_entity(E, dict(classname="point_script", targetname="ramp_script", cs_script="maps/scripts/ramp_test2.vjs"), (-1000, 0, TOP + 40))

n = dict(info_player_terrorist=0, info_player_counterterrorist=0)
for i, e in entities(E):
    if i not in set(kids): continue
    c = cls(E, e)
    if c in n: set_origin(e, -900 if c.endswith("_terrorist") else -780, (n[c] - 7.5) * 80, TOP + 8); set_angles(e, 0, 0, 0); n[c] += 1
    elif c == "info_player_start": set_origin(e, -840, 0, TOP + 8); set_angles(e, 0, 0, 0)
    elif c in ("team_select", "end_of_match"): set_origin(e, -1000, 0, TOP + 60); set_angles(e, 0, 0, 0)
k = PROBE; e = E[k]; set_origin(e, 1000, 0, 700); link(k)
for a, b in dict(box_mins="-2500 -2400 -1450", box_maxs="3500 2400 900", voxel_size="96").items(): setp(E, e, a, b)
live = set(kids) | {c for i in kids for c in E[i]["a"].get("children", [33, []])[1]}      # template leftovers still listed in selection sets
drop_nodes(m, {i for i, x in enumerate(E) if x["t"] in ("CMapMesh", "CMapEntity") and i not in live}); compact(m); E = m["E"]

if __name__ == "__main__":
    for a in ("maps/scripts", "postprocess"): os.makedirs(os.path.join(C, a), exist_ok=True)
    for a in ("maps",): os.makedirs(os.path.join(G, a), exist_ok=True)
    with open(os.path.join(G, "addoninfo.txt"), "w") as f: f.write('"AddonInfo"\n{\n}')
    shutil.copy(os.path.join(SRC, "postprocess", "basic_linear_post.vpost"), os.path.join(C, "postprocess"))
    js = open(os.path.join(HERE, "ramp_test.js"), encoding="utf8").read(); assert js.count("/*STATIONS*/[]") == 1
    with open(os.path.join(C, "maps", "scripts", MAP + ".js"), "w", encoding="utf8", newline="") as f:
        f.write(js.replace("/*STATIONS*/[]", json.dumps([[round(v, 3) for v in (s[0][0], s[0][2], s[1][0], s[1][2])] for s in stations])))
    print("bytes", save_checked(m, os.path.join(C, "maps", MAP + ".vmap")), "spawns", n)
    print("fine stations", len(finest), [tuple(round(x, 1) for x in p) for p in finest[0][:3]], "original start", [tuple(round(x, 1) for x in p) for p in stations[0][:3]])

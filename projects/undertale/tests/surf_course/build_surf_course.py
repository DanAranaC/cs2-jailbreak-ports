"""Creates the map surf_course2 in the addon jail_ramp_test: the complete surf game of jb_undertale, from the brushes of the original .bsp.
    python build_surf_course.py      then  templates\\BUILD_MAP.bat jail_ramp_test surf_course2 good
Ramps are the original pieces as convex hulls in func_brush entities (see ../ramp_test/NOTES.md). Rewrites the .vmap: close it in Hammer first."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "..", "tools")]
from meshgen import *; from ramps import *
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON, MAP = "jail_ramp_test", "surf_course2"
SRC = os.path.join(CS2, "content", "csgo_addons", "addon_template"); C = os.path.join(CS2, "content", "csgo_addons", ADDON, "maps")
WALL, LAVA, RAMP, TRIG, FLOOR = "materials/dev/reflectivity_30.vmat", "materials/dev/dev_measuregeneric01.vmat", "materials/dev/reflectivity_50.vmat", "materials/tools/toolstrigger.vmat", "materials/dev/graygrid.vmat"
b = Builder(os.path.join(SRC, "maps", "xxx_mapname_xxx.vmap")); E = b.E
b.keep({"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match", "info_player_terrorist", "info_player_counterterrorist"})

# ---- ramps
R, fixed = load_ramps(); print("ramps", len(R), "joined", fixed)
NAME = {"": "surf_ramp_always", **{k: k for k in MODES if k}}; COLOR = {"": "255 255 255", "surf_supereasyramp": "170 255 170", "surf_easyramp": "255 240 150", "surf_hardramp": "255 160 150"}
def touch(p, q): return all(p.hi[a] >= q.lo[a] - 1 and p.lo[a] <= q.hi[a] + 1 for a in range(3))
def brush(name, key, meshes): b.link(b.brush_entity(dict(classname="func_brush", targetname=name, Solidity=0, spawnflags=2, StartDisabled=int(key == "surf_hardramp"), rendercolor=COLOR[key], renderamt=255), meshes))
for key in MODES:
    left = [r for r in R if r.name == key]
    while left:
        group = [left.pop(0)]
        for g in group:
            for r in [r for r in left if touch(g, r)]: group.append(r); left.remove(r)
        brush(NAME[key], key, [b.mesh([(f["n"], f["p"], 0) for f in r.faces], [RAMP], "convex_single") for r in group])

# ---- the room
used = {r.id for r in R}; bad = []
for x in data()["brushes"]:
    if x["id"] in used or x["id"] == 1010: continue
    walls = [(f["n"], f["p"], 1 if f["m"] == "HOTLAND_LAVA2" else 2 if f["n"][2] > .9 else 0) for f in x["faces"]]
    if x["name"]: brush(x["name"], x["name"], [b.mesh(walls, [WALL, LAVA, FLOOR], "convex_single")])
    else: b.link(b.mesh(walls, [WALL, LAVA, FLOOR]))
b.link(b.mesh(box((-992, 2368, 234), (-160, 2400, 768)), [WALL])); b.link(b.mesh(box((-192, 2368, 234), (-160, 3040, 768)), [WALL]))      # closes the start room (new)

# ---- lava, start, finish, winners
LAVAS = [((-960, 3040, -832), (-224, 5088)), ((-192, 4352, -1600), (1856, 5088)), ((1856, 4352, -1600), (2880, 7424)), ((1856, 4352, -2144), (2880, 7936)), ((-1248, 4352, -2656), (1848, 6080)), ((1312, 6080, -2656), (1824, 6112)), ((-2272, 6112, -4736), (1824, 7168))]
def teleport(name, lo, hi, off=0): b.link(b.brush_entity(dict(classname="trigger_teleport", targetname=name, spawnflags=4097, StartDisabled=off, target="surf_start"), [b.mesh(box(lo, hi), [TRIG])]))
for lo, hi in LAVAS: teleport("surf_lava", lo, (*hi, lo[2] + 8))
teleport("surf_hardramp", (1856, 7425, -1088), (2880, 7455, -1080), 1)
b.point(dict(classname="info_teleport_destination", targetname="surf_start"), (-608, 2840, 238), (0, 90, 0))
for i, p in enumerate([(-928, 3000, 518), (-928, 2936, 398), (-928, 2872, 318), (-928, 2808, 239)], 1): b.point(dict(classname="info_teleport_destination", targetname=f"surf_destination{i}"), p)
b.point(dict(classname="point_script", targetname="surf_script", cs_script=f"maps/scripts/{MAP}.vjs"), (-608, 2440, 300))
b.text("SURF\n!supereasy  !easy  !hard", (-608, 3000, 237), (0, 0, 0), color="255 220 60 255")
n = dict(info_player_terrorist=0, info_player_counterterrorist=0)
for i in list(b.kids):
    e = E[i]; c = cls(E, e) if e["t"] == "CMapEntity" else ""
    if c in n: k = n[c]; n[c] += 1; set_origin(e, -840 + 80 * (k % 8), (2440 if c.endswith("_terrorist") else 2600) + 80 * (k // 8), 240); set_angles(e, 0, 90, 0)
    elif c == "info_player_start": set_origin(e, -608, 2800, 240); set_angles(e, 0, 90, 0)
    elif c in ("team_select", "end_of_match"): set_origin(e, -608, 2500, 320); set_angles(e, 0, 90, 0)

# ---- light: lamps along the middle of every hall, probe volume per hall
OMNI = dict(classname="light_omni2", brightness_units=1, brightness_legacy=1, enabled=1, directlight=1, colormode=0, bouncelight=1, bouncescale="1.0", shape=0, size_params="8.0 24.0 0.15", outer_angle="180.0", inner_angle="180.0", castshadows=2, rendertocubemaps=1, brightnessscale="1.0", showlight=0, fog=0, fogshadows=-1, fogstrength=-5)
ROOMS = data()["rooms"]
def lamps(room, nx, ny, nz, lumens, color, rng=3000):
    lo, hi = ROOMS[room]; at = lambda a, i, k: lo[a] + (hi[a] - lo[a]) * (i + .5) / k; count = 0
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                p = [at(0, i, nx), at(1, j, ny), at(2, k, nz)]
                if any(all(r.lo[a] - 40 < p[a] < r.hi[a] + 40 for a in range(3)) for r in R): p[2] = max(r.hi[2] for r in R if all(r.lo[a] - 40 < p[a] < r.hi[a] + 40 for a in range(3))) + 220
                b.point({**OMNI, "color": color, "brightness_lumens": lumens, "range": rng}, p); count += 1
    return count
W = "255 225 190"
print("lamps", lamps("start", 2, 2, 1, 2500, W) + lamps("A", 1, 3, 2, 9000, W) + lamps("B", 4, 1, 2, 9000, W) + lamps("C", 1, 5, 2, 12000, W) + lamps("D", 1, 1, 2, 9000, W) + lamps("E", 1, 5, 1, 9000, W) + lamps("F", 5, 2, 1, 14000, W) + lamps("G", 6, 1, 3, 14000, W))
for lo, hi in ROOMS.values(): b.probe(lo, hi)

# ---- launches for !auto: at the end of every ramp that has another ramp behind it
SURF = [(r, f, sorted((p[0], p[1]) for p in f["p"])) for r in R for f in r.slopes()]
def height(x, y, mode, near):
    """Highest ramp surface at x, y, within 260 units of `near`."""
    best = None
    for r, f, _ in SURF:
        if not r.mask & mode or not (r.lo[0] <= x <= r.hi[0] and r.lo[1] <= y <= r.hi[1]): continue
        P = [(p[0], p[1]) for p in f["p"]]; s = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in zip(P, P[1:] + P[:1])]
        if min(s) < -1 and max(s) > 1: continue
        o, m = f["p"][0], f["n"]; z = o[2] - (m[0] * (x - o[0]) + m[1] * (y - o[1])) / m[2]
        if abs(z - near) < 260 and (best is None or z > best): best = z
    return best
launches = []; worst = 0
for r in R:
    for f in r.slopes():
        ridge, edge = r.line(f, True), r.line(f, False)
        for h in (.3, .6, .9):
            s, e = ([u + (v - u) * h for u, v in zip(ridge[i], edge[i])] for i in (0, 1)); l = math.dist(s, e); d = [(v - u) / l for u, v in zip(s, e)]
            beyond = [u + 30 * v for u, v in zip(e, d)]; modes = 0
            for bit in (1, 2, 4):
                if r.mask & bit:
                    z = height(beyond[0], beyond[1], bit, beyond[2])
                    if z is not None and abs(z - beyond[2]) < 12: modes |= bit
            if not modes: continue
            back = min(60, l * .6); p = [u - back * v for u, v in zip(e, d)]; z0 = {}
            for bit in (1, 2, 4):
                if not modes & bit: continue
                top = [z for i in range(9) for j in range(9) if (z := height(p[0] - 16 + 4 * i, p[1] - 16 + 4 * j, bit, p[2])) is not None]
                z0.setdefault(round(max(top) + 3, 1), []).append(bit)
            u = [0, 0]; u[r.side] = -30 * (1 if f["n"][r.side] > 0 else -1)
            for z, bits in z0.items(): launches.append(dict(id=r.id, m=sum(bits), h=h, p=[round(p[0], 2), round(p[1], 2), z], lift=round(z - p[2], 1), d=[round(v, 4) for v in d], u=u))
SOLID = [(MODES[x["name"]], [(f["n"], sum(u * v for u, v in zip(f["n"], f["p"][0]))) for f in x["faces"]]) for x in data()["brushes"] if x["id"] not in used]
def blocked(q):
    """The player box (32 x 32 x 72) would start inside a wall of one of its difficulties."""
    return any(m & q["m"] and min(d - sum(n[a] * q["p"][a] for a in range(3)) + 16 * (abs(n[0]) + abs(n[1])) + 72 * max(0, -n[2]) for n, d in planes) > .1 for m, planes in SOLID)
drop = [q for q in launches if blocked(q)]; launches = [q for q in launches if not blocked(q)] + [{**q, "m": 2} for q in drop if q["m"] & 2 and not blocked({**q, "m": 2})]
print("launch points removed because they start inside a wall:", [(q["id"], q["h"]) for q in drop])
print("height above the ramp line, all launches:", min(q["lift"] for q in launches), "to", max(q["lift"] for q in launches))
print("launches per speed", {k: sum(1 for q in launches if q["m"] & v) for k, v in dict(supereasy=1, easy=2, hard=4).items()})

if __name__ == "__main__":
    os.makedirs(os.path.join(C, "scripts"), exist_ok=True)
    js = open(os.path.join(HERE, "surf_course.js"), encoding="utf8").read(); assert js.count("/*LAUNCHES*/[]") == 1
    with open(os.path.join(C, "scripts", MAP + ".js"), "w", encoding="utf8", newline="") as f: f.write(js.replace("/*LAUNCHES*/[]", json.dumps(launches, separators=(",", ":"))))
    print("bytes", b.finish(os.path.join(C, MAP + ".vmap")))

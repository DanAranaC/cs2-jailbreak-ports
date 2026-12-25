"""Read, inspect and edit CS2 .vmap files (DMX "binary 9" prefabs) without Hammer.

Standard library only. As a library:

    from vmap import *
    m = load("map_gameplay.vmap"); E = m["E"]
    for i, e in entities(E):
        if cls(E, e) == "func_button": setp(E, e, "use_sound", "Buttons.snd9")
    save_checked(m, "map_gameplay.vmap")

Command line:

    python vmap.py info  FILE
    python vmap.py check FILE                      round trip, duplicate ids, broken references
    python vmap.py ents  FILE [--cls TEXT] [--name TEXT] [--near X Y Z R] [--io] [--all]
    python vmap.py meshes FILE [--mat TEXT] [--near X Y Z R]

Model returned by load():
    m["E"]  list of elements: {"t": type, "n": name, "g": 16 byte guid, "a": {attribute: [dmx_type, value]}}
    References between elements are indexes into m["E"] (dmx type 1, arrays are type 33). -1 = none.
    Vectors, floats inside arrays, ints and bools are kept as RAW BYTES so that save(load(x)) == x.
    Entity keyvalues are always strings: [5, "text"].

Only binary files work. The top-level map .vmap written by the importer is keyvalues2 TEXT: edit it in Hammer.
"""
import argparse, collections, copy, os, re, struct, sys

FMT = {2: "i", 3: "f", 4: "B", 7: "i", 8: "4B", 9: "2f", 10: "3f", 11: "4f", 12: "3f", 13: "4f", 14: "16f", 15: "Q", 16: "B"}


# ---------------------------------------------------------------- file format
class _Reader:
    def __init__(self, b): self.b, self.p = b, 0
    def i(self): v = struct.unpack_from("<i", self.b, self.p)[0]; self.p += 4; return v
    def u8(self): v = self.b[self.p]; self.p += 1; return v
    def raw(self, n): v = self.b[self.p:self.p + n]; self.p += n; return v
    def z(self): e = self.b.index(b"\0", self.p); v = self.b[self.p:e].decode("utf8"); self.p = e + 1; return v


def load(path):
    with open(path, "rb") as f: b = f.read()
    if not b.startswith(b"<!-- dmx encoding binary 9"):
        raise ValueError(f"{path}: not a binary 9 DMX file (starts with {b[:50]!r}). Text .vmap files are not supported.")
    r = _Reader(b); head = r.z()

    def one(t, arr, inline, S):
        if t == 1:
            i = r.i(); return ("ext", r.z()) if i == -2 else i
        if t == 5: return r.z() if arr or inline else S[r.i()]
        if t == 6: return r.raw(r.i())
        return r.raw(struct.calcsize("<" + FMT[t]))

    def val(S, inline=False):
        t = r.u8()
        return [t, [one(t - 32, True, inline, S) for _ in range(r.i())] if t > 32 else one(t, False, inline, S)]

    pre = [[(r.z(), val(None, True)) for _ in range(r.i())] for _ in range(r.i())]
    S = [r.z() for _ in range(r.i())]
    E = []
    for _ in range(r.i()):
        t = S[r.i()]; n = S[r.i()]; E.append(dict(t=t, n=n, g=r.raw(16), a={}))
    for e in E:
        for _ in range(r.i()): k = S[r.i()]; e["a"][k] = val(S)
    if r.p != len(b): raise ValueError(f"{path}: {len(b) - r.p} bytes left over")
    return dict(head=head, pre=pre, S=S, E=E)


def parts(path):
    """Element lists of a map: the .vmap itself, or its prefabs when it is a text file that only places prefabs (the importer makes those)"""
    text = open(path, "rb").read()
    if b"encoding binary" in text[:80]: return [load(path)["E"]]
    root = path.replace("\\", "/").rsplit("/maps/", 1)[0]; return [load(f"{root}/{p.decode()}")["E"] for p in re.findall(rb'"targetMapPath" "string" "([^"]+)"', text)]

def dumps(m):
    S = list(m["S"]); ix = {}
    for i, s in enumerate(S): ix.setdefault(s, i)
    pk = lambda n: struct.pack("<i", n)
    z = lambda s: s.encode("utf8") + b"\0"

    def si(s):
        if s not in ix: ix[s] = len(S); S.append(s)
        return pk(ix[s])

    def one(t, v, arr, inline):
        if t == 1: return pk(-2) + z(v[1]) if isinstance(v, tuple) else pk(v)
        if t == 5: return z(v) if arr or inline else si(v)
        if t == 6: return pk(len(v)) + v
        return v

    def val(tv, inline=False):
        t, v = tv
        return bytes([t]) + (pk(len(v)) + b"".join(one(t - 32, x, True, inline) for x in v) if t > 32 else one(t, v, False, inline))

    P = pk(len(m["pre"])) + b"".join(pk(len(e)) + b"".join(z(k) + val(v, True) for k, v in e) for e in m["pre"])
    H = b"".join(si(e["t"]) + si(e["n"]) + e["g"] for e in m["E"])
    A = b"".join(pk(len(e["a"])) + b"".join(si(k) + val(v) for k, v in e["a"].items()) for e in m["E"])
    return z(m["head"]) + P + pk(len(S)) + b"".join(map(z, S)) + pk(len(m["E"])) + H + A


def save_checked(m, path):
    """Validate, write, read back. Raises instead of leaving a broken map."""
    bad = problems(m)
    if bad: raise ValueError("not saved: " + "; ".join(bad))
    b = dumps(m); tmp = path + ".tmp"
    with open(tmp, "wb") as f: f.write(b)
    load(tmp); os.replace(tmp, path)
    return len(b)


# ---------------------------------------------------------------- small helpers
vec = lambda b: struct.unpack("<3f", b)
pvec = lambda *v: struct.pack("<3f", *v)
_int = lambda b: struct.unpack("<i", b)[0]


def props(E, e): return E[e["a"]["entity_properties"][1]]["a"]
def getp(E, e, key, default=""): return props(E, e).get(key, [5, default])[1]
def setp(E, e, key, value): props(E, e)[key] = [5, str(value)]
def cls(E, e): return getp(E, e, "classname") if "entity_properties" in e["a"] else ""
def name(E, e): return getp(E, e, "targetname")
def origin(e): return vec(e["a"]["origin"][1])
def set_origin(e, x, y, z): e["a"]["origin"][1] = pvec(x, y, z)
def angles(e): return vec(e["a"]["angles"][1])
def set_angles(e, p, y, r): e["a"]["angles"][1] = pvec(p, y, r)
def world(E): return next(e for e in E if e["t"] == "CMapWorld")
def entities(E): return [(i, e) for i, e in enumerate(E) if e["t"] == "CMapEntity" and "entity_properties" in e["a"]]


def connections(E, e):
    """Output connections as attribute dicts: change c["targetName"][1], c["inputName"][1], c["overrideParam"][1]..."""
    return [E[j]["a"] for j in e["a"].get("connectionsData", [33, []])[1]]


# ---------------------------------------------------------------- geometry
def stream(E, mesh, which, prefix):
    """Raw list of a mesh stream. which: vertexData | faceVertexData | faceData. prefix: position, texcoord, normal, tangent, materialindex"""
    return next(E[s]["a"]["data"][1] for s in E[mesh[which][1]]["a"]["streams"][1] if E[s]["n"].startswith(prefix))


def mesh_of(E, node): return E[node["a"]["meshData"][1]]["a"]


def bounds(E, node):
    o = origin(node); v = [vec(p) for p in stream(E, mesh_of(E, node), "vertexData", "position")]
    return [min(p[k] for p in v) + o[k] for k in range(3)], [max(p[k] for p in v) + o[k] for k in range(3)]


def loops(mesh):
    """(face number, [half edge indexes])"""
    nx = mesh["edgeNextIndices"][1]
    for f, h in enumerate(mesh["faceEdgeIndices"][1]):
        h = _int(h)
        if h < 0: continue
        L, g = [], h
        while True:
            L.append(g); g = _int(nx[g])
            if g == h: break
        yield f, L


def _corner(mesh, g):
    """(vertex index, face-vertex index) of half edge g"""
    return _int(mesh["vertexDataIndices"][1][_int(mesh["edgeVertexIndices"][1][g])]), _int(mesh["edgeVertexDataIndices"][1][g])


def faces(E):
    """Every face of every mesh: (element index, face number, material, [world points])"""
    for i, e in enumerate(E):
        if e["t"] != "CMapMesh": continue
        me = mesh_of(E, e); o = origin(e); V = [vec(p) for p in stream(E, me, "vertexData", "position")]
        if not V: continue
        mi = stream(E, me, "faceData", "materialindex"); mats = me["materials"][1]
        for f, L in loops(me):
            yield i, f, mats[_int(mi[_int(me["faceDataIndices"][1][f])])], [tuple(a + b for a, b in zip(V[_corner(me, g)[0]], o)) for g in L]


def normal(pts):
    n = [0, 0, 0]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        for k in range(3): i, j = (k + 1) % 3, (k + 2) % 3; n[k] += (a[i] - b[i]) * (a[j] + b[j])
    l = sum(x * x for x in n) ** .5 or 1
    return [x / l for x in n]


# ---------------------------------------------------------------- editing
def drop_nodes(m, drop):
    """Unlink map nodes (set of element indexes), including CVisibilityMgr's parallel lists. Call compact() afterwards."""
    for e in m["E"]:
        for k, v in list(e["a"].items()):
            if v[0] == 33 and drop & {x for x in v[1] if isinstance(x, int)}:
                n = len(v[1]); keep = [j for j, x in enumerate(v[1]) if x not in drop]
                if e["t"] == "CVisibilityMgr":
                    for k2, v2 in e["a"].items():
                        if k2 != k and v2[0] > 32 and len(v2[1]) == n: v2[1] = [v2[1][j] for j in keep]
                v[1] = [v[1][j] for j in keep]


def compact(m):
    """Delete elements nothing points to. Element indexes CHANGE: do not reuse old ones."""
    E = m["E"]; seen = set(); st = [0] + [i for i, e in enumerate(E) if e["t"] == "$prefix_element$"]
    while st:
        i = st.pop()
        if i < 0 or i in seen: continue
        seen.add(i)
        for v in E[i]["a"].values():
            if v[0] == 1 and isinstance(v[1], int): st.append(v[1])
            if v[0] == 33: st += [x for x in v[1] if isinstance(x, int)]
    keep = [i for i in range(len(E)) if i in seen]; mp = {o: n for n, o in enumerate(keep)}
    for i in keep:
        for v in E[i]["a"].values():
            if v[0] == 1 and isinstance(v[1], int) and v[1] >= 0: v[1] = mp[v[1]]
            if v[0] == 33: v[1] = [mp[x] if isinstance(x, int) and x >= 0 else x for x in v[1]]
    m["E"] = [E[i] for i in keep]


def clone(E, i, top=None):
    """Deep copy of element i and everything below it, with new guids and node ids. Link it: world(E)["a"]["children"][1].append(k)
    top: highest node id so far, for programs that make thousands of copies (see meshgen.py). Without it the ids are searched each time."""
    nxt = max((_int(e["a"]["nodeID"][1]) for e in E if "nodeID" in e["a"]), default=0) if top is None else top; mp = {}

    def go(i):
        nonlocal nxt
        if i in mp: return mp[i]
        x = copy.deepcopy(E[i]); k = len(E); mp[i] = k; E.append(x); x["g"] = os.urandom(16)
        if "nodeID" in x["a"]: nxt += 1; x["a"]["nodeID"][1] = struct.pack("<i", nxt)
        if "referenceID" in x["a"]: x["a"]["referenceID"][1] = os.urandom(8)
        for v in x["a"].values():
            if v[0] == 1 and isinstance(v[1], int) and v[1] >= 0: v[1] = go(v[1])
            if v[0] == 33: v[1] = [go(j) if isinstance(j, int) and j >= 0 else j for j in v[1]]
        return k
    return go(i)


def add_point_entity(E, keyvalues, pos, ang=(0, 0, 0), template=None):
    """New point entity. template = index of any existing point entity to copy the node structure from."""
    if template is None:
        template = next(i for i, e in entities(E) if i in set(world(E)["a"]["children"][1]) and not e["a"]["children"][1])
    k = clone(E, template); e = E[k]; e["a"]["connectionsData"][1] = []
    p = props(E, e); p.clear(); p.update({a: [5, str(b)] for a, b in keyvalues.items()})
    set_origin(e, *pos); set_angles(e, *ang); world(E)["a"]["children"][1].append(k); return k


def add_probe_volume(E, pos, lo, hi, voxel="24.0", level="1"):
    """Copy an existing env_combined_light_probe_volume. lo / hi are WORLD corners; the keyvalues are stored relative to the origin.
    pos is also where the reflection is captured, so it must be in open air."""
    assert all(a < p < b for a, p, b in zip(lo, pos, hi)), "pos must be inside the box"
    k = clone(E, next(i for i, e in entities(E) if cls(E, e) == "env_combined_light_probe_volume")); e = E[k]; set_origin(e, *pos)
    setp(E, e, "box_mins", " ".join(str(a - p) for a, p in zip(lo, pos))); setp(E, e, "box_maxs", " ".join(str(a - p) for a, p in zip(hi, pos)))
    setp(E, e, "voxel_size", voxel); setp(E, e, "indoor_outdoor_level", level)
    world(E)["a"]["children"][1].append(k); return k


def add_box(E, lo, hi, material, units_u, units_v, solid=False):
    """World box with planar texture mapping. units_u / units_v = world units per texture repeat (see measure_uv).
    Copies the nodes of an existing 8 vertex world box."""
    w = world(E); kids = set(w["a"]["children"][1])

    def is_box(e):
        me = mesh_of(E, e); return len(stream(E, me, "vertexData", "position")) == 8 and [len(L) for _, L in loops(me)] == [4] * 6 \
            and all(abs(abs(c) - 1) < .01 or abs(c) < .01 for n in stream(E, me, "faceVertexData", "normal") for c in vec(n))
    tpl = next(i for i, e in enumerate(E) if e["t"] == "CMapMesh" and i in kids and is_box(e))
    k = clone(E, tpl); a = E[k]["a"]; me = mesh_of(E, E[k]); c = [(x + y) / 2 for x, y in zip(lo, hi)]; h = [(y - x) / 2 for x, y in zip(lo, hi)]
    old = [vec(p) for p in stream(E, me, "vertexData", "position")]; mid = [(min(p[q] for p in old) + max(p[q] for p in old)) / 2 for q in range(3)]
    a["origin"][1] = pvec(*c); a["angles"][1] = pvec(0, 0, 0); a["visexclude"][1] = b"\1"; a["physicsType"][1] = "default" if solid else "none"
    P = stream(E, me, "vertexData", "position")
    for j, p in enumerate(old): P[j] = pvec(*[h[q] if p[q] > mid[q] else -h[q] for q in range(3)])
    me["materials"][1] = [material]
    M = stream(E, me, "faceData", "materialindex"); M[:] = [struct.pack("<i", 0)] * len(M)
    U, N, T = (stream(E, me, "faceVertexData", s) for s in ("texcoord", "normal", "tangent"))
    for f, L in loops(me):
        for g in L:
            vi, j = _corner(me, g); p = [x + y for x, y in zip(vec(P[vi]), c)]; n = vec(N[j])
            if abs(n[2]) > .5: u, v, t = p[0] / units_u, -p[1] / units_v, (1, 0, 0)
            elif abs(n[0]) > .5: u, v, t = n[0] * p[1] / units_u, -p[2] / units_v, (0, n[0], 0)
            else: u, v, t = -n[1] * p[0] / units_u, -p[2] / units_v, (-n[1], 0, 0)
            U[j] = struct.pack("<2f", u, v); T[j] = struct.pack("<4f", *t, struct.unpack("<4f", T[j])[3])
    w["a"]["children"][1].append(k); return k


def measure_uv(E, element, face):
    """World units per texture repeat (u, v) of an existing upright wall face, so new walls match it."""
    me = mesh_of(E, E[element]); V = [vec(p) for p in stream(E, me, "vertexData", "position")]; U = stream(E, me, "faceVertexData", "texcoord")
    pts = [(V[a], struct.unpack("<2f", U[b])) for a, b in (_corner(me, g) for g in dict(loops(me))[face])]
    k = max((0, 1), key=lambda q: max(p[q] for p, _ in pts) - min(p[q] for p, _ in pts))
    span = lambda key, uv: abs((max(pts, key=key)[0][uv[0]] - min(pts, key=key)[0][uv[0]]) / ((max(pts, key=key)[1][uv[1]] - min(pts, key=key)[1][uv[1]]) or 1))
    return span(lambda q: q[0][k], (k, 0)), span(lambda q: q[0][2], (2, 1))


# ---------------------------------------------------------------- checks and command line
def problems(m):
    E = m["E"]; out = []; n = len(E)
    for i, e in enumerate(E):
        for k, v in e["a"].items():
            for x in ([v[1]] if v[0] == 1 else v[1] if v[0] == 33 else []):
                if isinstance(x, int) and not -1 <= x < n: out.append(f"element {i} {k} points to {x}")
    dup = lambda c: sum(v > 1 for v in c.values())
    if dup(collections.Counter(e["g"] for e in E)): out.append("duplicate guids")
    if dup(collections.Counter(e["a"]["nodeID"][1] for e in E if "nodeID" in e["a"] and e["t"] in ("CMapMesh", "CMapEntity"))): out.append("duplicate node ids")
    if dup(collections.Counter(x for e in E if "children" in e["a"] for x in e["a"]["children"][1])): out.append("a node has two parents")
    return out


def _near(o, a): return not a or sum((x - y) ** 2 for x, y in zip(o, a[:3])) <= a[3] ** 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["info", "check", "ents", "meshes"]); ap.add_argument("file")
    ap.add_argument("--cls", default=""); ap.add_argument("--name", default=""); ap.add_argument("--mat", default="")
    ap.add_argument("--near", nargs=4, type=float, metavar=("X", "Y", "Z", "R")); ap.add_argument("--io", action="store_true"); ap.add_argument("--all", action="store_true")
    a = ap.parse_args(); m = load(a.file); E = m["E"]
    if a.cmd == "info":
        print(collections.Counter(e["t"] for e in E).most_common(12)); print(collections.Counter(cls(E, e) for _, e in entities(E)).most_common())
    elif a.cmd == "check":
        with open(a.file, "rb") as f: same = dumps(m) == f.read()
        bad = problems(m); print("round trip", "OK" if same else "DIFFERENT", "|", len(E), "elements |", "; ".join(bad) or "no problems"); sys.exit(bool(bad) or not same)
    elif a.cmd == "ents":
        for i, e in entities(E):
            if a.cls not in cls(E, e) or a.name not in name(E, e) or not _near(origin(e), a.near): continue
            p = {k: v[1] for k, v in props(E, e).items() if k not in ("classname", "targetname") and (a.all or v[1] not in ("", "0"))}
            print(i, cls(E, e), name(E, e) or "-", [round(x) for x in origin(e)], [round(x) for x in angles(e)], p)
            if a.io:
                for c in connections(E, e): print("     ", c["outputName"][1], "->", c["targetName"][1], c["inputName"][1], repr(c["overrideParam"][1]), "delay", round(struct.unpack("<f", c["delay"][1])[0], 2))
    else:
        parent = {x: i for i, e in enumerate(E) if "children" in e["a"] for x in e["a"]["children"][1]}
        for i, e in enumerate(E):
            if e["t"] != "CMapMesh": continue
            mats = sorted({x.split("/")[-1] for x in mesh_of(E, e)["materials"][1]}); lo, hi = bounds(E, e)
            if a.mat and not any(a.mat in x for x in mats) or not _near([(x + y) / 2 for x, y in zip(lo, hi)], a.near): continue
            pe = E[parent[i]] if i in parent else None; own = f"{cls(E, pe)}:{name(E, pe)}" if pe and pe["t"] == "CMapEntity" else "world"
            print(i, own, [round(x) for x in lo], [round(x) for x in hi], e["a"]["physicsType"][1], mats)


if __name__ == "__main__": main()

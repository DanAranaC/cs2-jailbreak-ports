"""Make new Hammer meshes and entities inside a map loaded with vmap.py. Used by projects/undertale.

    b = Builder(TEMPLATE_VMAP)            Valve's addon_template map; b.keep({...classnames}) drops the rest
    b.link(b.mesh(faces, materials))      faces = [(outward normal, [world points], material number[, (u axis+shift, v axis+shift, width, height) of a Source 1 texture])]
    b.link(b.brush_entity({...}, [mesh, ...]))
"""
import math
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmap import *
i4 = lambda n: struct.pack("<i", n)

def box(lo, hi, mat=0):
    out = []
    for a in range(3):
        for s, v in ((-1, lo[a]), (1, hi[a])):
            b, c = (a + 1) % 3, (a + 2) % 3; pts = []
            for x, y in ((lo[b], lo[c]), (hi[b], lo[c]), (hi[b], hi[c]), (lo[b], hi[c])): q = [0, 0, 0]; q[a], q[b], q[c] = v, x, y; pts.append(tuple(q))
            n = [0, 0, 0]; n[a] = s; out.append((n, pts, mat))
    return out

class Builder:
    def __init__(self, template):
        self.m = load(template); E = self.E = self.m["E"]; self.kids = world(E)["a"]["children"][1]; ks = set(self.kids)
        first = lambda c: clone(E, next(i for i, e in entities(E) if cls(E, e) == c))
        self._mesh = clone(E, next(i for i, e in enumerate(E) if e["t"] == "CMapMesh" and i in ks))      # donors, never linked
        self._ent = first("func_bomb_target"); self._probe = first("env_combined_light_probe_volume"); self._text = first("point_worldtext")

        self._seen, self._top = 0, 0; self._point = next(i for i in self.kids if E[i]["t"] == "CMapEntity" and not E[i]["a"]["children"][1]); self._point = clone(E, self._point); self._world = world(E)

    def clone(self, i):
        E = self.E
        for e in E[self._seen:]:
            if "nodeID" in e["a"]: self._top = max(self._top, struct.unpack("<i", e["a"]["nodeID"][1])[0])
        self._seen = len(E); return clone(E, i, self._top)

    def link(self, i): self.kids.append(i); return i

    def keep(self, classes):
        E = self.E; drop_nodes(self.m, {i for i in self.kids if not (E[i]["t"] == "CMapEntity" and cls(E, E[i]) in classes)}); self.kids = world(E)["a"]["children"][1]

    def mesh(self, faces, materials, physics="default", weld=.1, smooth=None):
        """Closed mesh. Points closer than `weld` become one. Raises if an edge does not have exactly two faces."""
        E = self.E; k = self.clone(self._mesh); node = E[k]["a"]; me = mesh_of(E, E[k]); V = []; F = []; M = []; TX = []
        near = {}; cell = max(weld, 1e-6) * 4
        def vid(p):         # the first point that is close enough. Only points in the same or a neighbour cell are compared
            r = [range(math.floor((x - weld) / cell), math.floor((x + weld) / cell) + 1) for x in p]
            for j in sorted({j for x in r[0] for y in r[1] for z in r[2] for j in near.get((x, y, z), ())}):
                if max(abs(a - b) for a, b in zip(p, V[j])) < weld: return j
            V.append(tuple(p)); near.setdefault(tuple(math.floor(x / cell) for x in p), []).append(len(V) - 1); return len(V) - 1
        for n, pts, mat, *tx in faces:
            pts = list(pts)
            if sum(a * b for a, b in zip(normal(pts), n)) < 0: pts = pts[::-1]
            L = [vid(p) for p in pts]; L = [a for a, b in zip(L, L[-1:] + L[:-1]) if a != b]
            if len(L) > 2: F.append(L); M.append(mat); TX.append(tx[0] if tx else None)
        half = {}; pair = 0
        for L in F:
            for a, b in zip(L, L[1:] + L[:1]):
                if (a, b) in half and half[a, b] % 2 == 0: raise ValueError("edge used twice in the same direction")
                if (b, a) in half: half[a, b] = half[b, a] + 1
                else: half[a, b] = 2 * pair; pair += 1
        n = 2 * pair
        if len(half) != n: raise ValueError("mesh is not closed")
        dest = [0] * n; nxt = [0] * n; fac = [0] * n; first = []; lead = {}
        for (a, b), h in half.items(): dest[h] = b; lead[a] = h
        for f, L in enumerate(F):
            hs = [half[a, b] for a, b in zip(L, L[1:] + L[:1])]; first.append(hs[0])
            for x, y in zip(hs, hs[1:] + hs[:1]): nxt[x] = y; fac[x] = f
        seen = set(); fans = set()       # parts that touch in only one corner: the map compiler crashes (access violation)
        for h in range(n):
            if h in seen: continue
            if dest[h ^ 1] in fans: raise ValueError(f"parts touch in one corner {V[dest[h ^ 1]]}")
            fans.add(dest[h ^ 1])
            while h not in seen: seen.add(h); h = nxt[h ^ 1]
        c = [(min(p[q] for p in V) + max(p[q] for p in V)) / 2 for q in range(3)]; node["origin"][1] = pvec(*c); node["angles"][1] = pvec(0, 0, 0)
        # vertexEdgeIndices = a half edge that LEAVES the vertex, edgeVertexIndices = the vertex it goes TO (checked on Valve's template)
        for key, val in dict(vertexEdgeIndices=[lead[v] for v in range(len(V))], vertexDataIndices=range(len(V)), edgeVertexIndices=dest, edgeOppositeIndices=[h ^ 1 for h in range(n)],
                             edgeNextIndices=nxt, edgeFaceIndices=fac, edgeDataIndices=[h // 2 for h in range(n)], edgeVertexDataIndices=range(n), faceEdgeIndices=first, faceDataIndices=range(len(F))).items(): me[key][1] = [i4(x) for x in val]
        me["materials"][1] = list(materials)
        for which, count in (("vertexData", len(V)), ("faceVertexData", n), ("edgeData", pair), ("faceData", len(F))):
            d = E[me[which][1]]["a"]; d["size"][1] = i4(count)
            for s in d["streams"][1]: v = E[s]["a"]["data"]; v[1] = [v[1][0]] * count
        E[me["subdivisionData"][1]]["a"]["subdivisionLevels"][1] = [i4(0)] * n
        stream(E, me, "vertexData", "position")[:] = [pvec(*[a - b for a, b in zip(p, c)]) for p in V]
        stream(E, me, "faceData", "materialindex")[:] = [i4(x) for x in M]
        U, N, T = (stream(E, me, "faceVertexData", s) for s in ("texcoord", "normal", "tangent")); AU, AV, SC = (stream(E, me, "faceData", s) for s in ("textureAxisU", "textureAxisV", "textureScale"))
        for f, L in enumerate(F):
            nn = normal([V[v] for v in L]); t = (0., 1., 0.) if abs(nn[0]) > .8 else (1., 0., 0.); d = sum(a * b for a, b in zip(t, nn)); t = [a - d * b for a, b in zip(t, nn)]; l = sum(x * x for x in t) ** .5; t = [x / l for x in t]
            b = [t[1] * nn[2] - t[2] * nn[1], t[2] * nn[0] - t[0] * nn[2], t[0] * nn[1] - t[1] * nn[0]]
            AU[f] = struct.pack("<4f", *t, 0); AV[f] = struct.pack("<4f", *b, 0); SC[f] = struct.pack("<2f", .25, .25)
            if TX[f]:
                u, w, tw, th = TX[f]; lu, lv = (sum(x * x for x in q[:3]) ** .5 or 1 for q in (u, w)); t = [x / lu for x in u[:3]]; AU[f] = struct.pack("<4f", *t, u[3]); AV[f] = struct.pack("<4f", *(x / lv for x in w[:3]), w[3]); SC[f] = struct.pack("<2f", 1 / lu, 1 / lv)
                for a, v in zip(L, L[1:] + L[:1]): h = half[a, v]; p = V[v]; U[h] = struct.pack("<2f", (sum(x * y for x, y in zip(p, u)) + u[3]) / tw, (sum(x * y for x, y in zip(p, w)) + w[3]) / th); N[h] = pvec(*nn); T[h] = struct.pack("<4f", *t, -1)
                continue
            for a, v in zip(L, L[1:] + L[:1]):
                h = half[a, v]; p = V[v]; U[h] = struct.pack("<2f", *(sum(x * y for x, y in zip(p, ax)) / 128 for ax in (t, b))); N[h] = pvec(*nn); T[h] = struct.pack("<4f", *t, -1)
        if smooth is not None:       # round things: corners get the middle of the faces around them that are turned less than this (cosine)
            fn = [normal([V[v] for v in L]) for L in F]; at = {}
            for f, L in enumerate(F):
                for v in L: at.setdefault(v, []).append(f)
            for f, L in enumerate(F):
                for a, v in zip(L, L[1:] + L[:1]): q = [sum(fn[o][i] for o in at[v] if sum(x * y for x, y in zip(fn[o], fn[f])) > smooth) for i in range(3)]; l = sum(x * x for x in q) ** .5 or 1; N[half[a, v]] = pvec(*(x / l for x in q))
        node["physicsType"][1] = physics; return k

    def brush_entity(self, keyvalues, meshes):
        E = self.E; k = self.clone(self._ent); e = E[k]; p = props(E, e); p.clear(); p.update({a: [5, str(b)] for a, b in keyvalues.items()})
        e["a"]["children"][1] = list(meshes); e["a"]["origin"][1] = E[meshes[0]]["a"]["origin"][1]; return k

    def point(self, keyvalues, pos, ang=(0, 0, 0)):
        k = self.clone(self._point); e = self.E[k]; e["a"]["connectionsData"][1] = []; p = props(self.E, e); p.clear(); p.update({a: [5, str(v)] for a, v in keyvalues.items()}); set_origin(e, *pos); set_angles(e, *ang); return self.link(k)

    def probe(self, lo, hi, voxel=96):
        k = self.clone(self._probe); e = self.E[k]; c = [(a + b) / 2 for a, b in zip(lo, hi)]; set_origin(e, *c); h = [(b - a) / 2 for a, b in zip(lo, hi)]
        setp(self.E, e, "box_mins", " ".join(f"{-x:g}" for x in h)); setp(self.E, e, "box_maxs", " ".join(f"{x:g}" for x in h)); setp(self.E, e, "voxel_size", voxel); setp(self.E, e, "flood_fill", 0)     # 1 = skips every room behind a closed door, their light then comes from the room next to it
        return self.link(k)

    def cubemap(self, o, lo, hi, level=1):
        """env_cubemap_box: the picture is taken at o and used inside the box lo - hi. A higher level goes before a lower one."""
        d = lambda q: " ".join(f"{a - c:g}" for a, c in zip(q, o)); return self.point(dict(classname="env_cubemap_box", targetname="", StartDisabled=0, bakenearz="2.0", bakefarz="4096.0", moveable=0, box_mins=d(lo), box_maxs=d(hi), indoor_outdoor_level=level, edge_fade_dists="16 16 16", clientSideEntity=1), o)

    def text(self, message, pos, ang, px=.5, color="255 255 255 255"):
        k = self.clone(self._text); e = self.E[k]; set_origin(e, *pos); set_angles(e, *ang)
        for a, b in dict(message=message, fullbright=1, color=color, world_units_per_pixel=px, font_size=60, justify_horizontal=1, justify_vertical=1).items(): setp(self.E, e, a, b)
        return self.link(k)

    def finish(self, path):
        """Drops template leftovers that only selection sets still list, compacts, validates and saves."""
        E = self.E; live = set(self.kids) | {c for i in self.kids for c in E[i]["a"].get("children", [33, []])[1]}
        drop_nodes(self.m, {i for i, x in enumerate(E) if x["t"] in ("CMapMesh", "CMapEntity") and i not in live}); compact(self.m); return save_checked(self.m, path)

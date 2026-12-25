"""Reads a Source 1 map (.bsp version 21, CS:GO) into WORK/map.pkl: every brush with its texture positions, and all entities in order. Step 1 of docs/6-hand-conversion.md.
    python -I tools/bsp_extract.py MAP.bsp WORK_FOLDER
map.pkl = dict(brushes=[dict(id, ent = number of its entity (0 = world), c = contents, f = faces: n d normal and distance, p points, m texture, u v tw th texture position, vis = is it seen)],
               ents=[[(key, value), ...]])      outputs of an entity are in there too, the parts of their value are split by character 27.
Displacements are not read: the number of them is printed."""
import collections, lzma, os, pickle, re, struct, sys

def main(BSP, WORK):
    d = open(BSP, "rb").read(); os.makedirs(WORK, exist_ok=True)
    def lump(i):
        o, l = struct.unpack_from("<ii", d, 8 + 16 * i); b = d[o:o + l]
        if b[:4] == b"LZMA": s, z = struct.unpack_from("<II", b, 4); b = lzma.decompress(b[12:17] + struct.pack("<Q", s) + b[17:17 + z], format=lzma.FORMAT_ALONE)
        return b
    many = lambda f, i: list(struct.iter_unpack(f, lump(i)))
    planes, brushes, sides, texinfo, texdata, models, nodes = many("<4fi", 1), many("<3i", 18), many("<HhhBB", 19), many("<16f2i", 6), many("<3f5i", 2), many("<9f3i", 14), many("<3i6h2H2h", 5)
    leafs, lb = lump(10), [x[0] for x in many("<H", 17)]; sd = lump(43); st = [x[0] for x in many("<i", 44)]
    def tex(ti):
        if ti < 0: return "TOOLS/TOOLSNODRAW", None, 64, 64, 0
        t = texinfo[ti]; r = texdata[t[17]]; o = st[r[3]]; return sd[o:sd.index(b"\0", o)].decode(), t[:8], r[4], r[5], t[16]
    def model_brushes(h):
        out, s = set(), [h]
        while s:
            x = s.pop()
            if x < 0: f, n = struct.unpack_from("<HH", leafs, (-1 - x) * 32 + 24); out |= set(lb[f:f + n])
            else: s += nodes[x][1:3]
        return out
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    def poly(P, k):
        n, dd = P[k][:3], P[k][3]; u = cross((0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0), n); l = dot(u, u) ** .5; u = [x / l for x in u]; v = cross(n, u); o = [x * dd for x in n]
        w = [tuple(o[i] + a * 40000 * u[i] + b * 40000 * v[i] for i in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j, p in enumerate(P):
            if j == k: continue
            r = []
            for a, b in zip(w, w[1:] + w[:1]):
                da, db = dot(a, p) - p[3], dot(b, p) - p[3]
                if da <= .01: r.append(a)
                if (da < -.01 and db > .01) or (da > .01 and db < -.01): t = da / (da - db); r.append(tuple(x + t * (y - x) for x, y in zip(a, b)))
            w = r
            if len(w) < 3: return []
        return w
    ents = [re.findall(r'"([^"]*)" "([^"]*)"', x) for x in re.findall(r"\{\n(.*?)\n\}", lump(0).decode("latin1"), re.S)]
    own = {}
    for i, e in enumerate(ents):
        e = dict(e); m = e.get("model", "")
        if m.startswith("*"):
            for b in model_brushes(models[int(m[1:])][9]): own[b] = (i, tuple(float(x) for x in e.get("origin", "0 0 0").split()))
    for b in model_brushes(models[0][9]): own.setdefault(b, (0, (0, 0, 0)))
    # faces that the original compiler kept: a side without one is inside a wall or outside the map
    verts, edges, sedges = many("<3f", 3), many("<2H", 12), [x[0] for x in many("<i", 13)]; seen = collections.defaultdict(list)
    w0, wn = models[0][10], models[0][11]
    for f in many("<HBBihhhh4Bif2i2iiHHI", 7)[w0:w0 + wn]:
        P = [verts[edges[abs(e)][0 if e >= 0 else 1]] for e in sedges[f[3]:f[3] + f[4]]]; seen[f[0] >> 1, f[5]].append((tuple(min(p[a] for p in P) for a in range(3)), tuple(max(p[a] for p in P) for a in range(3))))
    def drawn(plane, ti, w):
        lo, hi = [min(p[a] for p in w) for a in range(3)], [max(p[a] for p in w) for a in range(3)]
        return any(all(l[a] < hi[a] + .1 and h[a] > lo[a] - .1 for a in range(3)) and sum(min(h[a], hi[a]) - max(l[a], lo[a]) > .05 for a in range(3)) > 1 for l, h in seen.get((plane >> 1, ti), ()))
    out, lost = [], []
    for i, (f, n, c) in enumerate(brushes):
        if i not in own: lost.append(i); continue
        ent, o = own[i]; S = [s for s in sides[f:f + n] if not s[3]]; P = [planes[s[0]][:4] for s in S]; F = []
        for j, s in enumerate(S):
            w = poly(P, j)
            if len(w) < 3: continue
            m, tv, tw, th, fl = tex(s[1])
            F.append(dict(vis=ent != 0 or drawn(s[0], s[1], w), m=m.lower(), n=P[j][:3], d=P[j][3] + dot(P[j], o), p=[tuple(a + b for a, b in zip(q, o)) for q in w], tw=tw, th=th, flags=fl,
                          u=(*tv[:3], tv[3] - dot(tv[:3], o)) if tv else None, v=(*tv[4:7], tv[7] - dot(tv[4:7], o)) if tv else None))
        if F: out.append(dict(id=i, ent=ent, c=c, f=F))
        else: lost.append(i)
    pickle.dump(dict(brushes=out, ents=ents), open(os.path.join(WORK, "map.pkl"), "wb"))
    print(len(out), "brushes of", len(brushes), "| without owner or shape:", lost, "|", len(ents), "entities")
    print("world faces", sum(len(b["f"]) for b in out if not b["ent"]), "drawn", sum(f["vis"] for b in out if not b["ent"] for f in b["f"]), "| faces in the original", wn)
    print("contents", {hex(k): v for k, v in collections.Counter(b["c"] for b in out).most_common()}, "| displacements left out", len(lump(26)) // 176)

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])

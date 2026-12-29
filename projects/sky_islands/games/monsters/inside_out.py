"""Which closed pieces of the exported models are inside out? CS2 draws only the front of a face, Blender draws both: pictures from Blender never show this.
python inside_out.py [FOLDER or FILE ...]      without anything: monsters, dragon and jails. Ends with 1 if a piece is wrong
python inside_out.py --fix FILE ...      turns them in the file. The skin stays: bubbles inside the clay are right that way"""
import glob, os, sys
import numpy as np
C = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games/models/"
def look(f, turn=None):
    V, F, M, N, m = [], [], [], [], ""
    for num, l in enumerate(open(f, encoding="utf8")):
        if l.startswith("v "): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("usemtl"): m = l.split()[1]
        elif l.startswith("f "):
            q = [int(x.split("/")[0]) - 1 for x in l.split()[1:]]
            for i in range(1, len(q) - 1): F.append((q[0], q[i], q[i + 1])); M.append(m); N.append(num)
    if not F: return []
    V = np.array(V); _, one = np.unique(np.round(V, 3), axis=0, return_inverse=True); one = one.ravel(); F = np.array(F); G = one[F]; n = one.max() + 1; g = np.arange(n)
    while True:          # connected pieces
        k = g[G].min(1); h = g.copy(); [np.minimum.at(h, G[:, i], k) for i in range(3)]; h = h[h]
        if (h == g).all(): break
        g = h
    p = g[G[:, 0]]; P = V[F]; ok = (G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2]); e = np.sort(np.concatenate([G[ok][:, [0, 1]], G[ok][:, [1, 2]], G[ok][:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); open_ = set(g[u[c % 2 == 1][:, 0]]); out = {}
    order = np.argsort(p, kind="stable"); cut = np.flatnonzero(np.diff(p[order])) + 1
    for q in np.split(order, cut):
        if p[q[0]] in open_: continue
        T = P[q] - P[q].reshape(-1, 3).mean(0); v = np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6; a = out.setdefault(M[q[0]], [0, 0]); wrong = v < -.01 and "skin" not in M[q[0]]; a[int(wrong)] += 1; turn is not None and wrong and turn.update(N[i] for i in q)
    return out
def fix(f):
    """turns the faces of the wrong pieces around, their normals too"""
    T = set(); look(f, T); L = open(f, encoding="utf8").read().split("\n"); vn = [i for i, l in enumerate(L) if l.startswith("vn ")]; new = {}; add = []
    for i in T:
        q = [c.split("/") for c in L[i].split()[1:]][::-1]
        for c in q:
            if len(c) > 2 and c[2]: k = int(c[2]); new.setdefault(k, len(vn) + len(new) + 1); c[2] = str(new[k])
        L[i] = "f " + " ".join("/".join(c) for c in q)
    add = ["vn " + " ".join(f"{-float(x):.6f}" for x in L[vn[k - 1]].split()[1:4]) for k in new]; vn and L.insert(vn[-1] + 1, "\n".join(add)) if add else None
    open(f, "w", encoding="utf8", newline="\n").write("\n".join(L)); print("turned", len(T), "faces in", os.path.basename(f))
if "--fix" in sys.argv: sys.argv.remove("--fix"); [fix(f) for f in sys.argv[1:]]
bad = 0; A = sys.argv[1:] or [C + d for d in ("monsters", "dragon", "jails")]
for a in A:
    for f in sorted(glob.glob(a + "/*.obj")) if os.path.isdir(a) else [a]:
        o = look(f)
        if o: w = {m: v for m, v in o.items() if v[1]}; bad += sum(v[1] for v in w.values()); print(f"{os.path.basename(f)[:-4]:18}", "ok  " if not w else "WRONG  " + ", ".join(f"{m}: {v[1]} inside out, {v[0]} right" for m, v in w.items()))
print(bad, "pieces inside out"); sys.exit(bad > 0)

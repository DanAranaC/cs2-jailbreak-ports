"""Surfaces that flicker when the camera moves: two materials at the same height, facing the same way (z-fighting).   python tools/check_flicker.py MAP.vmap [smallest area, 40] [how near, 0.15]
Looks at the resting parts of the map (not at entities). Prints material pair, how many, area, the biggest place. Parts hidden inside a third shape are reported too: look before you change them. Fix: move one of the two by 1 unit or more."""
import collections, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmap import *

def clip(P, Q):
    """the common part of two convex shapes in the plane, both counter-clockwise"""
    for (ax, ay), (bx, by) in zip(Q, Q[1:] + Q[:1]):
        side = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax); out = []
        for p, q in zip(P, P[1:] + P[:1]):
            s, t = side(p), side(q)
            if s >= 0: out.append(p)
            if s * t < 0: k = s / (s - t); out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        P = out
        if len(P) < 3: return []
    return P
area = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2 if len(P) > 2 else 0

def find(path, least=40, near=.15):
    E = load(path)["E"]; planes = collections.defaultdict(list); n = 0
    rest = set(world(E)["a"]["children"][1])
    for i, _, mat, pts in faces(E):
        if i not in rest or "/tools/" in mat: continue
        N = normal(pts); L = math.sqrt(sum(a * a for a in N))
        if L < 1e-6: continue
        N = [a / L for a in N]; ax = max(range(3), key=lambda k: abs(N[k])); u, v = [k for k in range(3) if k != ax]; P = [(p[u], p[v]) for p in pts]; A = area(P)
        if A < 0: P = P[::-1]
        d = sum(a * b for a, b in zip(N, pts[0])); n += 1; f = (mat, P, d, N, abs(A) / abs(N[ax]), pts, i, (min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)), ax)
        planes[tuple(round(a * 50) for a in N)].append(f)
    bad = collections.defaultdict(list)
    for F in planes.values():
        F.sort(key=lambda f: f[2])
        for j, f in enumerate(F):
            for g in F[j + 1:]:
                if g[2] - f[2] > near: break
                if f[0] == g[0] or f[7][0] >= g[7][2] or g[7][0] >= f[7][2] or f[7][1] >= g[7][3] or g[7][1] >= f[7][3]: continue
                C = clip(f[1], g[1]); A = area(C) / abs(f[3][f[8]])
                if A < least: continue
                c = [sum(p[k] for p in C) / len(C) for k in (0, 1)]; ax = f[8]; u, v = [k for k in range(3) if k != ax]; w = [0, 0, 0]; w[u], w[v] = c; w[ax] = (f[2] - f[3][u] * c[0] - f[3][v] * c[1]) / f[3][ax]
                bad[tuple(sorted(os.path.basename(x[0])[:-5] for x in (f, g)))].append((A, [round(x) for x in w], [round(x, 2) for x in f[3]]))
    return n, bad

if __name__ == "__main__":
    n, bad = find(sys.argv[1], *map(float, sys.argv[2:])); print(f"{os.path.basename(sys.argv[1])}: {n} faces, {sum(map(len, bad.values()))} flickering places")
    for pair, q in sorted(bad.items(), key=lambda t: -sum(x[0] for x in t[1])): q.sort(reverse=True); print(f"  {' + '.join(pair)}: {len(q)} places, area {sum(x[0] for x in q):.0f}, biggest {q[0][0]:.0f} at {q[0][1]} facing {q[0][2]}")

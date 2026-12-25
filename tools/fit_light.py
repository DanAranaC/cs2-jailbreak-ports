"""Finds the lamps that give the light of the original map. Needs numpy, scipy, numba.
Why: old lamps (`_linear_attn`) fade with the distance, lamps of CS2 with the square of it. One factor for all makes rooms too bright near a lamp and too dark far away.
How: rays from ~50,000 places to every lamp (and to possible soft fill lamps in open air), plus light that bounces, then the strengths (0 or more) that come closest to the light stored in the .bsp.
Used by projects/arcade/fit_arcade.py. Everything is calculated, a lit build still has to confirm it (tools/original_light.py)."""
import numpy as np
from numba import njit, prange

def bvh(T, leaf=4):
    lo, hi, c = T.min(1), T.max(1), T.mean(1); idx = np.arange(len(T)); B = []; todo = [(0, len(T), -1, 0)]
    while todo:
        a, z, par, side = todo.pop(); me = len(B); s = idx[a:z]; B.append([*lo[s].min(0), *hi[s].max(0), a, z, -1, -1])
        if par >= 0: B[par][8 + side] = me
        if z - a <= leaf: continue
        k = int(np.argmax(np.ptp(c[s], 0))); m = (z - a) // 2; idx[a:z] = s[np.argpartition(c[s, k], m)]; todo += [(a, a + m, me, 0), (a + m, z, me, 1)]
    B = np.array(B); V = T[idx].astype(np.float64); return B[:, :6].copy(), B[:, 6:].astype(np.int32), np.concatenate([V[:, 0], V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]], 1), idx

@njit(fastmath=False, cache=True)
def ray(B, I, V, ox, oy, oz, dx, dy, dz, far, any_):
    """distance and triangle of the nearest hit (any_: of some hit)"""
    ix = 1 / dx if abs(dx) > 1e-12 else 1e12; iy = 1 / dy if abs(dy) > 1e-12 else 1e12; iz = 1 / dz if abs(dz) > 1e-12 else 1e12
    st = np.empty(64, np.int32); n = 1; st[0] = 0; best = far; who = -1
    while n:
        n -= 1; k = st[n]; b = B[k]; t1 = (b[0] - ox) * ix; t2 = (b[3] - ox) * ix; a = min(t1, t2); z = max(t1, t2)
        t1 = (b[1] - oy) * iy; t2 = (b[4] - oy) * iy; a = max(a, min(t1, t2)); z = min(z, max(t1, t2)); t1 = (b[2] - oz) * iz; t2 = (b[5] - oz) * iz; a = max(a, min(t1, t2)); z = min(z, max(t1, t2))
        if z < a - 1e-6 or z < 0 or a > best: continue
        if I[k, 2] >= 0: st[n] = I[k, 2]; st[n + 1] = I[k, 3]; n += 2; continue
        for i in range(I[k, 0], I[k, 1]):
            v = V[i]; hx = dy * v[8] - dz * v[7]; hy = dz * v[6] - dx * v[8]; hz = dx * v[7] - dy * v[6]; q = v[3] * hx + v[4] * hy + v[5] * hz
            if abs(q) < 1e-9: continue
            f = 1 / q; sx = ox - v[0]; sy = oy - v[1]; sz = oz - v[2]; u = f * (sx * hx + sy * hy + sz * hz)
            if u < -1e-7 or u > 1 + 1e-7: continue
            qx = sy * v[5] - sz * v[4]; qy = sz * v[3] - sx * v[5]; qz = sx * v[4] - sy * v[3]; w = f * (dx * qx + dy * qy + dz * qz)
            if w < -1e-7 or u + w > 1 + 1e-7: continue
            t = f * (v[6] * qx + v[7] * qy + v[8] * qz)
            if t > .02 and t < best:
                best = t; who = i
                if any_: return best, who
    return best, who

@njit(parallel=True, cache=True)
def cast(B, I, V, O, D, far):
    r = np.empty(len(O)); w = np.empty(len(O), np.int32)
    for i in prange(len(O)): r[i], w[i] = ray(B, I, V, O[i, 0], O[i, 1], O[i, 2], D[i, 0], D[i, 1], D[i, 2], far, False)
    return r, w

@njit(parallel=True, cache=True)
def direct(B, I, V, P, N, L, size, rng):
    """light at place i for 1 lumen of lamp j, in cos / distance^2"""
    M = np.zeros((len(P), len(L)), np.float32)
    for i in prange(len(P)):
        x, y, z = P[i] + N[i]
        for j in range(len(L)):
            if L[j, 0] == L[j, 0]:
                dx = L[j, 0] - x; dy = L[j, 1] - y; dz = L[j, 2] - z; c = dx * N[i, 0] + dy * N[i, 1] + dz * N[i, 2]
                if c <= 0: continue
                r2 = dx * dx + dy * dy + dz * dz; r = r2 ** .5
                if r > rng: continue
                if ray(B, I, V, x, y, z, dx / r, dy / r, dz / r, r - .5, True)[1] < 0: M[i, j] = c / r / max(r2, size * size)
    return M

def bounce(tr, P, N, rays=48, seed=0):
    """sparse matrix: light that arrives at a place from the others, for walls that send everything back"""
    from scipy.spatial import cKDTree; from scipy.sparse import csr_matrix
    g = np.random.default_rng(seed); n = len(P); a, b = g.random((2, n * rays)); NN = np.repeat(N, rays, 0); t = np.where(np.abs(NN[:, :1]) > .9, [[0., 1, 0]], [[1., 0, 0]]); u = np.cross(NN, t); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(NN, u); r = np.sqrt(a)
    D = u * (r * np.cos(2 * np.pi * b))[:, None] + v * (r * np.sin(2 * np.pi * b))[:, None] + NN * np.sqrt(1 - a)[:, None]; O = np.repeat(P + N, rays, 0); d, w = cast(*tr[:3], O, D, 20000.); ok = w >= 0
    H = O + D * d[:, None]; E = tr[2][np.maximum(w, 0)]; m = np.cross(E[:, 3:6], E[:, 6:9]); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-12; m *= -np.sign((m * D).sum(1))[:, None]
    dist, k = cKDTree(np.hstack([P, N * 200])).query(np.hstack([H, m * 200]), distance_upper_bound=300, workers=-1); ok &= np.isfinite(dist); return csr_matrix((np.full(ok.sum(), 1 / rays, np.float32), (np.repeat(np.arange(n), rays)[ok], k[ok])), shape=(n, n))

@njit(cache=True)
def nnls(A, b, x, low, high, rounds=400):
    """min x'Ax/2 - b'x between low and high"""
    g = A @ x - b
    for _ in range(rounds):
        big = 0.
        for j in range(len(x)):
            n = min(high[j], max(low[j], x[j] - g[j] / A[j, j])); d = n - x[j]
            if d != 0: g += d * A[j]; x[j] = n; big = max(big, abs(d) * A[j, j] ** .5)
        if big < 1e-5: break
    return x

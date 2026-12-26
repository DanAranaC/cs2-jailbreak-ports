"""Puts the finished light of the original map into the lightmap of a compiled CS2 map: walls look exactly like the original, no circles from lamps. Seconds instead of a light build.
    python tools/paint_light.py ORIGINAL.bsp ADDON MAP.vpk OUT.vpk        ADDON: its last light build must be the one in MAP.vpk (_vrad3 is read)
Changes only maps/MAP/lightmaps/irradiance.vtex_c. Places that the original does not have, and places in the sun (stored apart), keep the light of the build. Needs numpy, scipy, numba."""
import io, os, struct, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit, prange
from PIL import Image
import vpk, original_light as C, fit_light as F
from check_light import CS2, read
from baked_light import Baked
WHITE = .45       # the original goes up to 3.5, the old screen cut that to white: above 1 only this part of it

@njit(cache=True)
def raster(uv, I, w, h, margin=2.5):
    """for every pixel of the lightmap: triangle and place in it. Also a small margin around each triangle"""
    T = np.full((h, w), -1, np.int32); A = np.zeros((h, w, 2), np.float32); far = np.full((h, w), 1e9, np.float32)
    for t in range(len(I)):
        a, b, c = uv[I[t, 0]], uv[I[t, 1]], uv[I[t, 2]]; x0, y0, x1, y1, x2, y2 = a[0] * w - .5, a[1] * h - .5, b[0] * w - .5, b[1] * h - .5, c[0] * w - .5, c[1] * h - .5; D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(D) < 1e-6: continue
        for y in range(max(0, int(min(y0, y1, y2) - margin)), min(h, int(max(y0, y1, y2) + margin + 2))):
            for x in range(max(0, int(min(x0, x1, x2) - margin)), min(w, int(max(x0, x1, x2) + margin + 2))):
                u = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / D; v = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / D
                if u >= 0 and v >= 0 and u + v <= 1: d = 0.
                else:
                    d = 1e9
                    for px, py, qx, qy in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                        ex, ey = qx - px, qy - py; k = min(1., max(0., ((x - px) * ex + (y - py) * ey) / (ex * ex + ey * ey + 1e-12))); d = min(d, ((x - px - k * ex) ** 2 + (y - py - k * ey) ** 2) ** .5)
                    if d > margin: continue
                if d < far[y, x]: far[y, x] = d; T[y, x] = t; A[y, x, 0] = u; A[y, x, 1] = v
    return T, A, far

def half(x): return np.clip(x, 0, 60000).astype(np.float16).view(np.uint16).astype(np.int64)
W4 = np.array([0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64])
def unq(q, bits): m = (1 << bits) - 1; return np.where(q == 0, 0, np.where(q == m, 0xFFFF, ((q << 16) + 0x8000) >> bits))
def bc6h(im):
    """unsigned BC6H, one region. 12 bit ends with 8 bit difference (steps below 1%), 10 bit ends where a block has too much contrast"""
    h, w, _ = im.shape; B = half(im).reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3); full = np.minimum(B * 64 // 31 + 1, 0xFFFF)
    k = B.sum(2); lo, hi = full[np.arange(len(B)), k.argmin(1)], full[np.arange(len(B)), k.argmax(1)]; out = np.zeros((len(B), 2), np.uint64); done = np.zeros(len(B), bool); best = np.full(len(B), 1 << 62)
    for bits, dbits, mode in ((12, 8, 0b01011), (10, 10, 0b00011)):
        q0, q1 = lo * ((1 << bits)) >> 16, hi * ((1 << bits)) >> 16
        def index(a, b): e0, e1 = unq(a, bits), unq(b, bits); P = ((e0[:, None] * (64 - W4)[None, :, None] + e1[:, None] * W4[None, :, None] + 32) >> 6) * 31 >> 6; d = np.abs(B[:, :, None] - P[:, None]).sum(3); return d.argmin(2), d.min(2).sum(1)
        ix, err = index(q0, q1); swap = ix[:, 0] >= 8; a, b = np.where(swap[:, None], q1, q0), np.where(swap[:, None], q0, q1); ix = np.where(swap[:, None], 15 - ix, ix); fit = np.ones(len(B), bool)
        if dbits < bits: dd = b - a; fit = (np.abs(dd) < (1 << (dbits - 1))).all(1); second = dd & ((1 << dbits) - 1)
        else: second = b
        L = [(np.full(len(B), mode), 5)] + [(a[:, c] & 1023, 10) for c in range(3)]
        for c in range(3):
            L.append((second[:, c], dbits))
            if bits == 12: L += [(a[:, c] >> 11 & 1, 1), (a[:, c] >> 10 & 1, 1)]
        L.append((ix[:, 0], 3)); L += [(ix[:, i], 4) for i in range(1, 16)]; r = np.zeros((len(B), 2), np.uint64); at = 0
        for v, n in L:
            v = v.astype(np.uint64)
            if at < 64: r[:, 0] |= v << np.uint64(at)
            if at + n > 64: r[:, 1] |= (v >> np.uint64(64 - at)) if at < 64 else v << np.uint64(at - 64)
            at += n
        assert at == 128, at; k = fit & (err < best) & ~done; out[k] = r[k]; best[k] = err[k]
        if bits == 12: done |= fit
    return out.astype("<u8").tobytes()

@njit(cache=True)
def lz4(s):
    n = len(s); o = np.empty(n + n // 200 + 64, np.uint8); tab = np.full(1 << 16, -1, np.int64); i = a = p = 0
    while i < n - 13:
        v = np.uint32(s[i]) | np.uint32(s[i + 1]) << 8 | np.uint32(s[i + 2]) << 16 | np.uint32(s[i + 3]) << 24; k = (np.uint64(v) * np.uint64(2654435761) & np.uint64(0xFFFFFFFF)) >> np.uint64(16); c = tab[k]; tab[k] = i
        if c < 0 or i - c > 65535 or s[c] != s[i] or s[c + 1] != s[i + 1] or s[c + 2] != s[i + 2] or s[c + 3] != s[i + 3]: i += 1; continue
        m = 4
        while i + m < n - 5 and s[c + m] == s[i + m]: m += 1
        l = i - a; t = p; p += 1; o[t] = min(l, 15) << 4 | min(m - 4, 15); r = l - 15
        while r >= 0: o[p] = min(r, 255); p += 1; r -= 255
        for j in range(a, i): o[p] = s[j]; p += 1
        o[p] = (i - c) & 255; o[p + 1] = (i - c) >> 8; p += 2; r = m - 4 - 15
        while r >= 0: o[p] = min(r, 255); p += 1; r -= 255
        i += m; a = i
    l = n - a; t = p; p += 1; o[t] = min(l, 15) << 4; r = l - 15
    while r >= 0: o[p] = min(r, 255); p += 1; r -= 255
    for j in range(a, n): o[p] = s[j]; p += 1
    return o[:p]
@njit(cache=True)
def unlz4(s, n):
    o = np.empty(n, np.uint8); i = p = 0
    while i < len(s):
        t = s[i]; i += 1; l = int(t >> 4)
        if l == 15:
            while True:
                b = s[i]; i += 1; l += b
                if b != 255: break
        for j in range(l): o[p] = s[i]; p += 1; i += 1
        if i >= len(s): break
        c = int(s[i]) | int(s[i + 1]) << 8; i += 2; m = int(t & 15)
        if m == 15:
            while True:
                b = s[i]; i += 1; m += b
                if b != 255: break
        for j in range(m + 4): o[p] = o[p - c]; p += 1
    assert p == n; return o
def texture(d):
    """start of the picture, width, height, place of its packed size"""
    head, bo, bc = struct.unpack_from("<I", d)[0], *struct.unpack_from("<II", d, 8); D = next(8 + bo + 12 * i + 4 + struct.unpack_from("<I", d, 8 + bo + 12 * i + 4)[0] for i in range(bc) if d[8 + bo + 12 * i:][:4] == b"DATA")
    w, h, depth, fmt, mips = struct.unpack_from("<HHHBB", d, D + 20); assert (fmt, mips, depth) == (19, 1, 1), (fmt, mips); size = d.index(struct.pack("<I", len(d) - head), D); return head, w, h, size
def pixels(d): head, w, h, _ = texture(d); return unlz4(np.frombuffer(d, np.uint8, offset=head), w * h), w, h

def light(base, bsp, sun, sky, addon):
    """new light for every pixel of the lightmap `base` (h, w, 3). sun: direction to the sun, sky(P, N, S): of the places that nothing shades, which really see the sky"""
    from scipy.spatial import cKDTree
    b = Baked(addon); h, w, _ = base.shape; T, A, far = raster(b.uv, b.I, w, h); y, x = np.nonzero(T >= 0); t, u, v = T[y, x], A[y, x, 0].astype(float), A[y, x, 1].astype(float); I = b.I[t]; mix = lambda Q: Q[I[:, 0]] * (1 - u - v)[:, None] + Q[I[:, 1]] * u[:, None] + Q[I[:, 2]] * v[:, None]
    P, N = mix(b.V[:, :3]), b.V[I[:, 0], 3:6]; O = C.original(bsp, True); d, i = cKDTree(np.hstack([O[:, :3], O[:, 3:6] * 100])).query(np.hstack([P, N * 100]), k=8, workers=-1); g = np.exp(-(d / 11) ** 2 / 2) + 1e-6 / (1 + d ** 2); c = (O[i, 6:9] * g[..., None]).sum(1) / g.sum(1)[:, None]; Y = c @ C.Y; c = c * np.where(Y > 1, (1 + (Y - 1) * WHITE) / np.maximum(Y, 1), 1)[:, None]
    ours = base[y, x]; own = np.clip((d[:, 0] - 20) / 24, 0, 1)       # 1 = light of the build: the original has nothing near
    # pixels that several far places share (the build puts equal walls together): light of the build
    m = b.V[b.I][:, :, :3].mean(1); q = b.uv[b.I].mean(1); X, Yy = np.clip((q[:, 0] * w).astype(int), 0, w - 1), np.clip((q[:, 1] * h).astype(int), 0, h - 1); s = T[Yy, X]; k = np.flatnonzero(s >= 0); I2 = b.I[s[k]]; a = A[Yy[k], X[k]].astype(float); there = b.V[I2[:, 0], :3] * (1 - a.sum(1))[:, None] + b.V[I2[:, 1], :3] * a[:, :1] + b.V[I2[:, 2], :3] * a[:, 1:]
    ext = np.linalg.norm(np.ptp(b.V[b.I][:, :, :3], axis=1), axis=1); shared = np.zeros(len(b.I), bool); bad = k[np.linalg.norm(there - m[k], axis=1) > 24 + .1 * ext[k]]; shared[bad] = True; shared[s[bad]] = True; own[shared[t]] = 1
    if sun is not None:       # direct sun is stored in an other texture
        S = np.array(sun, float); up = np.flatnonzero(N @ S > .02); lit = np.zeros(len(P), bool); tr = b.tr; lit[up] = F.cast(*tr[:3], P[up] + 1.5 * N[up], np.tile(S, (len(up), 1)), 40000.)[1] < 0
        lit[lit] = sky(P[lit], N[lit], S); own[lit] = 1; print("pixels in the sun %.1f%%" % (100 * lit.mean()))
    print("pixels with a wall %d, light of the original %.1f%%, triangles on shared pixels %d" % (len(y), 100 * (own < .5).mean(), shared.sum())); im = base.copy(); im[y, x] = c * (1 - own)[:, None] + ours * own[:, None]; return im
def paint(bsp, addon, src, dst, sun=None, sky=None):
    x = read(os.path.join(CS2, "game", "csgo_addons", addon, "_vrad3", "irradiance.exr")); base = np.stack([x[c] for c in "RGB"], -1).astype(float); M = vpk.contents(src); n = next(k for k in M if k.endswith("/irradiance.vtex_c")); d = M[n]; head, w, h, size = texture(d); assert base.shape[:2] == (h, w), "the light files do not belong to this map"
    old = np.frombuffer(pixels(d)[0], np.uint8); new = light(base, bsp, sun, sky, addon); z = lz4(np.frombuffer(bc6h(new), np.uint8)); e = bytearray(d[:head]); struct.pack_into("<I", e, size, len(z)); struct.pack_into("<I", e, 0, struct.unpack_from("<I", d)[0]); M[n] = bytes(e) + z.tobytes(); chk = pixels(M[n])[0]; assert len(chk) == len(old); vpk.write(dst, M); return new
if __name__ == "__main__": paint(*sys.argv[1:5])

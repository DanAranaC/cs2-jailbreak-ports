"""The light that the last lit build put on walls and floors, at any place (exact, not through the light probes like original_light.py).
    from baked_light import Baked; b = Baked(ADDON); light = b.at(P, N)      nan = no baked surface there
Reads _vrad3/lightmap_packing_geometry.dat (corners: position, normal, tangent; then the place in the lightmap; then triangles) and irradiance.exr. The sun is stored apart and not included."""
import os, struct
import numpy as np
from check_light import CS2, read
import fit_light as F

class Baked:
    def __init__(s, addon, folder=None):
        d = folder or os.path.join(CS2, "game", "csgo_addons", addon, "_vrad3"); b = open(os.path.join(d, "lightmap_packing_geometry.dat"), "rb").read(); _, stride, n = struct.unpack_from("<3I", b); p = 12
        s.V = np.frombuffer(b, "<f4", n * stride // 4, p).reshape(n, -1)[:, :6].astype(float); p += n * stride; s.uv = np.frombuffer(b, "<f4", 2 * n, p).reshape(n, 2).astype(float); p += 8 * n; c = struct.unpack_from("<I", b, p)[0]; s.I = np.frombuffer(b, "<u4", c, p + 4).reshape(-1, 3)
        assert c % 3 == 0 and s.I.max() == n - 1, "unknown file layout"; im = read(os.path.join(d, "irradiance.exr")); s.im = .2126 * im["R"] + .7152 * im["G"] + .0722 * im["B"]; s.tr = F.bvh(s.V[s.I][:, :, :3])
    def at(s, P, N, near=1.5):
        d, w = F.cast(*s.tr[:3], P + N, -N, 1 + near); ok = w >= 0; v = s.tr[2][np.maximum(w, 0)]; H = P + N - N * d[:, None]; a, b, q = v[:, 3:6], v[:, 6:9], H - v[:, :3]; aa, ab, bb, qa, qb = (a * a).sum(1), (a * b).sum(1), (b * b).sum(1), (q * a).sum(1), (q * b).sum(1); D = aa * bb - ab * ab; x = (bb * qa - ab * qb) / D; y = (aa * qb - ab * qa) / D
        I = s.I[s.tr[3][np.maximum(w, 0)]]; uv = s.uv[I[:, 0]] * (1 - x - y)[:, None] + s.uv[I[:, 1]] * x[:, None] + s.uv[I[:, 2]] * y[:, None]; ok &= np.einsum("ij,ij->i", s.V[I[:, 0], 3:6], N) > .7; h, wd = s.im.shape; ok &= np.isfinite(uv).all(1); uv = np.where(ok[:, None], uv, 0)
        fx = np.clip(uv[:, 0] * wd - .5, 0, wd - 1.001); fy = np.clip(uv[:, 1] * h - .5, 0, h - 1.001); i, j = fx.astype(int), fy.astype(int); fx -= i; fy -= j; m = s.im
        return np.where(ok, m[j, i] * (1 - fx) * (1 - fy) + m[j, i + 1] * fx * (1 - fy) + m[j + 1, i] * (1 - fx) * fy + m[j + 1, i + 1] * fx * fy, np.nan)

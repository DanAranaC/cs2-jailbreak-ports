"""The forge: sculpts one monster by script (runs in Blender). The Dragon was the first try of this way (design/concepts/dragon_head.py).
    blender -b --factory-startup --python-exit-code 7 -P forge.py -- NAME OUT.png [CELL [CONTENT_FOLDER TEXTURE_SIZE]]      with a content folder it also makes the light model for CS2 (bake.py)
A monster (m_*.py) = clay (ropes, balls, own fields, each with a KIND), a skin for every kind (scales, hide, fur, horn ...), and hard parts (teeth, eyes, gold)."""
import importlib, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../../design/concepts")]
import bpy; import numpy as np
from mathutils import Vector
from sculpt import f4, spline, rope_d, cells, noise, step, _poly
T0 = time.time(); MONSTERS = {}; PI = math.pi
def monster(name, **k): return lambda f: MONSTERS.__setitem__(name, dict(make=f, **k)) or f
unit = lambda v: np.array(v, float) / np.linalg.norm(v)
col = lambda *q: np.array(q, f4); mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
class Clay:
    def __init__(self, lo, hi, cell, mirror=True):
        self.mirror = mirror; lo = (lo[0], 0 if mirror else lo[1], lo[2]); self.lo, self.cell = np.array(lo, f4), cell; self.ax = [np.arange(lo[a], hi[a] + cell, cell, dtype=f4) for a in range(3)]; n = [len(a) for a in self.ax]; self.F = np.full(n, 12, f4); self.O = np.full(n, -1, np.int16); self.P = []; self.kinds = []; assert np.prod(n) < 1.3e8, f"too much clay {n}"
    def box(self, lo, hi):
        s = tuple(slice(max(0, int((lo[a] - self.ax[a][0]) / self.cell)), max(0, min(len(self.ax[a]), int((hi[a] - self.ax[a][0]) / self.cell) + 2))) for a in range(3)); return s, (self.ax[0][s[0]][:, None, None], self.ax[1][s[1]][None, :, None], self.ax[2][s[2]][None, None, :]), min(q.stop - q.start for q in s) > 0
    def part(self, kind, a, b, t0=0, t1=0, s0=0):
        if kind not in self.kinds: self.kinds.append(kind)
        self.P.append((*a[:3], *b[:3], a[3], b[3], self.kinds.index(kind), t0, t1, s0)); return len(self.P) - 1
    def add(self, d, s, k, i, cut=False):
        A = self.F[s]; k = max(k, .01)
        if cut: d = -d; own = d > A - k * .2; h = np.maximum(k - np.abs(A - d), 0) / k; self.F[s] = np.maximum(A, d) + h * h * k * .25
        else: own = d < A; h = np.maximum(k - np.abs(A - d), 0) / k; self.F[s] = np.minimum(A, d) - h * h * k * .25
        self.O[s] = np.where(own, i, self.O[s])
    def rope(self, pts, kind, k=5, cut=False, n=5):
        """smooth tapered rope through (x, y, z, radius)"""
        P = spline(pts, n) if len(pts) > 2 else np.array(pts, f4); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]
        for j, (a, b) in enumerate(zip(P[:-1], P[1:])):
            r = max(a[3], b[3]) + k + 2; s, (x, y, z), ok = self.box(np.minimum(a, b)[:3] - r, np.maximum(a, b)[:3] + r)
            if ok: self.add(rope_d(x, y, z, a, b), s, k, self.part(kind, a, b, L[j] / L[-1], L[j + 1] / L[-1], L[j]), cut)
    def ball(self, at, r, kind, k=6, cut=False, axis=(1, 0, 0)):
        at, r = np.array(at, f4), np.array(r if np.ndim(r) else (r,) * 3, f4); s, (x, y, z), ok = self.box(at - r - k - 2, at + r + k + 2); u = unit(axis) * .01
        if ok: self.add((np.sqrt(((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((z - at[2]) / r[2]) ** 2) - 1) * r.min(), s, k, self.part(kind, (*at, r.min()), (*(at + u), r.min())), cut)
    def field(self, f, lo, hi, kind, k=3, cut=False, at=(0, 0, 0)):
        """own shape: f(x, y, z) = distance, negative inside"""
        s, (x, y, z), ok = self.box(lo, hi)
        if ok: self.add(np.broadcast_to(f(x, y, z), [q.stop - q.start for q in s]).astype(f4), s, k, self.part(kind, (*at, 1), (at[0] + .01, *at[1:], 1)), cut)
    def mesh(self):
        import openvdb as vdb
        F = np.concatenate([self.F[:, :0:-1], self.F], 1) if self.mirror else self.F; g = vdb.FloatGrid(6.0); g.copyFromArray(F.clip(-6, 6)); p, _, q = _poly(g); o = np.array((self.lo[0], -self.ax[1][-1] if self.mirror else self.lo[1], self.lo[2]), f4); return (p * self.cell + o).astype(f4), q
    def look(self, V, wide=1.3):
        """for every point: which part, how much of every kind, the way along the part, the way from its middle line"""
        Y = V.copy(); Y[:, 1] = np.abs(Y[:, 1]) if self.mirror else Y[:, 1]; top = np.array(self.F.shape) - 1; idx = lambda d: tuple(np.clip(np.rint((Y - self.lo) / self.cell + d).astype(int), 0, top).T); i = self.O[idx(0)]; P = np.array(self.P, f4); K = P[:, 8].astype(int); M = np.zeros((len(V), len(self.kinds)), f4)
        for dx in (-wide, 0, wide):
            for dy in (-wide, 0, wide):
                for dz in (-wide, 0, wide): q = self.O[idx(np.array((dx, dy, dz)))]; q = np.where(q < 0, i, q); M[np.arange(len(V)), K[q]] += 1 / 27
        p = P[i]; u = p[:, 3:6] - p[:, :3]; l = np.linalg.norm(u, axis=1) + 1e-6; w = Y - p[:, :3]; t = np.clip((w * u).sum(1) / l ** 2, 0, 1); off = w - u * t[:, None]; return M, p[:, 9] + t * (p[:, 10] - p[:, 9]), p[:, 11] + t * l, off, u / l[:, None]
class Q:
    """what a skin knows about its points"""
    def __init__(s, V, N, t, way, off, axis): s.V, s.N, s.t, s.way, s.off, s.axis, s.n = V, N, t, way, off, axis, len(V); s.warp = np.stack([noise(V / 16, i, 2) for i in (1, 2, 3)], 1)
    def flat(s, c): return np.tile(col(*c), (s.n, 1))
    def along(s, wide, long, seed=0, o=3): return noise(s.off / wide + s.axis * (s.way / long)[:, None] + s.warp * .25, seed, o)
# ---------------------------------------------------------------- skins: height, color, roughness, glow
def scales(a=(.05, .046, .06), b=(.15, .115, .095), size=2.7, plates=.5, big=9, spots=None):
    def f(q):
        W = q.V + q.warp * 1.9; g = lambda z, s, e=.24: (lambda c: (step(.03, e, c[1] - c[0]) * (.86 + .14 * np.sqrt(np.clip(1 - c[0] ** 2, 0, 1))), c[2]))(cells(W / z, s, .72)); s1, _ = g(size, 5); s2, c2 = g(size * 2, 11); s3, c3 = g(big, 23, .17); m = step(-.12, .22, noise(q.V / 34, 40, 3)); p = np.clip(m * plates * 1.4, 0, 1); m2 = m
        h = size * (.2 * s1 * (1 - .75 * p) + (.33 * s2 + (c2 - .5) * .18) * m2 * (1 - .7 * p)) + big * (.22 * s3 + (c3 - .5) * .12) * p; gr = np.clip(1 - (s1 * .5 + s2 * m2 * .5 + s3 * p * .6), 0, 1); c = mix(q.flat(a), q.flat(b), .5 + noise(q.V / 26, 110, 4) * .9 + (c2 - .5) * .5 * m2 + (c3 - .5) * .6 * p)
        if spots: c = mix(c, q.flat(spots), .6 * step(.05, .5, noise(q.V / 40, 120, 3)))
        return h + .15 * noise(q.V / 1.5, 60, 3), c * (1 - .72 * gr[:, None]), .5, 0
    return f
def hide(a=(.10, .07, .065), b=(.24, .15, .13), fold=1.6, size=14, wet=.45, veins=None):
    def f(q):
        w = 1 - step(0, .2, np.abs(noise(q.V / size + q.warp * .5, 70, 3))); p = cells((q.V + q.warp) / 2.1, 5)[0]; fine = 1 - step(0, .22, np.abs(noise(q.V / (size * .28), 77, 2))); h = -fold * w - .35 * fold * fine - .35 * p + .2 * noise(q.V / 1.6, 60, 2); c = mix(q.flat(a), q.flat(b), .5 + noise(q.V / 22, 110, 4) + .3 * (.5 - p)) * (1 - .5 * w - .2 * fine)[:, None]
        if veins: v = 1 - step(.02, .09, np.abs(noise(q.V / 19 + q.warp * .4, 131, 2))); h = h + v * .9; c = mix(c, q.flat(veins), v * .8)
        return h, c, wet, 0
    return f
def horn(a=(.075, .055, .045), b=(.60, .47, .31), wide=1.5, rings=0, deep=1.):
    def f(q):
        g = step(.16, 0, np.abs(q.along(wide, 45, 80))); r = step(.25, 0, np.abs(q.along(9, 5, 83, 2))) * step(.8, .1, q.t); chip = step(.42, .62, noise(q.V / 5.5, 90, 3)) * step(.25, .8, q.t); h = -deep * (1.4 * g + .9 * r + 1.1 * chip) * (1 - .8 * step(.6, 1, q.t))
        if rings: s = q.way / rings + q.warp[:, 0] * .25; s = s - np.floor(s); h = h + rings * .22 * (step(0, .3, s) * (1 - step(.45, 1, s)) - .4)
        c = mix(q.flat(a), q.flat(b), step(.08, .8, q.t + .12 * noise(q.V / 9, 85, 3))) * (1 + .4 * np.clip(h / deep, -1.5, 0))[:, None]; return h, c, .5, 0
    return f
def fur(a=(.03, .028, .032), b=(.20, .17, .15), long=16, wide=1.3, deep=2.2):
    def f(q):
        clump = q.along(wide * 4, long * 1.6, 41, 2); s = q.along(wide, long, 42, 3); fine = q.along(wide * .45, long * .7, 43, 2); h = deep * (clump * .9 + s * .8 + fine * .35); c = mix(q.flat(a), q.flat(b), .42 + s * .8 + clump * .8 + noise(q.V / 30, 110, 3) * .7); return h, c * (.75 + .5 * np.clip(fine + .5, 0, 1))[:, None], .72, 0
    return f
def shell(a=(.018, .016, .024), b=(.10, .05, .07), pits=3.2, wet=.24, bumps=1.):
    def f(q): F1, F2, c_ = cells((q.V + q.warp) / pits, 7); big = noise(q.V / 13, 71, 3); pit = step(.34, .12, F1) * step(.3, .6, c_); crack = 1 - step(0, .05, np.abs(noise(q.V / 24 + q.warp * .5, 72, 2))); return bumps * (big * 1.5 - pit * .8 - crack * .7 + .12 * noise(q.V / 1.4, 60, 2)), mix(q.flat(a), q.flat(b), .4 + big * .9 + (c_ - .5) * .3) * (1 - .5 * np.maximum(pit, crack))[:, None], wet, 0
    return f
def flesh(a=(.17, .02, .024), b=(.42, .10, .10), wet=.16): return lambda q: (.5 * noise(q.V / 4, 95, 3) + .2 * cells(q.V / 1.6, 97)[0], mix(q.flat(a), q.flat(b), .45 + noise(q.V / 9, 96, 3)), wet, 0)
def stone(a=(.30, .29, .30), b=(.62, .59, .55), crack=17, glow=None, rough=.6):
    def f(q):
        F1, F2, c_ = cells((q.V + q.warp * 4) / crack, 31, .95); e = 1 - step(.015, .075, F2 - F1); show = step(-.15, .2, noise(q.V / 30, 33, 2)); e = e * show; chip = step(.35, .6, noise(q.V / 7, 90, 3)); h = -1.7 * e - .9 * chip + .5 * noise(q.V / 6, 91, 3) + (c_ - .5) * .9 * show; c = mix(q.flat(a), q.flat(b), .55 + noise(q.V / 20, 110, 4) - chip * .4) * (1 - .8 * e)[:, None]
        if glow: c = mix(c, q.flat(glow), e); return h, c, rough, e * .9
        return h, c, rough, 0
    return f
def cloth(a=(.02, .015, .03), b=(.10, .05, .12), weave=1.1): return lambda q: (.18 * np.sin(q.V[:, 2] * 6.28 / weave) * np.sin((q.V[:, 1] + q.V[:, 0]) * 6.28 / weave) + .8 * noise(q.V / (7, 7, 26), 51, 3), mix(q.flat(a), q.flat(b), .45 + noise(q.V / (9, 9, 34), 52, 4)), .85, 0)
# ---------------------------------------------------------------- hard parts
class Hard:
    """teeth, eyes, gold: exact shapes with a plain material"""
    LOOK = dict(tooth=((.62, .50, .33), .22, 0, 0), gold=((.86, .50, .13), .24, 1, 0), eye=((1, .42, .04), .05, 0, 1), pupil=((.004, .002, .002), .05, 0, 0), rune=((.35, .78, 1), .2, 0, 5), red=((1, .05, .03), .05, 0, 1.5), black=((.01, .009, .012), .12, 0, 0))
    def __init__(s): s.mats = {}; s.obs = []; s.ends = []; s.groups = {}; s.group = None; s.R = np.random.default_rng(12)
    def mat(s, n):
        if n not in s.mats:
            c, r, m_, g = s.LOOK[n]; m = s.mats[n] = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m_; b.inputs["Emission Strength"].default_value = g
        return s.mats[n]
    def solid(s, P, F, m, smooth=True, bevel=0):
        X = np.array(P, float); X = X - X.mean(0); T_ = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); e = {}
        for f in F:
            for i, j in zip(f, (*f[1:], f[0])): e[min(i, j), max(i, j)] = e.get((min(i, j), max(i, j)), 0) + 1
        if all(n == 2 for n in e.values()) and np.einsum("ij,ij->i", X[T_[:, 0]], np.cross(X[T_[:, 1]], X[T_[:, 2]])).sum() < 0: F = [tuple(f)[::-1] for f in F]          # CS2 draws only the front of a face: closed pieces must look outwards
        q = bpy.data.meshes.new(m); q.from_pydata([tuple(map(float, p)) for p in P], [], F); q.polygons.foreach_set("use_smooth", [smooth] * len(F)); q.update(); o = bpy.data.objects.new(m, q); q.materials.append(s.mat(m)); bpy.context.scene.collection.objects.link(o); s.obs.append(o); s.groups.setdefault(s.group or "part", []).append(o)
        q.set_sharp_from_angle(angle=.6) if smooth else None
        if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
        return o
    def frame(s, axis): a = unit(axis); u = np.cross(a, (0, 1, 0) if abs(a[1]) < .9 else (0, 0, 1)); u /= np.linalg.norm(u); return a, u, np.cross(a, u)
    def turned(s, at, axis, outline, m="gold", n=72, smooth=True, bevel=0):
        n = min(n, 2 * round(5 + 2.1 * math.sqrt(max(r for r, _ in outline))))        # small rings need few sides: r 5 = 20, r 20 = 28, r 64 = 44
        a, u, v = s.frame(axis); k = len(outline); at = np.array(at, float); return s.solid([at + (u * math.cos(b) + v * math.sin(b)) * r + a * w for b in np.arange(n) * 2 * PI / n for r, w in outline], [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)], m, smooth, bevel)
    def ring(s, at, axis, r, thick, m="gold", n=48, k=10): k = min(k, 6); return s.turned(at, axis, [(r + thick * math.cos(q), thick * math.sin(q)) for q in np.arange(k) * 2 * PI / k], m, n)
    def collar(s, at, axis, r, high=11, runes=12):
        s.begin("collar"); s.turned(at, axis, [(r - 5, -high), (r, -high - 2), (r + 3, -high + 1), (r + 1.4, -high + 4), (r + 1.4, high - 4), (r + 3, high - 1), (r, high + 2), (r - 5, high)]); a, u, v = s.frame(axis); [s.ring(np.array(at) + a * w, axis, r + 1.6, 2.2) for w in (-high, high)]
        for i in range(runes): b = 2 * PI * i / runes; w = u * math.cos(b) + v * math.sin(b); s.stud(np.array(at) + w * (r + 1.2), w, a, high * .42)
        s.group = None
    def band(s, c, at, axis, r, high=11, runes=12, k=1., gap=2.2, m="gold"):
        """a collar forged to the real shape of the clay: it goes around the part at `at` (r = about how thick it is there), without cutting it and without air. Gives f(out) = the point on the band in this direction"""
        a, u, v = s.frame(axis); n = 64; B = np.arange(n) * 2 * PI / n; at = np.array(at, float); G = np.arange(0, r * 1.45, c.cell * .5)
        def cut(mid):
            D = u * np.cos(B)[:, None] + v * np.sin(B)[:, None]; X = mid + D[:, None, None] * G[None, :, None, None] + a * np.linspace(-high - 2, high + 2, 5)[None, None, :, None]; X[..., 1] = np.abs(X[..., 1]) if c.mirror else X[..., 1]; i = tuple(np.clip(np.rint((X - c.lo) / c.cell).astype(int), 0, np.array(c.F.shape) - 1)[..., q] for q in range(3)); air = (c.F[i] > 0) & (np.cumsum(c.F[i] <= 0, 1) > 0); e = np.where(air.any(1), air.argmax(1), len(G) - 1); return G[e].max(1), G[e].min(1)
        def hull(mid):
            q, _ = cut(mid); w = lambda x, f: f([np.roll(x, i) for i in range(-2, 3)], axis=0); q = w(w(q, np.min), np.max); P = sorted(zip(q * np.cos(B), q * np.sin(B))); H_ = []          # thorns do not count
            for S in (P, P[::-1]):
                K = []
                for p in S:
                    while len(K) > 1 and (K[-1][0] - K[-2][0]) * (p[1] - K[-2][1]) - (K[-1][1] - K[-2][1]) * (p[0] - K[-2][0]) <= 0: K.pop()
                    K.append(p)
                H_ += K[:-1]
            return np.array(H_)
        for _ in range(3): h = hull(at); x = h.min(0) / 2 + h.max(0) / 2; at = at + u * x[0] + v * x[1]
        h = hull(at); h1 = np.roll(h, -1, 0); ok = np.linalg.norm(h1 - h, axis=1) > 1e-3; h, h1 = h[ok], h1[ok]; n_ = np.stack([(h1 - h)[:, 1], -(h1 - h)[:, 0]], 1); n_ /= np.linalg.norm(n_, axis=1)[:, None]; far = (n_ * h).sum(1); R_ = lambda b: float((far / np.maximum(n_ @ (math.cos(b), math.sin(b)), 1e-6)).min()) + gap; R = np.array([R_(b) for b in B]); R = np.maximum(R, (np.roll(R, 1) + np.roll(R, -1)) / 2); deep = float(np.clip((R - cut(at)[1]).max() + 1.5, 4, r * .6)); f = lambda b: float(np.interp(b % (2 * PI), np.r_[B, 2 * PI], np.r_[R, R[0]])); print(f"band: around {at.round(1).tolist()}, radius {R.min():.1f} to {R.max():.1f} (asked {r}), {deep:.1f} deep")
        def loop(outline): j = len(outline); N = 40 if r < 12 else 64; s.solid([at + (u * math.cos(b) + v * math.sin(b)) * (f(b) + x) + a * w for b in np.arange(N) * 2 * PI / N for x, w in outline], [(i * j + q, i * j + (q + 1) % j, ((i + 1) % N) * j + (q + 1) % j, ((i + 1) % N) * j + q) for i in range(N) for q in range(j)], m)
        s.begin("collar"); loop([(-deep, -high), (0, -high - 2 * k), (3 * k, -high + k), (1.4 * k, -high + 4 * k), (1.4 * k, high - 4 * k), (3 * k, high - k), (0, high + 2 * k), (-deep, high)]); [loop([(1.6 * k + 2.2 * k * math.cos(q), w + 2.2 * k * math.sin(q)) for q in np.arange(6) * PI / 3]) for w in (-high, high)]; go = lambda b: u * math.cos(b) + v * math.sin(b)
        for i in range(runes): b = 2 * PI * (i + .5) / runes; t = go(b + .05) * f(b + .05) - go(b - .05) * f(b - .05); s.stud(at + go(b) * (f(b) + 1.2 * k), np.cross(t, a), a, high * .42)
        s.group = None; return lambda out, more=0.: at + go(math.atan2(np.dot(out, v), np.dot(out, u))) * (f(math.atan2(np.dot(out, v), np.dot(out, u))) + 1.4 * k + more)
    def stud(s, p, out, up, r, m="rune"): out, up = unit(out), unit(up); t = np.cross(up, out); s.solid([p + up * x * r + t * y * r * .65 + out * z * r for x, y, z in ((-1, 0, -.1), (0, -1, -.1), (1, 0, -.1), (0, 1, -.1), (0, 0, .55))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], m, False)
    def link(s, p, d, side, r):
        """one link: straight sides, round ends. Its middle line is 3.3 r long and 2 r wide, the wire .33 r thick"""
        d = unit(d); side = np.array(side, float); side -= d * (side @ d); side = unit(side); o = np.cross(d, side); P, m, path = [], 5, []
        for e in (1, -1): path += [(e * (.85 + .8 * math.sin(q)), e * .8 * math.cos(q), (e * math.sin(q), e * math.cos(q))) for q in np.linspace(0, PI, 5)]
        n = len(path)
        for x, y, (nx, ny) in path: c = np.array(p) + (d * x + side * y) * r; t = d * nx + side * ny; P += [c + (t * math.cos(2 * PI * j / m) + o * math.sin(2 * PI * j / m)) * r * .3 for j in range(m)]
        s.solid(P, [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)], "gold")
    def hoop(s, p, out, to, r):
        """half ring that holds a chain. Gives its middle and the side for the first link"""
        out = unit(out); n = np.cross(out, to); n = np.cross(out, (0, 0, 1) if abs(out[2]) < .9 else (1, 0, 0)) if np.linalg.norm(n) < .15 else n; n = unit(n); c = np.array(p, float) + out * r * .55; s.ring(c, n, r, r * .33, n=20, k=7); return c, n
    def chain(s, p, end, r=5, out=None, sag=.05, end_out=(0, 0, 1)):
        """from the hoop at p (looks along out) to a hoop at end. Links always have the right distance, their size gives way a little. end is remembered: the map builds a post there"""
        p, end = np.array(p, float), np.array(end, float); out = unit(end - p if out is None else out); s.begin("chain"); A, n0 = s.hoop(p, out, end - p, r); B, n1 = s.hoop(end, end_out, p - end, r); s.ends.append([*map(float, end), r]); u = unit(B - A); L0 = np.linalg.norm(B - A); T = np.linspace(0, 1, 200); C = A + (B - A) * T[:, None]; C[:, 2] -= sag * L0 * 4 * T * (1 - T)
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; free = w[-1] - 2 * .98 * r; n = max(1, round((free - 1.05 * r) / (2.62 * r)) + 1); step_ = 2.62 * r if n == 1 else (free - 2 * 1.35 * r) / (n - 1); k = step_ / (2.62 * r) if n > 1 else 1; at = lambda x: np.array([np.interp(x, w, C[:, i]) for i in range(3)]); side = n0
        for i in range(n): x = (.98 + 1.35) * r + i * step_ if n > 1 else w[-1] / 2; d = unit(at(x + r) - at(x - r)); side = side - d * (side @ d); side = unit(side); s.link(at(x), d, side, r * k); side = np.cross(d, side)
        s.group = None
    def begin(s, what): s.group = f"{what} {len(s.groups)}"; s.groups[s.group] = []
    def tooth(s, at, d, long, r, back=(-1, 0, 0), m="tooth"):
        at, d, back = np.array(at, float), unit(d), unit(back); x = np.cross(d, back); x /= np.linalg.norm(x); u = np.cross(x, d); P, n = [], 9
        for i in range(8): t = i / 7; q = r * (1 - t) ** .75 + .06; c = at + d * long * (t - .18) + back * long * .22 * t * t; P += [c + q * (x * math.cos(2 * PI * j / n) * .8 + u * math.sin(2 * PI * j / n)) for j in range(n)]
        s.solid(P, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(7) for j in range(n)] + [tuple(range(7 * n, 8 * n))], m)
    def ball(s, at, r, m="eye", n=24): r = np.array(r if np.ndim(r) else (r,) * 3, float); k = n // 2; P = [np.array(at) + r * (math.sin(PI * i / k) * math.cos(2 * PI * j / n), math.sin(PI * i / k) * math.sin(2 * PI * j / n), math.cos(PI * i / k)) for i in range(k + 1) for j in range(n)]; return s.solid(P, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(k) for j in range(n)], m)
    def eye(s, at, r, look, m="eye", slit=.17):
        """glowing ball with a slit, it looks along look"""
        s.ball(at, r, m); d = unit(look); x = np.cross((0, 0, 1), d); x /= np.linalg.norm(x); z = np.cross(d, x); P = []; n = 20
        for i in range(n + 1):
            for j in (-1, 0, 1): a = (i / n - .5) * 1.5; w = slit * r * math.cos(a / 1.5 * PI) * j; q = z * math.sin(a) * r + x * w; P.append(np.array(at) + q + d * (math.sqrt(max(0, r * r - q @ q)) + r * .015))
        s.solid(P, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n) for j in (0, 1)], "pupil")
def bar(H, a, b, r, m="gold"): a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); H.turned(a, d, [(.01, 0), (r, 0), (r, L), (.01, L)], m, 20)
Hard.bar = bar
# ---------------------------------------------------------------- clay + skins -> mesh
def build(name, cell=None):
    M = MONSTERS[name]; H = Hard(); c = Clay(M["lo"], M["hi"], cell or M["cell"], M.get("mirror", True)); skins = M["make"](c, H); V, F = c.mesh(); print("clay", c.F.shape, len(V), "points", f"{time.time() - T0:.0f} s", flush=True)
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True)
    def normals(): n = np.empty(len(V) * 3, f4); me.vertex_normals.foreach_get("vector", n); return n.reshape(-1, 3)
    N = normals(); Y = V + N * cell_out(c); Y[:, 1] = np.abs(Y[:, 1]) if c.mirror else Y[:, 1]; i = tuple(np.clip(np.rint((Y - c.lo) / c.cell).astype(int), 0, np.array(c.F.shape) - 1).T)
    if np.median(c.F[i]) < 0: me.flip_normals(); N = normals()
    K, t, way, off, axis = c.look(V); c.F = c.O = None; D = np.zeros(len(V), f4); C = np.zeros((len(V), 3), f4); R = np.zeros(len(V), f4); G = np.zeros(len(V), f4); assert set(c.kinds) <= set(skins), set(c.kinds) - set(skins)
    for j, k in enumerate(c.kinds):
        m = np.nonzero(K[:, j] > .004)[0]
        if not len(m): continue
        h, co, ro, gl = skins[k](Q(V[m], N[m], t[m], way[m], off[m], axis[m])); w = K[m, j]; D[m] += w * h; C[m] += w[:, None] * co; R[m] += w * ro; G[m] += w * gl
    me.vertices.foreach_set("co", (V + N * D[:, None]).astype(f4).ravel()); a = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[np.clip(C, 0, 1), np.ones(len(V))].astype(f4).ravel()); a = me.color_attributes.new("what", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[R, G, G, np.ones(len(V))].astype(f4).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update()
    o = skinned(name, me); check(name, H, V + N * D[:, None], F); print("skin", f"{time.time() - T0:.0f} s", flush=True); return dict(o=o, V=V, N=N, D=D, K=K, G=G, H=H, M=M, quads=len(F), cell=c.cell)
def skinned(name, me):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new("skin_high"); m.use_nodes = True; n = m.node_tree; b = next(q for q in n.nodes if q.type == "BSDF_PRINCIPLED"); x, y, z = n.nodes.new("ShaderNodeVertexColor"), n.nodes.new("ShaderNodeVertexColor"), n.nodes.new("ShaderNodeSeparateColor"); x.layer_name, y.layer_name = "tone", "what"
    k = n.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 3; [n.links.new(*q) for q in ((x.outputs[0], b.inputs["Base Color"]), (y.outputs[0], z.inputs[0]), (z.outputs[0], b.inputs["Roughness"]), (x.outputs[0], b.inputs["Emission Color"]), (z.outputs[1], k.inputs[0]), (k.outputs[0], b.inputs["Emission Strength"]))]; me.materials.append(m); return o
def check(name, H, V, F):
    """do chains and collars go through the monster or through each other? The first hoop of a chain is not looked at, it sits in its collar"""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    small = V[::3]; kd = KDTree(len(small)); [kd.insert(p, i) for i, p in enumerate(small.tolist())]; kd.balance(); T = {}
    for g, obs in H.groups.items():
        if g.startswith(("chain", "collar")):
            P, Q_ = [], []
            for o in obs[g.startswith("chain"):]: k = len(P); P += [tuple(v.co) for v in o.data.vertices]; Q_ += [tuple(k + i for i in f.vertices) for f in o.data.polygons]
            T[g] = BVHTree.FromPolygons(P, Q_)
            if g.startswith("chain"):        # the links between the two hoops against the skin
                near = [kd.find(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))[2] for o in obs[2:]]; r = max((Vector(obs[2].data.vertices[0].co) - Vector(v.co)).length for v in obs[2].data.vertices) / 4; bad = sum(d < r * .8 for d in near[1:]); print(f"PROBLEM {name}: {g} has {bad} of {len(near)} links in the skin") if bad else None
    K = list(T)
    for i, a in enumerate(K):
        for b in K[i + 1:]:
            n = len(T[a].overlap(T[b])); 
            if n: print(f"PROBLEM {name}: {a} cuts {b} ({n})")
def cell_out(c): return c.cell * 1.5
def picture(path, M, size=(960, 760)):
    S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = size; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; gpu(); w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.03, .04, .08, 1); b.inputs[1].default_value = .9
    P = np.array([o.matrix_world @ Vector(q) for o in S.objects if o.type == "MESH" for q in o.bound_box]); lo, hi = (np.array(M["see"][:3]), np.array(M["see"][3:])) if "see" in M else (P.min(0), P.max(0)); mid = (lo + hi) / 2; r = float(np.linalg.norm(hi - lo)) / 2
    def area(way, e, s, c): l = bpy.data.lights.new("a", "AREA"); l.energy = e * r * r * 45; l.size = s * r; l.color = c; q = bpy.data.objects.new("a", l); q.location = mid + unit(way) * r * 2.6; q.rotation_euler = (-Vector(way)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(q)
    area((1, -.8, 1.1), 1, .7, (1, .88, .72)); area((-.9, 1, .9), 1.5, .8, (.5, .66, 1)); area((.8, .8, -.6), .12, 1, (1, .55, .35)); area((-.1, -1.3, .1), .15, 1.2, (.6, .7, 1))
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(c); S.camera = c; c.data.lens = 60; c.data.clip_end = 90000; w = unit(M.get("way", (1, -.55, .12))); c.location = mid + w * r * M.get("far", 3.1); c.rotation_euler = (-Vector(w)).to_track_quat("-Z", "Y").to_euler(); S.render.filepath = path; bpy.ops.render.render(write_still=True)
def gpu():
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; bpy.context.scene.cycles.device = "GPU"
if __name__ == "__main__":
    sys.modules["forge"] = sys.modules["__main__"]; A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); [importlib.import_module(f[:-3]) for f in sorted(os.listdir(HERE)) if f.startswith("m_") and f.endswith(".py")]
    B = build(A[0], float(A[2]) if len(A) > 2 else None); __import__('bake').bake(A[0], B, A[3], *map(int, A[4].split('x'))) if len(A) > 3 else None; picture(A[1], B["M"]); print("done", A[0], f"{time.time() - T0:.0f} s")

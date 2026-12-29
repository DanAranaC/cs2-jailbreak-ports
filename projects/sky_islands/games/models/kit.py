"""Modelling kit for Blender (runs INSIDE Blender, see build_models.sh). 1 Blender unit = 1 CS2 unit. +x = front of the model, z = up, the origin is where it stands or turns.
A model is a function that gets a Kit and adds parts:
    @model("bench", solid=True)
    def bench(k): k.box((0, 0, 16), (20, 60, 4), "marble", bevel=1); k.hull_box((0, 0, 9), (20, 60, 18))
Materials: "marble", "gold", "glass", or a color of colors.py: "red" (painted), "glow:warm" (shines by itself)."""
import itertools, math, os, random, sys
import bmesh, bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colors import GRID, SWATCHES
MODELS = {}
TILE = dict(marble=96, gold=64)      # textured materials: so many units per picture
TEXTURED = ("marble", "gold")

def model(name, group="shared", budget=2500, sharp=38, note=""):
    def add(f):
        assert name not in MODELS, name + " is there twice"
        MODELS[name] = dict(make=f, group=group, budget=budget, sharp=sharp, note=note); return f
    return add

def rot(x=0, y=0, z=0): return Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")
def circle(r, n, a0=0): return [(r * math.cos(math.radians(a0) + 2 * math.pi * i / n), r * math.sin(math.radians(a0) + 2 * math.pi * i / n)) for i in range(n)]
def star(r, r2, points=5, a0=90): return [((r if i % 2 == 0 else r2) * math.cos(math.radians(a0) + math.pi * i / points), (r if i % 2 == 0 else r2) * math.sin(math.radians(a0) + math.pi * i / points)) for i in range(2 * points)]
def gear(r, teeth, deep, share=.5):
    out = []
    for i in range(teeth):
        for a, q in ((0, r - deep), (.12, r), (share, r), (share + .12, r - deep)): t = 2 * math.pi * (i + a) / teeth; out.append((q * math.cos(t), q * math.sin(t)))
    return out
def curve(points, n):
    """n + 1 points on a smooth line through all points"""
    P = [Vector(p) for p in points]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []; m = len(P) - 3
    for i in range(n + 1):
        t = i / n * m; k = min(int(t), m - 1); t -= k; a, b, c, d = P[k:k + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out
def arc(r, a0, a1, n, c=(0, 0)): return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

class Part:
    """one closed body with one material. move, turn, size give the part back, so they can be written in a row"""
    def __init__(self, bm, mat): self.bm = bm; self.mat = mat; self.m = Matrix()
    def move(self, x=0, y=0, z=0): self.m = Matrix.Translation((x, y, z)) @ self.m; return self
    def turn(self, x=0, y=0, z=0): self.m = rot(x, y, z) @ self.m; return self
    def size(self, x, y=None, z=None): self.m = Matrix.Diagonal((x, y or x, z or x, 1)) @ self.m; return self
    def copy(self): p = Part(self.bm.copy(), self.mat); p.m = self.m.copy(); return p

class Kit:
    def __init__(self, name, seed=1): self.name = name; self.parts = []; self.hulls = []; self.R = random.Random(seed); self.base = Matrix()
    # ---- adding
    def add(self, bm, mat, at=(0, 0, 0), turn=(0, 0, 0)):
        p = Part(bm, mat); p.turn(*turn).move(*at); self.parts.append(p); return p
    def again(self, parts, *places):
        """copies of parts at more places: (x, y, z, turn around z)"""
        out = []
        for x, y, z, a in places:
            for p in parts: q = p.copy(); q.turn(z=a).move(x, y, z); self.parts.append(q); out.append(q)
        return out
    def mirror(self, parts, axis="y"):
        out = []
        for p in parts: q = p.copy(); q.m = Matrix.Diagonal([-1 if a == axis else 1 for a in "xyz"] + [1]) @ q.m; self.parts.append(q); out.append(q)
        return out
    def group(self, make):
        """the parts that make() adds"""
        n = len(self.parts); make(); return self.parts[n:]
    # ---- shapes
    def box(self, at, size, mat, bevel=0, seg=2, turn=(0, 0, 0)):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = [c * s for c, s in zip(v.co, size)]
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .49), segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
        return self.add(bm, mat, at, turn)
    def lathe(self, rows, mat, n=16, at=(0, 0, 0), turn=(0, 0, 0), squash=1, a0=0):
        """turned body. rows = [(radius, height), ...] from the bottom up. radius 0 only at the ends"""
        bm = bmesh.new(); rings = []
        for r, z in rows:
            if r < 1e-4: rings.append([bm.verts.new((0, 0, z))])
            else: rings.append([bm.verts.new((x, y * squash, z)) for x, y in circle(r, n, a0)])
        for p, q in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n; f = [p[i % len(p)], p[j % len(p)], q[j % len(q)], q[i % len(q)]]; f = [v for k, v in enumerate(f) if v not in f[:k]]
                if len(f) > 2: bm.faces.new(f)
        if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
        if len(rings[-1]) > 1: bm.faces.new(rings[-1])
        return self.add(bm, mat, at, turn)
    def cyl(self, at, r, h, mat, n=16, bevel=0, turn=(0, 0, 0), r2=None, a0=0):
        """stands on at, h up"""
        r2 = r if r2 is None else r2; b = min(bevel, h * .49, r * .9)
        return self.lathe([(r - b, 0), (r, b), (r2, h - b), (r2 - b, h)] if b else [(r, 0), (r2, h)], mat, n, at, turn, a0=a0)
    def ball(self, at, r, mat, n=16, rows=8, turn=(0, 0, 0), size=(1, 1, 1)):
        p = self.lathe([(r * math.sin(math.pi * i / rows) if 0 < i < rows else 0, -r * math.cos(math.pi * i / rows)) for i in range(rows + 1)], mat, n); p.size(*size).turn(*turn).move(*at); return p
    def ring(self, at, R, r, mat, n=24, m=8, turn=(0, 0, 0), flat=1):
        """lies flat, its hole looks up"""
        bm = bmesh.new(); V = [[bm.verts.new(((R + r * math.cos(2 * math.pi * j / m)) * math.cos(2 * math.pi * i / n), (R + r * math.cos(2 * math.pi * j / m)) * math.sin(2 * math.pi * i / n), r * flat * math.sin(2 * math.pi * j / m))) for j in range(m)] for i in range(n)]
        for i in range(n):
            for j in range(m): bm.faces.new((V[i][j], V[(i + 1) % n][j], V[(i + 1) % n][(j + 1) % m], V[i][(j + 1) % m]))
        return self.add(bm, mat, at, turn)
    def tube(self, path, r, mat, n=8, closed=False, at=(0, 0, 0), turn=(0, 0, 0)):
        """round tube along points, r = number or one per point. The frame is carried along, so it never twists"""
        P = [Vector(p) for p in path]; k = len(P); rs = r if isinstance(r, (list, tuple)) else [r] * k
        T = [((P[(i + 1) % k] if closed or i + 1 < k else P[i]) - (P[i - 1] if closed or i else P[i])).normalized() for i in range(k)]
        u = T[0].orthogonal().normalized(); U = [u]
        for a, b in zip(T, T[1:]): u = a.rotation_difference(b) @ u; u = (u - b * u.dot(b)).normalized(); U.append(u)
        twist = 0
        if closed: e = T[-1].rotation_difference(T[0]) @ U[-1]; twist = math.atan2(T[0].dot(U[0].cross(e)), U[0].dot(e))
        bm = bmesh.new(); L = []
        for i, (p, t, u, q) in enumerate(zip(P, T, U, rs)): w = t.cross(u); L.append([bm.verts.new(p + q * (math.cos(a) * u + math.sin(a) * w)) for j in range(n) for a in [2 * math.pi * j / n - twist * i / k]])
        for a, b in zip(L, L[1:] + ([L[0]] if closed else [])):
            for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
        if not closed: bm.faces.new(L[0][::-1]); bm.faces.new(L[-1])
        return self.add(bm, mat, at, turn)
    def loft(self, rings, mat, at=(0, 0, 0), turn=(0, 0, 0), closed=False):
        """skin over rings with the same number of points (blades, hulls of boats). A ring with one point is a tip. closed = the last ring joins the first"""
        bm = bmesh.new(); L = [[bm.verts.new(p) for p in r] for r in rings]
        for a, b in zip(L, L[1:] + ([L[0]] if closed else [])):
            n = max(len(a), len(b))
            for j in range(n):
                k = (j + 1) % n; f = [a[0]] if len(a) == 1 else [a[j], a[k]]; f += [b[0]] if len(b) == 1 else [b[k], b[j]]; bm.faces.new(f)
        for r in (L[0], L[-1]):
            if len(r) > 2 and not closed: bm.faces.new(r)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return self.add(bm, mat, at, turn)
    def cuff(self, at, way, r, hole, long, mat, n=16):
        """a hollow ring like the end of a sleeve, `way` = where it opens to. Its rim stands free, no surface lies in another one"""
        d = Vector(way).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); at = Vector(at)
        return self.loft([[at + (u * math.cos(a) + w * math.sin(a)) * q + d * z for q, z in ((r * .97, -long / 2), (r, 0), (r * 1.04, long / 2 - .3), (r, long / 2), (hole, long / 2), (hole, -long / 2))] for a in [2 * math.pi * i / n for i in range(n)]], mat, closed=True)
    def scroll(self, at, size, mat="gold", turn=(0, 0, 0), turns=1.6, r=.09, side=1, n=22):
        """a curl like on old picture frames, in the x - z plane, it starts at `at` going up. side -1 = curls the other way"""
        P = []; 
        for i in range(n + 1): t = i / n; a = math.pi - 2 * math.pi * turns * t; q = size * .5 * (1 - .8 * t); P.append((side * (size * .5 + q * math.cos(a)), 0, size * .55 * min(1, t * 6) + q * math.sin(a)))
        self.tube([(0, 0, 0)] + P[2:], [size * r * (1.25 - .75 * i / n) for i in range(n)], mat, 6, at=at, turn=turn); e = rot(*turn) @ Vector(P[-1]); return self.ball(tuple(Vector(at) + e), size * r * 1.5, mat, 8, 5)
    def crystal(self, at, r, h, mat, turn=(0, 0, 0), n=6):
        """a six sided crystal, its tip is cut a little to one side"""
        a = self.R.uniform(0, 60); ring = lambda q, z, dx=0: [(x + dx, y, z) for x, y in circle(q, n, a)]
        return self.loft([ring(r * .8, 0), ring(r, h * .3), ring(r * .92, h * .74), ring(r * .3, h * .95, r * .16), [(r * .2, 0, h)]], mat, at, turn)
    def fluted(self, at, r, h, mat="marble", grooves=14, deep=.1, top=.86):
        """shaft of a column with grooves"""
        ring = lambda q, z: [(x, y, z) for i in range(grooves) for a in range(4) for x, y in [(q * (1 - deep * (0, .75, 1, .75)[a]) * math.cos(2 * math.pi * (i + a / 4) / grooves), q * (1 - deep * (0, .75, 1, .75)[a]) * math.sin(2 * math.pi * (i + a / 4) / grooves))]]
        return self.loft([ring(r, 0), ring(r * (1 + top) / 2 * 1.02, h * .5), ring(r * top, h)], mat, at)
    def plate(self, outline, h, mat, bevel=0, at=(0, 0, 0), turn=(0, 0, 0), seg=1):
        """a flat outline (x, y) counterclockwise, h thick, its lower side at 0. It may have dents (star, gear)"""
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in outline]); f.normal_update()
        if f.normal.z > 0: f.normal_flip()
        top = bmesh.ops.extrude_face_region(bm, geom=[f], use_keep_orig=True); bmesh.ops.translate(bm, verts=[v for v in top["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, h)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6], offset=bevel, segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
        return self.add(bm, mat, at, turn)
    def pillow(self, at, size, mat, turn=(0, 0, 0), n=20, rows=8, square=.45):
        """soft body: a ball that is nearly a box. square 1 = ball, .2 = nearly a box"""
        s = lambda v, e: math.copysign(abs(v) ** e, v); p = self.lathe([(1 if 0 < i < rows else 0, i) for i in range(rows + 1)], mat, n)
        for v in p.bm.verts:
            i = round(v.co.z); t = math.pi * i / rows - math.pi / 2; a = math.atan2(v.co.y, v.co.x); c = s(math.cos(t), .7) if 0 < i < rows else 0; v.co = (c * s(math.cos(a), square) * size[0] / 2, c * s(math.sin(a), square) * size[1] / 2, s(math.sin(t), .9) * size[2] / 2)
        p.turn(*turn).move(*at); return p
    def feather(self, at, long, wide, mat="cream", tip=None, shaft="gold", turn=(0, 0, 0), bend=.1, sweep=.12, thick=None, fine=1, side=1):
        """one feather along +z, seen from +x, it curls back (bend) and to side (sweep). tip = color of the dipped end. 0 = plain, hidden parts of a wing (about 40 triangles), 1 = shaft and two splits (130), 2 = for a close look: more splits, down at the quill (330)"""
        thick = thick or wide * .13; out = []
        line = lambda t: Vector((-bend * long * t * t, side * sweep * long * (t * t - .25 * t), long * t))
        vane = lambda t: min(1, .42 + 1.9 * (t - .13)) * math.sqrt(max(0, 1 - max(0, (t - .5) / .5) ** 2.1))
        T = {0: [.12, .4, .72], 1: [.13, .3, .5, .66], 2: [.13, .22, .34, .46, .58, .7]}[fine]; splits = {0: {}, 1: {.42: 1, .62: -1}, 2: {.28: -1, .4: 1, .53: -1, .64: 1, .74: -1}}[fine]; cut = .8 if tip else None
        T = sorted(T + ([.8, .88, .94, .98] if fine == 2 else [.8, .9, .97]) + [q for z in splits for q in (z, z + .012)]) if fine else T + ([.8] if tip else []) + [.88]
        def ring(t):
            c = line(t); w = wide / 2 * vane(t); h = thick * (1 - .65 * t); E = []
            for s in (-1, 1):
                v = w * (1.18 if s == side else .82)
                for z, q in splits.items():
                    if q == s and abs(t - z - .012) < 1e-6: v *= .5                 # a split: the edge jumps in here and grows again until the next ring
                E.append(c + Vector((-v * .22, s * v, v * .55)))                     # the barbs point to the tip, the edges hang back a little
            return [E[0], c + Vector((h * .5, 0, 0)), E[1], c - Vector((h * .5, 0, 0))]
        def body(ts, m, end): out.append(self.loft([ring(t) for t in ts] + ([[line(1.02)]] if end else []), m, at, turn))
        if tip: body([t for t in T if t <= cut], mat, False); body([t for t in T if t >= cut], tip, True)
        else: body(T, mat, True)
        if fine:
            q = (0, .12, .35, .6, .85, .98) if fine == 2 else (0, .3, .65, .95); out.append(self.tube([line(t) + Vector((thick * (.66 - .36 * t) if t > .1 else 0, 0, 0)) for t in q], [thick * (.42 - .34 * t) for t in q], shaft, 5 if fine == 2 else 3, at=at, turn=turn))
        if fine == 2:
            for i in range(8):
                s = 1 if i % 2 else -1; c = line(.09 + .012 * i); g = wide * (.34 + .1 * (i % 3)); d = Vector((.25 * ((i % 3) - 1), s, .5 - .16 * (i % 4))).normalized(); n = d.cross(Vector((1, 0, 0))).normalized() * g * .17; m = c + d * g * .5 + Vector((0, 0, g * .06))
                out.append(self.loft([[c], [m + n, m + Vector((g * .1, 0, 0)), m - n, m - Vector((g * .1, 0, 0))], [c + d * g + Vector((0, 0, g * .3))]], "cloud", at, turn))
        return out
    def wing(self, at, size, mat="cream", side=1, turn=(0, 0, 0), count=8, tip="gold", shaft="gold", spread=1.0, fine=1, down="cloud"):
        """an open wing in the y - z plane, seen from +x, shoulder at `at`. side 1 = to +y. The arm goes up and out, long feathers fan from its end, two short rows cover their roots"""
        arm = curve([(0, 0, 0), (0, .16 * size, .2 * size), (0, .36 * size, .3 * size)], 8)
        def make():
            for row, (n, long, front, f) in enumerate(((count, 1, 0, fine), (max(3, count - 2), .56, .0637, 0), (max(3, count - 3), .32, .1213, 0))):
                for i in range(n):
                    t = i / (n - 1); r = arm[round(8 * t)]; angle = 128 - 112 * t ** .85 * spread; l = size * long * (.5 + .5 * t ** .8)
                    self.feather((0, 0, 0), l, l * (.2 + .1 * (1 - t)) + size * .035, mat if row < 2 else down, tip if row == 0 else None, shaft, bend=.07, sweep=.1, thick=size * .022, fine=f, side=-1); k = 1 + (tip is not None) + (f > 0) if row == 0 else 1
                    for p in self.parts[-k:]: p.turn(-angle, 0, 0).move(size * (front + .047 * i / (n - 1)), r.y, r.z)
            self.tube([p + Vector((size * .1, 0, 0)) for p in arm[::2]], [size * v for v in (.03, .062, .064, .05, .02)], down, 8); self.ball((size * .1, 0, 0), size * .05, down, 8, 5)
        P = self.group(make)
        for p in P:
            if side < 0: p.m = Matrix.Diagonal((1, -1, 1, 1)) @ p.m
            p.turn(*turn).move(*at)
        return P
    def cloud(self, at, balls, mat="cloud", detail=.16, tris=700, turn=(0, 0, 0)):
        """soft cloud from balls [(x, y, z, r)], melted into ONE closed skin (no hidden faces inside)"""
        bm = bmesh.new()
        for x, y, z, r in balls: bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=Matrix.Translation((x, y, z)))
        o = _object("cloud", bm); m = o.modifiers.new("melt", "REMESH"); m.mode = "VOXEL"; m.voxel_size = max(b[3] for b in balls) * detail; m = o.modifiers.new("soft", "SMOOTH"); m.factor = .5; m.iterations = 6
        n = sum(len(p.vertices) - 2 for p in _evaluated(o).polygons); m = o.modifiers.new("less", "DECIMATE"); m.ratio = min(1, tris / n)
        out = bmesh.new(); out.from_mesh(_evaluated(o)); bpy.data.objects.remove(o); return self.add(out, mat, at, turn)
    # ---- collision: simple convex bodies, several are fine
    def hull(self, points): self.hulls.append([Vector(p) for p in points])
    def hull_box(self, at, size, turn=(0, 0, 0)): m = Matrix.Translation(at) @ rot(*turn); self.hull([m @ Vector((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
    def hull_cyl(self, at, r, h, n=8, r2=None): self.hull([(at[0] + x * q, at[1] + y * q, at[2] + z) for q, z in ((r, 0), (r if r2 is None else r2, h)) for x, y in circle(1 / math.cos(math.pi / n) ** .5, n, 180 / n)])

# ---------------------------------------------------------------- from parts to one mesh
def _object(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def _evaluated(o): bpy.context.view_layer.update(); return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def slot(mat):
    """(material, swatch or None)"""
    if mat in TEXTURED or mat == "glass": return mat, None
    kind, c = mat.split(":") if ":" in mat else ("paint", mat); assert c in SWATCHES, f"unknown color {c}"; return kind, SWATCHES[c][0]
def _cut(a, b):
    """area of the common piece of two triangles in 2D (Sutherland Hodgman) and its middle"""
    turn = lambda t: t if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0 else t[::-1]
    P, b = turn(a), turn(b)
    for i in range(3):
        (x0, y0), (x1, y1) = b[i], b[(i + 1) % 3]; side = lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0); out = []
        for p, q in zip(P, P[1:] + P[:1]):
            u, v = side(p), side(q)
            if u >= 0: out.append(p)
            if u * v < 0: t = u / (u - v); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = out
        if len(P) < 3: return 0, None
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1]))) / 2, (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
def flicker(parts, near=.05, least=.04):
    """two parts with a surface at the same place that looks the same way: the game can not decide which one to draw (z-fighting). Only places that can be seen count. parts = [(number, material, bmesh)]"""
    T = []; pts = []; polys = []
    for i, mat, bm in parts:
        for t in bm.calc_loop_triangles():
            q = [l.vert.co.copy() for l in t]; n = (q[1] - q[0]).cross(q[2] - q[0])
            if n.length > 1e-5: T.append((i, mat, q, n.normalized())); polys.append((len(pts), len(pts) + 1, len(pts) + 2)); pts += q
    tree = BVHTree.FromPolygons(pts, polys); cells = {}; found = {}
    for k, (i, mat, q, n) in enumerate(T):
        lo, hi = [[int(f(p[a] for p in q) // 4) for a in range(3)] for f in (min, max)]
        for c in itertools.product(*[range(lo[a], hi[a] + 1) for a in range(3)]): cells.setdefault(c, []).append(k)
    seen = set()
    for ks in cells.values():
        for x, a in enumerate(ks):
            i, m1, q, n = T[a]
            for b in ks[x + 1:]:
                j, m2, r, o = T[b]
                if i == j or n.dot(o) < .9995 or max(abs((p - q[0]).dot(n)) for p in r) > near or (a, b) in seen: continue
                seen.add((a, b)); u = n.orthogonal().normalized(); w = n.cross(u); flat = lambda t: [((p - q[0]).dot(u), (p - q[0]).dot(w)) for p in t]; area, mid = _cut(flat(q), flat(r))
                if area < least: continue
                at = q[0] + u * mid[0] + w * mid[1]; eye = at + n * (near + .03)
                if any(tree.ray_cast(eye, (n + d * .7).normalized())[0] is None for d in (Vector(), u, -u, w, -w)): g = found.setdefault((i, j), [0, m1, m2, at]); g[0] += area
    return [f"flicker, part {i} ({m1}) and part {j} ({m2}) lie in each other at ({at.x:.1f} {at.y:.1f} {at.z:.1f}), {a:.1f} units2" for (i, j), (a, m1, m2, at) in sorted(found.items(), key=lambda v: -v[1][0])]
def finish(kit, sharp):
    """parts > one object: transforms applied, seams of the picture, sharp edges, weighted normals, triangles. Every part is checked"""
    whole = bmesh.new(); uv = whole.loops.layers.uv.new("UVMap"); names = []; problems = []; live = []
    for i, p in enumerate(kit.parts):
        bm = p.bm; bm.transform(p.m); mat, sw = slot(p.mat); what = f"{kit.name}: part {i} ({p.mat})"
        if p.m.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bmesh.ops.dissolve_degenerate(bm, dist=.002, edges=bm.edges[:])
        if any(len(e.link_faces) != 2 for e in bm.edges): problems.append(what + " is not closed")
        v = bm.calc_volume(signed=True)
        if v < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); v = -v        # inside out: a hole in the game
        if v < 1e-4: problems.append(what + " has no volume")
        bm.normal_update(); names += [mat] if mat not in names else []
        z0, z1 = min(q.co.z for q in bm.verts), max(q.co.z for q in bm.verts); V = {}
        for q in bm.verts: V[q] = whole.verts.new(q.co)
        for f in bm.faces:
            n = whole.faces.new([V[q] for q in f.verts]); n.material_index = names.index(mat); n.smooth = True; a = max(range(3), key=lambda k: abs(f.normal[k])); u, w = [(1, 2), (0, 2), (0, 1)][a]
            for l in n.loops:
                c = l.vert.co
                if sw is not None: l[uv].uv = ((sw % GRID + .5) / GRID, 1 - (sw // GRID + .78 - .56 * (c.z - z0) / max(z1 - z0, .01)) / GRID)          # paint: a soft gradient, darker at the foot of the part
                else: t = TILE.get(mat, 64); l[uv].uv = (c[u] / t + i * .37, c[w] / t + i * .21)        # stone, gold: from the side the face looks to
        live.append((i, p.mat, bm))
    problems += [f"{kit.name}: {q}" for q in flicker(live)]; [q[2].free() for q in live]
    whole.normal_update()
    for e in whole.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(sharp)
    o = _object(kit.name, whole); [o.data.materials.append(bpy.data.materials["m_" + n]) for n in names]
    m = o.modifiers.new("normals", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 60
    done = _evaluated(o); old = o.data; o.modifiers.clear(); o.data = done; bpy.data.meshes.remove(old); done.name = kit.name
    return o, problems
def hull_object(kit):
    """collision as separate closed convex bodies in one object"""
    if not kit.hulls: return None
    bm = bmesh.new()
    for h in kit.hulls:
        one = bmesh.new(); [one.verts.new(p) for p in h]; q = bmesh.ops.convex_hull(one, input=one.verts[:]); inside = {v for k in ("geom_interior", "geom_unused") for v in q[k] if isinstance(v, bmesh.types.BMVert) and v.is_valid}; bmesh.ops.delete(one, geom=list(inside), context="VERTS")
        bmesh.ops.recalc_face_normals(one, faces=one.faces[:]); assert abs(one.calc_volume()) > .5, kit.name + ": flat hull"; me = bpy.data.meshes.new("h"); one.to_mesh(me); one.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bm.loops.layers.uv.new("UVMap"); o = _object(kit.name + "_phys", bm); o.data.materials.append(bpy.data.materials["m_paint"]); return o

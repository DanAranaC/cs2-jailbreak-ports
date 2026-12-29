"""Building parts for the jails (runs in Blender): marble, gold, glass, coins as light meshes with collision from simple hulls. Units of CS2, +x = the side of the door, z 0 = floor of the cell."""
import math, os, sys, json, tempfile
import bpy, bmesh, numpy as np
from mathutils import Vector
PI = math.pi
def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)
def polar(r, a, z=0): return np.array((r * math.cos(a), r * math.sin(a), z))
COLOR = dict(marble=(.80, .77, .73), warm=(.62, .54, .45), dark=(.10, .09, .10), gold=(.86, .50, .13), rune=(.35, .78, 1), egg=(.20, .05, .07), ember=(1, .22, .03), burnt=(.12, .10, .09), bone=(.70, .62, .47), wood=(.13, .055, .022), glass=(.45, .75, .85), water=(.03, .22, .26), red=(.36, .012, .02), straw=(.55, .36, .12), silk=(.75, .74, .78), purple=(.62, .16, 1), moss=(.07, .16, .04), iron=(.09, .09, .10), scale=(.02, .13, .07), chitin=(.05, .018, .03), amber=(1, .55, .12), mask=(.66, .58, .47), arm=(.17, .03, .13), honey=(.95, .55, .16), leaf=(.055, .20, .035), leaf_=(.13, .31, .05), bark=(.085, .055, .03), ivory=(.85, .80, .68), ebony=(.012, .010, .012), purple_=(.12, .03, .2), rune_=(.5, .62, .68), arm_=(.42, .06, .16))
class Part:
    """one model: faces by material, and hulls (lists of points)"""
    def __init__(s, name): s.name = name; s.P = []; s.F = {}; s.hulls = []; s.n = 0
    def add(s, P, F, m): s.P += [tuple(map(float, p)) for p in P]; s.F.setdefault(m, []).extend([tuple(i + s.n for i in f) for f in F]); s.n += len(P)
    def hull(s, P): s.hulls.append([tuple(map(float, p)) for p in P])
    def frame(s, axis): a = unit(axis); u = np.cross((0, 1, 0) if abs(a[1]) < .9 else (0, 0, 1), a); u = unit(u); return a, u, np.cross(a, u)
    def lathe(s, at, rows, m, n=48, axis=(0, 0, 1), a0=0, a1=2 * PI, solid=False, turn=0):
        """rows = (radius, height), outside from the bottom up. A closed outline gives a ring, radius 0 at an end closes it"""
        a, u, v = s.frame(axis); full = a1 - a0 > 2 * PI - 1e-6; k = len(rows); w = n if full else n + 1; P = [np.array(at, float) + (u * math.cos(b) + v * math.sin(b)) * r + a * h for b in (a0 + turn + (a1 - a0) * np.arange(w) / n) for r, h in rows]
        s.add(P, [(i * k + j, ((i + 1) % w) * k + j, ((i + 1) % w) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], m)
        if solid: s.hull(P)
    def ring(s, at, r, wide, high, m, n=64, a0=0, a1=2 * PI, bevel=1.5):
        """flat ring with a small edge: middle radius r. at = middle of its foot"""
        q, w, b = r - wide / 2, r + wide / 2, min(bevel, wide / 3, high / 3); s.lathe(at, [(q, 0), (w, 0), (w, high - b), (w - b, high), (q + b, high), (q, high - b), (q, 0)], m, n, a0=a0, a1=a1)
        if a1 - a0 < 2 * PI - 1e-6:
            for e in (a0, a1): P = [np.array(at) + polar(x, e, z) for x, z in ((q, 0), (w, 0), (w, high), (q, high))]; s.add(P, [(0, 1, 2, 3) if e == a0 else (3, 2, 1, 0)], m)
    def tube(s, path, r, m, k=8, closed=False, solid=False):
        """round bar along points. r = number or one per point"""
        Q = np.array(path, float); n = len(Q); r = np.full(n, r, float) if np.ndim(r) == 0 else np.array(r, float); T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0) if closed else np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); P = []
        for i in range(n): u = u - T[i] * (u @ T[i]); u = unit(u); v = np.cross(T[i], u); P += [Q[i] + (u * math.cos(b) + v * math.sin(b)) * r[i] for b in 2 * PI * np.arange(k) / k]
        F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n if closed else n - 1) for j in range(k)]; s.add(P, F + ([] if closed else [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]), m)
        if solid: s.hull(P)
    def box(s, lo, hi, m, yaw=0, at=(0, 0, 0), bevel=1.2, solid=True):
        """box with cut edges, turned around `at`"""
        lo, hi = np.array(lo, float), np.array(hi, float); b = min(bevel, *(hi - lo) / 3); c, z = math.cos(yaw), math.sin(yaw); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector((lo + hi) / 2 + np.array(v.co) * (hi - lo))
        if b > .05: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES")
        bm.verts.index_update(); t = lambda p: np.array((p[0] * c - p[1] * z + at[0], p[0] * z + p[1] * c + at[1], p[2] + at[2])); s.add([t(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], m); bm.free()
        if solid: s.hull([t((x, y, q)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for q in (lo[2], hi[2])])
    def arch(s, a, b, z0, z1, deep, m, point=.0, thick=12, n=14, fill=None):
        """an arch between the points a and b (x, y), from height z0 up to z1. deep = size to the inside and outside. fill = height up to which the wall above it is closed"""
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; o = np.array((d[1], -d[0])); T = np.linspace(0, PI, n + 1); X = L / 2 * (1 - np.cos(T)); Z = z0 + (z1 - z0) * (np.sin(T) ** (1 - .35 * point)) * (1 - point * .25 * np.abs(np.cos(T)) * np.sin(T)); P = []; F = []
        top = Z + thick if fill is None else np.full(n + 1, fill, float); inner = lambda i, q: (*(a + d * X[i] + o * q), Z[i]); outer = lambda i, q: (*(a + d * (X[i] if fill is not None else L / 2 + (X[i] - L / 2) * (1 + 2 * thick / L))) + o * q, top[i] if fill is not None else (z0 if i in (0, n) else top[i]))
        for i in range(n + 1): P += [inner(i, -deep / 2), inner(i, deep / 2), outer(i, deep / 2), outer(i, -deep / 2)]
        for i in range(n): F += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
        s.add(P, F + [(3, 2, 1, 0), tuple(range(4 * n, 4 * n + 4))], m)
    def make(s):
        q = bpy.data.meshes.new(s.name); F, M_ = [], []
        for i, (m, f) in enumerate(s.F.items()): F += f; M_ += [i] * len(f); q.materials.append(material(m))
        q.from_pydata(s.P, [], F); q.polygons.foreach_set("material_index", M_); q.update(); bm = bmesh.new(); bm.from_mesh(q); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.01); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        clear = {i for i, m in enumerate(s.F) if m in ("glass", "water", "honey")}; seen = set(); thin = []          # CS2 draws one side only: every piece that is not closed gets a back
        for f0 in bm.faces:
            if f0 in seen: continue
            part, todo = [], [f0]; seen.add(f0)
            while todo:
                f = todo.pop(); part.append(f)
                for e in f.edges:
                    for o in e.link_faces:
                        if o not in seen: seen.add(o); todo.append(o)
            if any(len(e.link_faces) != 2 for f in part for e in f.edges): thin += [f for f in part if f.material_index not in clear]
        if thin: back = [f for f in bmesh.ops.duplicate(bm, geom=thin)["geom"] if isinstance(f, bmesh.types.BMFace)]; bmesh.ops.reverse_faces(bm, faces=back); bm.normal_update()
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            n = f.normal; k = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops: p = l.vert.co; l[uv].uv = [((p.y, p.z), (p.x, p.z), (p.x, p.y))[k][i] / 256 for i in (0, 1)]
        bm.to_mesh(q); bm.free(); q.polygons.foreach_set("use_smooth", [True] * len(q.polygons)); q.set_sharp_from_angle(angle=.62); o = bpy.data.objects.new(s.name, q); bpy.context.scene.collection.objects.link(o); s.ob = o; s.tris = sum(len(p.vertices) - 2 for p in q.polygons); return o
MATS = {}
def material(n):
    if n in MATS: return MATS[n]
    m = MATS[n] = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); c = COLOR[n]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = dict(gold=.24, marble=.3, egg=.2).get(n, .5); b.inputs["Metallic"].default_value = float(n == "gold")
    if n in ("glass", "water", "honey"): b.inputs["Alpha"].default_value = dict(glass=.22, water=.7, honey=.35)[n]; b.inputs["Roughness"].default_value = .05
    if n in ("rune", "ember", "purple", "amber"): b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 4
    if n in ("marble", "warm", "burnt"):
        x, r, w = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeValToRGB"), t.nodes.new("ShaderNodeTexCoord"); x.inputs["Scale"].default_value = .012; x.inputs["Detail"].default_value = 9; x.inputs["Distortion"].default_value = 1.6; e = r.color_ramp.elements; e[0].position, e[1].position = .47, .53; e[0].color = e[1].color = (*c, 1); v = r.color_ramp.elements.new(.5); v.color = (*[q * .62 for q in c], 1); t.links.new(w.outputs["Object"], x.inputs["Vector"]); t.links.new(x.outputs["Fac"], r.inputs["Fac"]); t.links.new(r.outputs[0], b.inputs["Base Color"])
    return m
KV3 = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def export(ob, path):
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob; raw = os.path.join(tempfile.mkdtemp(), "o.obj"); bpy.ops.wm.obj_export(filepath=raw, export_selected_objects=True, forward_axis="X", up_axis="Y", export_triangulated_mesh=True, export_materials=True, path_mode="STRIP")
    with open(raw) as a, open(path, "w", newline="\n") as b: b.write("".join(l for l in a if not l.startswith(("mtllib", "#"))))
def picture(path, eye, to, size=(1280, 800), lens=30, samples=48):
    S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = samples; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = size; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; S.cycles.device = "GPU"
    if not S.world:
        w = S.world = bpy.data.worlds.new("w"); w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.42, .62, .95, 1); b.inputs[1].default_value = .7; l = bpy.data.lights.new("sun", "SUN"); l.energy = 4.2; l.angle = .02; l.color = (1, .88, .72); q = bpy.data.objects.new("sun", l); q.rotation_euler = Vector((-.55, .5, -.75)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(q); c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(c); S.camera = c; c.data.clip_end = 90000
    c = S.camera; c.data.lens = lens; c.location = eye; c.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); S.render.filepath = path; bpy.ops.render.render(write_still=True)

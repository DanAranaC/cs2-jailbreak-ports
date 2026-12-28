"""Runs inside Blender (build_models.sh starts it): builds the models, checks them, writes .obj, .vmdl and a preview picture of each.
    blender -b --factory-startup --python-exit-code 7 -P make.py -- CONTENT_FOLDER PREVIEW_FOLDER [NAME or GROUP ...]"""
import tempfile, importlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit
from kit import MODELS, Kit, finish, hull_object
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; OUT, PREVIEW, ONLY = A[0], A[1], set(A[2:]); FOLDER = "models/sky"; os.makedirs(f"{OUT}/{FOLDER}", exist_ok=True); os.makedirs(PREVIEW, exist_ok=True)
[importlib.import_module(f[:-3]) for f in sorted(os.listdir(HERE)) if f.startswith("set_") and f.endswith(".py")]        # the models live in set_*.py
def materials():
    """the same look as in the game, for the previews"""
    for n, (rough, glow) in dict(marble=(.3, .12), gold=(.22, .25), paint=(.55, .1), gem=(.08, .45), glow=(1, 1), glass=(.1, 0)).items():
        m = bpy.data.materials.new("m_" + n); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = rough
        if n == "glass": b.inputs["Base Color"].default_value = (.6, .8, 1, 1); b.inputs["Alpha"].default_value = .35; continue
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{OUT}/materials/sky_models/{'paint' if n in ('glow', 'gem') else n}.png", check_existing=True); t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
def stage():
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x = s.render.resolution_y = int(os.environ.get("SIZE", 480)); s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.50, .60, .74, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
    l = bpy.data.lights.new("sun", "SUN"); l.energy = 2.6; l.color = (1, .93, .82); l.angle = .05; o = bpy.data.objects.new("sun", l); o.rotation_euler = (.75, .25, 1.0); s.collection.objects.link(o)
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); c.data.type = "ORTHO"; c.data.clip_end = 20000; s.collection.objects.link(c); s.camera = c; return c
def picture(cam, o, path, way=eval(os.environ.get("WAY", "(1, -.75, .55)"))):        # WAY="(1, 0, .1)" SIZE=1600: from the front, big
    P = [Vector(v.co) for v in o.data.vertices]; f = -Vector(way).normalized(); q = f.to_track_quat("-Z", "Y"); R = q.to_matrix(); x, y = [[p.dot(R.col[a]) for p in P] for a in (0, 1)]; mx, my = (min(x) + max(x)) / 2, (min(y) + max(y)) / 2
    cam.rotation_euler = q.to_euler(); far = max(p.length for p in P) * 2 + 100; cam.location = R.col[0] * mx + R.col[1] * my - f * far; cam.data.ortho_scale = max(max(x) - min(x), max(y) - min(y)) * 1.08; bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
HEAD = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def vmdl(name, mats, hulls, surface):
    maps = ", ".join(f'{{ from = "{m}.vmat" to = "materials/sky_models/{m}.vmat" }}' for m in mats)
    phys = f'   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "{surface}" collision_prop = "default" filename = "{FOLDER}/{name}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n' if hulls else ""
    return HEAD + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "{FOLDER}/{name}.obj" import_scale = 1.0 }} ] }},\n{phys}  ]\n }}\n}}\n'
def put(path, text):
    """write once and only when it changed: open Workshop Tools compile a new file at once and lock it for a moment"""
    if os.path.exists(path) and open(path, encoding="utf8").read() == text: return
    for i in range(40):
        try:
            with open(path, "w", encoding="utf8", newline="\n") as f: f.write(text)
            return
        except PermissionError: time.sleep(.25)
    raise SystemExit(f"locked by another program: {path}")
def export(o, path):
    """forward X, up Y: the only setting that arrives in CS2 without a turn (docs/11-blender-models.md)"""
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; raw = os.path.join(TMP, "out.obj")
    bpy.ops.wm.obj_export(filepath=raw, export_selected_objects=True, forward_axis="X", up_axis="Y", export_triangulated_mesh=True, export_materials=True, path_mode="STRIP")
    with open(raw) as f: put(path, "\n".join(l for l in f.read().split("\n") if not l.startswith(("mtllib", "#"))))
TMP = tempfile.mkdtemp(); materials(); cam = stage(); report = {}; bad = []; t0 = time.time()
unknown = ONLY - set(MODELS) - {q["group"] for q in MODELS.values()}; assert not unknown, f"no such model or group: {unknown}"
for name, q in MODELS.items():
    if ONLY and name not in ONLY and q["group"] not in ONLY: continue
    k = Kit(name); q["make"](k); o, wrong = finish(k, q["sharp"]); h = hull_object(k); bad += wrong
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons); P = [v.co for v in o.data.vertices]; lo, hi = [min(p[a] for p in P) for a in range(3)], [max(p[a] for p in P) for a in range(3)]
    if tris > q["budget"]: bad.append(f"{name}: {tris} triangles, budget {q['budget']}")
    if h:
        H = [v.co for v in h.data.vertices]
        if any(min(p[a] for p in H) < lo[a] - 3 or max(p[a] for p in H) > hi[a] + 3 for a in range(3)): bad.append(f"{name}: collision is bigger than the picture")
    if h: h.hide_render = True
    picture(cam, o, f"{PREVIEW}/{name}.png"); mats = [m.name for m in o.data.materials]; export(o, f"{OUT}/{FOLDER}/{name}.obj"); phys = f"{OUT}/{FOLDER}/{name}_phys.obj"
    if h: export(h, phys)
    elif os.path.exists(phys): os.remove(phys)
    put(f"{OUT}/{FOLDER}/{name}.vmdl", vmdl(name, mats, bool(h), "concrete"))
    report[name] = dict(group=q["group"], tris=tris, lo=[round(v, 2) for v in lo], hi=[round(v, 2) for v in hi], hulls=len(k.hulls), touch=[round(sum(p[a] for p in max(k.hulls, key=lambda q: max(p.z for p in q))) / len(max(k.hulls, key=lambda q: max(p.z for p in q))), 2) for a in range(3)] if k.hulls else [], mats=mats, note=q["note"]); [bpy.data.objects.remove(x) for x in (o, h) if x]
with open(f"{PREVIEW}/models.json", "w") as f: json.dump(report, f)
LIST = f"{HERE}/models.json"; old = json.load(open(LIST)) if ONLY and os.path.exists(LIST) else {}; old.update(report)        # the map builders read it: sizes, collision
if not os.environ.get("DRAFT"):
  with open(LIST, "w", newline="\n") as f: f.write("{\n" + ",\n".join(f' "{n}": {json.dumps(old[n])}' for n in MODELS if n in old) + "\n}\n")
print(f"MODELS {len(report)} made in {time.time() - t0:.0f} s, {sum(r['tris'] for r in report.values())} triangles"); [print("PROBLEM", b) for b in bad]
if bad: raise SystemExit("models have problems")

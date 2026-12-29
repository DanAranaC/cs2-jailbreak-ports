"""The light copy of the sculpted head for CS2. Started by design/concepts/dragon_head.py with the view "game", uses its names (V, Nn, D, o, S ...).
About 30000 triangles for the head. Scales, folds and grooves become textures: color, normal, roughness, dark corners. Then one .obj with teeth, eyes, collar and chains, own collision and the .vmdl"""
import bmesh, tempfile
CONTENT = A[3]; SIZE = int(A[4]) if len(A) > 4 else 2048; WANT = 30000; UP = 185; MF, OF = f"{CONTENT}/materials/dragon", f"{CONTENT}/models/dragon"; os.makedirs(MF, exist_ok=True); os.makedirs(OF, exist_ok=True)
import bake
from bake import only
flat = sum(w_ * float(D[w_ > .5].mean()) for w_ in (skin, horn, mouth)); LP = (V + Nn * flat[:, None]).astype(f4); LF = np.asarray(Q)[(LP[np.asarray(Q)][:, :, 1] > 0).any(1)]; LP[:, 1] = np.maximum(LP[:, 1], 0); WH = (SIZE, SIZE // 2)        # one picture for left and right
low, UV, used, dens = bake.light(LP, LF, True, *WH, WANT, CELL); lm = low.data
o.data.materials[0].name = "skin_high"; ms = bpy.data.materials.new("skin"); ms.use_nodes = True; lm.materials.append(ms); t = ms.node_tree; bs = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED")
S.render.engine = "CYCLES"; bpy.context.preferences.addons["cycles"].preferences.compute_device_type = "OPTIX"; bpy.context.preferences.addons["cycles"].preferences.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in bpy.context.preferences.addons["cycles"].preferences.devices]; S.cycles.device = "GPU"
if not S.world: S.world = bpy.data.worlds.new("bake")
S.world.light_settings.distance = 30; b = S.render.bake; b.use_selected_to_active = True; b.cage_extrusion = 3.5; b.max_ray_distance = 9; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True; b.normal_g = "POS_Y"
hidden = [q for q in S.objects if q not in (o, low)]; [setattr(q, "hide_render", True) for q in hidden]; IMG = {}
for name, kind, n in (("normal", "NORMAL", 8), ("color", "DIFFUSE", 8), ("rough", "ROUGHNESS", 4), ("ao", "AO", 48)):
    k = 2 if name == "ao" else 1; b.margin = 4 // k; im = bpy.data.images.new("skin_" + name, WH[0] // k, WH[1] // k, alpha=False, float_buffer=False); im.colorspace_settings.name = "sRGB" if name == "color" else "Non-Color"; q = t.nodes.new("ShaderNodeTexImage"); q.image = im; IMG[name] = q; t.nodes.active = q; S.cycles.samples = n; only(o, low); bpy.ops.object.bake(type=kind); im.filepath_raw = f"{MF}/skin_{name}.png"; im.file_format = "PNG"; im.save(); print("baked", name, f"{time.time() - T0:.0f} s", flush=True)
bake.baked(low, UV, True); [setattr(q, "hide_render", False) for q in hidden]; o.hide_render = True
nm = t.nodes.new("ShaderNodeNormalMap"); t.links.new(IMG["normal"].outputs[0], nm.inputs["Color"]); t.links.new(nm.outputs[0], bs.inputs["Normal"]); t.links.new(IMG["color"].outputs[0], bs.inputs["Base Color"]); t.links.new(IMG["rough"].outputs[0], bs.inputs["Roughness"])        # for the control picture of Blender
# one model out of all parts
dg = bpy.context.evaluated_depsgraph_get(); parts = []
for q in [low, *hidden]:
    if q.type != "MESH": continue
    c_ = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); c_.transform(q.matrix_world); c_.transform(__import__("mathutils").Matrix.Translation((0, 0, UP)))
    if not c_.uv_layers: c_.uv_layers.new(name=lm.uv_layers[0].name)
    else: c_.uv_layers[0].name = lm.uv_layers[0].name
    x = bpy.data.objects.new("p", c_); S.collection.objects.link(x); parts.append(x)
only(*parts); bpy.ops.object.join(); one = bpy.context.object; tris = sum(len(p.vertices) - 2 for p in one.data.polygons)
def export(ob, path):
    only(ob); raw = os.path.join(tempfile.mkdtemp(), "o.obj"); bpy.ops.wm.obj_export(filepath=raw, export_selected_objects=True, forward_axis="X", up_axis="Y", export_triangulated_mesh=True, export_materials=True, path_mode="STRIP"); open(path, "w", newline="\n").write("\n".join(l for l in open(raw).read().split("\n") if not l.startswith(("mtllib", "#"))))
# collision: simple hulls along the neck, skull and lower jaw
hm = bpy.data.meshes.new("phys"); bm = bmesh.new(); hulls = 0
def hull(balls):
    global hulls; k = bmesh.new()
    for x, y, z, r in balls: [k.verts.new((x + r * math.cos(u) * math.cos(w_), y + r * math.sin(u) * math.cos(w_), z + UP + r * math.sin(w_))) for u in np.arange(0, 6.28, math.pi / 4) for w_ in (-1.2, -.4, .4, 1.2)]
    r = bmesh.ops.convex_hull(k, input=k.verts); bmesh.ops.delete(k, geom=list({g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS"); q = bpy.data.meshes.new("h"); k.to_mesh(q); bm.from_mesh(q); hulls += 1
for i in range(len(NECK) - 1): hull(NECK[i:i + 2])
hull([(-10, 0, 10, 30), (30, 0, 10, 25)]); hull([(30, 0, 10, 25), (98, 0, 0, 12)]); hull([J(0, 18, -2, 13), J(0, -18, -2, 13), J(100, 0, -4, 9)]); [hull([(*h_[i][:2], h_[i][2], h_[i][3]) for i in j] if s_ > 0 else [(h_[i][0], -h_[i][1], h_[i][2], h_[i][3]) for i in j]) for h_ in HORN[:2] for s_ in (1, -1) for j in ((0, 1), (1, 2), (2, 3))]
bm.to_mesh(hm); hp = bpy.data.objects.new("phys", hm); S.collection.objects.link(hp); export(one, f"{OF}/head.obj"); export(hp, f"{OF}/head_phys.obj"); P_ = np.array([v.co for v in one.data.vertices])
f3 = lambda v: "[%.6f %.6f %.6f 0.000000]" % ((v,) * 3 if not isinstance(v, tuple) else v)
def vmat(name, **k): open(f"{MF}/{name}.vmat", "w", newline="\n").write('"Layer0"\n{\n' + "".join(f'\t"{a}"\t\t"{v}"\n' for a, v in k.items()) + "}\n")
plain = dict(TextureNormal="[0.501961 0.501961 0.996078 1.000000]", TextureAmbientOcclusion="materials/default/default_ao.tga"); spec = dict(F_SPECULAR_DIRECT=1, F_SPECULAR_INDIRECT=1); tex = lambda n: f"materials/dragon/skin_{n}.png"; L_ = "csgo_vertexlitgeneric.vfx"
vmat("skin", Shader=L_, TextureColor=tex("game"), TextureNormal=tex("normal"), TextureRoughness=tex("rough"), TextureAmbientOcclusion=tex("ao"), TextureMetalness=f3(0), **spec)
vmat("tooth", Shader=L_, TextureColor=f3((.80, .73, .60)), TextureRoughness=f3(.25), TextureMetalness=f3(0), **plain, **spec); vmat("gold", Shader=L_, TextureColor=f3((.90, .58, .20)), TextureRoughness=f3(.24), TextureMetalness=f3(.6), F_SELF_ILLUM=1, TextureSelfIllumMask=f3(.08), **plain, **spec); vmat("pupil", Shader=L_, TextureColor=f3((.02, .01, .01)), TextureRoughness=f3(.06), TextureMetalness=f3(0), **plain, **spec)
vmat("eye", Shader=L_, TextureColor=f3((1, .50, .05)), TextureRoughness=f3(.06), TextureMetalness=f3(0), F_SELF_ILLUM=1, TextureSelfIllumMask=f3(1), **plain, **spec); vmat("rune", Shader="csgo_unlitgeneric.vfx", F_UNLIT=1, TextureColor="[0.550000 0.880000 1.000000 1.000000]", F_BLEND_MODE=0)
maps = ", ".join(f'{{ from = "{m}.vmat" to = "materials/dragon/{m}.vmat" }}' for m in ("skin", "tooth", "gold", "pupil", "eye", "rune"))
open(f"{OF}/head.vmdl", "w", newline="\n").write('<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n' + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/dragon/head.obj" import_scale = 1.0 }} ] }},\n   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "concrete" collision_prop = "default" filename = "models/dragon/head_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n  ]\n }}\n}}\n')
print(f"MODEL {tris} triangles together, {len(lm.polygons)} the head, {hulls} hulls, from {P_.min(0).round(1).tolist()} to {P_.max(0).round(1).tolist()}, {time.time() - T0:.0f} s", flush=True); one.hide_render = hp.hide_render = True

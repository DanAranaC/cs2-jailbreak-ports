"""From a sculpture of forge.py to a light model for CS2: 26000 triangles, details as textures (color, normal, roughness, dark corners, glow), simple collision, .vmdl"""
import bmesh, json, tempfile
from forge import *
f3 = lambda v: "[%.6f %.6f %.6f 0.000000]" % (tuple(v) if np.ndim(v) else (v,) * 3)
KV3 = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def only(*q): bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in q]; bpy.context.view_layer.objects.active = q[-1]
def export(ob, path):
    only(ob); raw = os.path.join(tempfile.mkdtemp(), "o.obj"); bpy.ops.wm.obj_export(filepath=raw, export_selected_objects=True, forward_axis="X", up_axis="Y", export_triangulated_mesh=True, export_materials=True, path_mode="STRIP")
    with open(raw) as a, open(path, "w", newline="\n") as b: b.write("".join(l for l in a if not l.startswith(("mtllib", "#"))))
def hulls_of(P, n=22):
    """collision: groups of near points, a simple hull around each, 14 % bigger so that no gaps stay between them"""
    C = P[np.random.default_rng(1).choice(len(P), n, False)]; bm = bmesh.new(); made = 0
    for _ in range(12): g = ((P[:, None] - C[None]) ** 2).sum(2).argmin(1); C = np.array([P[g == i].mean(0) if (g == i).any() else C[i] for i in range(n)])
    for i in range(n):
        Z = P[g == i]
        if len(Z) < 12 or np.ptp(Z, axis=0).min() < 2: continue
        W = np.random.default_rng(i).normal(size=(18, 3)); W /= np.linalg.norm(W, axis=1)[:, None]; k = bmesh.new(); Z = Z[np.unique((Z @ W.T).argmax(0))]; mid = Z.mean(0); [k.verts.new(mid + (p - mid) * 1.14) for p in Z]; r = bmesh.ops.convex_hull(k, input=k.verts); bmesh.ops.delete(k, geom=list({v for v in r["geom_interior"] + r["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS"); q = bpy.data.meshes.new("h"); k.to_mesh(q); bm.from_mesh(q); made += 1
    q = bpy.data.meshes.new("phys"); bm.to_mesh(q); o = bpy.data.objects.new("phys", q); bpy.context.scene.collection.objects.link(o); return o, made
WHOLE = ("mask",)        # looks different left and right although its shape is the same
def plain(name, P, F):
    q = bpy.data.meshes.new(name); k = F.shape[1]; use, F = np.unique(F, return_inverse=True); q.vertices.add(len(use)); q.vertices.foreach_set("co", P[use].astype(f4).ravel()); F = F.reshape(-1, k); q.loops.add(F.size); q.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); q.polygons.add(len(F)); q.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32)); q.update(calc_edges=True); o = bpy.data.objects.new(name, q); bpy.context.scene.collection.objects.link(o); return o
PACK = os.environ.get("PACK", "").split() or ["50", "1", "1"]
def unwrap(low, wide):
    """flat pieces, packed for a picture that is `wide` times as wide as high. (Few big pieces were tried: 33 % used instead of 48. 66 degrees: 37)"""
    me = low.data; me.uv_layers.new(name="UVMap")
    def ed(*fs): bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); [f() for f in fs]; bpy.ops.object.mode_set(mode="OBJECT")
    def get(): L = me.uv_layers[0].data; uv = np.empty(len(L) * 2, f4); L.foreach_get("uv", uv); return uv.reshape(-1, 2)
    only(low); ed(lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(float(PACK[0])), island_margin=.0015, correct_aspect=False)); uv = get(); uv[:, 1] *= wide; me.uv_layers[0].data.foreach_set("uv", uv.ravel())
    if wide != 1 and PACK[1] == "1":        # Blender turns the pieces right only if it knows the shape of the picture
        im = bpy.data.images.new("shape", 1024 * wide, 1024); m = bpy.data.materials.new("shape"); m.use_nodes = True; q = m.node_tree.nodes.new("ShaderNodeTexImage"); q.image = im; m.node_tree.nodes.active = q; me.materials.append(m)
    ed(lambda: bpy.ops.uv.pack_islands(shape_method="CONCAVE", margin_method="FRACTION", margin=.001, rotate=wide == 1 or PACK[2] == "1")); me.materials.clear()
def light(P, F, half, W, Hh, want, cell):
    """the light copy with its flat pieces. half: P is only the left side, the right one is added, its picture lies 2 to the side until baked() moves it back"""
    low = plain("low", P, F); lm = low.data
    m = low.modifiers.new("d", "DECIMATE"); m.ratio = want / (2 if half else 1) / (2 * len(F)); m.use_collapse_triangulate = True; only(low); bpy.ops.object.modifier_apply(modifier="d"); lm = low.data
    unwrap(low, W // Hh)
    n = len(lm.polygons); T = np.empty(n * 3, np.int32); lm.loops.foreach_get("vertex_index", T); T = T.reshape(-1, 3); uv = np.empty(n * 6, f4); lm.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 3, 2); P = np.empty(len(lm.vertices) * 3, f4); lm.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
    area = lambda E: np.linalg.norm(np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0]), axis=1) / 2; x, y = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; used = np.abs(x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]).sum() / 2; dens = math.sqrt(used * W * Hh / area(P[T]).sum())
    M_ = np.stack([x * (W, Hh), y * (W, Hh)], 2); e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; l1 = np.linalg.norm(e1, axis=1) + 1e-9; u2 = (e2 * e1).sum(1) / l1; h2 = np.sqrt(np.maximum((e2 ** 2).sum(1) - u2 ** 2, 1e-9)); J = np.stack([M_[:, :, 0] / l1[:, None], (M_[:, :, 1] - M_[:, :, 0] / l1[:, None] * u2[:, None]) / h2[:, None]], 2); sv = np.linalg.svd(J, compute_uv=False); print(f"low {n * (2 if half else 1)}, {'half' if half else 'whole'} {W}x{Hh}, texture used {used:.0%}, {dens:.2f} pixels per unit, stretch {np.median(sv[:, 0] / np.maximum(sv[:, 1], 1e-6)):.2f}, worst tenth {np.quantile(np.sqrt(sv[:, 0] * sv[:, 1]), .1):.2f} pixels per unit, {time.time() - T0:.0f} s", flush=True)
    if half:        # the other side: same picture, but moved one picture away while baking
        E = np.sort(np.r_[T[:, :2], T[:, 1:], T[:, ::2]], 1); E, c_ = np.unique(E, axis=0, return_counts=True); rim = np.unique(E[c_ == 1]); rim = rim[P[rim, 1] < cell * 3]; P[rim, 1] = 0; new = np.arange(len(P)) + len(P); new[rim] = rim; keep = np.ones(len(P) * 2, bool); keep[len(P) + rim] = False; idx = np.cumsum(keep) - 1; T2 = idx[new[T[:, ::-1]]]; P = np.r_[P, P * (1, -1, 1)][keep]; T = np.r_[T, T2]; uv = np.r_[uv, uv[:, ::-1] + (2, 0)]
    bpy.data.objects.remove(low); low = plain("low", P, T); lm = low.data; lm.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(f4).ravel()); lm.polygons.foreach_set("use_smooth", [True] * len(lm.polygons)); lm.update()
    return low, uv, used, dens
def baked(low, uv, half):
    if half: uv[len(uv) // 2:] -= (2, 0); low.data.uv_layers[0].data.foreach_set("uv", uv.astype(f4).ravel())
def bake(name, B, content, W, Hh, want=None):
    want = want or (26000 if W * Hh > 1 << 20 else 20000)
    S = bpy.context.scene; o, V, N, D, K, cell = (B[k] for k in ("o", "V", "N", "D", "K", "cell")); MF, OF = f"{content}/materials/monsters", f"{content}/models/monsters"; os.makedirs(MF, exist_ok=True); os.makedirs(OF, exist_ok=True); skin = "skin_" + name
    j = K.argmax(1); flat = np.array([D[j == i].mean() if (j == i).any() else 0 for i in range(K.shape[1])], f4); P = (V + N * (K @ flat)[:, None]).astype(f4); F = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 4); half = B["M"].get("mirror", True) and name not in WHOLE
    if half: F = F[(P[F][:, :, 1] > 0).any(1)]; P[:, 1] = np.maximum(P[:, 1], 0)        # only the left side, the right one gets the same picture
    low, uv, used, dens = light(P, F, half, W, Hh, want, cell); lm = low.data
    ms = bpy.data.materials.new(skin); ms.use_nodes = True; lm.materials.append(ms); t = ms.node_tree; bs = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); S.render.engine = "CYCLES"; gpu(); S.world = bpy.data.worlds.new("bake"); S.world.light_settings.distance = 30
    b = S.render.bake; b.use_selected_to_active = True; b.cage_extrusion = max(2.5, cell * 5); b.max_ray_distance = max(7, cell * 13); b.margin = 8; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True
    hard = [q for q in S.objects if q not in (o, low)]; [setattr(q, "hide_render", True) for q in hard]; IMG = {}; glow = float(B["G"].max()) > .02; hm = o.data.materials[0].node_tree; hb = next(q for q in hm.nodes if q.type == "BSDF_PRINCIPLED"); sep = next(q for q in hm.nodes if q.type == "SEPARATE_COLOR")
    for n, kind, sm in (("normal", "NORMAL", 8), ("color", "DIFFUSE", 8), ("rough", "ROUGHNESS", 4), ("ao", "AO", 40), *([("glow", "EMIT", 1)] if glow else [])):
        if n == "glow": [hm.links.remove(l) for l in list(hb.inputs["Emission Strength"].links)]; hb.inputs["Emission Strength"].default_value = 1; hm.links.new(sep.outputs[1], hb.inputs["Emission Color"])
        k = 2 if n == "ao" else 1; b.margin = 4 // k; im = bpy.data.images.new(f"{name}_{n}", W // k, Hh // k, alpha=False); im.colorspace_settings.name = "sRGB" if n == "color" else "Non-Color"; q = t.nodes.new("ShaderNodeTexImage"); q.image = im; IMG[n] = q; t.nodes.active = q; S.cycles.samples = sm; only(o, low); bpy.ops.object.bake(type=kind); im.filepath_raw = f"{MF}/{name}_{n}.png"; im.file_format = "PNG"; im.save()
    print("baked", f"{time.time() - T0:.0f} s", flush=True); [setattr(q, "hide_render", False) for q in hard]; o.hide_render = True; nm = t.nodes.new("ShaderNodeNormalMap"); [t.links.new(*q) for q in ((IMG["normal"].outputs[0], nm.inputs["Color"]), (nm.outputs[0], bs.inputs["Normal"]), (IMG["color"].outputs[0], bs.inputs["Base Color"]), (IMG["rough"].outputs[0], bs.inputs["Roughness"]))]
    if glow: k = t.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 3; [t.links.new(*q) for q in ((IMG["glow"].outputs[0], k.inputs[0]), (k.outputs[0], bs.inputs["Emission Strength"]), (IMG["color"].outputs[0], bs.inputs["Emission Color"]))]
    baked(low, uv, half)
    hp, hulls = hulls_of(np.array([v.co for v in lm.vertices])); dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for q in [low, *hard]:
        c = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); c.transform(q.matrix_world)
        if not c.uv_layers: c.uv_layers.new(name="UVMap")
        c.uv_layers[0].name = "UVMap"; x = bpy.data.objects.new("p", c); S.collection.objects.link(x); parts.append(x)
    only(*parts); bpy.ops.object.join(); one = bpy.context.object; tris = sum(len(p.vertices) - 2 for p in one.data.polygons); mats = [m.name for m in one.data.materials]; export(one, f"{OF}/{name}.obj"); export(hp, f"{OF}/{name}_phys.obj"); E = np.array([v.co for v in one.data.vertices])
    tex = lambda n: f"materials/monsters/{name}_{n}.png"; k = dict(Shader="csgo_vertexlitgeneric.vfx", TextureColor=tex("game"), TextureNormal=tex("normal"), TextureRoughness=tex("rough"), TextureAmbientOcclusion=tex("ao"), TextureMetalness=f3(0), F_SPECULAR_DIRECT=1, F_SPECULAR_INDIRECT=1, **(dict(F_SELF_ILLUM=1, TextureSelfIllumMask=tex("glow")) if glow else {}))
    with open(f"{MF}/{skin}.vmat", "w", newline="\n") as f: f.write('"Layer0"\n{\n' + "".join(f'\t"{a}"\t\t"{v}"\n' for a, v in k.items()) + "}\n")
    maps = ", ".join(f'{{ from = "{m}.vmat" to = "materials/monsters/{m if m == skin else "m_" + m}.vmat" }}' for m in mats)
    with open(f"{OF}/{name}.vmdl", "w", newline="\n") as f: f.write(KV3 + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/monsters/{name}.obj" import_scale = 1.0 }} ] }},\n   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "concrete" collision_prop = "default" filename = "models/monsters/{name}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n  ]\n }}\n}}\n')
    with open(f"{OF}/{name}.json", "w") as f: json.dump(dict(tris=tris, hulls=hulls, lo=E.min(0).round(1).tolist(), hi=E.max(0).round(1).tolist(), size=[W, Hh], mats=mats, used=round(float(used), 2), pixels=round(float(dens), 2), ends=B["H"].ends), f)
    print(f"MODEL {name}: {tris} triangles, {hulls} hulls, {E.min(0).round(0).tolist()} to {E.max(0).round(0).tolist()}, {time.time() - T0:.0f} s", flush=True); one.hide_render = hp.hide_render = True

"""Three ideas for the prison of the Dragon, only pictures to choose from, not models of the game.
    blender -b --factory-startup --python-exit-code 7 -P dragon.py -- CONTENT_FOLDER OUT_FOLDER a|b|c      (CONTENT_FOLDER has materials/sky_models, made by games/models/materials.py)"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../games/models"))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit; from kit import Kit, finish, circle, arc, curve; from mathutils import Matrix, Vector
kit.flicker = lambda *a, **k: []
CONTENT, OUT, WHICH = sys.argv[sys.argv.index("--") + 1:][:3]; os.makedirs(OUT, exist_ok=True); S = lambda a: math.sin(math.radians(a)); C = lambda a: math.cos(math.radians(a))
DARK, DARK2, BONE = "ink", "night", "cream"
def frame(d, up=(0, 0, 1)):
    d = Vector(d).normalized(); u = Vector(up); s = d.cross(u); s = s.normalized() if s.length > .01 else Vector((1, 0, 0)); return d, s, s.cross(d).normalized()        # along, side, up
def place(p, at, d, up=(0, 0, 1), k=1):
    """a part that was built along z now looks along d"""
    a, s, u = frame(d, up); m = Matrix((s, u, a)).transposed().to_4x4(); p.m = Matrix.Translation(at) @ m @ Matrix.Diagonal((k, k, k, 1)) @ p.m; return p
def hoop(k, at, d, R, r, mat="gold", n=30): a, s, u = frame(d); k.tube([Vector(at) + s * R * C(q) + u * R * S(q) for q in [360 * i / n for i in range(n)]], r, mat, 8, closed=True)
def eye(k, at, d, r):
    for q, m, o in ((1, "cloud", 0), (.62, "gem:sky", .52), (.34, "ink", .86)): place(k.ball((0, 0, 0), r * q, m, 18, 10), Vector(at) + Vector(d).normalized() * r * o, d)
def chain(k, a, b, r=5, sag=0):
    a, b = Vector(a), Vector(b); n = max(2, round((b - a).length / (r * 2.5))); P = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for i in range(n):
        d, s, u = frame(P[i + 1] - P[i]); w = s if i % 2 else u; m = (P[i] + P[i + 1]) / 2; k.tube([m + d * r * 1.75 * C(q) + w * r * S(q) for q in range(0, 360, 30)], r * .3, "gold", 6, closed=True)
def man(k, x, y, z=0, yaw=0):
    P = k.group(lambda: (k.lathe([(0, 0), (6, 0), (7, 30), (10, 36), (12, 54), (6, 60), (0, 61)], "orange", 14, squash=.7), k.ball((0, 0, 67), 6, "peach", 14, 8))); [p.turn(0, 0, yaw).move(x, y, z) for p in P]
def head(k, at, yaw=0, pitch=0, size=1.0, bone=False, muzzle=True):
    """dragon head, looks to +x. Origin = where the neck begins"""
    M, H = (BONE, BONE) if bone else (DARK, "gold")
    def make():
        skin = lambda R, m, n=20: k.loft([[(x, w * math.copysign(abs(C(a)) ** .8, C(a)), z + h * math.copysign(abs(S(a)) ** .9, S(a))) for a in [360 * i / n for i in range(n)]] for x, z, w, h in R], m)
        skin([(-46, 0, 27, 27), (-22, 5, 28, 28), (-4, 10, 33, 27), (14, 11, 35, 23), (32, 7, 27, 17), (52, 2, 20, 12.5), (74, 0, 18, 11), (90, 0, 17, 11.5), (100, -2, 10, 7)], M)        # skull
        skin([(-6, -20, 22, 8), (20, -24, 24, 8), (50, -23, 17, 6.5), (80, -20, 14, 6), (94, -18, 8, 4)], M)        # jaw
        for s in (-1, 1):
            k.tube(curve([(-10, s * 17, 28), (-40, s * 30, 52), (-78, s * 37, 62), (-112, s * 30, 84)], 18), [10 * (1 - i / 18) ** .8 + .5 for i in range(19)], BONE, 12); k.tube(curve([(-14, s * 28, 10), (-44, s * 44, 10), (-70, s * 50, 22)], 10), [6.5 * (1 - i / 10) + .4 for i in range(11)], BONE, 10)
            k.tube(curve([(-2, s * 27, 26), (16, s * 27, 30), (36, s * 20, 20), (52, s * 14, 14)], 10), [3, 5, 6.4, 7, 7, 6.4, 5.6, 4.6, 3.6, 2.6, 1.4], M, 10)        # brow
            k.ball((23, s * 26.6, 14), 7, "black" if bone else "glow:ember", 16, 10, size=(1.4, .8, .7)); k.ball((92, s * 8, 8), 3, "black", 10, 6)
            for i in range(9): x = 28 + 8 * i; w = 24 - 12 * (i / 8) ** .7; k.lathe([(2.2, 0), (1.5, -5), (0, -11 - 3 * (i in (4, 7)))], "cloud", 6, at=(x, s * w, -5)); k.lathe([(1.8, 0), (1.2, 4), (0, 8.5)], "cloud", 6, at=(x + 4, s * (w - 4.6), -18))
        for i in range(5): k.lathe([(5 - .6 * i, 0), (3, 7), (0, 17 - 2 * i)], BONE, 6, at=(-36 + 13 * i, 0, 28 + (6, 8, 8, 4, 0)[i]), turn=(0, -38, 0))
        if muzzle: [k.ring((x, 0, -8), 25, 3.4, "gold", 36, 8, turn=(0, 90, 0), flat=1) for x in (60, 78)]; k.tube([(-16, 0, 40), (20, 0, 34), (56, 0, 17), (78, 0, 16)], 2.6, "gold", 8)
    P = k.group(make); [p.size(size).turn(0, pitch, yaw).move(*at) for p in P]
def body(k, path, radii, spikes=True, out=lambda p: Vector((p.x, p.y, 0)).normalized()):
    """scaly body along a path. out = which way is the back"""
    k.tube(path, radii, DARK, 18); n = len(path)
    for i in range(2, n - 2):
        d = (Vector(path[i + 1]) - Vector(path[i - 1])).normalized(); o = out(Vector(path[i])); o = (o - d * o.dot(d)).normalized(); s = d.cross(o); r = radii[i]
        for j in range(-3, 4):
            a = j * 27 + (13 if i % 2 else 0); w = o * C(a) + s * S(a); p = k.lathe([(0, -.3), (.62, .0), (.5, .55), (0, 1.15)], DARK2 if (i + j) % 3 else "violet", 5, squash=.42); place(p, Vector(path[i]) + w * r * .97, -d + w * .34, up=w, k=r * .52)
        if spikes and i % 3 == 0: place(k.lathe([(.30, 0), (.2, .5), (0, 1.25)], BONE, 6), Vector(path[i]) + o * r * .92, o - d * .7, k=r)
def cage(k, R=170, H=230, eyes=True):
    """the jail of the angels: round marble floor, columns, golden bars, a dome of ribs, the eye that never sleeps"""
    k.lathe([(0, -34), (R * .62, -34), (R + 6, -16), (R + 22, -12), (R + 22, -3), (R + 14, 0), (0, 0)], "marble", 72); [k.ring((0, 0, z), r, w, "gold", 72, 8) for z, r, w in ((-7.5, R + 22, 3), (-17, R + 6, 2.2), (.6, R - 22, 1.4), (.6, 62, 1.4))]
    [k.lathe([(0, 0), (5, 3), (3.4, 9), (0, 12)], "gem:sun", 6, at=(62 * C(a), 62 * S(a), -8)) for a in range(0, 360, 30)]
    k.lathe([(0, -190), (7, -176), (4, -166), (20, -140), (12, -124), (54, -84), (44, -72), (R * .64, -34.5), (0, -34.5)], "gold", 24); k.lathe([(0, -280), (20, -226), (0, -190.5)], "gem:ice", 6)
    N = 10
    for i in range(N):
        a = 360 / N * (i + .5); x, y = R * C(a), R * S(a); k.fluted((x, y, 8), 11, H - 30, "marble"); k.lathe([(17, 0), (17, 5), (12.5, 9), (0, 9)], "gold", 20, at=(x, y, -.2)); k.lathe([(10, 0), (17, 9), (19, 12), (19, 17), (0, 17)], "gold", 20, at=(x, y, H - 24))
        for q in (-1, 1): k.scroll((x * 1.03, y * 1.03, H - 14), 13, "gold", turn=(0, 0, a + 90 + 90 * q), n=16)
        door = i == N - 1; b0 = 360 / N * i + 360 / N
        for j in range(1, 6):
            b = a + 360 / N * j / 6; bx, by = (R - 2) * C(b), (R - 2) * S(b); top = H - 40 + 24 * math.sin(math.pi * j / 6)
            k.cyl((bx, by, 0), 2.3 if not door else 3, top, "gold", 8); k.lathe([(0, 0), (4.6, 5), (0, 15)], "gold" if not door else "gem:ice", 6, at=(bx, by, top - 1))
        for z in ((60, 128) if not door else (96,)): k.tube([((R - 2) * C(a + 360 / N * t / 6), (R - 2) * S(a + 360 / N * t / 6), z) for t in range(0, 7)], 2 if not door else 3.4, "gold", 8)
    k.ring((0, 0, H - 2), R, 9, "gold", 72, 10, flat=.7); k.ring((0, 0, H + 6), R, 5, "marble", 72, 8); top = H + 118
    for i in range(N): a = 360 / N * (i + .5); k.tube(curve([(R * C(a), R * S(a), H + 4), (R * .93 * C(a), R * .93 * S(a), H + 52), (R * .56 * C(a), R * .56 * S(a), H + 98), (26 * C(a), 26 * S(a), top)], 14), 4.4, "gold", 10)
    k.ring((0, 0, H + 74), R * .8, 2.6, "gold", 60, 8); k.ring((0, 0, top), 27, 6, "gold", 40, 10)
    if eyes: eye(k, (0, 0, top + 34), (1, -.45, -.12), 34); [hoop(k, (0, 0, top + 34), d, r, 3.4, n=56) for d, r in (((1, .25, .5), 52), ((-.4, 1, .55), 62))]
    [chain(k, (30 * C(a), 30 * S(a), top + 92), (8 * C(a), 8 * S(a), top + 235), 7) for a in (0, 120, 240)]; k.ring((0, 0, top + 92), 32, 4, "gold", 40, 8)
def a(k): cage(k); head(k, (-104, 0, 62), 0, 6, .62); place(k.lathe([(0, 0), (62, 26), (74, 96), (50, 150), (0, 176)], "glass", 8), (-92, 0, 4), (0, 0, 1)); [chain(k, (-92 + 74 * C(q), 74 * S(q), 100), (158 * C(q * .55 + 81), 158 * S(q * .55 + 81), 190), 4) for q in (70, 290)]; [man(k, *p) for p in ((60, -50, 0, -30), (40, 60, 0, 20), (96, 20, 0, 0), (0, -100, 0, -60))]
def b(k):
    k.lathe([(0, -46), (150, -46), (236, -22), (250, -14), (250, -4), (240, 0), (0, 0)], "marble", 72, squash=.74); [k.lathe([(r, z - w), (r + w, z), (r, z + w), (r - w, z)], "gold", 72, squash=.74) for r, z, w in ((250, -9, 4), (206, .4, 1.6))] if False else None
    spine = curve([(-330, 40, 20), (-250, 10, 40), (-190, 0, 120), (-100, 0, 226), (20, 0, 250), (130, 0, 226), (196, 0, 150), (246, 0, 96)], 44); k.tube(spine, [4 + 12 * math.sin(math.pi * min(1, i / 30) / 2) for i in range(45)], BONE, 12)
    for i in range(2, 44): d = Vector(spine[i + (i < 44)]) - Vector(spine[i - 1]); u = frame(d)[2]; place(k.lathe([(8, 0), (5, 12), (0, 32 if 8 < i < 36 else 18)], BONE, 6), Vector(spine[i]) + u * 9, u - d.normalized() * .3); hoop(k, spine[i], d, 15 if i > 14 else 9, 3.6, BONE, 14)
    for i in range(9):
        x = -150 + 37 * i; q = 1 - ((i - 4) / 6.4) ** 2; top = min(spine, key=lambda p: abs(p[0] - x))[2]
        for s in (-1, 1): k.tube(curve([(x, s * 8, top - 4), (x + 4, s * 92 * q, top - 14), (x + 10, s * 158 * q, top * .56), (x + 8, s * 150 * q, 54), (x + 4, s * 108 * q, -3)], 18), [9.5 - 4 * t / 18 for t in range(19)], BONE, 10); y = s * 150 * q; k.ring((x + 8, y, 54), 10, 3.6, "gold", 20, 8); k.lathe([(9, 0), (9, 4), (3, 7), (3, 40), (8, 44), (0, 54)], "gold", 12, at=(x + 4, s * (112 * q), -2))
    for s in (-1, 1): [k.tube([(-140 + 296 * t / 20, s * 157 * (1 - ((-140 + 296 * t / 20 + 2) / 237) ** 2), z) for t in range(21)], 2.6, "gold", 8) for z in (90, 134)]
    head(k, (262, 0, 78), 0, 14, 1.0, bone=True); [chain(k, (300, s * 28, 72), (222, s * 110, -4), 6) for s in (-1, 1)]; [chain(k, (x, 0, z), (x * 1.1, 0, 470), 8) for x, z in ((-100, 262), (120, 256))]; k.tube([(-150, 0, 472), (150, 0, 472)], 7, "gold", 10); eye(k, (0, 0, 500), (.5, -1, -.4), 30); hoop(k, (0, 0, 500), (.5, -1, .3), 46, 3.4, n=48)
    [k.tube([(x, -118 if z else -128, 0), (x, -140, 150)], 3, "gold", 8) for x, z in ((26, 0), (40, 0), (54, 0))]; [man(k, *p) for p in ((-60, -40, 0, -60), (10, 40, 0, 0), (60, -30, 0, -40), (100, 40, 0, 0))]
def c(k):
    cage(k); P = []; n = 120
    for i in range(n + 1): t = i / n; ang = -200 + 560 * t; R = 232 - 26 * t; P.append((R * C(ang), R * S(ang), -64 + 330 * t ** 1.15 + 10 * S(ang * 2)))
    P += curve([P[-1], (196, 52, 304), (188, 92, 344), (208, 74, 372)], 8)[1:] if False else []
    r = [3 + 31 * min(1, i / n * 1.5) ** .8 for i in range(n + 1)]; body(k, [Vector(p) for p in P], r); e, d = Vector(P[-1]), Vector(P[-1]) - Vector(P[-3]); y = math.degrees(math.atan2(d.y, d.x)); head(k, e + d.normalized() * 34, y - 24, 14, 1.18)
    for i in (28, 46, 64, 82, 100, 114):
        q, d = Vector(P[i]), Vector(P[i + 1]) - Vector(P[i - 1]); [hoop(k, q + d.normalized() * o, d, r[i] * 1.2 + 2, 4.6) for o in (-7, 7)]; o = Vector((q.x, q.y, 0)).normalized(); eye(k, q + o * (r[i] * 1.2 + 6), o, 11); a = math.degrees(math.atan2(q.y, q.x)); chain(k, q - o * r[i] * .9, (168 * C(a), 168 * S(a), q.z), 4) if q.z > 10 else None
    [man(k, *p) for p in ((60, -50, 0, -30), (40, 60, 0, 20), (110, -10, 0, 0), (0, -100, 0, -60))]
def look():
    for n, (rough, glow) in dict(marble=(.35, .03), gold=(.25, .16), paint=(.5, .04), gem=(.08, 1.1), glow=(1, 5), glass=(.05, 0)).items():
        m = bpy.data.materials.new("m_" + n); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = rough
        if n == "glass": b.inputs["Base Color"].default_value = (.45, .8, 1, 1); b.inputs["Alpha"].default_value = .28; b.inputs["Emission Color"].default_value = (.3, .7, 1, 1); b.inputs["Emission Strength"].default_value = .25; continue
        if n == "gold": b.inputs["Metallic"].default_value = .45
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{CONTENT}/materials/sky_models/{'paint' if n in ('glow', 'gem') else n}.png", check_existing=True); t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
look(); k = Kit(WHICH); {"a": a, "b": b, "c": c}[WHICH](k); o, wrong = finish(k, 38); print("PARTS", len(k.parts), "TRIS", sum(len(p.vertices) - 2 for p in o.data.polygons), wrong[:4])
s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x, s.render.resolution_y = 1000, 1100; s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.06, .09, .2, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.2
for col, e, r in (((1, .86, .66), 3.6, (.85, .15, .9)), ((.45, .62, 1), 1.6, (1.2, 0, -2.2))): l = bpy.data.lights.new("sun", "SUN"); l.energy = e; l.color = col; l.angle = .04; q = bpy.data.objects.new("sun", l); q.rotation_euler = r; s.collection.objects.link(q)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 20000; cam.data.lens = 50; P = [v.co for v in o.data.vertices]; mid = Vector((0, 0, 130 if WHICH != "b" else 170)); way = Vector((1, -.62, .2) if WHICH != "b" else (.62, -1, .22)).normalized(); cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler(); cam.location = mid + way * (1230 if WHICH != "b" else 1330); s.render.filepath = f"{OUT}/dragon_{WHICH}.png"; bpy.ops.render.render(write_still=True)

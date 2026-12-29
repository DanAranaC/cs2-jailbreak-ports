"""The head of the Dragon, sculpted by script. Our own design, only the level of detail was shown by João with a picture.
    blender -b --factory-startup --python-exit-code 7 -P dragon_head.py -- OUT.png [CELL] [front|side]
    ... -- OUT.png .55 game CONTENT_FOLDER [4096]      also makes the light model with baked textures for CS2 (games/dragon/bake_head.py)"""
import math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy; import numpy as np
from sculpt import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; CELL = float(A[1]) if len(A) > 1 else .8; VIEW = A[2] if len(A) > 2 else "front"; GAME = VIEW == "game"; T0 = time.time(); R = np.random.default_rng(12)
bpy.ops.wm.read_factory_settings(use_empty=True)
OPEN = 36; ca, sa = math.cos(math.radians(OPEN)), math.sin(math.radians(OPEN))
def J(L, y, h, r): return (-14 + L * ca + h * sa, y, -8 - L * sa + h * ca, r)          # a point of the lower jaw: way to the front, side, height
c = Clay((-300 if GAME else -235, 0, -185), (128, 112, 142), CELL)
# neck and skull
NECK = [(-14, 0, -2, 27), (-50, 0, 0, 29), (-95, 0, -10, 34), (-145, 0, -42, 42), (-190, 0, -98, 52), (-215, 0, -170, 60)]; c.rope(NECK, 10)
c.blob((-4, 0, 11), (40, 31, 25), 12); c.rope([(12, 0, 20, 19), (44, 0, 13, 14.5), (74, 0, 7, 12), (99, 0, 2, 10)], 9); c.rope([(8, 16, 6, 16), (46, 13, 2, 12), (78, 10.5, -1, 9), (99, 8, -3, 7.5)], 8)
for q in ([(-30, 22, 14, 11), (-70, 22, 10, 13), (-120, 27, -14, 17), (-170, 34, -62, 22)], [(-22, 28, -10, 9), (-62, 30, -16, 11), (-110, 34, -40, 15), (-160, 42, -96, 21)], [(-18, 12, -26, 9), (-60, 13, -32, 10), (-105, 16, -52, 13), (-150, 20, -100, 17)]): c.rope(q, 7)       # muscles
# face: brow, cheek bone, nose, lips
BROW = [(-22, 27, 27, 7), (2, 30.5, 29, 8.6), (24, 28, 24.5, 7.6), (40, 19, 18.5, 6), (58, 9.5, 17, 4.5), (80, 6, 13, 3)]; c.rope(BROW, 5); c.rope([(-26, 33, 2, 10), (4, 33, -1, 9.5), (30, 26, -1, 7), (56, 18.5, 0, 4.5), (80, 13.5, 2, 3)], 6)
c.rope([(40, 0, 27, 5), (62, 0, 21, 5), (84, 0, 15.5, 6), (100, 0, 10, 5)], 6); c.blob((97, 8.5, 6), (9, 6.5, 7), 5); c.rope([(90, 13, 5, 2.4), (97, 14.5, 10, 2.6), (104, 11, 10, 2.4), (106, 6, 5, 2.2)], 3)
LIP = [(2, 30, -11, 4.5), (24, 26.5, -10.5, 4.6), (48, 21.5, -9.5, 4.3), (72, 17.5, -9.5, 4.4), (92, 12.5, -10, 4.6), (103, 6, -10, 4.6), (105, 0, -10, 4.4)]; c.rope(LIP, 5)
# lower jaw
c.rope([J(0, 27, 0, 13), J(26, 27, -4, 11), J(54, 21, -5, 8.5), J(82, 14.5, -5, 7.2), J(103, 7, -5, 6.6), J(107, 0, -5, 6.6)], 7); c.rope([J(4, 10, -9, 11), J(40, 8, -10, 9), J(76, 5, -9, 7), J(100, 0, -9, 7)], 8); c.rope([J(0, 0, -11, 14), J(50, 0, -11, 9), J(98, 0, -9, 7)], 8)
JLIP = [J(14, 28.5, 4, 3.8), J(40, 25, 3, 4), J(66, 18.5, 2.4, 3.8), J(90, 12, 2.6, 3.8), J(104, 5, 3, 3.8), J(107, 0, 3, 3.6)]; c.rope(JLIP, 4.5); c.blob(J(104, 0, -11, 0)[:3], (9, 9, 8), 7)
c.rope([(-64, 0, -32, 13), (-28, 0, -31, 14), J(18, 0, -16, 13), J(46, 0, -13, 9)], 9)          # throat
# mouth: hollow, skin of the cheek, tongue
HOLE = [(92, 0, -24, 9), (56, 0, -21, 12.5), (22, 0, -19, 16), (-10, 0, -15, 10), (-36, 0, -13, 6)]; c.rope(HOLE, 6, cut=True); c.rope([(60, 11, -17, 8), (30, 14, -17, 11), (10, 14, -20, 10)], 5, cut=True); c.rope([J(88, 0, 5, 6), J(56, 6, 4, 9), J(26, 9, 5, 11)], 5, cut=True)
for q in ([(20, 28, -11, 3.6), (17, 28.5, -21, 3), (15, 28.5, -31, 3.6)], [(10, 29, -10, 4.6), (7, 30, -20, 4.2), (6, 29.5, -31, 4.6)], [(-1, 30, -8, 6), (-4, 31, -20, 6), (-4, 30, -30, 6)]): c.rope(q, 3.4)
for i in range(6): c.rope([(78 - 11 * i, 0, -6.5, 1.1), (76 - 11 * i, 7, -7, 1), (71 - 11 * i, 13, -8.5, .8)], 2)        # ridges of the palate
TONGUE = [J(8, 0, 6, 10), J(34, 0, 6, 9.5), J(60, 0, 10, 8), J(80, 0, 17, 5.6), J(92, 2.5, 22, 3)]; c.rope(TONGUE, 3); c.rope([J(80, 0, 17, 5), J(93, 5, 21, 2.6), J(102, 8.5, 19, 1)], 2.5)
# eye hole, lids, nostril
for q in ([(44, 25, 8, 5), (62, 20, 6.5, 5), (82, 16.5, 5, 3.4)], [(-14, 39, 12, 5), (2, 39, 9, 4.6)], [(16, 38, -5.5, 3), (44, 29, -5, 3), (66, 22, -4, 2.4)], [J(22, 36, 0, 4), J(56, 27, -.5, 3.6), J(84, 18, -.5, 2.6)], [(48, 7.5, 27, 3.4), (66, 6.5, 22, 3)], [(-40, 38, 0, 5), (-66, 46, -8, 6)]): c.rope(q, 6, cut=True)          # hollows: snout, temple, under the cheek bone
c.rope([(106, 0, -9, 4.6), (108, 0, -14, 3), (107, 0, -19, .8)], 4); c.blob((25, 29.5, 13), (12.5, 9, 8.5), 4, cut=True); c.rope([(10, 30.5, 14, 2.6), (22, 30.8, 19.5, 3), (36, 24.5, 16, 2.6)], 3); c.rope([(10, 30.5, 12, 2.4), (24, 31, 5.6, 3), (37, 24.5, 11, 2.4)], 3); c.rope([(108, 9, 5, 2.6), (101, 9.5, 6.5, 3.4), (94, 8, 4, 2)], 2.4, cut=True)
# horns: (points, melting)
HORN = [[(-12, 17, 30, 13.5), (-42, 28, 58, 12), (-84, 47, 80, 10), (-134, 64, 88, 6.8), (-176, 70, 104, 3.4), (-202, 70, 126, .5)], [(-14, 29, 24, 10), (-46, 51, 34, 8.4), (-86, 74, 36, 5.6), (-122, 88, 48, 2.6), (-140, 92, 62, .4)], [(-18, 35, 8, 8.6), (-48, 58, 8, 7), (-82, 78, 0, 4.4), (-112, 90, 6, .5)], [(-14, 34, -14, 7), (-36, 52, -22, 5.4), (-60, 64, -34, 3.2), (-78, 72, -36, .6)], [J(6, 32, -8, 6.5), J(-10, 46, -20, 4.6), J(-28, 56, -28, .7)], [J(26, 31, -9, 5), J(14, 41, -20, 3.4), J(2, 48, -27, .6)], [J(46, 25, -10, 4), J(38, 33, -19, 2.6), J(29, 38, -25, .5)], [J(64, 20, -10, 3.4), J(58, 26, -17, 2), J(52, 29, -22, .4)], [J(98, 6, -15, 3.6), J(97, 9, -25, 2.2), J(91, 11, -33, .4)], [J(84, 9, -14, 3), J(81, 12, -21, 1.8), J(76, 14, -26, .4)],
    [(0, 31, 33, 5), (-10, 38, 42, 3.4), (-24, 43, 48, .5)], [(16, 28.5, 32, 4.2), (9, 34, 40, 2.8), (-2, 38, 45, .5)], [(31, 21, 27, 3.4), (26, 26, 34, 2.2), (17, 29, 38, .4)], [(82, 0, 19, 4.4), (80, 0, 28, 3), (73, 0, 36, .5)], [(66, 0, 24, 3.4), (63, 0, 31, 2.2), (57, 0, 36, .4)], [(-4, 9, 35, 4.6), (-18, 11, 45, 3), (-34, 13, 50, .5)], [(12, 6, 33, 3.6), (3, 7, 41, 2.4), (-10, 8, 45, .4)]]
N = spline(NECK, 6)
for i in range(3, len(N) - 2, 2):          # back, and thorns on the side of the neck
    p, d = N[i], N[i + 1] - N[i - 1]; d = d[:3] / np.linalg.norm(d[:3]); up = np.array((-d[2], 0, d[0])) * (1 if d[0] < 0 else -1); up = up if up[2] > 0 else -up; g = 1 + i * .05
    b = p[:3] + up * p[3] * .92; HORN.append([(*b, 6.4 * g), (*(b + up * 13 * g + d * 7), 4 * g), (*(b + up * 21 * g + d * 21 * g), .6)])
    for a, k in ((33, .72), (62, .62), (90, .5)):
        a += R.uniform(-9, 9); w = up * math.cos(math.radians(a)) + np.array((0, 1, 0)) * math.sin(math.radians(a)); b = p[:3] + w * p[3] * (1 + .16 * math.sin(math.radians(a))) + d * R.uniform(-5, 5); k *= g * R.uniform(.7, 1.25); HORN.append([(*b, 5.4 * k), (*(b + w * 9 * k + d * 8 * k), 3.4 * k), (*(b + w * 13 * k + d * 22 * k), .5)])
for h in HORN: c.rope(h, 3.2)
V, Q = c.mesh(); V = V.astype(f4); print("clay", len(V), f"{time.time() - T0:.0f} s", flush=True)
me = bpy.data.meshes.new("head"); me.from_pydata(V.tolist(), [], Q.tolist()) if len(V) < 1 else None
me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(Q.size); me.loops.foreach_set("vertex_index", Q.ravel().astype(np.int32)); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start", np.arange(0, Q.size, 4, dtype=np.int32)); me.update(calc_edges=True)
def normals(): n = np.empty(len(V) * 3, f4); me.vertex_normals.foreach_get("vector", n); return n.reshape(-1, 3)
Nn = normals(); q = V[:, 0] > 90; flip = (Nn[q] @ np.array((1, 0, 0), f4)).mean() < 0
if flip: me.flip_normals(); Nn = normals()
Y = V.copy(); Y[:, 1] = np.abs(Y[:, 1])
# ---------------------------------------------------------------- where is what
hornd = np.full(len(V), 99, f4); hornt = np.zeros(len(V), f4); horno = np.zeros((len(V), 3), f4)
for h in HORN: d, t, o = near(Y, h, 4); q = d < hornd; hornd[q] = d[q]; hornt[q] = t[q]; horno[q] = o[q]
horn = step(2.6, 1.2, hornd) * step(.05, .13, hornt + .03 * noise(V / 4, 7, 2))
tongue = step(2.2, .4, np.minimum(near(Y, TONGUE)[0], near(Y, [J(80, 0, 17, 5), J(93, 5, 21, 2.6), J(102, 8.5, 19, 1)])[0])); hole = near(Y, HOLE)[0]; jx = (Y[:, 0] + 14) * ca - (Y[:, 2] + 8) * sa; jh = (Y[:, 0] + 14) * sa + (Y[:, 2] + 8) * ca
mouth = np.maximum(tongue, step(6.5, 2.5, hole) * (Y[:, 0] < 96)); mouth = np.maximum(mouth, step(-.2, -.5, Nn[:, 2]) * (Y[:, 0] > 5) * (Y[:, 0] < 101) * (Y[:, 2] > -17) * step(24, 19, Y[:, 1] + .17 * (Y[:, 0] - 5)) * (Y[:, 2] < -4)); mouth = np.maximum(mouth, step(.1, .5, Nn[:, 2] * ca + Nn[:, 0] * sa) * (jx > 14) * (jx < 103) * (jh > -9) * (jh < 7) * step(23, 18, Y[:, 1] + .15 * (jx - 14)) * (Y[:, 2] < -12)); skin = (1 - horn) * (1 - mouth)
nd, nt, _ = near(V, NECK); belly = step(-.15, -.62, Nn[:, 2] + .35 * Nn[:, 0]) * step(.12, .22, nt) * step(30, 14, Y[:, 1]); lip = step(4, .5, np.minimum(near(Y, LIP)[0], near(Y, JLIP)[0])); eyed = np.linalg.norm((Y - (25, 29, 12)) / (1.1, 1, 1), axis=1); lid = step(17, 9, eyed)
# ---------------------------------------------------------------- the skin
warp = np.stack([noise(V / 16, s, 2) for s in (1, 2, 3)], 1); W = V + warp * 1.9
def scales(size, seed, sharp=.24): F1, F2, C_ = cells(W / size, seed, .72); e = F2 - F1; return step(.03, sharp, e) * (.86 + .14 * np.sqrt(np.clip(1 - F1 * F1, 0, 1))), C_, e
small, cs, es = scales(2.7, 5); mid, cm, em = scales(5.4, 11); big, cb, eb = scales(np.array((12, 8.5, 8.5), f4), 23, .17); top = step(.35, .8, Nn[:, 2]) * (1 - belly) * step(-60, 0, V[:, 0]) * step(95, 60, V[:, 0]); patch = step(-.12, .22, noise(V / 34, 40, 3)); neckb = step(.2, .5, nt) * (1 - belly)
plate = np.clip(top * .9 + neckb * patch, 0, 1) * (1 - lid) * (1 - lip); m2 = np.clip(patch + neckb * .5, 0, 1) * (1 - lid * .8) * (1 - lip * .7)
h = small * .55 * (1 - .75 * plate) + (mid * .9 + (cm - .5) * .5) * m2 * (1 - .7 * plate) + (big * 2.0 + (cb - .5) * 1.1) * plate; fine = noise(V / 1.5, 60, 3)
fold = np.abs(noise(np.stack([V[:, 0] * .16 + warp[:, 0], V[:, 1] * .05, V[:, 2] * .05], 1), 70, 3)); wr = step(.0, .22, fold) - 1; corner = step(34, 8, np.linalg.norm(Y - (4, 29, -20), axis=1)); throat = step(-.2, .2, .1 - Nn[:, 2]) * step(.03, .14, nt)
h += wr * (1.9 * throat * (1 - belly) + 1.5 * corner + .35); ring = nt * 46 + warp[:, 1] * .22; s = ring - np.floor(ring); bandh = step(0, .16, s) * (1 - .55 * step(.35, 1, s)); h = h * (1 - belly * .75) + belly * 3.6 * (bandh - .4); lidw = np.abs(np.sin(eyed * 1.15 + warp[:, 0] * .8)); h += lid * (lidw - .6) * 1.0
st = np.stack([hornt * 3, horno[:, 1] / 1.5, horno[:, 2] / 1.5], 1); hh = -1.5 * step(.16, 0, np.abs(noise(st, 80, 3))) - .9 * step(.25, 0, np.abs(noise(np.stack([hornt * 22, horno[:, 1] * .12, horno[:, 2] * .12], 1), 83, 2))) * step(.75, .1, hornt); chip = step(.42, .62, noise(V / 5.5, 90, 3)) * step(.25, .8, hornt); hh = (hh - chip * 1.1) * (1 - .8 * step(.6, 1, hornt))
mm = .35 * noise(V / 3, 95, 3) + tongue * (-1.5 * step(1.8, 0, np.abs(V[:, 1]))) + .22 * cells(V / 1.3, 97)[0] * tongue
D = skin * (h * .92 + fine * .16) + horn * (hh + fine * .1) + mouth * mm + noise(V / 60, 99, 2) * 2.2 * step(20, 80, np.abs(V[:, 0] - 40)); V2 = V + Nn * D[:, None]; me.vertices.foreach_set("co", V2.astype(f4).ravel()); me.update()
# ---------------------------------------------------------------- colors
mix = lambda a, b, t: a + (b - a) * t[:, None]; col = lambda *q: np.array(q, f4)
groove = np.clip(1 - (small * .5 + mid * m2 * .5 + big * plate * .6), 0, 1); tone = noise(V / 26, 110, 4); base = mix(np.tile(col(.050, .046, .060), (len(V), 1)), np.tile(col(.150, .115, .095), (len(V), 1)), np.clip(.5 + tone * .9 + (cm - .5) * .5 * m2 + (cb - .5) * .6 * plate, 0, 1)); base = mix(base, np.tile(col(.26, .19, .125), (len(V), 1)), np.clip(belly * .75 + lip * .35 + .25 * step(.3, -.6, Nn[:, 2]), 0, 1)); base = mix(base, np.tile(col(.125, .045, .10), (len(V), 1)), .45 * step(.05, .5, noise(V / 40, 120, 3)) * (1 - belly)); base = base * (1 - .72 * groove[:, None] * (1 - belly[:, None])); base = base * (1 - .7 * (belly * step(.2, 0, s))[:, None]); base = base * (1 + .9 * (step(.55, .95, big) * plate * .5 + lid * lidw * .3))[:, None]
hc = mix(np.tile(col(.075, .055, .045), (len(V), 1)), np.tile(col(.60, .47, .31), (len(V), 1)), step(.08, .8, hornt)); hc = hc * (1 + .5 * np.clip(hh, -1.4, 0))[:, None]; hc = mix(hc, np.tile(col(.72, .62, .46), (len(V), 1)), chip * .7); mc = mix(np.tile(col(.20, .022, .026), (len(V), 1)), np.tile(col(.42, .10, .10), (len(V), 1)), np.clip(tongue * .8 + .3 * fine, 0, 1)); mc = mc * step(-46, 34, V[:, 0])[:, None] ** 1.5
K = mix(mix(base, hc, horn), mc, mouth); K = np.c_[np.clip(K, 0, 1), np.ones(len(V))].astype(f4); a = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", K.ravel()); w = np.c_[np.clip(mouth, 0, 1), horn, groove, np.ones(len(V))].astype(f4); a = me.color_attributes.new("what", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", w.ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(Q), bool)); me.update()
o = bpy.data.objects.new("head", me); S = bpy.context.scene; S.collection.objects.link(o); print("skin", f"{time.time() - T0:.0f} s", flush=True)
def material(name, color=None, rough=.5, glow=0, metal=0, attr=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if attr:
        c_ = t.nodes.new("ShaderNodeVertexColor"); c_.layer_name = "tone"; t.links.new(c_.outputs[0], b.inputs["Base Color"]); g = t.nodes.new("ShaderNodeVertexColor"); g.layer_name = "what"; e = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(g.outputs[0], e.inputs[0]); r = t.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = .52; r.inputs["To Max"].default_value = .16; t.links.new(e.outputs[0], r.inputs["Value"]); t.links.new(r.outputs[0], b.inputs["Roughness"])
    else: b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = glow
    return m
o.data.materials.append(material("skin", attr=True)); TOOTH, EYE, PUPIL = material("tooth", (.62, .50, .33), .22), material("eye", (1, .42, .04), .05, 1.0), material("pupil", (.004, .002, .002), .05)
def solid(name, P, F, m, smooth=True): q = bpy.data.meshes.new(name); q.from_pydata(P, [], F); q.polygons.foreach_set("use_smooth", [smooth] * len(F)); q.update(); ob = bpy.data.objects.new(name, q); q.materials.append(m); S.collection.objects.link(ob); return ob
def tooth(at, d, long, r, back):
    at, d, back = np.array(at, float), np.array(d, float), np.array(back, float); d /= np.linalg.norm(d); s = np.cross(d, back); s /= np.linalg.norm(s); u = np.cross(s, d); P, F, n = [], [], 9
    for i in range(8):
        t = i / 7; rr = r * (1 - t) ** .75 + .06; m = at + d * long * (t - .18) + back * long * .22 * t * t; P += [tuple(m + rr * (s * math.cos(2 * math.pi * j / n) * .8 + u * math.sin(2 * math.pi * j / n))) for j in range(n)]
    for i in range(7): F += [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for j in range(n)]
    solid("t", P, F + [tuple(range(7 * n, 8 * n))], TOOTH)
U, D_ = spline(LIP, 8), spline(JLIP, 8); size = lambda t: 7 + 9 * math.exp(-((t - .80) / .07) ** 2) + 7 * math.exp(-((t - .5) / .06) ** 2) + 2.2 * math.sin(t * 40)
for s_ in (-1, 1):
    for t in np.arange(.13, .985, .043): p = U[int(t * (len(U) - 1))]; l = size(t) * R.uniform(.8, 1.25); tooth((p[0] - 1, s_ * (p[1] - 2.2), p[2] - 2.6), (R.uniform(-.1, .12), s_ * R.uniform(-.05, .16), -1), l + 3, .9 + l * .17, (-1, 0, 0))
    for t in np.arange(.10, .985, .05): p = D_[int(t * (len(D_) - 1))]; l = size(t + .05) * .9 * R.uniform(.8, 1.25); tooth((p[0] - 1, s_ * (p[1] - 2), p[2] + 2.4), (sa + R.uniform(-.1, .1), s_ * R.uniform(-.05, .16), ca), l + 3, .9 + l * .17, (-1, 0, .3))
    for m, r, off in ((EYE, 8.6, 0), (PUPIL, 8.6, .34)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24 if GAME else 48, ring_count=12 if GAME else 24, radius=r, location=(25 + off * .5, s_ * (22.6 + off), 12.4 + off * .1)); e = bpy.context.object; e.data.materials.append(m); e.data.polygons.foreach_set("use_smooth", [True] * len(e.data.polygons)); e.scale = (1, 1, 1) if m is EYE else (.17, .99, .80)
# ---------------------------------------------------------------- the collar of the angels
GOLD, RUNE = material("gold", (.86, .50, .13), .24, 0, 1), material("rune", (.35, .78, 1), .2, 5); RUNE.node_tree.nodes
def turned(name, at, axis, outline, m, n=64 if GAME else 120, bumps=0):
    """an outline (radius, way along the axis) turned around the axis"""
    a = np.array(axis, float); a /= np.linalg.norm(a); u = np.cross(a, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(a, u); P = []; k = len(outline)
    for i in range(n): b = 2 * math.pi * i / n; P += [tuple(np.array(at) + (u * math.cos(b) + v * math.sin(b)) * (q + bumps * (i % 10 < 5)) + a * w) for q, w in outline]
    ob = solid(name, P, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)], m, False); b = ob.modifiers.new("b", "BEVEL"); b.width = .5; b.segments = 2; b.limit_method = "ANGLE"; return a, u, v
CA, CX = (-86, 0, -14), (1, 0, .30); a_, u_, v_ = turned("collar", CA, CX, [(47, -11), (52, -13), (55, -10), (53.4, -7), (53.4, 7), (55, 10), (52, 13), (47, 11)], GOLD); [turned("edge", np.array(CA) + a_ * w, CX, [(53.6 + 2.6 * math.cos(q), 2.6 * math.sin(q)) for q in np.arange(0, 6.28, .7)], GOLD) for w in (-11, 11)]
sys.path.insert(0, os.path.join(HERE, "../../games/monsters")); import forge        # the chains of the other monsters
CH = forge.Hard(); CH.mats["gold"] = GOLD
for i in range(12):
    b = 2 * math.pi * i / 12; w = u_ * math.cos(b) + v_ * math.sin(b); p = np.array(CA) + w * 53.6; t = np.cross(a_, w)
    solid("rune", [tuple(p + a_ * x * 4.6 + t * y * 3 + w * z) for x, y, z in ((-1, 0, -.4), (0, -1, -.4), (1, 0, -.4), (0, 1, -.4), (0, 0, 2.6))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], RUNE, False)
ENDS = ((math.radians(100), (-190, -330, 60)), (math.radians(-100), (-190, 330, 60)), (math.radians(150), (-40, -230, -190)), (math.radians(-150), (-40, 230, -190)))
for b, to in ENDS if GAME else ((math.radians(100), (-190, -330, 60)), (math.radians(-100), (-190, 330, 60)), (math.radians(150), (-40, -230, -300)), (math.radians(35), (-330, -120, 330))): w = u_ * math.cos(b) + v_ * math.sin(b); CH.chain(np.array(CA) + w * 53, to, 6.4, w, .03)
forge.check("dragon", CH, V + Nn * D[:, None], Q)
if GAME: exec(compile(open(os.path.join(HERE, "../../games/dragon/bake_head.py"), encoding="utf8").read(), "bake_head.py", "exec"))
# ---------------------------------------------------------------- picture
S.render.engine = "CYCLES"; S.cycles.samples = 72; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 1280, 860; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
try:
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try: p.compute_device_type = kind; p.get_devices()
        except TypeError: continue
        if any(d.type == kind for d in p.devices): [setattr(d, "use", d.type == kind) for d in p.devices]; S.cycles.device = "GPU"; print("GPU", kind); break
except Exception as e: print("cpu", e)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .025, .05, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
from mathutils import Vector
def area(at, to, e, size, col): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = col; q = bpy.data.objects.new("a", l); q.location = at; q.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(q)
area((230, -190, 260), (20, 0, 0), 2.3e6, 90, (1, .88, .72)); area((-160, 260, 220), (-30, 0, 20), 3.4e6, 110, (.50, .66, 1)); area((200, 160, -120), (30, 0, -20), 1.2e5, 160, (1, .55, .35)); area((-40, -330, 40), (-60, 0, 0), 2.4e5, 200, (.6, .7, 1))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 50; cam.data.clip_end = 9000; mid = Vector((-14, 2, 12)); at = Vector((390, -215, 6) if VIEW == "front" else (90, -480, 60)); cam.location = mid + at; cam.rotation_euler = (-at).to_track_quat("-Z", "Y").to_euler(); S.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("done", f"{time.time() - T0:.0f} s")

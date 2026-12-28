"""The SNES room: a TV made of small models, two controllers, a screen with buttons to change the cartridge.
    python build_snes_console.py [--script] [--simple] [--live] [--roms FOLDER]        then build.sh in this folder does the rest
--script = only the script with the cartridges (no map build needed), --simple = no second layer of pieces: half as many models, letters less sharp
Your own games: put .sfc or .smc files into the folder roms next to this file. They go INTO the script of the map. Never publish a map with games that are not yours."""
import base64, json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "sky_islands", "games"))
import common
common.CS2 = os.environ.get("CS2_PATH") or common.CS2; common.ADDON = "snes_console"; common.HERE = os.path.join(H, "..")          # CS2_PATH: when Steam is not in its usual place
common.OUT = os.environ.get("SNES_OUT") or os.path.join(common.CS2, "content", "csgo_addons", common.ADDON); common.GAME = os.path.join(common.CS2, "game", "csgo_addons", common.ADDON); common.TEMPLATE = os.environ.get("SNES_TEMPLATE") or os.path.join(common.CS2, "content", "csgo_addons", "addon_template")
if os.environ.get("SNES_OUT"): os.environ["GAMES_OUT"] = common.OUT
from common import *
SIMPLE = "--simple" in sys.argv; PATTERNS = json.load(open(os.path.join(H, "console", "patterns.json"))); BACKS, FRONTS = PATTERNS["backs"], PATTERNS["fronts"]
DARK, WALL, FLOOR, WOOD, WHITE, BLACK = (M(n) for n in ("dark", "snes_wall", "snes_floor", "snes_wood", "white", "snes_black")); CLIP = "materials/tools/toolsplayerclip.vmat"
W, D, TOP = 320, 256, 256                       # half width and half depth of the room, its height
CX, CZ = 3.5, 3.0                                 # one cell: 64 x 56 of them are 224 x 168, that is 4 to 3 like a real TV
TV = (0, D - 14, 132); SCREEN = TV[1] - 6         # middle of the TV, and where its pieces are
CAMERA = [0, SCREEN - 158, 128]                   # the TV and the help at its sides fill the view
ROWS = 8

# ---------------------------------------------------------------- the cartridges
def cartridges():
    folder = sys.argv[sys.argv.index("--roms") + 1] if "--roms" in sys.argv else os.path.join(H, "roms"); own = os.path.join(common.OUT, "star_catch.sfc"); os.makedirs(common.OUT, exist_ok=True); subprocess.run(["node", os.path.join(H, "cartridge", "star_catch.mjs"), own], check=True); files = [("STAR CATCH", own)]
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not f.lower().endswith((".sfc", ".smc")): continue
        size = os.path.getsize(os.path.join(folder, f))
        if not 0x8000 <= size <= 0x800200: print("LEFT OUT, not the size of a cartridge:", f); continue
        files.append(("".join(c if " " <= c <= "~" else "?" for c in os.path.splitext(f)[0]).upper(), os.path.join(folder, f)))
    out = []
    for name, path in files: data = open(path, "rb").read(); out.append(dict(name=name, data=base64.b64encode(data).decode())); print(f"cartridge: {name} ({len(data) // 1024} KB)")
    os.remove(own)
    if len(out) > 1: print(f"NOTE: {len(out) - 1} of your own games are inside this script now. Play with it, do not upload it.")
    return out

# ---------------------------------------------------------------- models: one flat piece with all patterns as skins
MODELDOC = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def piece(name, skins, w=1, h=1):
    """a flat piece that looks to the south. The obj reader wants y up: written as y z x. The picture ends a little before its edge, so the points of the other side never bleed in"""
    a, b, e = CX * w / 2, CZ * h / 2, .03; P = [(-a, 0, -b, e, e), (a, 0, -b, 1 - e, e), (a, 0, b, 1 - e, 1 - e), (-a, 0, b, e, 1 - e)]; d = os.path.join(common.OUT, "models", "snes_console"); os.makedirs(d, exist_ok=True); path = lambda s: f"materials/snes_console/{s}.vmat"
    open(os.path.join(d, name + ".obj"), "w", newline="\n").write("\n".join(["o piece"] + [f"v {y:.4f} {z:.4f} {x:.4f}" for x, y, z, u, v in P] + [f"vt {u:.4f} {v:.4f}" for x, y, z, u, v in P] + ["vn -1 0 0", "usemtl piece", "f 1/1/1 2/2/1 3/3/1", "f 1/1/1 3/3/1 4/4/1"]) + "\n")
    groups = f'{{ _class = "DefaultMaterialGroup" remaps = [ {{ from = "piece.vmat" to = "{path(skins[0])}" }} ] use_global_default = false global_default_material = "" }},\n' + "".join(f'{{ _class = "MaterialGroup" name = "skin{i}" remaps = [ {{ from = "{path(skins[0])}" to = "{path(s)}" }} ] }},\n' for i, s in enumerate(skins) if i)
    open(os.path.join(d, name + ".vmdl"), "w", newline="\n").write(MODELDOC + '{\n rootNode =\n {\n  _class = "RootNode"\n  children =\n  [\n   { _class = "MaterialGroupList" children = [\n' + groups + f' ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/snes_console/{name}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
def pieces():
    import numpy as np; from PIL import Image
    d = os.path.join(common.OUT, "materials", "snes_console"); os.makedirs(d, exist_ok=True); big = lambda a: Image.fromarray(np.kron(np.array(a, "u1").reshape(4, 4), np.ones((16, 16), "u1")))          # 16 x 16 for every point: stays sharp when the picture is compressed
    head = '"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"F_RENDER_BACKFACES"\t\t"1"\n'
    for i, h in enumerate(BACKS): big([int(h[k:k + 2], 16) for k in range(0, 32, 2)]).convert("RGB").save(os.path.join(d, f"b{i}_color.png")); put(f"materials/snes_console/b{i}.vmat", head + f'\t"F_BLEND_MODE"\t\t"0"\n\t"TextureColor"\t\t"materials/snes_console/b{i}_color.png"\n}}\n')
    piece("back", [f"b{i}" for i in range(len(BACKS))]); piece("wide", ["b0"], 8, 2)          # wide: one plain piece in place of 8 x 2 cells
    if SIMPLE: return
    for i, m in enumerate(FRONTS + [0]): big([255 * (m >> k & 1) for k in range(16)]).save(os.path.join(d, f"f{i}_trans.png")); put(f"materials/snes_console/f{i}.vmat", head + f'\t"F_BLEND_MODE"\t\t"2"\n\t"TextureColor"\t\t"[1.000000 1.000000 1.000000 1.000000]"\n\t"TextureTranslucency"\t\t"materials/snes_console/f{i}_trans.png"\n}}\n')
    piece("front", [f"f{i}" for i in range(len(FRONTS) + 1)])

# ---------------------------------------------------------------- the room
def room(g):
    g.block((-W, -D, -16), (W, D, 0), FLOOR); g.block((-W, -D, TOP), (W, D, TOP + 16), DARK)
    for lo, hi in (((-W - 16, -D, -16), (-W, D, TOP + 16)), ((W, -D, -16), (W + 16, D, TOP + 16)), ((-W - 16, D, -16), (W + 16, D + 16, TOP + 16)), ((-W - 16, -D - 16, -16), (W + 16, -D, TOP + 16))): g.block(lo, hi, WALL)
    x, z = CX * 32, CZ * 28; y = SCREEN; b = 10          # the TV: a black plate behind the pieces and a frame around them
    g.block((-x - b, y + 2, TV[2] - z - b), (x + b, D, TV[2] + z + b), BLACK)
    for lo, hi in (((-x - b, y - 5, TV[2] + z + .5), (x + b, y + 2, TV[2] + z + b)), ((-x - b, y - 5, TV[2] - z - b), (x + b, y + 2, TV[2] - z - .5)), ((-x - b, y - 5, TV[2] - z - .5), (-x - .5, y + 2, TV[2] + z + .5)), ((x + .5, y - 5, TV[2] - z - .5), (x + b, y + 2, TV[2] + z + .5))): g.block(lo, hi, DARK)
    base = dict(classname="prop_dynamic", solid=0, disableshadows=1, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, renderamt=255)
    for i in range(64 * 56):
        at = ((i % 64 - 31.5) * CX, y, TV[2] + (27.5 - i // 64) * CZ); g.b.point({**base, "targetname": f"back_{i}", "model": "models/snes_console/back.vmdl", "StartDisabled": 0, "rendercolor": "16 18 60"}, at)
        if not SIMPLE: g.b.point({**base, "targetname": f"front_{i}", "model": "models/snes_console/front.vmdl", "StartDisabled": 1, "skin": len(FRONTS), "rendercolor": "255 255 255"}, (at[0], at[1] - .1, at[2]))
    # the wide ones lie a little behind the small ones: for a moment both are there
    for i in range(8 * 28): g.b.point({**base, "targetname": f"wide_{i}", "model": "models/snes_console/wide.vmdl", "StartDisabled": 1, "rendercolor": "16 18 60"}, ((i % 8 - 3.5) * CX * 8, y + .15, TV[2] + (13.5 - i // 8) * CZ * 2))
    # the console on its table. Nobody can walk between the table and the TV, so nobody stands in the picture
    g.block((-170, 78, 0), (170, 118, 36), WOOD); g.block((-34, 84, 36), (34, 114, 46), M("snes_grey")); g.block((-15, 92, 46), (15, 104, 58), M("snes_cart")); g.block((-28, 86, 46), (-20, 90, 48), M("snes_violet")); g.block((20, 86, 46), (28, 90, 48), M("snes_violet")); g.block((-W, 78, 0), (W, 82, TOP), CLIP)
    seats = []
    for i, sx in enumerate((-80, 80)):
        g.block((sx - 15, 84, 36), (sx + 15, 98, 40), M("snes_grey")); g.brush(f"pad_{i}", [g.cube((sx - 6, 86, 40), (sx + 6, 96, 44), WHITE)], solid=False, color=("255 80 80", "90 150 255")[i], at=(sx, 91, 42)); g.text(f"E: PLAYER {i + 1}", (sx, 90, 58), 270, .16, "255 230 140 255", f"seat_{i}", 60); seats.append(dict(at=[sx, 91, 42]))
    g.text("", (0, y - 6, TV[2] - z - 22), 270, .16, "255 230 140 255", "tv_note", 60)
    left = ["W A S D", "D-PAD", "", "CTRL", "R", "", "SHIFT", "L"]; right = ["SPACE", "B", "", "LEFT MOUSE", "Y", "", "RIGHT MOUSE", "A", "", "R", "X"]; below = "F: START        TAB: SELECT        E: LEAVE"
    for side, lines in ((-1, left), (1, right)):
        for k, t in enumerate(lines):
            if t: g.text(t, (side * (x + 42), D - 1, TV[2] + 60 - 11 * k), 270, .11, "255 255 255 255" if k % 3 == 0 else "255 210 90 255", "", 60)
    g.text(below, (0, y - 6, TV[2] + z + 14), 270, .12, "255 255 255 255", "", 60)
    # the shop screen on the wall to the right, with six buttons under it
    sx, sy = W - 6, -70; g.block((sx, sy - 100, 72), (W, sy + 100, 206), BLACK); line = lambda t, z_, name, px, col, off=0: g.text(t, (sx - 1, sy + off, z_), 180, px, col, name, 60)
    line("CARTRIDGES", 197, "", .17, "255 230 140 255")
    for k in range(ROWS): line(" ", 183 - 10 * k, f"shop_{k}", .11, "255 255 255 255", 26); line(" ", 183 - 10 * k, f"mark_{k}", .085, "150 220 255 255", -66)
    line(" ", 98, "shop_state", .11, "140 255 160 255"); line(" ", 86, "shop_rate", .09, "190 190 205 255"); buttons = []
    for k, (n, t, col) in enumerate((("up", "UP", "255 215 90"), ("down", "DOWN", "255 215 90"), ("insert", "INSERT", "90 230 120"), ("eject", "EJECT", "255 100 90"), ("reset", "RESET", "255 150 70"), ("rate", "PICTURES", "120 170 255"))):
        by = sy + 80 - 32 * k; g.brush(f"button_{n}", [g.cube((W - 8, by - 8, 48), (W, by + 8, 60), WHITE)], solid=False, color=col, at=(W - 4, by, 54)); line(t, 65, "", .085, "255 255 255 255", by - sy); buttons.append(dict(id=n, at=[W - 8, by, 54]))
    for q in ((-170, -90), (170, -90), (-170, 40), (170, 40)): g.lamp((*q, 226), 420, 900, "255 236 214", "", "--live" in sys.argv)          # --live: lamps that need no baking
    g.b.probe((-W, -D, 0), (W, D, TOP), 48); g.b.cubemap((0, -40, 90), (-W, -D, 0), (W, D, TOP), 1); g.sound("click", "ui/menu_accept", 700, .5, 1.)
    spawns = [(px, py, 4, 90) for py in (-210, -150) for px in range(-250, 251, 50)]; return seats, buttons, spawns

if __name__ == "__main__":
    g = Game("snes_console"); g.watch = (-W + 30, -D + 30, 190); seats, buttons, spawns = room(g)
    if "--script" not in sys.argv:
        lit("dark", (34, 34, 40), line=1); lit("snes_wall", (112, 104, 142), line=.9); lit("snes_floor", (70, 58, 60), line=.85, every=128, surface="carpet"); lit("snes_wood", (120, 78, 46), line=.92, every=64, surface="wood"); lit("snes_grey", (188, 186, 196), line=1); lit("snes_violet", (98, 82, 160), line=1); lit("snes_cart", (120, 120, 128), line=1); glow("snes_black", (.004, .004, .006)); glow("white"); pieces()
    g.finish(dict(patterns=PATTERNS, camera=CAMERA, seats=seats, buttons=buttons, rows=ROWS, roms=cartridges()), spawns[:11], spawns[11:])

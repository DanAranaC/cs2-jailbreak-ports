"""The room with the big Game Boy Color: a screen made of small models, a controller, a screen with buttons to change the cartridge.
    python build_gameboy_color_console.py [--script] [--live] [--roms FOLDER] [--publish]        then build.sh in this folder does the rest
--publish = for the Workshop: only our own cartridges and the games in roms/publish (made by yourself, or with the permission of their author), and no speed test in the chat
--script = only the script with the cartridges (no map build needed)
Your own games: put .gb and .gbc files into the folder roms next to this file. They go INTO the script of the map. Never publish a map with games that are not yours."""
import base64, json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "sky_islands", "games"))
import common
common.CS2 = os.environ.get("CS2_PATH") or common.CS2; common.ADDON = "gameboy_color_console"; common.HERE = os.path.join(H, "..")          # CS2_PATH: when Steam is not in its usual place
common.OUT = os.environ.get("GAMEBOY_COLOR_OUT") or os.path.join(common.CS2, "content", "csgo_addons", common.ADDON); common.GAME = os.path.join(common.CS2, "game", "csgo_addons", common.ADDON); common.TEMPLATE = os.environ.get("GAMEBOY_COLOR_TEMPLATE") or os.path.join(common.CS2, "content", "csgo_addons", "addon_template")
if os.environ.get("GAMEBOY_COLOR_OUT"): os.environ["GAMES_OUT"] = common.OUT
from common import *
PATTERNS = json.load(open(os.path.join(H, "console", "patterns.json"))); OLD = json.load(open(os.path.join(H, "..", "gameboy_console", "console", "patterns.json"))); GREYS = (255, 173, 92, 26)          # the patterns of the Game Boy map, for old games in grey or green
SHADES = (0, 255, 140, 51)          # brightness of the numbers in a pattern: see through, the color, and two darker ones (SHADE in console/picture.js)
DARK, WALL, FLOOR, WOOD, WHITE, BLACK, BODY, KEYS_, ROUND = (M(n) for n in ("dark", "gb_wall", "gb_floor", "gb_wood", "white", "gb_black", "gb_body", "gb_keys", "gb_round")); CLIP = "materials/tools/toolsplayerclip.vmat"
W, D, TOP = 320, 256, 288                       # half width and half depth of the room, its height
C = 4.5                                          # one cell: 40 x 36 of them are 180 x 162
TV = (0, D - 14, 172); SCREEN = TV[1] - 6         # middle of the screen, and where its pieces are
CAMERA = [0, SCREEN - 140, TV[2]]                 # the screen and the help at its sides fill the view
ROWS = 8

# ---------------------------------------------------------------- the cartridges
def cartridges():
    folder = sys.argv[sys.argv.index("--roms") + 1] if "--roms" in sys.argv else os.path.join(H, "roms"); own = os.path.join(common.OUT, "seed_drift.gbc"); os.makedirs(common.OUT, exist_ok=True); old = own[:-1]; files = [("SEED DRIFT", own), ("SEED DRIFT, OLD ONE", old)]          # in color, and the one of the first Game Boy
    for f, made in (("..", "gameboy_console", "cartridge", "seed_drift.mjs"), old), (("cartridge", "seed_drift.mjs"), own): subprocess.run(["node", os.path.join(H, *f), made], check=True)
    share, public = os.path.join(folder, "publish"), "--publish" in sys.argv; found = [os.path.join(d, f) for d in ([share] if public else [share, folder]) if os.path.isdir(d) for f in sorted(os.listdir(d))]
    for file in found:
        f = os.path.basename(file)
        if not f.lower().endswith((".gb", ".gbc")): continue
        size = os.path.getsize(file)
        if not 0x8000 <= size <= 0x800000: print("LEFT OUT, not the size of a cartridge:", f); continue
        files.append(("".join(c if " " <= c <= "~" else "?" for c in os.path.splitext(f)[0]).upper(), file))
    out = []
    for name, path in files: data = open(path, "rb").read(); out.append(dict(name=name, data=base64.b64encode(data).decode())); print(f"cartridge: {name} ({len(data) // 1024} KB)")
    os.remove(own); os.remove(old)
    if public: print(f"FOR THE WORKSHOP: {len(out)} cartridges, see the list above. Everybody gets them")
    elif len(out) > 2: print(f"NOTE: {len(out) - 2} of your own games are inside this script now. Play with it, do not upload it.")
    return out

# ---------------------------------------------------------------- models: one flat piece with all patterns as skins
MODELDOC = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def piece(name, skins):
    """a flat piece that looks to the south. The obj reader wants y up: written as y z x. The picture ends a little before its edge, so the points of the other side never bleed in"""
    a, b, e = C / 2, C / 2, .03; P = [(-a, 0, -b, e, e), (a, 0, -b, 1 - e, e), (a, 0, b, 1 - e, 1 - e), (-a, 0, b, e, 1 - e)]; d = os.path.join(common.OUT, "models", "gameboy_color_console"); os.makedirs(d, exist_ok=True); path = lambda s: f"materials/gameboy_color_console/{s}.vmat"
    open(os.path.join(d, name + ".obj"), "w", newline="\n").write("\n".join(["o piece"] + [f"v {y:.4f} {z:.4f} {x:.4f}" for x, y, z, u, v in P] + [f"vt {u:.4f} {v:.4f}" for x, y, z, u, v in P] + ["vn -1 0 0", "usemtl piece", "f 1/1/1 2/2/1 3/3/1", "f 1/1/1 3/3/1 4/4/1"]) + "\n")
    groups = f'{{ _class = "DefaultMaterialGroup" remaps = [ {{ from = "piece.vmat" to = "{path(skins[0])}" }} ] use_global_default = false global_default_material = "" }},\n' + "".join(f'{{ _class = "MaterialGroup" name = "skin{i}" remaps = [ {{ from = "{path(skins[0])}" to = "{path(s)}" }} ] }},\n' for i, s in enumerate(skins) if i)
    open(os.path.join(d, name + ".vmdl"), "w", newline="\n").write(MODELDOC + '{\n rootNode =\n {\n  _class = "RootNode"\n  children =\n  [\n   { _class = "MaterialGroupList" children = [\n' + groups + f' ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/gameboy_color_console/{name}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
def pieces():
    import numpy as np; from PIL import Image
    d = os.path.join(common.OUT, "materials", "gameboy_color_console"); os.makedirs(d, exist_ok=True); big = lambda v: Image.fromarray(np.kron(np.array(v, "u1").reshape(4, 4), np.ones((16, 16), "u1"))).convert("RGB")          # 16 x 16 for every point: stays sharp when the picture is compressed
    head = '"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"F_RENDER_BACKFACES"\t\t"1"\n'
    for i, p in enumerate(OLD["patterns"]): big([GREYS[int(c)] for c in p]).save(os.path.join(d, f"g{i}_color.png")); put(f"materials/gameboy_color_console/g{i}.vmat", head + f'\t"F_BLEND_MODE"\t\t"0"\n\t"TextureColor"\t\t"materials/gameboy_color_console/g{i}_color.png"\n}}\n')
    assert set(OLD["patterns"][0]) == {"0"}          # skin 0 of the back is all white: the plain one for color
    for i, p in enumerate(PATTERNS["patterns"]):
        v = [SHADES[int(c)] for c in p]; near = lambda k: min((abs(k % 4 - q % 4) + abs(k // 4 - q // 4), -v[q], v[q]) for q in range(16) if v[q])[2] if any(v) else 255          # see-through points get the shade of their neighbor, so no other shade shows at the edge
        big([c or near(k) for k, c in enumerate(v)]).save(os.path.join(d, f"p{i}_color.png")); big([255 if c else 0 for c in v]).save(os.path.join(d, f"p{i}_trans.png"))
        put(f"materials/gameboy_color_console/p{i}.vmat", head + f'\t"F_BLEND_MODE"\t\t"2"\n\t"TextureColor"\t\t"materials/gameboy_color_console/p{i}_color.png"\n\t"TextureTranslucency"\t\t"materials/gameboy_color_console/p{i}_trans.png"\n}}\n')
    piece("back", [f"g{i}" for i in range(len(OLD["patterns"]))]); piece("front", [f"p{i}" for i in range(len(PATTERNS["patterns"]))])

# ---------------------------------------------------------------- the room
def room(g):
    g.block((-W, -D, -16), (W, D, 0), FLOOR); g.block((-W, -D, TOP), (W, D, TOP + 16), DARK)
    for lo, hi in (((-W - 16, -D, -16), (-W, D, TOP + 16)), ((W, -D, -16), (W + 16, D, TOP + 16)), ((-W - 16, D, -16), (W + 16, D + 16, TOP + 16)), ((-W - 16, -D - 16, -16), (W + 16, -D, TOP + 16))): g.block(lo, hi, WALL)
    x, z = C * 20, C * 18; y = SCREEN; b = 9          # the big handheld: its body, a dark frame around the screen, a black plate behind the pieces, keys under it
    g.block((-x - 18, y + 4, 36), (x + 18, D, TV[2] + z + 14), BODY); g.block((-x - .5, y + 2, TV[2] - z - .5), (x + .5, y + 4, TV[2] + z + .5), BLACK)
    for lo, hi in (((-x - b, y - 3, TV[2] + z + .5), (x + b, y + 4, TV[2] + z + b)), ((-x - b, y - 3, TV[2] - z - b), (x + b, y + 4, TV[2] - z - .5)), ((-x - b, y - 3, TV[2] - z - .5), (-x - .5, y + 4, TV[2] + z + .5)), ((x + .5, y - 3, TV[2] - z - .5), (x + b, y + 4, TV[2] + z + .5))): g.block(lo, hi, DARK)
    for lo, hi, m in (((-74, y - 1, 48), (-46, y + 4, 56), KEYS_), ((-64, y - 1, 38), (-56, y + 4, 66), KEYS_), ((44, y - 1, 39), (57, y + 4, 52), ROUND), ((64, y - 1, 49), (77, y + 4, 62), ROUND), ((-17, y - 1, 41), (-3, y + 4, 45), KEYS_), ((3, y - 1, 41), (17, y + 4, 45), KEYS_)): g.block(lo, hi, m)
    for i in range(40 * 36):          # the piece in front is a little closer to the players
        for name, off in (("back", 0), ("front", .1)): g.b.point(dict(classname="prop_dynamic", solid=0, disableshadows=1, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, renderamt=255, targetname=f"{name}_{i}", model=f"models/gameboy_color_console/{name}.vmdl", StartDisabled=0, rendercolor="24 24 80"), ((i % 40 - 19.5) * C, y - off, TV[2] + (17.5 - i // 40) * C))
    # the table with the controller. Nobody can walk between the table and the screen, so nobody stands in the picture
    g.block((-90, 78, 0), (90, 118, 36), WOOD); g.block((-W, 78, 0), (W, 82, TOP), CLIP); g.block((-15, 84, 36), (15, 98, 40), BODY); g.brush("pad_0", [g.cube((-6, 86, 40), (6, 96, 44), WHITE)], solid=False, color="90 230 120", at=(0, 91, 42)); g.text("E: PLAY", (0, 90, 54), 270, .16, "255 230 140 255", "seat_0", 60); seats = [dict(at=[0, 91, 42])]
    g.text("", (0, y - 6, TV[2] - z - 20), 270, .12, "240 236 255 255", "tv_note", 60)
    for side, lines in ((-1, ["W A S D", "D-PAD", "", "TAB", "SELECT", "", "E", "LEAVE"]), (1, ["LEFT MOUSE", "B", "", "RIGHT MOUSE", "OR SPACE", "A", "", "F", "START"])):
        for k, t in enumerate(lines):
            if t: g.text(t, (side * (x + 52), D - 1, TV[2] + 40 - 11 * k), 270, .11, "255 210 90 255" if t in ("D-PAD", "SELECT", "B", "A", "START", "LEAVE") else "255 255 255 255", "", 60)
    for t, tx in (("TAB: SELECT", -28), ("F: START", 24)): g.text(t, (tx, y - 1, 52), 270, .06, "240 236 255 255", "", 60)          # over the two small keys of the big handheld, for who stands in the room
    # the shop screen on the wall to the right, with seven buttons under it
    sx, sy = W - 6, -70; g.block((sx, sy - 116, 72), (W, sy + 116, 218), BLACK); line = lambda t, z_, name, px, col, off=0: g.text(t, (sx - 1, sy + off, z_), 180, px, col, name, 60)
    line("CARTRIDGES", 208, "", .17, "255 230 140 255")
    for k in range(ROWS): line(" ", 193 - 10 * k, f"shop_{k}", .11, "255 255 255 255", 30); line(" ", 193 - 10 * k, f"mark_{k}", .085, "150 220 255 255", -76)
    line(" ", 109, "shop_state", .11, "140 255 160 255"); line(" ", 97, "shop_rate", .085, "190 190 205 255"); line(" ", 86, "shop_screen", .085, "190 190 205 255"); buttons = []
    for k, (n, t, col) in enumerate((("up", "UP", "255 215 90"), ("down", "DOWN", "255 215 90"), ("insert", "INSERT", "90 230 120"), ("eject", "EJECT", "255 100 90"), ("reset", "RESET", "255 150 70"), ("rate", "PICTURES", "120 170 255"), ("color", "OLD GAMES", "120 170 255"))):
        by = sy + 98 - 28 * k; g.brush(f"button_{n}", [g.cube((W - 8, by - 7, 48), (W, by + 7, 60), WHITE)], solid=False, color=col, at=(W - 4, by, 54)); line(t, 65, "", .075, "255 255 255 255", by - sy); buttons.append(dict(id=n, at=[W - 8, by, 54]))
    for q in ((-170, -90), (170, -90), (-170, 40), (170, 40)): g.lamp((*q, 256), 420, 900, "255 236 214", "", "--live" in sys.argv)          # --live: lamps that need no baking
    g.b.probe((-W, -D, 0), (W, D, TOP), 48); g.b.cubemap((0, -40, 90), (-W, -D, 0), (W, D, TOP), 1); g.sound("click", "ui/menu_accept", 700, .5, 1.)
    spawns = [(px, py, 4, 90) for py in (-210, -150) for px in range(-250, 251, 50)]; return seats, buttons, spawns

if __name__ == "__main__":
    g = Game("gameboy_color_console"); g.watch = (-W + 30, -D + 30, 190); seats, buttons, spawns = room(g)
    if "--script" not in sys.argv:
        lit("dark", (34, 34, 40), line=1); lit("gb_wall", (128, 142, 160), line=.9); lit("gb_floor", (58, 56, 72), line=.85, every=128, surface="carpet"); lit("gb_wood", (120, 78, 46), line=.92, every=64, surface="wood"); lit("gb_body", (112, 64, 176), line=1); lit("gb_keys", (36, 34, 46), line=1); lit("gb_round", (36, 34, 46), line=1); glow("gb_black", (.004, .004, .006)); glow("white"); pieces()
    g.finish(dict(publish="--publish" in sys.argv, grey=dict(first=OLD["first"], pair=OLD["pair"]), patterns=dict(first=PATTERNS["first"], pair=PATTERNS["pair"], patterns=PATTERNS["patterns"]), camera=CAMERA, seats=seats, buttons=buttons, rows=ROWS, roms=cartridges()), spawns[:11], spawns[11:])

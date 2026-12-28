"""The room with the big Game Boy: a screen made of small models, a controller, a screen with buttons to change the cartridge.
    python build_gameboy_console.py [--script] [--live] [--roms FOLDER]        then build.sh in this folder does the rest
--script = only the script with the cartridges (no map build needed)
Your own games: put .gb files into the folder roms next to this file. They go INTO the script of the map. Never publish a map with games that are not yours."""
import base64, json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "sky_islands", "games"))
import common
common.CS2 = os.environ.get("CS2_PATH") or common.CS2; common.ADDON = "gameboy_console"; common.HERE = os.path.join(H, "..")          # CS2_PATH: when Steam is not in its usual place
common.OUT = os.environ.get("GAMEBOY_OUT") or os.path.join(common.CS2, "content", "csgo_addons", common.ADDON); common.GAME = os.path.join(common.CS2, "game", "csgo_addons", common.ADDON); common.TEMPLATE = os.environ.get("GAMEBOY_TEMPLATE") or os.path.join(common.CS2, "content", "csgo_addons", "addon_template")
if os.environ.get("GAMEBOY_OUT"): os.environ["GAMES_OUT"] = common.OUT
from common import *
PATTERNS = json.load(open(os.path.join(H, "console", "patterns.json"))); GREYS = (255, 173, 92, 26)          # the four greys from light to dark, the script gives them their color
DARK, WALL, FLOOR, WOOD, WHITE, BLACK, BODY, KEYS_, ROUND = (M(n) for n in ("dark", "gb_wall", "gb_floor", "gb_wood", "white", "gb_black", "gb_body", "gb_keys", "gb_round")); CLIP = "materials/tools/toolsplayerclip.vmat"
W, D, TOP = 320, 256, 288                       # half width and half depth of the room, its height
C = 4.5                                          # one cell: 40 x 36 of them are 180 x 162
TV = (0, D - 14, 172); SCREEN = TV[1] - 6         # middle of the screen, and where its pieces are
CAMERA = [0, SCREEN - 140, TV[2]]                 # the screen and the help at its sides fill the view
ROWS = 8

# ---------------------------------------------------------------- the cartridges
def cartridges():
    folder = sys.argv[sys.argv.index("--roms") + 1] if "--roms" in sys.argv else os.path.join(H, "roms"); own = os.path.join(common.OUT, "seed_drift.gb"); os.makedirs(common.OUT, exist_ok=True); subprocess.run(["node", os.path.join(H, "cartridge", "seed_drift.mjs"), own], check=True); files = [("SEED DRIFT", own)]
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not f.lower().endswith((".gb", ".gbc")): continue
        size = os.path.getsize(os.path.join(folder, f))
        if not 0x8000 <= size <= 0x800000: print("LEFT OUT, not the size of a cartridge:", f); continue
        files.append(("".join(c if " " <= c <= "~" else "?" for c in os.path.splitext(f)[0]).upper(), os.path.join(folder, f)))
    out = []
    for name, path in files: data = open(path, "rb").read(); out.append(dict(name=name, data=base64.b64encode(data).decode())); print(f"cartridge: {name} ({len(data) // 1024} KB)")
    os.remove(own)
    if len(out) > 1: print(f"NOTE: {len(out) - 1} of your own games are inside this script now. Play with it, do not upload it.")
    return out

# ---------------------------------------------------------------- models: one flat piece with all patterns as skins
MODELDOC = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def piece(name, skins):
    """a flat piece that looks to the south. The obj reader wants y up: written as y z x. The picture ends a little before its edge, so the points of the other side never bleed in"""
    a, b, e = C / 2, C / 2, .03; P = [(-a, 0, -b, e, e), (a, 0, -b, 1 - e, e), (a, 0, b, 1 - e, 1 - e), (-a, 0, b, e, 1 - e)]; d = os.path.join(common.OUT, "models", "gameboy_console"); os.makedirs(d, exist_ok=True); path = lambda s: f"materials/gameboy_console/{s}.vmat"
    open(os.path.join(d, name + ".obj"), "w", newline="\n").write("\n".join(["o piece"] + [f"v {y:.4f} {z:.4f} {x:.4f}" for x, y, z, u, v in P] + [f"vt {u:.4f} {v:.4f}" for x, y, z, u, v in P] + ["vn -1 0 0", "usemtl piece", "f 1/1/1 2/2/1 3/3/1", "f 1/1/1 3/3/1 4/4/1"]) + "\n")
    groups = f'{{ _class = "DefaultMaterialGroup" remaps = [ {{ from = "piece.vmat" to = "{path(skins[0])}" }} ] use_global_default = false global_default_material = "" }},\n' + "".join(f'{{ _class = "MaterialGroup" name = "skin{i}" remaps = [ {{ from = "{path(skins[0])}" to = "{path(s)}" }} ] }},\n' for i, s in enumerate(skins) if i)
    open(os.path.join(d, name + ".vmdl"), "w", newline="\n").write(MODELDOC + '{\n rootNode =\n {\n  _class = "RootNode"\n  children =\n  [\n   { _class = "MaterialGroupList" children = [\n' + groups + f' ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/gameboy_console/{name}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
def pieces():
    import numpy as np; from PIL import Image
    d = os.path.join(common.OUT, "materials", "gameboy_console"); os.makedirs(d, exist_ok=True)
    for i, p in enumerate(PATTERNS["patterns"]):          # 16 x 16 for every point: stays sharp when the picture is compressed
        Image.fromarray(np.kron(np.array([GREYS[int(c)] for c in p], "u1").reshape(4, 4), np.ones((16, 16), "u1"))).convert("RGB").save(os.path.join(d, f"p{i}_color.png"))
        put(f"materials/gameboy_console/p{i}.vmat", f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"F_RENDER_BACKFACES"\t\t"1"\n\t"F_BLEND_MODE"\t\t"0"\n\t"TextureColor"\t\t"materials/gameboy_console/p{i}_color.png"\n}}\n')
    piece("cell", [f"p{i}" for i in range(len(PATTERNS["patterns"]))])

# ---------------------------------------------------------------- the sharp screen: 72 lines of text for each of the three darker greys, 160 letters wide, on the own screen of who plays
SIZE, LINE = 11, 12          # a letter of 11 px is about 6.6 wide and 12.5 high: two points above each other. A little higher than its line, otherwise thin lines shine through (seen in a browser)
def sharp():
    lines = "".join(f'<Label id="l{g}_{k}" class="L G{g} T{k}" text="{{s:l{g}_{k}}}" />' for g in range(3) for k in range(72)); looks = (("#cedc88", "#8c955c", "#4a4f31", "#15160e"), ("#e8ece2", "#9da099", "#545551", "#181817"), ("#ffbe5a", "#ad813d", "#5c4420", "#1a1309"))          # as COLORS in screen.js times GREYS
    help_ = '<Label class="H" text="W A S D: D-PAD   LEFT MOUSE: B   RIGHT MOUSE OR SPACE: A   F: START   TAB: SELECT   E: LEAVE" />'
    xml = f'<root>\n\t<styles><include src="file://{{resources}}/styles/custom_game/gameboy_console.css" /></styles>\n\t<Panel class="Root" hittest="false"><Panel id="gb" class="Gb Off Color0" hittest="false"><Panel class="S" hittest="false">{lines}</Panel>{help_}</Panel></Panel>\n</root>\n'
    css = f""".Root {{ width: 100%; height: 100%; }}
.Gb {{ width: 100%; height: 100%; background-color: #000000; }}
.Gb.Off {{ visibility: collapse; }}
.S {{ width: {160 * SIZE * 6 // 10}px; height: {72 * LINE}px; horizontal-align: center; margin-top: 90px; }}
.L {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', 'Noto Mono', 'Courier New', 'Consolas', monospace; font-size: {SIZE}px; white-space: nowrap; horizontal-align: center; }}
.H {{ horizontal-align: center; margin-top: 40px; font-size: 20px; color: #aab0c0; }}
""" + "".join(f".T{k} {{ margin-top: {k * LINE}px; }}\n" for k in range(72)) + "".join(f".Color{i} .S {{ background-color: {c[0]}; }}\n" + "".join(f".Color{i} .G{g} {{ color: {c[g + 1]}; }}\n" for g in range(3)) for i, c in enumerate(looks))
    return xml, css

# ---------------------------------------------------------------- the room
def room(g):
    g.block((-W, -D, -16), (W, D, 0), FLOOR); g.block((-W, -D, TOP), (W, D, TOP + 16), DARK)
    for lo, hi in (((-W - 16, -D, -16), (-W, D, TOP + 16)), ((W, -D, -16), (W + 16, D, TOP + 16)), ((-W - 16, D, -16), (W + 16, D + 16, TOP + 16)), ((-W - 16, -D - 16, -16), (W + 16, -D, TOP + 16))): g.block(lo, hi, WALL)
    x, z = C * 20, C * 18; y = SCREEN; b = 9          # the big handheld: its body, a dark frame around the screen, a black plate behind the pieces, keys under it
    g.block((-x - 18, y + 4, 36), (x + 18, D, TV[2] + z + 14), BODY); g.block((-x - .5, y + 2, TV[2] - z - .5), (x + .5, y + 4, TV[2] + z + .5), BLACK)
    for lo, hi in (((-x - b, y - 3, TV[2] + z + .5), (x + b, y + 4, TV[2] + z + b)), ((-x - b, y - 3, TV[2] - z - b), (x + b, y + 4, TV[2] - z - .5)), ((-x - b, y - 3, TV[2] - z - .5), (-x - .5, y + 4, TV[2] + z + .5)), ((x + .5, y - 3, TV[2] - z - .5), (x + b, y + 4, TV[2] + z + .5))): g.block(lo, hi, DARK)
    for lo, hi, m in (((-74, y - 1, 48), (-46, y + 4, 56), KEYS_), ((-64, y - 1, 38), (-56, y + 4, 66), KEYS_), ((44, y - 1, 39), (57, y + 4, 52), ROUND), ((64, y - 1, 49), (77, y + 4, 62), ROUND), ((-17, y - 1, 41), (-3, y + 4, 45), KEYS_), ((3, y - 1, 41), (17, y + 4, 45), KEYS_)): g.block(lo, hi, m)
    for i in range(40 * 36): g.b.point(dict(classname="prop_dynamic", solid=0, disableshadows=1, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, renderamt=255, targetname=f"cell_{i}", model="models/gameboy_console/cell.vmdl", StartDisabled=0, rendercolor="206 220 136"), ((i % 40 - 19.5) * C, y, TV[2] + (17.5 - i // 40) * C))
    # the table with the controller. Nobody can walk between the table and the screen, so nobody stands in the picture
    g.block((-90, 78, 0), (90, 118, 36), WOOD); g.block((-W, 78, 0), (W, 82, TOP), CLIP); g.block((-15, 84, 36), (15, 98, 40), BODY); g.brush("pad_0", [g.cube((-6, 86, 40), (6, 96, 44), WHITE)], solid=False, color="90 230 120", at=(0, 91, 42)); g.text("E: PLAY", (0, 90, 54), 270, .16, "255 230 140 255", "seat_0", 60); seats = [dict(at=[0, 91, 42])]
    g.text("", (0, y - 6, TV[2] - z - 20), 270, .12, "40 44 60 255", "tv_note", 60)
    for side, lines in ((-1, ["W A S D", "D-PAD"]), (1, ["LEFT MOUSE", "B", "", "RIGHT MOUSE", "OR SPACE", "A"])):
        for k, t in enumerate(lines):
            if t: g.text(t, (side * (x + 52), D - 1, TV[2] + 40 - 11 * k), 270, .11, "255 210 90 255" if len(t) == 1 or t == "D-PAD" else "255 255 255 255", "", 60)
    g.text("F: START        TAB: SELECT        E: LEAVE", (0, D - 1, TV[2] + z + 18), 270, .1, "255 255 255 255", "", 60)
    # the shop screen on the wall to the right, with eight buttons under it
    sx, sy = W - 6, -70; g.block((sx, sy - 116, 72), (W, sy + 116, 218), BLACK); line = lambda t, z_, name, px, col, off=0: g.text(t, (sx - 1, sy + off, z_), 180, px, col, name, 60)
    line("CARTRIDGES", 208, "", .17, "255 230 140 255")
    for k in range(ROWS): line(" ", 193 - 10 * k, f"shop_{k}", .11, "255 255 255 255", 30); line(" ", 193 - 10 * k, f"mark_{k}", .085, "150 220 255 255", -76)
    line(" ", 109, "shop_state", .11, "140 255 160 255"); line(" ", 97, "shop_rate", .085, "190 190 205 255"); line(" ", 86, "shop_screen", .085, "190 190 205 255"); buttons = []
    for k, (n, t, col) in enumerate((("up", "UP", "255 215 90"), ("down", "DOWN", "255 215 90"), ("insert", "INSERT", "90 230 120"), ("eject", "EJECT", "255 100 90"), ("reset", "RESET", "255 150 70"), ("rate", "PICTURES", "120 170 255"), ("color", "COLOR", "120 170 255"), ("sharp", "SCREEN", "200 130 255"))):
        by = sy + 98 - 28 * k; g.brush(f"button_{n}", [g.cube((W - 8, by - 7, 48), (W, by + 7, 60), WHITE)], solid=False, color=col, at=(W - 4, by, 54)); line(t, 65, "", .075, "255 255 255 255", by - sy); buttons.append(dict(id=n, at=[W - 8, by, 54]))
    for q in ((-170, -90), (170, -90), (-170, 40), (170, 40)): g.lamp((*q, 256), 420, 900, "255 236 214", "", "--live" in sys.argv)          # --live: lamps that need no baking
    g.hud("gameboy_console", *sharp()); g.b.probe((-W, -D, 0), (W, D, TOP), 48); g.b.cubemap((0, -40, 90), (-W, -D, 0), (W, D, TOP), 1); g.sound("click", "ui/menu_accept", 700, .5, 1.)
    spawns = [(px, py, 4, 90) for py in (-210, -150) for px in range(-250, 251, 50)]; return seats, buttons, spawns

if __name__ == "__main__":
    g = Game("gameboy_console"); g.watch = (-W + 30, -D + 30, 190); seats, buttons, spawns = room(g)
    if "--script" not in sys.argv:
        lit("dark", (34, 34, 40), line=1); lit("gb_wall", (96, 120, 126), line=.9); lit("gb_floor", (62, 66, 60), line=.85, every=128, surface="carpet"); lit("gb_wood", (120, 78, 46), line=.92, every=64, surface="wood"); lit("gb_body", (226, 214, 180), line=1); lit("gb_keys", (40, 70, 78), line=1); lit("gb_round", (222, 120, 60), line=1); glow("gb_black", (.004, .004, .006)); glow("white"); pieces()
    g.finish(dict(patterns=dict(first=PATTERNS["first"], pair=PATTERNS["pair"], patterns=len(PATTERNS["patterns"])), camera=CAMERA, seats=seats, buttons=buttons, rows=ROWS, roms=cartridges()), spawns[:11], spawns[11:])

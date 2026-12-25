"""Creates the map three_games in the addon jail_ramp_test: Simon, 9 Colors and the Dodge course of jb_undertale at their original coordinates.
    python build_three_games.py      then  templates\\BUILD_MAP.bat jail_ramp_test three_games good
Also writes the script, colors and sounds of the map. Rewrites the .vmap: close it in Hammer first. With --script only the script, colors and sounds are written: no build needed."""
import json, math, os, re, struct, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "..", "..", "tools")]
from meshgen import *
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON, MAP = "jail_ramp_test", "three_games"
OUT = os.path.join(CS2, "content", "csgo_addons", ADDON); C = os.path.join(OUT, "maps")
b = Builder(os.path.join(CS2, "content", "csgo_addons", "addon_template", "maps", "xxx_mapname_xxx.vmap")); E = b.E
b.keep({"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match", "info_player_terrorist", "info_player_counterterrorist"})

# ---- colors that glow by themselves (own materials), and gray Valve materials for walls
RGB = dict(green=(0, .8, .1), red=(.95, .05, .05), blue=(.05, .2, 1), yellow=(1, .85, 0), orange=(1, .42, 0), purple=(.6, .15, .8), white=(.95, .95, .95), black=(.01, .01, .01), brown=(.35, .17, .05),
           darkgreen=(0, .28, .04), darkred=(.35, .02, .02), darkblue=(.02, .07, .4), darkyellow=(.38, .3, 0), lava=(1, .3, .02), beam=(1, .05, .1), wood=(.5, .3, .12), dark=(.08, .08, .1))
G = {k: f"materials/three_games/{k}.vmat" for k in RGB}
WALL, FLOOR, GLASS, LADDER = "materials/dev/reflectivity_50.vmat", "materials/dev/graygrid.vmat", "materials/ar_baggage/baggage_glass_clear_01.vmat", "materials/tools/toolsinvisibleladder.vmat"
TILE = dict(CMYK_ORANGE="orange", WHITE="white", CMYK_BLUE="blue", RUINS_FLOOR_PATH="purple", CMYK_RED="red", YELLOW="yellow", CMYK_YELLOW="yellow", GREEN="green", CMYK_GREEN="green", BLACK="black", CMYK_BROWN="brown", RUINS_PILLAR="wood")
TINT = dict(simon=(190, 160, 215), colors=(225, 165, 130), dodge=(205, 140, 125))
DATA = json.load(open(os.path.join(HERE, "original_brushes.json")))
def bounds(x): P = [p for f in x["faces"] for p in f["p"]]; return tuple(min(p[a] for p in P) for a in range(3)), tuple(max(p[a] for p in P) for a in range(3))
def named(rx): return [x for x in DATA if x["name"] and re.fullmatch(rx, x["name"])]
def hull(x, material): return b.mesh([(f["n"], f["p"], 0) for f in x["faces"]], [material], "convex_single")
def cube(lo, hi, material): return b.mesh(box(lo, hi), [material], "convex_single")
def brush(name, meshes, on=True, solid=True): b.link(b.brush_entity(dict(classname="func_brush", targetname=name, Solidity=0 if solid else 1, spawnflags=2, StartDisabled=int(not on), rendercolor="255 255 255", renderamt=255), meshes))
def tint(k, room): E[k]["a"]["tintColor"][1] = bytes((*TINT[room], 255)); return b.link(k)

# ---- walls and floors
SOLID = []
for x in DATA:
    if not x["room"]: continue
    SOLID.append(bounds(x)); mats = {f["m"] for f in x["faces"]}
    if 484 <= x["id"] <= 492: b.link(hull(x, G[next(TILE[m] for m in mats if m in TILE)])); continue
    if any(m.startswith("GLASS") for m in mats): b.link(hull(x, GLASS)); continue
    tint(b.mesh([(f["n"], f["p"], 2 if f["m"] == "HOTLAND_LAVA2" else 1 if f["n"][2] > .9 else 0) for f in x["faces"]], [WALL, FLOOR, G["lava"]] if any(f["m"] == "HOTLAND_LAVA2" for f in x["faces"]) else [WALL, FLOOR]), x["room"])
for room, lo, hi in [   # new: these close the doorways to rooms that are not in this map
    ("simon", (-2816, 2304, 0), (-2784, 4384, 512)), ("simon", (-2528, 2304, 0), (-1760, 2336, 512)), ("simon", (-1760, 2776, 0), (-1728, 3032, 234)),
    ("colors", (-992, 2776, 0), (-960, 3032, 234)), ("colors", (-192, 1536, 0), (64, 1568, 234)),
    ("dodge", (-224, 2496, 236), (-192, 3032, 736)), ("dodge", (-192, 2496, 236), (96, 2528, 736)), ("dodge", (512, 2496, 236), (1088, 2528, 736)), ("dodge", (576, 3032, 236), (1088, 3064, 736)), ("dodge", (256, 3736, 236), (512, 3768, 456)), ("dodge", (720, 2544, 220), (784, 2608, 236))]:
    SOLID.append((lo, hi)); tint(b.mesh([(n, p, 1 if n[2] > .9 else 0) for n, p, _ in box(lo, hi)], [WALL, FLOOR]), room)
for lo, hi in [((-1859, 4143, 0), (-1855, 4177, 108)), ((-1859, 2474, 0), (-1855, 2508, 236))]: b.link(b.mesh(box(lo, hi), [LADDER]))

# ---- Simon
BOOTH = [-2454, -2262, -2070, -1878]
def mover(name, meshes, pitch, distance, speed): b.link(b.brush_entity(dict(classname="func_movelinear", targetname=name, movedir=f"{pitch} 0 0", authoredposition=2, startposition="1.0", movedistance=distance, speed=speed, blockdamage=0, spawnflags=0, rendercolor="255 255 255", renderamt=255), meshes))
for i, x in enumerate(BOOTH, 1):
    mover("simon_door", [cube((x - 64, 3524, 0), (x + 64, 3525, 80), GLASS)], 90, 81, 100)
    for c, dx, z in (("green", 0, 56), ("red", 16, 56), ("blue", 0, 40), ("yellow", 16, 40)):
        lo = x - 16 + dx; b.link(cube((lo, 3635, z), (lo + 16, 3651, z + 16), G["dark" + c]))
        big = (x - 24 if dx == 0 else x, 3643, 56 if z == 56 else 32)
        brush(f"lit_{c}_{i}", [cube(big, (big[0] + 24, 3650.5, big[2] + 24), G[c]), cube((lo + .5, 3634, z + .5), (lo + 15.5, 3634.9, z + 15.5), G[c])], False, False)
for i in range(11): brush(f"bar_{i + 1}", [cube((-2253 + 16 * i, 4350, 267), (-2238 + 16 * i, 4351, 283), G["yellow"])], False, False)

# ---- 9 Colors: pictures, answer walls, ladders, lasers
hurt = {}
for x in named(r"Hurt_\w+"): hurt.setdefault(x["name"][5:], []).append([[round(v, 1) for v in q] for q in bounds(x)])
groups = {}
for x in named(r"Toggle(Say|Wall)_\w+"): groups.setdefault(x["name"], []).append(hull(x, G[next((TILE[m] for f in x["faces"] if (m := f["m"]) in TILE), "white")]))
for name, meshes in groups.items(): kind, order = name[6:].split("_"); brush(f"{kind.lower()}_{order}", meshes, False, kind == "Wall")
SIDES = [((-852, 2284), (-847, 2316)), ((-433, 2284), (-428, 2316)), ((-656, 2507), (-624, 2512)), ((-656, 2088), (-624, 2093))]     # original ladders are 1 thick, here 5: CS2 drops very flat hulls
brush("color_ladder", [cube((*lo, 106), (*hi, 234), LADDER) for lo, hi in SIDES], False)
brush("color_ladder_post", [cube((lo[0] + (i == 1) + 0, lo[1] + (i == 2), 106), (hi[0] - (i == 0), hi[1] - (i == 3), 234), G["wood"]) for i, (lo, hi) in enumerate(SIDES)], False, False)
def track(name, pos, target="", speed=0): b.point(dict(classname="path_track", targetname=name, speed=speed, spawnflags=0, orientationtype=0, **({"target": target} if target else {})), pos)
def train(name, meshes, first, flags, top): b.link(b.brush_entity(dict(classname="func_tracktrain", targetname=name, target=first, spawnflags=flags, startspeed=top, speed=0, velocitytype=0, orientationtype=0, wheels=50, height=0, bank=0, dmg=0, rendercolor="255 255 255", renderamt=255), meshes))
train("color_laser_y", [cube((-831, 2028, 58), (-449, 2044, 74), G["beam"])], "laser_track3", 27, 600); train("color_laser_x", [cube((-901, 2100, 10), (-885, 2482, 26), G["beam"])], "laser_track5", 27, 600)
track("laser_track1", (-640, 2036, 66), "laser_track2"); track("laser_track2", (-640, 2548, 66)); track("laser_track3", (-640, 2472, -16))
track("laser_track6", (-894.5, 2291, 18), "laser_track4"); track("laser_track4", (-382.5, 2291, 18)); track("laser_track5", (-468, 2300, -16))

# ---- Dodge course: platform with the original track, climb, falls, lasers, pistons
train("dodge_platform", [cube((-95, 3129, 220), (415, 3639, 236), WALL)], "dodge_track1", 531, 300)
for name, pos, nxt, speed in [("1", (160, 3384, 228), "7", 0), ("7", (160, 3384, -342), "2", 300), ("2", (160, 3384, -343), "6", 75), ("6", (2367, 3384, -343), "4", 75), ("4", (2368, 3384, -343), "5", 250), ("5", (3457, 3384, -343), "3", 75), ("3", (4352, 3384, -343), "", 0)]:
    track("dodge_track" + name, pos, "dodge_track" + nxt if nxt else "", speed)
brush("dodge_climb", [hull(x, G["lava"] if any(f["m"] == "HOTLAND_LAVA2" for f in x["faces"]) else WALL) for x in named("by_climb") if x["cls"] == "func_brush"])
brush("dodge_falls", [hull(x, G["lava"]) for x in named("by_lavafall")], True, False); falls = [bounds(x) for x in named("by_lavafall_hurt")]
beams = [bounds(next(x for x in named(f"by_laser_beam{i}") if x["cls"] == "trigger_hurt")) for i in range(1, 7)]
shooters = [bounds(named(f"by_laser{i}")[0]) for i in range(1, 7)]
brush("dodge_shooters", [cube((lo[0], 3638, lo[2]), (hi[0], 3640, hi[2]), G["dark"]) for lo, hi in shooters], False, False)
for i, ((lo, hi), (bl, bh)) in enumerate(zip(shooters, beams), 1):
    brush(f"warn_{i}", [cube((lo[0] + 4, 3636, lo[2] + 4), (hi[0] - 4, 3638, hi[2] - 4), G["yellow"])], False, False); brush(f"beam_{i}", [cube(bl, bh, G["beam"])], False, False)
pistons = []; parts = named(r"by_piston1_\d"); plates = [x for x in parts if bounds(x)[1][0] - bounds(x)[0][0] > 100]
for i, x in enumerate(plates, 1):
    lo, hi = bounds(x); rod = next(r for r in parts if r is not x and r["name"] == x["name"] and lo[0] < bounds(r)[0][0] < hi[0] and lo[1] < bounds(r)[0][1] < hi[1])
    mover(f"piston_{i}", [cube(lo, hi, WALL), hull(rod, WALL)], -90, 296, 1000); pistons.append(dict(name=f"piston_{i}", group=int(x["name"][-1]), z=(lo[2] + hi[2]) / 2, lo=lo, hi=hi))

# ---- buttons and texts. yaw = where the reader looks: 0 north, 90 west, 180 south, 270 east
def sign(text, pos, yaw, px=.15, color="255 255 255 255", name=""):
    k = b.text(text, pos, (0, yaw, 90), px, color)
    if name: setp(E, E[k], "targetname", name)
def button(lo, hi, color): b.link(cube(lo, hi, G[color]))
for x, y, z, face, on in [(-1952, 4351, 156, -1, 1), (-1916, 4351, 156, -1, 0), (-532, 1569, 64, 1, 1), (-580, 1569, 64, 1, 0), (140, 2782, 300, -1, 1), (180, 2782, 300, -1, 0)]:
    button((x - 8, min(y, y + 2 * face), z - 8), (x + 8, max(y, y + 2 * face), z + 8), "green" if on else "red"); sign("START" if on else "STOP", (x, y + 1.5 * face, z + 16), 0 if face < 0 else 180, .1)
sign("SIMON", (-2167, 4349, 385), 0, 1.2, "255 220 60 255"); sign("SECONDS LEFT", (-2165, 4349, 300), 0, .25)
for text, x, z in (("LOSER", -2752, 40), ("3RD", -2688, 40), ("2ND", -2624, 40), ("1ST", -2560, 40)): sign(text, (x, 2402, z), 180, .25, "255 220 60 255")
sign("9 COLORS", (-556, 1570, 130), 180, .4, "255 220 60 255"); sign("DODGE COURSE", (160, 3734, 520), 0, .8, "255 220 60 255"); sign("DODGE COURSE", (160, 2781, 345), 0, .12, "255 220 60 255"); sign("PLAYERS IN THE COURSE: 0", (160, 3734, 400), 0, .35, name="dodge_count")

# ---- sounds: own tones for Simon (same four notes as the original), Valve sounds for the rest
def tone(path, hz, seconds=.42, rate=44100):
    data = b""
    for i in range(int(rate * seconds)):
        t = i / rate; s = sum(math.sin(2 * math.pi * hz * k * t) / k for k in (1, 3, 5)); env = min(1, t / .008, (seconds - t) / .06); data += struct.pack("<h", int(15000 * s * env))
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)
NOTES = dict(green=164.81, red=220.0, blue=329.63, yellow=277.18)
def base(name, volume, far): return f'\t"{name}" = \n\t{{\n\t\ttype = "csgo_mega"\n\t\tvolume = {volume}\n\t\tpitch = 1.0\n\t\tdistance_volume_mapping_curve = \n\t\t[\n\t\t\t[0.0, 1.0, 0.0, 0.0, 2.0, 3.0],\n\t\t\t[{far}.0, 0.0, 0.0, 0.0, 2.0, 3.0],\n\t\t]\n\t}}\n'
def event(name, parent, sound): return f'\t"{name}" = \n\t{{\n\t\tbase = "{parent}"\n\t\tvsnd_files_track_01 = "sounds/{sound}.vsnd"\n\t}}\n'
SMASH = ["doors/metal_door_full_close_01", "ambient/common/machines/floodgate_stop1", "physics/metal/metal_barrel_impact_hard1", "ambient/cbble/chain_gate_b_01", "physics/metal/metal_box_impact_hard1"]   # !smash 1 to 5
events = base("Games.near", .5, 400) + base("Games.far", .8, 3000) + event("Games.laser", "Games.far", "ambient/common/energy/zap1") + base("Games.smash", 1.0, 2000) + event("Games.piston", "Games.smash", SMASH[0]) + "".join(event(f"Games.piston{i}", "Games.smash", s) for i, s in enumerate(SMASH, 1)) + event("Games.button", "Games.near", "buttons/blip1")
for c in NOTES: events += event(f"Games.{c}.near", "Games.near", f"three_games/{c}") + event(f"Games.{c}.far", "Games.far", f"three_games/{c}")
def speaker(name, ev, pos): b.point(dict(classname="point_soundevent", targetname="snd_" + name, soundName=ev, startOnSpawn=0, toLocalPlayer=0, stopOnNew=1), pos)
for c in NOTES:
    speaker(c + "_0", f"Games.{c}.far", (-2167, 4300, 277))
    for i, x in enumerate(BOOTH, 1): speaker(f"{c}_{i}", f"Games.{c}.near", (x, 3627, 60))
speaker("laser_colors", "Games.laser", (-640, 2300, 66)); speaker("piston", "Games.piston", (3218, 3384, -100)); speaker("button", "Games.button", (-1934, 4340, 156))
for i, (lo, hi) in enumerate(beams, 1): speaker(f"laser_{i}", "Games.laser", ((lo[0] + hi[0]) / 2, 3630, lo[2]))

# ---- script, spawns, light
b.point(dict(classname="point_script", targetname="games_script", cs_script=f"maps/scripts/{MAP}.vjs"), (-2166, 2600, 200))
n = dict(info_player_terrorist=0, info_player_counterterrorist=0)
for i in list(b.kids):
    e = E[i]; c = cls(E, e) if e["t"] == "CMapEntity" else ""
    if c in n: k = n[c]; n[c] += 1; set_origin(e, -2500 + 80 * (k % 8), (2560 if c.endswith("_terrorist") else 2800) + 80 * (k // 8), 4); set_angles(e, 0, 90, 0)
    elif c in ("info_player_start", "team_select", "end_of_match"): set_origin(e, -2166, 3200, 4 if c == "info_player_start" else 100); set_angles(e, 0, 90, 0)
OMNI = dict(classname="light_omni2", brightness_units=1, brightness_legacy=1, enabled=1, directlight=1, colormode=0, bouncelight=1, bouncescale="1.0", shape=0, size_params="8.0 24.0 0.15", outer_angle="180.0", inner_angle="180.0", castshadows=2, rendertocubemaps=1, brightnessscale="1.0", showlight=0, fog=0, fogshadows=-1, fogstrength=-5, color="255 230 200")
LAMPS = [(x, y, 400, 4500) for x in (-2550, -2020) for y in (2550, 3050, 3450, 4050)] + [(x, y, 150, 1500) for x in (-800, -520, -330, 0) for y in (1750, 2060, 2540, 2880)] + [(x, y, 560, 5000) for x in (0, 320) for y in (2900, 3300, 3600)] + [(820, 2780, 560, 4500), (160, 2640, 560, 3500)] + [(x, 3384, -75, 2600) for x in (60, 420, 720, 900, 1080, 1370, 1700, 2110, 2500, 2790, 3080, 3360, 3700, 4050, 4400)]
inside = [p for p in LAMPS if any(all(lo[a] - 6 < p[a] < hi[a] + 6 for a in range(3)) for lo, hi in SOLID)]; assert not inside, f"lamps inside a wall: {inside}"
for x, y, z, lumens in LAMPS: b.point({**OMNI, "brightness_lumens": lumens, "range": 1600}, (x, y, z))
for lo, hi in [((-2784, 2336, -2), (-1760, 4352, 512)), ((-960, 1568, -160), (64, 3032, 234)), ((-192, 2528, 234), (1056, 3736, 736)), ((-96, 3128, -352), (4608, 3640, 236))]: b.probe(lo, hi, 64)
print("booths 4, pistons", [(p["name"], p["group"]) for p in pistons], "falls", len(falls), "orders", sorted(g for g in groups if "Say" in g).__len__(), "hurt", sorted(hurt))

if __name__ == "__main__":
    for d in ("maps/scripts", "materials/three_games", "sounds/three_games", "soundevents"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
    for k, c in RGB.items(): open(os.path.join(OUT, "materials", "three_games", k + ".vmat"), "w", newline="\n").write('"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"TextureColor"\t\t"[%.6f %.6f %.6f 1.000000]"\n\t"F_BLEND_MODE"\t\t"0"\n}\n' % c)
    for c, hz in NOTES.items(): tone(os.path.join(OUT, "sounds", "three_games", c + ".wav"), hz)
    open(os.path.join(OUT, "soundevents", "soundevents_addon.vsndevts"), "w", newline="\n").write("<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n{\n" + events + "}\n")
    js = open(os.path.join(HERE, "three_games.js"), encoding="utf8").read(); assert js.count("/*MAPDATA*/{}") == 1
    data = json.dumps(dict(hurt=hurt, pistons=pistons, falls=falls, beams=beams), separators=(",", ":"))
    with open(os.path.join(C, "scripts", MAP + ".js"), "w", encoding="utf8", newline="") as f: f.write(js.replace("/*MAPDATA*/{}", data))
    if "--script" in sys.argv: print("only script, colors and sounds written, .vmap not touched"); sys.exit()
    print("bytes", b.finish(os.path.join(C, MAP + ".vmap")))

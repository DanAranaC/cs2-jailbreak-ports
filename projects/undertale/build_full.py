"""Rebuilds the whole jb_undertale map as a CS2 .vmap from WORK/map.pkl (tools/bsp_extract.py) and WORK/assets.json (assets.py).
    python build_full.py            map + sounds + script. Close the map in Hammer first: the .vmap is rewritten
    python build_full.py --script   only script, sounds and small models: no build needed
Every original entity keeps its number: the CS2 entity is called e<number>, frame n of a changing picture e<number>_f<n>.
The logic itself is not in the map. It goes as data into undertale.js, which runs it like the old engine did."""
import glob, collections, fnmatch, json, math, os, pickle, re, shutil, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from meshgen import *
import rooms
from rooms import bounds, grown, lifted
import paint_ui, sign_ui
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON, MAP, WORK = "jail_undertale", "jb_undertale", r"C:\Joao\undertale_import"
OUT = os.path.join(CS2, "content", "csgo_addons", ADDON); SCRIPT_ONLY = "--script" in sys.argv
D = pickle.load(open(os.path.join(WORK, "map.pkl"), "rb")); A = json.load(open(os.path.join(WORK, "assets.json"))); B, ENTS = D["brushes"], D["ents"]; KV = [dict(e) for e in ENTS]
cl = lambda i: KV[i]["classname"]; vec = lambda s: tuple(float(x) for x in (s or "0 0 0").split()[:3]); name = lambda i: KV[i].get("targetname", "").lower()
OF = collections.defaultdict(list)
for x in B: OF[x["ent"]].append(x)

# ---------------------------------------------------------------- materials
CLIP = 0x10000; TOOL = re.compile(r"tools"); NODRAW, INVIS, PCLIP = (f"materials/tools/{n}.vmat" for n in ("toolsnodraw", "toolsinvisible", "toolsplayerclip")); FX = "materials/undertale_fx/"
GLOW = re.compile(r"laser|hotland_lava|mettatonex|echo_top|discofloor|hearts|jumprope_colors|/draw_|/erase$")
def material(m, frame=0, glow=False):
    if m in ("tools/toolsblack", "undertale/ruins_mouse") or m not in A["mats"] and not TOOL.match(m): m = "cs_italy/black"; glow = True
    if TOOL.match(m): return NODRAW
    many = A["mats"][m]["frames"] > 1; return f"materials/{m.replace(' ', '_').replace('{', 'x_')}" + (f"__f{frame}" if many else "") + ("_glow" if glow or GLOW.search(m) else "") + ".vmat"
def faces(x, frame=0, glow=False, hidden=True):
    mats, F = [], []; tools = {f["m"] for f in x["f"]}; pure = all(TOOL.match(m) and "black" not in m for m in tools)
    for f in x["f"]:
        m = (PCLIP if "tools/toolsinvisible" not in tools else INVIS) if pure else material(f["m"], frame, glow) if f["vis"] or not hidden else NODRAW
        if m not in mats: mats.append(m)
        F.append((f["n"], f["p"], mats.index(m)) + (((f["u"], f["v"], f["tw"], f["th"]),) if f["u"] else ()))
    return F, mats
bad = []
def mesh(b, x, physics="default", **k):
    F, mats = faces(x, **k)
    for weld in (.1, .02, .3):
        try: return b.mesh(F, mats, physics, weld)
        except ValueError as e: err = str(e)
    from scipy.spatial import ConvexHull     # tiny round shapes: rebuild them from their corner points, one triangle at a time
    P = np.unique(np.round([p for f in x["f"] for p in f["p"]], 2), axis=0); keep = []
    for p in P:
        if all(np.abs(p - q).max() > .15 for q in keep): keep.append(p)
    try:
        H = ConvexHull(np.array(keep), qhull_options="QJ"); T = []
        for s, e in zip(H.simplices, H.equations): j = max(range(len(F)), key=lambda q: float(np.dot(F[q][0], e[:3]))); T.append((tuple(e[:3]), [tuple(map(float, H.points[v])) for v in s], *F[j][2:]))
        bad.append((x["id"], cl(x["ent"]), "rebuilt")); return b.mesh(T, mats, physics, .01)
    except Exception as e: bad[-1:] = [(x["id"], cl(x["ent"]), "LOST: " + str(e)[:60])]
def slab(b, xs):
    """Invisible collision for solid pieces thinner than 5 units: CS2 drops the collision of very flat pieces of an entity."""
    out = []
    for x in xs:
        lo, hi = map(list, bounds([x])); t = [h - l for l, h in zip(lo, hi)]; a = t.index(min(t))
        if t[a] >= 5 or sorted(t)[1] < 24 or any(max(map(abs, f["n"])) < .999 for f in x["f"]): continue
        if a == 2: lo[2] = hi[2] - 6
        else: c = (lo[a] + hi[a]) / 2; lo[a], hi[a] = c - 3, c + 3
        out.append(b.mesh(box(lo, hi), [INVIS], "convex_single"))
    return out

# ---------------------------------------------------------------- which pictures change
TOGGLES = {i: KV[i]["target"].lower() for i in range(len(KV)) if cl(i) == "env_texturetoggle"}
def frames(i):
    n = max((A["mats"].get(f["m"], {}).get("frames", 1) for x in OF[i] for f in x["f"]), default=1); return n if n > 1 and any(fnmatch.fnmatchcase(name(i), t) for t in TOGGLES.values()) else 1
BRUSH = {"func_brush", "func_wall_toggle", "func_breakable", "func_button", "func_rotating", "func_door_rotating", "func_tracktrain", "func_tanktrain"}; MOVER = {"func_door", "func_movelinear"}
ROPE = next(i for i in range(len(KV)) if name(i) == "rope" and cl(i) == "func_rotating"); PLATFORM = next(i for i in range(len(KV)) if name(i) == "by_platform" and cl(i) == "func_tanktrain")
STONE = next(i for i in range(len(KV)) if name(i) == "stone_secret_door" and cl(i) == "func_tracktrain")
# things that only exist after a template made them. Templates with flag 1 also leave the original in the map
MADE = {t.lower() for i in range(len(KV)) if cl(i) == "point_template" and not int(KV[i].get("spawnflags", 0)) & 1 for k, t in ENTS[i] if k.startswith("Template")}

# ---------------------------------------------------------------- models and sounds
W = lambda d, k, n: f"weapons/models/{d}/weapon_{k}_{n}.vmdl"
MODELS = {"w_shot_mag7": W("mag7", "shot", "mag7"), "w_snip_ssg08": W("ssg08", "snip", "ssg08"), "v_snip_ssg08": W("ssg08", "snip", "ssg08"), "w_pist_revolver": W("revolver", "pist", "revolver"), "v_pist_revolver": W("revolver", "pist", "revolver"), "w_eq_fraggrenade": "weapons/models/grenade/hegrenade/weapon_hegrenade.vmdl", "w_knife_survival_bowie": "weapons/models/knife/knife_bowie/weapon_knife_bowie.vmdl",
          "v_smg_p90": W("p90", "smg", "p90"), "v_rif_aug": W("aug", "rif", "aug"), "v_rif_m4a1": W("m4a4", "rif", "m4a4"), "w_rif_m4a1_s": W("m4a1_silencer", "rif", "m4a1_silencer"), "v_rif_ak47": W("ak47", "rif", "ak47"), "v_pist_p250": W("p250", "pist", "p250"), "v_pist_tec9": W("tec9", "pist", "tec9"), "v_pist_fiveseven": W("fiveseven", "pist", "fiveseven"), "v_pist_cz_75": W("cz75a", "pist", "cz75a"), "v_pist_deagle": W("deagle", "pist", "deagle"), "v_pist_elite": W("elite", "pist", "elite"),
          "napstablook": "napstablook", "fn_gooddummy": "gooddummy", "fn_maddummy": "maddummy", "standing": "dog_standing", "sleeping": "dog_sleeping", "mettaton": "mettaton", "flowey_bodygroups": "flowey"}
def model_of(i): s = os.path.splitext(KV[i]["model"].replace("\\", "/").split("/")[-1])[0].lower(); m = MODELS.get(s); return m and (m if "/" in m else f"models/undertale/{m}.vmdl")
EVENTS = {}
def sound_event(i):
    k = KV[i]; key = (k["message"].replace("\\", "/").lstrip("*#)").lower(), min(6000, int(float(k.get("radius", 1250)))), int(float(k.get("health", 10)))); return EVENTS.setdefault(key, f"UT.{len(EVENTS)}_" + re.sub(r"\W", "_", os.path.splitext(key[0])[0].split("/")[-1]))
FXS = dict(click=("buttons/button9", 700, .7), start=("items/rush_terminal_yes_01", 1000, .8), off=("ui/menu_back", 800, .8), pick=("ui/menu_focus", 700, .8), refuse=("items/rush_terminal_no_01", 500, .5), gun=("items/pickup_weapon_01", 800, .8), cord=("buttons/latchunlocked2", 600, .8), breaks=("physics/wood/wood_plank_break1", 1500, .8), glass=("physics/glass/glass_sheet_break1", 1500, .8), door=("doors/door_wood_full_open_01", 900, .7), gate=("doors/metal_door_move_01", 1500, .7), smash=("doors/metal_door_full_close_01", 2000, 1.0), zap=("ambient/common/energy/spark5", 1200, .7), rock=("doors/door_metal_gate_move1", 2000, .8),
    win=("ui/armsrace_level_up_e", 1200, .8), record=("ui/xp_levelup", 1500, .8), lose=("ui/armsrace_level_down", 900, .8), wrong=("ui/weapon_cant_buy", 900, .8), beep=("ui/counter_beep", 1200, .9), go=("ui/counter_beep_done", 1500, 1.0), tick=("ui/beep07", 900, .6), coin=("ui/item_store_add_to_cart", 900, .7), power=("ui/xp_star_spend", 1200, .7),
    boing=("player/footsteps/jump_launch_01", 1200, 1.0), party=("ui/chickens/photobooth_fx_confetti_01", 1500, .7), whoosh=("ui/armsrace_knife_reached_swish", 1200, .7), heal=("items/healthshot_success_01", 900, .7))
EXTRAS = os.environ.get("EXTRAS") == "1"      # the map of João is the base map. EXTRAS=1 adds the new modes of extras/, kept for a future map
SIGNS = [s for f in [os.path.join(HERE, "base.signs.json")] + (sorted(glob.glob(os.path.join(HERE, "extras", "*.signs.json"))) if EXTRAS else []) for s in json.load(open(f, encoding="utf8"))]     # dict(id, at: middle on the wall, face: 0 90 180 270, lines, px, name)
def write_sounds():
    ev = lambda n, f, far, vol: f'\t"{n}" = \n\t{{\n\t\ttype = "csgo_mega"\n\t\tvolume = {vol}\n\t\tpitch = 1.0\n\t\tdistance_volume_mapping_curve = \n\t\t[\n\t\t\t[0.0, 1.0, 0.0, 0.0, 2.0, 3.0],\n\t\t\t[{far}.0, 0.0, 0.0, 0.0, 2.0, 3.0],\n\t\t]\n\t\tvsnd_files_track_01 = "sounds/{f}.vsnd"\n\t}}\n'
    t = "".join(ev(n, os.path.splitext(f)[0], max(300, far), round(.08 * max(4, vol), 2)) for (f, far, vol), n in EVENTS.items()) + "".join(ev("UTfx." + n, *v) for n, v in FXS.items())
    os.makedirs(os.path.join(OUT, "soundevents"), exist_ok=True); open(os.path.join(OUT, "soundevents", "soundevents_addon.vsndevts"), "w", newline="\n").write("<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n{\n" + t + "}\n")

# ---------------------------------------------------------------- small own materials and the paint dot
PAINT = paint_ui.PAINT
def write_fx():
    sign_ui.write(OUT, os.path.join(CS2, "content", "csgo_addons", ADDON, "materials", "jb_undertale"))
    d, md = os.path.join(OUT, "materials", "undertale_fx"), os.path.join(OUT, "models", "undertale"); os.makedirs(d, exist_ok=True); os.makedirs(md, exist_ok=True)
    def vm(n, c, a=1, back=False): open(os.path.join(d, n + ".vmat"), "w", newline="\n").write('"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n' + ('\t"F_RENDER_BACKFACES"\t\t"1"\n' if back else "") + '\t"TextureColor"\t\t"[%.6f %.6f %.6f 1.000000]"\n' % tuple(x / 255 for x in c) + (f'\t"F_BLEND_MODE"\t\t"1"\n\t"TextureTranslucency"\t\t"[{a:.6f} {a:.6f} {a:.6f} 0.000000]"\n' if a < 1 else '\t"F_BLEND_MODE"\t\t"0"\n') + "}\n")
    vm("beam", (255, 20, 20)); vm("cone_red", (255, 30, 30), .25, True); vm("cone_green", (30, 255, 60), .25, True); vm("water", (60, 130, 220), .45, True)
    global INKS; INKS = paint_ui.write(OUT, lambda n, c: vm(n, c, 1, True), FX)

# ---------------------------------------------------------------- data for the script
KEEP = set("spawnflags startdisabled filtername wait health damage damagetype target delay min max startvalue initialvalue comparevalue refiretime userandomtime lowerrandombound upperrandombound negated filtertype filterteam filterclass speed maxspeed gravity pushdir parentname altpath skin gunname entitytemplate movedir lip spawnpos distance renderamt".split()) | {f"filter0{k}" for k in range(1, 6)} | {f"template{k:02d}" for k in range(1, 17)} | {f"case{k:02d}" for k in range(1, 17)}
SKIPPED = {"light", "info_player_terrorist", "info_player_counterterrorist", "info_player_start", "func_dustmotes", "worldspawn", "env_sprite", "water_lod_control", "infodecal", "logic_measure_movement", "point_clientcommand", "func_buyzone"}
# 9 Colors: settings on the wall left of the start button (made for the port). name of the button, picture of the plate above it (sign_ui.py), middle on the wall
COLOR_BUTTONS = [("colors_damage_" + n, "dmg_" + n, (x, 1568, 64)) for n, x in (("0", -406), ("25", -426), ("50", -446), ("ik", -466))] + [("colors_stop_less", "less", (-326, 1568, 64)), ("colors_stop_more", "more", (-366, 1568, 64))]
r2 = lambda v: round(v, 3) + 0
def script_data():
    out = {}
    for i, e in enumerate(ENTS):
        c = cl(i)
        if c in SKIPPED: continue
        k = {a.lower(): b for a, b in e if "\x1b" not in b}; d = dict(c=c, n=name(i)); v = {a: b for a, b in k.items() if a in KEEP and b != "" or c == "game_player_equip" and a.startswith(("weapon_", "item_"))}
        if v: d["k"] = v
        if "origin" in k: d["o"] = [r2(x) for x in vec(k["origin"])]
        if vec(k.get("angles")) != (0, 0, 0): d["a"] = [r2(x) for x in vec(k["angles"])]
        o = [[a.lower(), *b.split("\x1b")] for a, b in e if "\x1b" in b]
        if o: d["out"] = [[a, t.lower(), inp.lower(), par, float(dl or 0), int(n or -1)] for a, t, inp, par, dl, n in o]
        if i in OF:
            lo, hi = bounds(OF[i]); d["b"] = [[r2(x) for x in (*lo, *hi)]]; hulls = []
            for x in OF[i]:
                l, h = bounds([x]); flat = all(max(map(abs, f["n"])) > .9999 for f in x["f"]); hulls.append([[r2(q) for q in (*l, *h)]] + ([] if flat else [[[round(q, 5) for q in f["n"]] + [r2(f["d"])] for f in x["f"] if max(map(abs, f["n"])) <= .9999]]))
            d["h"] = hulls
            if frames(i) > 1: d["f"] = frames(i)
            if d["n"] in MADE: d["made"] = 1
        elif d["n"] in MADE: d["made"] = 1
        if c == "env_beam": d["s"], d["e"] = beam(i)
        out[i] = d
    for j, (n, _, (x, y, z)) in enumerate(COLOR_BUTTONS): out[len(KV) + 10 + j] = dict(c="func_button", n=n, k=dict(spawnflags="1025", wait="0.2", speed="5", lip="0", movedir="0 0 0", health="0"), b=[[x - 8, y, z - 8, x + 8, y + 1, z + 8]], h=[[[x - 8, y, z - 8, x + 8, y + 1, z + 8]]])
    return dict(ents=out, absent=[i for i in OF if i and cl(i) in BRUSH and i not in (ROPE, PLATFORM, STONE) and not pieces(i)] + [i for i in range(len(KV)) if cl(i).startswith("prop_dynamic") and not model_of(i)], ropehurt=next(i for i in range(len(KV)) if name(i) == "ropehurt"), rope=ROPE, platform=PLATFORM, stone=STONE, paint=PAINT, steps=paint_ui.STEPS, models={i: model_of(i) for i in range(len(KV)) if cl(i).startswith("prop_dynamic") and model_of(i)})
def beam(i): return [next(list(vec(KV[j]["origin"])) for j in range(len(KV)) if name(j) == KV[i][k].lower()) for k in ("LightningStart", "LightningEnd")]

# ---------------------------------------------------------------- pieces that need care
LADDER = "materials/tools/toolsinvisibleladder.vmat"; is_ladder = lambda x: bool(x["c"] & 0x20000000)
def solidity(i): c = cl(i); return 1 if name(i) == "cheese_brush" else int(KV[i].get("Solidity", 0)) if c == "func_brush" else 1 if c in ("func_rotating", "func_tracktrain", "func_tanktrain") else 0
def pieces(i): return [x for x in OF[i] if not (all(TOOL.match(f["m"]) and "black" not in f["m"] for f in x["f"]) and solidity(i) == 1)]     # invisible pieces that nobody can touch are left out
def ladder(b, x):
    """Original ladders are 1 unit thick. CS2 drops the collision of such flat pieces, so they get 3 more on both sides."""
    lo, hi = map(list, bounds([x])); a = min(range(3), key=lambda q: hi[q] - lo[q]); lo[a] -= 3; hi[a] += 3; return b.mesh(box(lo, hi), [LADDER], "convex_single")
sys.path.insert(0, os.path.join(HERE, "tests", "surf_course"))
def surf_ramps():
    """Ids of the surf ramps. Ramps with a small step between them are joined, like in the test map that João accepted."""
    from ramps import load_ramps
    old, (new, fixed) = {r.id: r for r in load_ramps(False)[0]}, load_ramps(); byid = {x["id"]: x for x in B}
    for _, i, step in fixed:
        x = byid[i]; o, w = old[i], next(r for r in new if r.id == i); move = {tuple(round(v, 1) for v in p): q for f, g in zip(o.faces, w.faces) for p, q in zip(f["p"], g["p"])}; moved = 0
        for f in x["f"]:
            P = []
            for p in f["p"]: q = min(move, key=lambda m: max(abs(u - v) for u, v in zip(m, p))); assert max(abs(u - v) for u, v in zip(q, p)) < .3, (i, p, q); P.append(tuple(float(v) for v in move[q])); moved += P[-1] != p
            f["p"] = P; nn = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); nn = nn / np.linalg.norm(nn); f["n"] = tuple(float(v) for v in (nn if np.dot(nn, f["n"]) > 0 else -nn)); f["d"] = float(np.mean([np.dot(f["n"], p) for p in P]))
        print("joined ramp", i, "step", step, "points moved", moved)
    # straight pieces of one entity with the same shape, end to end: one long piece. João was stopped dead at such a joint (surf hard, x -711), and a joint that is not there can not stop anybody
    again = True
    while again:
        again = False
        for a in [x for x in B if x["id"] in old]:
            for ax in (0, 1):
                hi = max(p[ax] for f in a["f"] for p in f["p"]); end = [f for f in a["f"] if f["n"][ax] > .9999]
                if len(end) != 1: continue
                for c in [x for x in B if x["id"] in old and x is not a and x["ent"] == a["ent"]]:
                    start, far = [f for f in c["f"] if f["n"][ax] < -.9999], [f for f in c["f"] if f["n"][ax] > .9999]
                    if len(start) != 1 or len(far) != 1: continue
                    key = lambda f: sorted(tuple(round(float(v), 1) for v in p) for p in f["p"]); flat = lambda x: sorted((*(round(float(v), 3) + 0. for v in f["n"]), round(float(f["d"]), 1)) for f in x["f"] if abs(f["n"][ax]) < .9999)
                    if key(end[0]) != key(start[0]) or flat(a) != flat(c) or any(abs(f["n"][ax]) > 1e-3 for x in (a, c) for f in x["f"] if abs(f["n"][ax]) < .9999): continue
                    to = max(p[ax] for f in c["f"] for p in f["p"])
                    for f in a["f"]: f["p"] = [tuple(to if k == ax and abs(p[ax] - hi) < .1 else float(v) for k, v in enumerate(p)) for p in f["p"]]
                    end[0].update(d=far[0]["d"], m=far[0]["m"], u=far[0]["u"], v=far[0]["v"], vis=far[0]["vis"]); B[:] = [x for x in B if x is not c]; OF[c["ent"]] = [x for x in OF[c["ent"]] if x is not c]; old.pop(c["id"]); print("one long ramp: ", c["id"], "into", a["id"]); again = True; break
                if again: break
            if again: break
    return set(old)

# ---------------------------------------------------------------- the map
def build():
    b = Builder(os.path.join(CS2, "content", "csgo_addons", "addon_template", "maps", "xxx_mapname_xxx.vmap")); E = b.E
    b.keep({"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match", "counterterrorist_team_intro", "terrorist_team_intro"}); n = collections.Counter()
    def pivot(k, i): E[k]["a"]["origin"][1] = pvec(*vec(KV[i].get("origin"))); return k
    def brush(i, nm, meshes, on, solid): b.link(pivot(b.brush_entity(dict(classname="func_brush", targetname=nm, Solidity=solid, spawnflags=2, StartDisabled=int(not on), rendercolor="255 255 255", renderamt=255), meshes), i)); n["brush"] += 1
    for x in OF[804]:           # floor of backwards course 4: with a nodraw underside the compiler finds no hull for such a wide flat box
        for f in x["f"]: f["m"] = "undertale/ruins_floor_path"
    for x in OF[0]:             # finish platform of the backwards race: it had no underside, so the light builder saw the back of the top from below and filled the floor and wall with a hard bright shape
        if x["id"] == 840: top = next(f for f in x["f"] if f["n"][2] > .9); next(f for f in x["f"] if f["n"][2] < -.9).update(m=top["m"], u=top["u"], v=top["v"], tw=top["tw"], th=top["th"], vis=True)
    RAMPS = surf_ramps()
    SURF = [x for x in OF[0] if x["id"] in RAMPS]
    import ramp_light; own = {x["ent"] for x in B if x["id"] in RAMPS}     # all ramps share one painted light, see ramp_light.py
    ramp_light.paint([x for x in B if x["id"] in RAMPS], os.path.join(CS2, "content", "csgo_addons", ADDON, "materials", "jb_undertale", "hotland_ground_color.png"), r"C:\Users\joaoc\Downloads\jb_undertale\bsp\jb_undertale_v1c.bsp", {int(KV[i]["model"][1:]) if i else 0: vec(KV[i].get("origin")) if i else (0, 0, 0) for i in own}, OUT, A["mats"])
    for x in OF[0]:
        if x["id"] in RAMPS:     # one hull in an entity: the only kind of ramp without bugs (see tests/ramp_test/NOTES.md)
            k = mesh(b, x, "convex_single", hidden=False); b.link(b.brush_entity(dict(classname="func_brush", targetname="surf_ramps", Solidity=0, spawnflags=2, StartDisabled=0, rendercolor="255 255 255", renderamt=255), [k])); n["ramp"] += 1; b.link(mesh(b, lifted(x, SURF), "none", hidden=False)); continue     # the copy in the world is only for the light: entities have no lightmap
        if x["c"] & 0x20: k = b.mesh(box(*bounds([x])), [FX + "water.vmat"], "none")
        elif is_ladder(x): k = ladder(b, x); n["ladder"] += 1
        else: k = mesh(b, x)
        if k is not None: b.link(k); n["world"] += 1
    for i in sorted(OF):
        if not i: continue
        c, k, xs = cl(i), KV[i], OF[i]; glow = float(k.get("_minlight", 0) or 0) >= 1; on = name(i) not in MADE and k.get("StartDisabled", "0") != "1"; fl = int(k.get("spawnflags", 0) or 0)
        if c == "func_buyzone": b.link(b.brush_entity(dict(classname=c, TeamNum=3), [b.mesh(faces(x)[0], ["materials/tools/toolstrigger.vmat"] * len(faces(x)[1]), "convex_single") for x in xs])); continue
        if c in MOVER or i == STONE:
            if i == STONE: d, L, start, speed = (-90, 0, 0), 1453, 0, 250
            else:
                d = vec(k.get("movedir")); p, y = math.radians(d[0]), math.radians(d[1]); v = (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), -math.sin(p)); lo, hi = bounds(xs); start = int(float(k.get("spawnpos", 0))); speed = k["speed"]
                L = float(k["movedistance"]) if c == "func_movelinear" else sum(abs(q) * (h - l) for q, l, h in zip(v, lo, hi)) - float(k.get("lip", 0))
            ms = [m for x in xs if (m := mesh(b, x, "convex_single", glow=glow, hidden=False)) is not None]
            b.link(pivot(b.brush_entity(dict(classname="func_movelinear", targetname=f"e{i}", movedir=" ".join(f"{q:g}" for q in d), authoredposition=2, startposition=f"{start}.0", movedistance=round(L, 2), speed=speed, blockdamage=0, spawnflags=0, rendercolor="255 255 255", renderamt=255), ms), i)); n["mover"] += 1; continue
        if i == ROPE: b.link(pivot(b.brush_entity(dict(classname="func_rotating", targetname=f"e{i}", maxspeed=600, fanfriction=0, spawnflags=64 + 8, dmg=0, angles="0 0 0", solidbsp=0, volume=0, rendercolor="255 255 255", renderamt=255), [m for x in xs if (m := mesh(b, x, "convex_single", hidden=False)) is not None]), i)); n["rope"] += 1; continue
        if i == PLATFORM: b.link(pivot(b.brush_entity(dict(classname="func_tracktrain", targetname=f"e{i}", target="by_track1", spawnflags=531, startspeed=300, speed=0, velocitytype=0, orientationtype=0, wheels=50, height=0, bank=0, dmg=0, rendercolor="255 255 255", renderamt=255), [mesh(b, x, "convex_single", hidden=False) for x in xs]), i)); n["train"] += 1; continue
        if c in ("func_physbox",):
            b.link(pivot(b.brush_entity(dict(classname=c, targetname=f"e{i}", spawnflags=32768, massscale=0, health=0, StartDisabled=0, rendercolor="255 255 255", renderamt=255), [mesh(b, x, "convex_single", hidden=False) for x in xs]), i)); n["ball"] += 1; continue
        if c == "func_clip_vphysics": b.link(b.brush_entity(dict(classname=c, targetname=f"e{i}", StartDisabled=k.get("StartDisabled", 0)), [b.mesh([f[:3] for f in faces(x)[0]], [INVIS] * len(faces(x)[1]), "convex_single") for x in xs])); continue
        if c not in BRUSH: continue
        solid = solidity(i); N = frames(i); ys = pieces(i)
        if not ys: n["left out"] += 1; continue
        if not glow and flat_sign(i):
            for x in ys:
                m = mesh(b, grown(x), "none", hidden=False)
                if m is not None: b.link(m); n["sign"] += 1
        for q in range(N):
            ms = [m for x in ys if (m := ladder(b, x) if is_ladder(x) else mesh(b, x, "none" if solid == 1 else "convex_single", frame=q, glow=glow, hidden=False)) is not None] + (slab(b, ys) if solid != 1 and c != "func_button" else [])
            if ms: brush(i, f"e{i}" + (f"_f{q}" if N > 1 else ""), ms, on and q == 0, solid)
    # points
    for i, k in enumerate(KV):
        c, o, a = k["classname"], vec(k.get("origin")), vec(k.get("angles")); on = name(i) not in MADE
        if c.startswith("prop_dynamic"):
            m = model_of(i)
            if not m: continue
            solid = 6 if k.get("solid", "6") != "0" and m.startswith("models/undertale") else 0; kv = dict(classname="prop_dynamic_override" if m.startswith("weapons/") else "prop_dynamic", targetname=f"e{i}", model=m, solid=solid, StartDisabled=int(not on or k.get("StartDisabled") == "1"), rendercolor="255 255 255", renderamt=255)
            if m.endswith(("weapon_pist_revolver.vmdl", "weapon_pist_elite.vmdl")): kv.update(use_animgraph=0, StartingAnim="dropped", IdleAnim="dropped")     # without a pose the speed loader of the revolver and the holster of the berettas are visible
            size = 1
            if "/v_" in k["model"] or "m4a1_s" in k["model"]: o, a, size = display(i)
            e = E[b.point(kv, o, a)]; e["a"]["scales"][1] = pvec(size, size, size); n["model"] += 1
            if m.endswith("flowey.vmdl"): b.point({**kv, "targetname": f"e{i}_b1", "model": "models/undertale/flowey_face1.vmdl", "StartDisabled": 1, "solid": 0}, o, a)
        elif c == "ambient_generic": b.point(dict(classname="point_soundevent", targetname=f"e{i}", soundName=sound_event(i), startOnSpawn=0, toLocalPlayer=0, stopOnNew=1), o); n["sound"] += 1
        elif c in ("info_particle_system", "env_spark", "point_tesla"):
            f = "particles/burning_fx/env_fire_small.vpcf" if c == "info_particle_system" and "fire" in k["effect_name"] else "particles/pet_photo/confetti/photo_confetti.vpcf" if c == "info_particle_system" else "particles/ambient_fx/env_sparks_omni.vpcf"; b.point(dict(classname="info_particle_system", targetname=f"e{i}", effect_name=f, start_active=0), o, a); n["particle"] += 1
        elif c == "point_spotlight":
            w = float(k["spotlightwidth"]) / 2 - 4; ring = [(math.cos(t), math.sin(t)) for t in (math.pi * j / 4 + .3927 for j in range(8))]; low = [(o[0] + w * x, o[1] + w * y, o[2]) for x, y in ring]; top = [(o[0] + w * .8 * x, o[1] + w * .8 * y, 480) for x, y in ring]
            F = [((0, 0, -1), low, 1), ((0, 0, 1), top, 1)] + [((low[j][0] + low[j - 1][0] - 2 * o[0], low[j][1] + low[j - 1][1] - 2 * o[1], 0), [low[j - 1], low[j], top[j], top[j - 1]], 0) for j in range(8)]; h = b.mesh(F, [FX + ("cone_red" if "red" in name(i) else "cone_green") + ".vmat", NODRAW], "none"); b.link(b.brush_entity(dict(classname="func_brush", targetname=f"e{i}", Solidity=1, spawnflags=2, StartDisabled=1, rendercolor="255 255 255", renderamt=255), [h])); n["cone"] += 1
        elif c == "env_beam":
            s, t = (np.array(q) for q in beam(i)); u = (t - s) / np.linalg.norm(t - s); v = np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0)); v /= np.linalg.norm(v); w = np.cross(u, v); C = [(v + w), (w - v), -(v + w), (v - w)]; near, far = [tuple(s + q * .8) for q in C], [tuple(t + q * .8) for q in C]
            F = [(tuple(-u), near, 0), (tuple(u), far, 0)] + [(tuple(C[j - 1] + C[j]), [near[j - 1], near[j], far[j], far[j - 1]], 0) for j in range(4)]; b.link(b.brush_entity(dict(classname="func_brush", targetname=f"e{i}", Solidity=1, spawnflags=2, StartDisabled=0, rendercolor="255 255 255", renderamt=255), [b.mesh(F, [FX + "beam.vmat"], "none")])); n["beam"] += 1
        elif c in ("info_player_terrorist", "info_player_counterterrorist"): b.point(dict(classname=c, targetname="", priority=0, enabled=1), o, a); n[c] += 1
        elif c == "path_track" and name(i).startswith("by_track"): b.point(dict(classname=c, targetname=name(i), speed=k.get("speed", 0), spawnflags=0, orientationtype=0, **({"target": k["target"].lower()} if "target" in k else {})), o)
        elif c == "infodecal":
            q = A["mats"]["jb_undertale/mousehole"]; hw, h = q["w"] / 8, q["h"] / 8; lo, hi = (o[0] - hw, 1534.6, o[2] - h), (o[0] + hw, 1535.6, o[2] + h); b.link(b.mesh([(m, p, 0 if m[1] < 0 else 1, ((1, 0, 0, -lo[0]), (0, 0, -1, hi[2]), 2 * hw, 2 * h)) for m, p, _ in box(lo, hi)], ["materials/jb_undertale/mousehole.vmat", NODRAW], "none"))
        elif c.startswith("weapon_"): GUNS.add(c)
    GUNS.update({"weapon_mag7", "weapon_revolver", "weapon_ssg08", "weapon_hegrenade", "weapon_deagle", "weapon_sawedoff"}); GUNS.difference_update({"weapon_c4", "weapon_tagrenade"})
    for j, g in enumerate(sorted(GUNS)):     # the script lets these templates make weapons at any place
        for q, (first, flag) in enumerate((("make_", 0), ("hang_", 1))):     # hang_: stays where it is until somebody takes it
            o = (-3900 + 24 * (j % 8), 1100 + 24 * (j // 8), 300 + 40 * q); b.point(dict(classname=g, targetname=f"gun{q}_" + g[7:], spawnflags=flag, CanBePickedUp=1), o); b.point(dict(classname="point_template", targetname=first + g[7:], Template01=f"gun{q}_" + g[7:], spawnflags=2), o)
    for j in range(INKS): b.point(dict(classname="prop_dynamic", targetname=f"ink_piece{j}", model=f"models/undertale/ink{j}.vmdl", solid=0, StartDisabled=0, rendercolor="255 255 255", renderamt=255), (-3900, 1000, 300)); b.point(dict(classname="point_template", targetname=f"make_ink{j}", Template01=f"ink_piece{j}", spawnflags=2), (-3900, 1000, 300))
    b.point(dict(classname="custom_hud_layout", targetname="draw_hud", layout="panorama/layout/custom_game/draw.vxml", observable=0), (1064, 4200, 300))
    k = b.text(" ", (1064, 4091, 520), (0, 180, 90), .3); setp(E, E[k], "targetname", "draw_clue")
    for j, (px, color) in enumerate(((.12, "255 255 255 255"), (.3, "255 255 255 255"), (.6, "255 216 58 255"))):     # K.text of extras/kit.js
        o = (-3900, 1040, 300); k = b.text(" ", o, (0, 180, 90), px, color); setp(E, E[k], "targetname", f"text_piece{j}"); b.point(dict(classname="point_template", targetname=f"make_text{j}", Template01=f"text_piece{j}", spawnflags=2), o)
    for j in range(4): b.point(dict(classname="info_particle_system", targetname=f"fx_party{j}", effect_name="particles/pet_photo/confetti/photo_confetti.vpcf", start_active=0), (-3900, 1040, 330))
    for s in SIGNS:
        px, (x, y, z), f = s.get("px", .1), s["at"], s["face"]; w, h = max(map(len, s["lines"])) * 38 * px + 90 * px, (len(s["lines"]) * 72 + 60) * px; u = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[f]; at = lambda d, side, up: (x + u[0] * d - u[1] * side, y + u[1] * d + u[0] * side, z + up)
        for grow, d, mat in ((2, .5, FX + "dot6.vmat"), (0, .8, FX + "dot9.vmat")):     # a white frame and a dark plate behind the text, like the boxes in Undertale
            q = at(.1, -w / 2 - grow, -h / 2 - grow), at(d, w / 2 + grow, h / 2 + grow); lo, hi = tuple(map(min, *q)), tuple(map(max, *q)); b.link(b.mesh(box(lo, hi), [mat], "none"))
        k = b.text("\n".join(s["lines"]), at(1.3, 0, 0), (0, f + 90, 90), px); setp(E, E[k], "targetname", "sign_" + s["id"]); n["sign"] += 1
    # settings of 9 Colors and help for Paint, in the style of the map (sign_ui.py)
    def sign(name, x, y, z, w, h, d=1, mat=None, solid="none"):       # a plate on a wall that looks to +y. name of sign_ui.PLATES, or mat = another picture with the same frame
        F, _ = [], 0; lo, hi = (x - w / 2, y, z - h / 2), (x + w / 2, y + d, z + h / 2)
        for f in box(lo, hi): F.append((f[0], f[1], 0, ((-1024 / w, 0, 0, 1024 * hi[0] / w), (0, 0, -1024 / h, 1024 * hi[2] / h), 1024, 1024)) if f[0][1] > .9 else (f[0], f[1], 1))
        return b.mesh(F, [mat or f"materials/undertale_signs/{name}.vmat", material("cs_italy/black") if d > .1 else NODRAW], solid)
    def button(x, y, z):        # a copy of the start button
        q = OF[next(i for i in range(len(KV)) if name(i) == "ninecolorson")][0]; lo, hi = bounds([q]); m = (x - (lo[0] + hi[0]) / 2, y - lo[1], z - (lo[2] + hi[2]) / 2); move = lambda u: (*u[:3], u[3] - sum(a * c for a, c in zip(u, m)))
        b.link(mesh(b, dict(q, f=[dict(f, p=[tuple(a + c for a, c in zip(p, m)) for p in f["p"]], d=f["d"] + sum(a * c for a, c in zip(f["n"], m)), **({"u": move(f["u"]), "v": move(f["v"])} if f["u"] else {})) for f in q["f"]]), "none"))
    W = 1568; b.link(sign("", -436, W, 108, 32, 16, mat=material("jb_undertale/damage"))); b.link(sign("stopwith", -346, W, 108, 32, 16)); b.link(sign("blank", -346, W, 88, 16, 16))
    for bn, plate, (x, y, z) in COLOR_BUTTONS: b.link(sign(plate, x, W, z + 24, 16, 16)); button(x, W, z)
    for on, x in [("dmg_" + n, x) for n, x in zip(("0", "25", "50", "ik"), (-406, -426, -446, -466))] + [(f"stop_{q}", -346) for q in range(11)]:      # yellow: the choice of now
        b.link(b.brush_entity(dict(classname="func_brush", targetname="colors_on_" + on, Solidity=1, spawnflags=2, StartDisabled=int(on not in ("dmg_ik", "stop_0")), rendercolor="255 255 255", renderamt=255, disableshadows=1), [sign("on_" + on, x, W + 1.2, 88, 16, 16, .05)]))
    for q in ("genocide_c4", "pacifist_c4", "neutral_c4"): b.point(dict(classname="prop_dynamic_override", targetname="bomb_" + q, model="weapons/models/c4/weapon_c4.vmdl", solid=0, StartDisabled=1, rendercolor="255 255 255", renderamt=255), (-2144, 1040, 4))     # the item of a route, moved and shown by showBombs()
    b.link(sign("paint_help", 1172, 4088, 600, 148, 74)); b.link(sign("paint_guards", 596, 4088, 600, 148, 74))
    for m, o in [("pillar3", (-713.75, 789.25, 143.25)), ("pillar4", (-479.25, 737.25, 51.25)), ("pillar2", (-321, 557, 79)), ("pillar2", (-2553.15, 4236.22, 79))] + [("pillar", (x, y, 256.25)) for x, y in ((-448, 640), (-1760, 1408), (-2688, 3808), (-3456, 3808), (-3600, 3104), (320, 480))]: b.point(dict(classname="prop_static", model=f"models/undertale/{m}.vmdl", solid=6, rendercolor="255 255 255", renderamt=255, skin="default"), o)
    for s in FXS:
        for j in range(3): b.point(dict(classname="point_soundevent", targetname=f"fx_{s}{j}", soundName="UTfx." + s, startOnSpawn=0, toLocalPlayer=0, stopOnNew=1), (-2160, 1040, 64 + j))
    b.point(dict(classname="point_script", targetname="undertale_script", cs_script=f"maps/scripts/{MAP}.vjs"), (-2160, 1040, 200))
    for i in list(b.kids):
        e = E[i]; c = cls(E, e) if e["t"] == "CMapEntity" else ""
        if c == "info_player_start": set_origin(e, *next(vec(k["origin"]) for k in KV if k["classname"] == c))
        elif c in ("team_select", "end_of_match", "counterterrorist_team_intro", "terrorist_team_intro"): set_origin(e, -3800, 1024, 4 if "intro" in c else 80); set_angles(e, 0, 0, 0)
        elif c == "env_sky": setp(E, e, "skyname", "materials/editor/toolscene_lighting_sky_dust.vmat")     # never visible here. Sky and light_environment as in the test maps that looked right
        elif c == "light_environment":
            for a, v in dict(brightness="0.01", skyintensity="0", directlight="1", bouncescale="0").items(): setp(E, e, a, v)
        elif c == "post_processing_volume": setp(E, e, "minexposure", "0.8"); setp(E, e, "maxexposure", "1.0")     # never brighter than the original: the game hardly counts red light, so with 2.0 the red tunnels were glaring
    # light: lumens per unit of _light, measured against the light stored in the original bsp (tools/original_light.py). 14 like in the Arcade port was 4.4 times too much
    OMNI = dict(classname="light_omni2", brightness_units=1, brightness_legacy=1, enabled=1, directlight=1, colormode=0, bouncelight=1, bouncescale="1.0", shape=0, size_params="16.0 24.0 0.15", outer_angle="180.0", inner_angle="180.0", castshadows=2, rendertocubemaps=1, brightnessscale="1.0", showlight=0, fog=0, fogshadows=-1, fogstrength=-5)
    lamps = []; FIT = json.load(open(os.path.join(HERE, "lamps.json"))); used = set()     # lamps.json: correction per lamp, from fit_lamps.py
    for k in KV:
        if k["classname"] != "light": continue
        r, g, bl, s = (float(x) for x in k["_light"].split()); flat = float(k.get("_constant_attn", 0) or 0) > 0; lum = s * (42 if flat else 28 if k.get("_quadratic_attn") == "0" else 2.0 if s <= 5 else 2.35 if s == 400 else 3.2); at = vec(k["origin"]); key = " ".join(f"{q:g}" for q in at); used.add(key); o = rooms.off_wall(at, WALLS); lamps.append(o)
        lum *= min(1.1 if s <= 5 else 1.8, max(.5, FIT[key])) * (1.5 if -5000 < at[2] < -600 else 1)     # the deep surf rooms are brighter than the original on purpose
        if NINE(at): o = (o[0], o[1], 130.); lum = 160; lamps[-1] = o     # 9 Colors: the old lamps lost light slowly and hung 45 above the tiles. Here that burns the tiles, so they hang higher
        b.point({**OMNI, "color": f"{r:g} {g:g} {bl:g}", "brightness_lumens": round(lum), "range": 900 if flat else 160 if s <= 5 else round(min(2400, max(300, 60 * s ** .5)))}, o); n["light"] += 1
    for o, lum in (((4180, 3384, -180), 1680), ((800, 1900, 640), 900)):     # end of the dodge course (the old lamps there never got weaker with distance) and the dark room above the fence
        b.point({**OMNI, "color": "255 255 255", "brightness_lumens": lum, "range": 900}, o); lamps.append(o); n["extra light"] += 1
    for x in (-3240, -3072, -2904): b.point({**OMNI, "color": "255 255 255", "brightness_lumens": 35, "range": 400}, (x, 5960, -56)); n["extra light"] += 1     # under that platform (João)
    n["probes"] = len([b.probe(*q, rooms.voxel(*q)) for q in rooms.rooms(OF[0], lamps, BOX)])
    assert used == set(FIT), "lamps.json does not fit"; n["reflections"] = rooms.reflections(b, OF[0] + [x for i in OF if i and "door" in cl(i) for x in OF[i]], lamps, BOX)
    print(dict(n)); print("no closed shape:", bad); print("bytes", b.finish(os.path.join(OUT, "maps", MAP + ".vmap")))
GUNS = set(); NINE = lambda o: abs(o[0] + 640) < 140 and abs(o[1] - 2300) < 140 and abs(o[2] - 45.35) < 1
# size of the CS2 gun models in their own directions (barrel +x, up +z): lowest and highest point, read from the model files
GUN_BOX = dict(elite=(-3.75, -.83, -4.9, 6.67, .85, 1.82), p250=(-3.36, -.7, -4.4, 4.65, .7, 1.13), tec9=(-3.59, -.98, -7.77, 9.79, 1.47, 2.42), fiveseven=(-3.48, -.69, -4.63, 4.62, .69, .98), cz75a=(-3.87, -.68, -5.7, 7.03, .7, 1.1), deagle=(-4.32, -.88, -4.85, 7.24, .87, 1.81), revolver=(-4.94, -.98, -4.68, 7.24, .99, 2.49),
               p90=(-14.31, -.98, -5.57, 6.07, 1.37, 3.22), aug=(-16.45, -1.29, -10.5, 14.81, 2.49, 3.03), m4a4=(-16.85, -1.53, -8.39, 18.55, 2.06, 3.12), m4a1_silencer=(-17.16, -2.07, -8.44, 30.31, 1.52, 3.35), ak47=(-14.62, -1.6, -9.46, 23.14, 1.22, 1.55), ssg08=(-18.36, -3.03, -8.15, 32.81, 1.99, 4.48))
# the guns do not sit at the zero point of their model: this bone ("weapon_offset") moves them, read from the same files
GUN_AT = dict(elite=(1.96, 0, 2.64), p250=(3.72, 0, 4.64), tec9=(6.99, 0, 4.41), fiveseven=(1.8, 0, 6.5), cz75a=(3.63, 0, 4.68), deagle=(1.78, 0, 2.86), revolver=(2.98, 0, 2.63), p90=(10.61, -.19, 5.76), aug=(3.55, -.21, 4.47), m4a4=(18.23, -.19, 12.4), m4a1_silencer=(3.47, 0, 4.72), ak47=(2.97, -.19, 2.98), ssg08=(3.63, -.27, 4.19)); WALL = -3552
def shelf():
    """the guns of the armory: entity -> gun, y of its button. The buttons are gun_button_1-7 (pistols) and 16-21, 48 units apart"""
    B = [vec(KV[i]["origin"])[1] for i in range(len(KV)) if name(i).startswith("gun_button_")]; out = {}
    for i in range(len(KV)):
        if cl(i).startswith("prop_dynamic") and ("/v_" in KV[i]["model"] or "m4a1_s" in KV[i]["model"]): y = vec(KV[i]["origin"])[1]; out[i] = model_of(i).split("/")[2], min((q for q in B), key=lambda q: abs(q - y - (4 if y < 1000 else 18)))
    assert len(out) == 13 and len({q[1] for q in out.values()}) == 13, out; return out
def display(i):
    """like the old map (angles from the original): rifles hang upright with the barrel up, pistols lie flat with the barrel to the left, each in the middle under its button"""
    g, y = shelf()[i]; x0, y0, z0, x1, y1, z1 = (a + b for a, b in zip(GUN_BOX[g], GUN_AT[g] * 2)); rifle = y < 1000; s = 1.1 if rifle else 1.4; x = WALL - .3 + s * y0
    if rifle: return (x, y + s * (z0 + z1) / 2, min(52, 81.5 - s * (x1 - x0) / 2) - s * (x0 + x1) / 2), (-90, 90, 0), s
    return (x, y - s * (x0 + x1) / 2, 66 - s * (z0 + z1) / 2), (0, 90, 0), s

def with_extras(t):
    """puts extras/*.js into the script: kit.js first, every other file in a block of its own. sim_world.mjs does the same"""
    d = os.path.join(HERE, "extras"); fs = sorted(f for f in os.listdir(d) if f.endswith(".js") and f != "kit.js"); read = lambda f: open(os.path.join(d, f), encoding="utf8").read(); assert t.count("/*EXTRAS*/") == 1
    if not EXTRAS: return t.replace("/*EXTRAS*/", "const K = { games: [] }, kitClick = () => { };")
    return t.replace("/*EXTRAS*/", "\n".join([read("kit.js")] + [f"{{ // ---- extras/{f}\n{read(f)}\n}}" for f in fs]))

# ---------------------------------------------------------------- light
WALLS = rooms.planes(OF[0]); BOX = (-4128, -2624, -12352), (4672, 8000, 2112)
def moving_button(i): return cl(i) == "func_button" and not int(KV[i].get("spawnflags", 0) or 0) & 1
def flat_sign(i):
    """signs: at most 2 units thick, always there, never changing. An entity gets its light from the probes, which is wrong right in front of a wall, so these get a copy that is part of the world"""
    if moving_button(i) or cl(i) not in ("func_button", "func_brush") or frames(i) > 1 or KV[i].get("parentname") or name(i) in MADE or KV[i].get("StartDisabled", "0") == "1" or KV[i].get("renderamt", "255") != "255": return False
    if name(i) and any(fnmatch.fnmatch(name(i), v.split("\x1b")[0].lower()) and v.split("\x1b")[1].lower() in ("kill", "disable", "enable", "toggle", "alpha", "color", "addoutput", "break") for e in ENTS for _, v in e if "\x1b" in v): return False
    if any(A["mats"].get(f["m"], {}).get("mode") == "blend" for x in OF[i] for f in x["f"]): return False     # see-through things would be drawn twice
    return all(min(h - l for l, h in zip(*bounds([x]))) <= 2 and all(max(map(abs, f["n"])) > .999 for f in x["f"]) for x in OF[i])
if __name__ == "__main__":
    for i in range(len(KV)):
        if cl(i) == "ambient_generic": sound_event(i)
    pp = os.path.join(OUT, "postprocess", "basic_linear_post.vpost"); os.makedirs(os.path.dirname(pp), exist_ok=True)      # the post_processing_volume needs it, without it the screen turns pink
    if not os.path.exists(pp): shutil.copyfile(os.path.join(os.path.dirname(OUT), "addon_template", "postprocess", "basic_linear_post.vpost"), pp)
    os.makedirs(os.path.join(OUT, "maps", "scripts"), exist_ok=True); write_sounds(); write_fx(); data = json.dumps(script_data(), separators=(",", ":")); open(os.path.join(WORK, "script_data.json"), "w").write(data); print("script data", len(data) // 1024, "KB")
    js = os.path.join(HERE, "undertale.js")
    if os.path.exists(js):
        t = open(js, encoding="utf8").read(); t = with_extras(t); assert t.count("/*MAPDATA*/{}") == 1; open(os.path.join(OUT, "maps", "scripts", MAP + ".js"), "w", encoding="utf8", newline="").write(t.replace("/*MAPDATA*/{}", data))
    if not SCRIPT_ONLY: build()

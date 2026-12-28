"""A stand-in for Valve's template map, so that the generator can run where CS2 is not installed:   python stand_in.py FOLDER      then GAMEBOY_COLOR_TEMPLATE=FOLDER GAMEBOY_COLOR_OUT=... python ../build_gameboy_color_console.py
Made from a map of this project whose entities get other class names. Only to test the generator, never to build."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, "..", "..", ".."); sys.path.insert(0, os.path.join(ROOT, "tools"))
from vmap import *
m = load(os.path.join(ROOT, "projects", "electric_revamp", "snapshot", "prefabs", "ba_jail_electric_revamp_f3", "ba_jail_electric_revamp_f3_environment_prefab.vmap")); E = m["E"]; kids = set(world(E)["a"]["children"][1])
brush = next(e for i, e in entities(E) if i in kids and e["a"]["children"][1]); setp(E, brush, "classname", "func_bomb_target"); points = [e for i, e in entities(E) if i in kids and not e["a"]["children"][1]]
for e, c in zip(points, ["env_combined_light_probe_volume", "point_worldtext", "env_sky", "light_environment", "info_player_start", "team_select", "end_of_match", "post_processing_volume", "info_map_parameters"] + ["info_player_terrorist"] * 11 + ["info_player_counterterrorist"] * 11): setp(E, e, "classname", c)
os.makedirs(os.path.join(sys.argv[1], "maps"), exist_ok=True); os.makedirs(os.path.join(sys.argv[1], "postprocess"), exist_ok=True); save_checked(m, os.path.join(sys.argv[1], "maps", "xxx_mapname_xxx.vmap"))

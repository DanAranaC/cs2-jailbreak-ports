"""What the map does at the start of every round. Runs after fix_surf.py; the gameplay prefab starts from the same backup (before_surf).
    python projects/arcade/fix_rounds.py
In CS:GO a logic_auto did this (open the gates, only the easy strafe jump, cells button after 24 s, cells open after 45 s, random grenade, drone gun).
In CS2 it removes itself when the map loads and OnMultiNewRound never comes (measured with tests/engine_test.sh). Now it is the logic_relay "round_start", triggered by resetRound() of the script."""
import os, shutil, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
from vmap import *
P = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_arcade\maps\prefabs\jb_arcade_b6"; F = os.path.join(P, "jb_arcade_b6_gameplay.vmap"); B = r"C:\Joao\arcade_import\before_surf\jb_arcade_b6_gameplay.vmap"
if not os.path.exists(B): os.makedirs(os.path.dirname(B), exist_ok=True); shutil.copy2(F, B)
m = load(B); E = m["E"]; names = {name(X, e) for f in ("gameplay", "environment_prefab") for X in [E if f == "gameplay" else load(os.path.join(P, f"jb_arcade_b6_{f}.vmap"))["E"]] for i, e in entities(X)}
autos = [e for i, e in entities(E) if cls(E, e) == "logic_auto"]; assert len(autos) == 1; e = autos[0]; keep = []; gone = []
for k in e["a"]["connectionsData"][1]:
    c = E[k]["a"]; get = lambda a: c[a][1]
    if get("outputName") == "OnMultiNewRound" and get("targetName") in names and get("inputName") != "RunScriptCode": c["outputName"][1] = "OnTrigger"; keep.append(k)
    else: gone.append(" ".join((get("outputName"), get("targetName"), get("inputName"), get("overrideParam"))))
e["a"]["connectionsData"][1] = keep; setp(E, e, "classname", "logic_relay"); setp(E, e, "targetname", "round_start"); setp(E, e, "spawnflags", "0")
compact(m); save_checked(m, F); print(len(keep), "events at round start; left out, the script does them or the target does not exist:", gone)

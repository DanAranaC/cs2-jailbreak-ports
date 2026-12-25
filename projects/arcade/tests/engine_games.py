"""Fills tests/engine_games.js with what the map says: which button sends which input to the script. Writes tests/engine_games_now.js"""
import json, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), os.path.join(HERE, "..", "..", "..", "tools")]
from vmap import *; from dump import D
E = load(D + "gameplay.vmap")["E"]; out = {}
for i, e in entities(E):
    if cls(E, e) == "func_button" and name(E, e): out.setdefault(name(E, e), []).extend(c["overrideParam"][1] for c in connections(E, e) if c["targetName"][1] == "jail_script" and c["outputName"][1] in ("OnPressed", "OnIn", "OnDamaged"))
t = open(os.path.join(HERE, "engine_games.js"), encoding="utf8").read(); assert t.count("/*BUTTONS*/{}") == 1
open(os.path.join(HERE, "engine_games_now.js"), "w", encoding="utf8", newline="\n").write(t.replace("/*BUTTONS*/{}", json.dumps({k: sorted(set(v)) for k, v in out.items() if v and k != "tutorial_button"}))); print(sum(1 for v in out.values() if v), "buttons that talk to the script")

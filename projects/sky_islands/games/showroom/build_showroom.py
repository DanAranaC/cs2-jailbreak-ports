"""All own models in one small map, to walk around and judge them: size next to a player, light, collision. Not a game, not part of the hub.
    python build_showroom.py      then build.sh showroom"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, heaven as h
from heaven import MARBLE, GOLD, PAVE
g = Game("showroom"); rows = {}; LIST = []; WIDE = 2200
for n, q in own_models().items():
    if q["group"] != "part": rows.setdefault(q["group"], []).append(n)
rows = dict(sorted(rows.items(), key=lambda q: max(own_models()[n]['hi'][2] for n in q[1])))       # the tallest group stands in the back
x = 0; y1 = 0
for group, names in rows.items():
    y, deep = 0, 0; line = []; lines = [line]
    for n in names:
        q = own_models()[n]; w = max(q["hi"][1] - q["lo"][1], 56) + 50
        if y + w > WIDE and line: line = []; lines.append(line); y = 0
        line.append((n, y + w / 2 - (q["hi"][1] + q["lo"][1]) / 2, y + w / 2)); y += w; y1 = max(y1, y)
    for i, line in enumerate(lines):
        front = max(own_models()[n]["hi"][0] for n, *_ in line); back = min(own_models()[n]["lo"][0] for n, *_ in line); x -= front + 40
        if i == 0: g.text(group.upper(), (x + front + 30, -90, 40), 0, .8, "255 205 100 255", "", 64)
        for n, y, mid in line:
            q = own_models()[n]; up = max(0, -q["lo"][2]); g.seraph("show_seraph", (x, y, up)) if n == "angel_seraph" else g.model(n, (x, y, up)); LIST.append([n, [round(x, 1), round(y, 1), up], q["touch"], q["hi"]])
            if n == "sphere_stand":
                for part, axis, speed in (("a", "x", 14), ("b", "y", 22), ("c", "x", 34), ("star", "z", 40)): g.turning(f"show_{part}", "sphere_" + part, (x, y, 100), axis, speed, back=part == "c")
            g.text(n.replace("_", " "), (x + front + 14, mid, 6), 0, .22, "60 70 110 255", "", 64)
        x += back - 110
X0, X1, Y0, Y1 = x - 100, 420, -200, max(y1 + 150, 640)
S = [(300 + 70 * (i % 2), Y0 + 60 + (Y1 - Y0 - 120) * i / 15, 4, 180) for i in range(16)]; assert all(X0 + 20 < q[0] < X1 - 20 and Y0 + 20 < q[1] < Y1 - 20 for q in S), "a spawn is not above the floor"
def spread(a, b, most=1200): n = max(1, math.ceil((b - a) / most)); return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
for a, b in spread(X0, X1):
    for c, d in spread(Y0, Y1): g.block((a, c, -32), (b, d, 0), PAVE); g.b.probe((a, c, -10), (b, d, 500), 64)
for lo, hi in (((X0 - 16, Y0 - 16), (X0, Y1 + 16)), ((X1, Y0 - 16), (X1 + 16, Y1 + 16)), ((X0, Y0 - 16), (X1, Y0)), ((X0, Y1), (X1, Y1 + 16))): g.block((*lo, -32), (*hi, 48), MARBLE); g.block((*lo, 48), (*hi, 900), "materials/tools/toolsplayerclip.vmat")
mid = ((X0 + X1) / 2, (Y0 + Y1) / 2); art.sky(g, mid, tint="255 236 214", haze="255 226 190"); g.b.cubemap((300, 300, 120), (X0 - 50, Y0 - 50, -40), (X1 + 50, Y1 + 50, 1200), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv: art.materials(); h.materials()
    with open(os.path.join(HERE, "pictures", "showroom.txt"), "w", newline="\n") as f:        # one picture for every four models of a line
        rows = {}
        for n, at, *_ in LIST: rows.setdefault(at[0], []).append((n, at[1]))
        for x, q in rows.items():
            for i in range(0, len(q), 4): c = q[i:i + 4]; high = max(own_models()[n]["hi"][2] for n, _ in c); f.write(f"{c[0][0]} {x + max(150, high * 1.25):.0f} {(c[0][1] + c[-1][1]) / 2:.0f} {max(84, high * .55):.0f} {14 if high < 150 else 2} 180\n")
    g.finish(dict(models=LIST, turning=[m[0] for m in g.models if own_models()[m[0]]["group"] == "part"]), S[::2], S[1::2], moon=h.SUN, sun=(48, 40))

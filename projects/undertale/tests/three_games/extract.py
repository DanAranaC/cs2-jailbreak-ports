"""python -I extract.py br.pkl : keeps only the original brushes that the three rooms need, in original_brushes.json."""
import json, os, pickle, re, sys
WORLD = {   # room: numbers of the walls and floors in the original .bsp
    "simon": [110, 111, 112, 113, 114, 149, 150, 132, 329, 229, 231, 379, 600, 601, 605, 859, 236, 1771, *range(1671, 1680), *range(1780, 1784), *range(1788, 1806)],
    "colors": [60, 61, 62, 63, 64, 65, 66, 101, 116, 117, 120, 121, 122, 123, 224, 370, 372, 376, *range(484, 493), 494, 548, 118, 119, *range(518, 541), 542],
    "dodge": [31, 32, 67, 69, *range(70, 80), 88, 89, 90, 96, 222, 319, 324, 326, 501, 1639, 1640, 1687]}
ENT = re.compile(r"Toggle(Say|Wall)_|Hurt_|simonsays_ladder_brush$|by_(climb|laser\d|laser_beam\d|lavafall|lavafall_hurt|piston1_\d|platform)$")
B = pickle.load(open(sys.argv[1], "rb")); room = {i: r for r, l in WORLD.items() for i in l}; out = []; found = set()
for i, cls, name, contents, F in B:
    if not F or not (i in room or name and ENT.match(name)): continue
    found.add(i); f = [dict(n=[round(x, 5) for x in n], m=m.split("/")[-1], p=[[round(v, 3) for v in p] for p in P]) for m, n, P in F]
    out.append(dict(id=i, cls=cls, name=name or "", room=room.get(i, ""), faces=f))
print(len(out), "brushes, not found:", set(room) - found)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "original_brushes.json"), "w"), separators=(",", ":"))

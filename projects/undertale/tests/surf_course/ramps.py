"""The surf ramps of jb_undertale as pieces with a riding direction. `load_ramps()` also joins ramps that had a small step between them."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
MODES = {"": 7, "surf_supereasyramp": 1, "surf_easyramp": 3, "surf_hardramp": 4}      # bit 1 super easy, 2 easy, 4 hard

def direction(lo, hi):
    """(axis, sign) the players ride, from the position in the course."""
    x, y, z = [(a + b) / 2 for a, b in zip(lo, hi)]
    if x < -400 and y < 4200 and z > -900: return 1, 1                 # first ramp
    if z > -1000 and x < 2100: return 0, 1                             # second
    if x > 2150 and z > -1610: return (1, 1) if y < 7450 else (1, -1)  # long shaft, then the turn at the far wall
    if x > 2150: return 1, -1                                          # way back
    if z > -2700 and y < 5200: return 0, -1
    if z > -2700 and y < 5900 and x < 1300: return 0, 1
    if z > -2700: return 1, 1
    return 0, -1                                                       # last hall

class Ramp:
    def __init__(self, b):
        self.id, self.name, self.faces = b["id"], b["name"], b["faces"]; self.mask = MODES[b["name"]]
        P = [q for f in self.faces for q in f["p"]]; self.lo = [min(p[a] for p in P) for a in range(3)]; self.hi = [max(p[a] for p in P) for a in range(3)]
        self.axis, self.sign = direction(self.lo, self.hi); self.side = 1 - self.axis; self.mid = (self.lo[self.side] + self.hi[self.side]) / 2
    def slopes(self): return [f for f in self.faces if f["n"][2] > .3 and abs(f["n"][self.side]) > .5]
    def line(self, face, ridge):
        """Start and end point (riding direction) of the ridge or of the lower edge of a slope."""
        ps = sorted(face["p"], key=lambda p: abs(p[self.side] - self.mid)); ps = ps[:2] if ridge else ps[-2:]
        return sorted(ps, key=lambda p: p[self.axis] * self.sign)
    def ridge(self): return self.line(self.slopes()[0], True)
    def straight(self): a, b = self.ridge(); return abs(a[2] - b[2]) < .1
    def shear(self, dz):
        a, b = self.ridge(); s, e = a[self.axis], b[self.axis]
        for f in self.faces:
            for p in f["p"]: p[2] += dz * (e - p[self.axis]) / (e - s)
        import sys; sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "tools")); from vmap import normal
        for f in self.faces:
            n = normal([tuple(p) for p in f["p"]]); f["n"] = n if sum(x * y for x, y in zip(n, f["n"])) > 0 else [-x for x in n]

def data(): return json.load(open(os.path.join(HERE, "original_surf_brushes.json")))
def is_ramp(b): return ("ramp" in b["name"] or 1685 <= b["id"] <= 1711 or b["id"] == 545) and any(.3 < f["n"][2] < .7 for f in b["faces"])

def joints(R):
    """(before, after, gap along the ride, sideways offset, step down) for ramps that follow each other in at least one difficulty."""
    out = []
    for a in R:
        for b in R:
            if a is b or not a.mask & b.mask or (a.axis, a.sign) != (b.axis, b.sign): continue
            e, s = a.ridge()[1], b.ridge()[0]; gap = (s[a.axis] - e[a.axis]) * a.sign
            if -20 < gap < 20 and abs(a.mid - b.mid) < 30 and abs(s[2] - e[2]) < 60: out.append((a, b, gap, b.mid - a.mid, e[2] - s[2]))
    return out

def load_ramps(join=True):
    R = [Ramp(b) for b in data()["brushes"] if is_ramp(b)]; fixed = []
    if join:
        for r in sorted(R, key=lambda r: (r.axis, r.sign, r.ridge()[0][r.axis] * r.sign)):      # in riding order, so a raised piece passes nothing on
            for a, b, gap, side, step in joints(R):
                if b is r and abs(gap) < 1 and .5 < abs(step) <= 20 and b.straight(): b.shear(step); fixed.append((a.id, b.id, round(step, 2))); break
    return R, fixed

if __name__ == "__main__":
    for join in (False, True):
        R, fixed = load_ramps(join); print("joined" if join else "original", len(R), "ramps", fixed)
        for a, b, gap, side, step in joints(R):
            if not join or abs(step) > .3 or abs(side) > .3 or abs(gap) > .3: print(f"  {a.id} {a.name[5:-4]:9}-> {b.id} {b.name[5:-4]:9} modes {a.mask & b.mask} gap {gap:.2f} side {side:.2f} step down {step:.2f}{'' if b.straight() else ' curve'}")
    nxt = {a.id for a, *_ in joints(R)}; prv = {b.id for _, b, *_ in joints(R)}
    for r in R:
        if r.id not in prv or r.id not in nxt: a, b = r.ridge(); print(r.id, r.name, "xy"[r.axis], r.sign, "START" if r.id not in prv else "", "END" if r.id not in nxt else "", [round(v) for v in a], [round(v) for v in b])

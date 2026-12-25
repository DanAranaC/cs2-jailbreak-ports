"""Which connections of a map can not work in CS2? Checks every class, output and input against the fgd files.
python tools/check_io.py PREFAB_FOLDER [CS2_FOLDER]      A name found in the fgd is no proof that the game implements it."""
import collections, fnmatch, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmap import load, entities, cls, name, connections
CS = sys.argv[2] if len(sys.argv) > 2 else r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"
D, excluded = {}, set()
def read(p):
    t = re.sub(r"(?m)//[^\n]*$", "", re.sub(r'"[^"\n]*"', '""', open(p, encoding="latin1").read()))
    excluded.update(x.lower() for x in re.findall(r"@exclude\s+(\w+)", t))
    for part in re.split(r"(?m)^\s*(?=@\w+Class\b)", t)[1:]:
        flat, depth = [], 0                                   # drop { ... } metadata, it contains = and [
        for ch in part:
            if ch == "{": depth += 1
            if not depth: flat.append(ch)
            if ch == "}": depth = max(0, depth - 1)
        flat = "".join(flat); head, _, body = flat.partition("[")
        names = re.findall(r"=\s*(\w+)", head)
        if not names: continue
        d = D.setdefault(names[-1].lower(), dict(base=[], input=set(), output=set()))
        d["base"] += [x.strip().lower() for y in re.findall(r"base\s*\(([^)]*)\)", head, re.I) for x in y.split(",")]
        for k in ("input", "output"): d[k] |= {x.lower() for x in re.findall(r"\b" + k + r"\s+(\w+)\s*\(", body, re.I)}
for f in glob.glob(CS + r"\game\core\*.fgd") + [CS + r"\game\csgo\csgo.fgd"]: read(f)
def allof(c, k, seen=None):
    seen = seen or set()
    if c in seen or c not in D: return set()
    seen.add(c); return set.union(set(D[c][k]), *[allof(b, k, seen) for b in D[c]["base"]])
ents = []
for f in glob.glob(sys.argv[1] + "/*.vmap"):
    E = load(f)["E"]; ents += [(cls(E, e), name(E, e), [{k: v[1] for k, v in c.items()} for c in connections(E, e)]) for _, e in entities(E)]
n = collections.Counter(c for c, *_ in ents); print("== classes that CS2 does not have or excludes")
for c, k in n.most_common():
    if c and (c not in D or c in excluded): print(f"  {k:4} {c}", "(excluded)" if c in excluded else "(unknown)")
bad = collections.defaultdict(list); total = 0
for c, nm, cs in ents:
    for x in cs:
        total += 1; o, t, i = x["outputName"], x["targetName"], x["inputName"]
        if c in D and o.lower() not in allof(c, "output"): bad[f"output {c}.{o}"].append(nm)
        if t.startswith("!"): bad[f"input {t} {i} ({x.get('overrideParam')})"].append(nm); continue
        hit = {a for a, b, _ in ents if b and fnmatch.fnmatch(b.lower(), t.lower())}
        if not hit: bad[f"no entity named {t}"].append(nm)
        for h in hit:
            if h not in D or h in excluded: bad[f"target class {h} . {i}"].append(nm)
            elif i.lower() not in allof(h, "input"): bad[f"input {h}.{i}"].append(nm)
print("== connections", total, "| to look at:")
for k, v in sorted(bad.items()): print(f"  {len(v):4} {k}   from {sorted(set(v))[:4]}")

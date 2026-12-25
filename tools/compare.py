"""Did the importer lose anything? Compares the decompiled .vmf with the imported prefabs.

    python compare.py MAP.vmf PREFAB_FOLDER

Prints entity counts that differ, connections that vanished and names that changed. Run it right after the import:
the "lost" list is the to-do list for the map script.
"""
import collections, glob, os, re, sys
from vmap import *

vmf, folder = sys.argv[1:3]; C = collections.Counter
with open(vmf, encoding="latin1") as f: text = f.read()
old, old_names, old_io = C(), C(), C()
for block in re.split(r"(?m)^entity\s*$", text)[1:]:
    head = re.search(r'"classname" "([^"]+)"', block)
    if not head: continue
    old[head[1]] += 1; n = re.search(r'"targetname" "([^"]+)"', block)
    if n: old_names[n[1]] += 1
    io = re.search(r"connections\s*\{(.*?)\}", block, re.S)
    for out, val in re.findall(r'"([^"]+)" "([^"]*)"', io[1] if io else ""):
        p = re.split("[,\x1b]", val); old_io[head[1], out, p[0], p[1]] += 1
new, new_names, new_io = C(), C(), C()
for path in sorted(glob.glob(os.path.join(folder, "*.vmap"))):
    E = load(path)["E"]
    for _, e in entities(E):
        new[cls(E, e)] += 1
        if name(E, e): new_names[name(E, e)] += 1
        for c in connections(E, e): new_io[cls(E, e), c["outputName"][1], c["targetName"][1], c["inputName"][1]] += 1
print("== entities (vmf -> cs2)"); [print(f"  {k:32}{old[k]:5} -> {new[k]}") for k in sorted(set(old) | set(new)) if old[k] != new[k]]
print("== names that changed"); [print(f"  {k:32}{old_names[k]:5} -> {new_names[k]}") for k in sorted(set(old_names) | set(new_names)) if old_names[k] != new_names[k]]
print("== connections lost"); [print("  ", *k, "x", v) for k, v in sorted((old_io - new_io).items())]
print("== connections new or renamed"); [print("  ", *k, "x", v) for k, v in sorted((new_io - old_io).items())]

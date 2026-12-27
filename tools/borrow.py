"""Copies compiled models (and the materials and textures they need) of an installed Workshop map into the compiled folder of an addon, to try them out.
ONLY FOR TESTS: they belong to the authors of that map. Before anything is published they are replaced, or the author has agreed. They never go into git.
    python tools/borrow.py WORKSHOP_ID ADDON models/a/b.vmdl [more ...]"""
import os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vpk
STEAM = r"C:\Program Files (x86)\Steam\steamapps"; NEED = re.compile(rb"[\w\-./ ]+\.(?:vmdl|vmat|vtex|vmesh|vphys|vanim|vagrp|vseq|vpcf|vsnap|vmorf|vnmskel|vnmclip|vnmgraph)\b")
def data_start(p):
    with open(p, "rb") as f: _, ver, tree = struct.unpack("<III", f.read(12)); return (28 if ver == 2 else 12) + tree
def borrow(wid, addon, names):
    folder = os.path.join(STEAM, "workshop", "content", "730", wid); head = os.path.join(folder, wid + "_dir.vpk"); out = os.path.join(STEAM, "common", "Counter-Strike Global Offensive", "game", "csgo_addons", addon)
    have = {n: (pre, arc, off, size) for n, total, pre, arc, off, size in vpk.read(head)}; base = data_start(head); todo = [n + "_c" for n in names]; done = {}
    while todo:
        n = todo.pop()
        if n in done or n not in have: continue          # what is not in there comes from CS2 itself
        pre, arc, off, size = have[n]
        with open(head if arc == 0x7FFF else os.path.join(folder, f"{wid}_{arc:03d}.vpk"), "rb") as f: f.seek(off if arc == 0x7FFF else off - base); d = pre + f.read(size)
        done[n] = len(d); p = os.path.abspath(os.path.join(out, n)); assert p.startswith(os.path.abspath(out) + os.sep), "unsafe path"; os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f: f.write(d)
        todo += [m.decode().strip() + "_c" for m in NEED.findall(d)]
    return done
if __name__ == "__main__":
    d = borrow(sys.argv[1], sys.argv[2], sys.argv[3:]); miss = [n for n in sys.argv[3:] if n + "_c" not in d]; print(len(d), "files", sum(d.values()) // 1000000, "MB", "MISSING " + " ".join(miss) if miss else "")

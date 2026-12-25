"""List or extract files from a .vpk (a compiled map, or game/csgo/pak01_dir.vpk).

    python vpk.py ls FILE [TEXT]          files whose path contains TEXT, with sizes
    python vpk.py x  FILE TEXT FOLDER     extract the matching files (single-file vpks such as compiled maps)
    python vpk.py add FILE OTHER TEXT     put the files of OTHER whose path contains TEXT into FILE (single-file vpks), e.g. the .nav of an older build into a quick test build

Useful checks on a compiled map:  ls MAP.vpk cubemap   (nothing = reflections were never baked)
Finding CS2 sounds:               ls pak01_dir.vpk sounds/doors
"""
import os, struct, sys, zlib

def read(path):
    with open(path, "rb") as f:
        sig, ver, tree = struct.unpack("<III", f.read(12)); head = 28 if ver == 2 else 12; f.seek(head); d = f.read(tree)
    assert sig == 0x55AA1234, "not a vpk"
    p = 0
    def z():
        nonlocal p
        e = d.index(b"\0", p); s = d[p:e].decode("latin1"); p = e + 1; return s
    while ext := z():
        while folder := z():
            while name := z():
                _, pre, arc, off, size, _ = struct.unpack_from("<IHHIIH", d, p); p += 18; pb = d[p:p + pre]; p += pre
                yield f"{'' if folder == ' ' else folder + '/'}{name}.{ext}", pre + size, pb, arc, head + tree + off, size

def contents(path):
    """{name: bytes} of a single-file vpk"""
    out = {}
    with open(path, "rb") as f:
        for name, total, pre, arc, off, size in read(path): assert arc == 0x7FFF or not size, "data is in another archive file"; f.seek(off); out[name] = pre + f.read(size)
    return out

def write(path, files):
    """single-file vpk, version 1. files = {name: bytes}"""
    tree = {}; data = []; at = 0
    for name, b in files.items():
        folder, _, rest = name.rpartition("/"); base, _, ext = rest.rpartition("."); tree.setdefault(ext, {}).setdefault(folder or " ", []).append((base, zlib.crc32(b), at, len(b))); data.append(b); at += len(b)
    t = b""
    for ext, folders in tree.items():
        t += ext.encode("latin1") + b"\0"
        for folder, names in folders.items(): t += folder.encode("latin1") + b"\0" + b"".join(n.encode("latin1") + b"\0" + struct.pack("<IHHIIH", crc, 0, 0x7FFF, o, l, 0xFFFF) for n, crc, o, l in names) + b"\0"
        t += b"\0"
    t += b"\0"
    with open(path + ".tmp", "wb") as f: f.write(struct.pack("<III", 0x55AA1234, 1, len(t)) + t); f.writelines(data)
    assert contents(path + ".tmp") == files; os.replace(path + ".tmp", path)

if __name__ == "__main__":
    if sys.argv[1] == "add":
        path, other, want = sys.argv[2:5]; new = {n: b for n, b in contents(other).items() if want in n}; assert new, "nothing found"; write(path, {**contents(path), **new}); print("added", *new); sys.exit()
    cmd, path = sys.argv[1:3]; want = sys.argv[3] if len(sys.argv) > 3 else ""
    for name, total, pre, arc, off, size in read(path):
        if want not in name: continue
        if cmd == "ls": print(f"{total:>11} {name}"); continue
        assert arc == 0x7FFF or not size, "data is in another archive file: use Source 2 Viewer"
        out = os.path.abspath(os.path.join(sys.argv[4], name)); assert out.startswith(os.path.abspath(sys.argv[4]) + os.sep), "unsafe path"
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(path, "rb") as f, open(out, "wb") as g: f.seek(off); g.write(pre + f.read(size))
        print(out)

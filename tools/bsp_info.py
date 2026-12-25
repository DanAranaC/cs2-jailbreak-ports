"""Look inside a CS:GO .bsp before porting it.

    python bsp_info.py MAP.bsp [OUT_FOLDER]

Prints entity counts and what is packed in the map. With OUT_FOLDER also writes entities.txt (all keyvalues and logic) and pak.zip
(the map's own materials, models and sounds). VBSP version 21 = CS:GO.
"""
import collections, io, lzma, os, re, struct, sys, zipfile

with open(sys.argv[1], "rb") as f: d = f.read()
assert d[:4] == b"VBSP", "not a Source 1 map"
def lump(i):
    o, l = struct.unpack_from("<ii", d, 8 + 16 * i); b = d[o:o + l]
    if b[:4] == b"LZMA":
        size, z = struct.unpack_from("<II", b, 4); b = lzma.decompress(b[12:17] + struct.pack("<Q", size) + b[17:17 + z], format=lzma.FORMAT_ALONE)
    return b
ents = lump(0).rstrip(b"\0"); text = ents.decode("latin1")
blocks = [re.findall(r'^"([^"]*)" "(.*)"$', x, re.M) for x in re.findall(r"\{\n(.*?)\n\}", text, re.S)]
print("bsp version", struct.unpack_from("<i", d, 4)[0], "|", len(blocks), "entities"); print(collections.Counter(dict(b).get("classname") for b in blocks).most_common())
pak = lump(40); names = zipfile.ZipFile(io.BytesIO(pak)).namelist()
print("packed files", len(names), collections.Counter(n.rsplit(".", 1)[-1].lower() for n in names).most_common()); print("sounds:", [n for n in names if n.lower().endswith((".mp3", ".wav"))])
if len(sys.argv) > 2:
    os.makedirs(sys.argv[2], exist_ok=True)
    with open(os.path.join(sys.argv[2], "entities.txt"), "wb") as f: f.write(ents.replace(b"\x1b", b","))
    with open(os.path.join(sys.argv[2], "pak.zip"), "wb") as f: f.write(pak)

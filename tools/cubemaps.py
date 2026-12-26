"""The reflection pictures inside a compiled map (after buildcubemaps): average colour of each, in the order of the light boxes.   python tools/cubemaps.py MAP.vpk [NUMBER OUT.png = the 6 sides of one picture]"""
import io, struct, sys
import numpy as np
from PIL import Image
import vpk
def dds(data, size):       # BC6H unsigned, one picture
    h = b"DDS " + struct.pack("<7I", 124, 0x81007, size, size, len(data), 0, 0) + b"\0" * 44 + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + struct.pack("<5I", 95, 3, 0, 1, 0)
    return np.asarray(Image.open(io.BytesIO(h + data)).convert("RGB")).astype(float) / 255
def picture(path):
    return next(d for n, d in vpk.contents(path).items() if n.endswith("env_cubemap_array.vtex_c"))
def side(d, count, k, size=4):       # small sizes are stored first
    bytes_of = lambda s: max(1, s // 4) ** 2 * 16; sizes = [4, 8, 16, 32, 64, 128, 256]; at = len(d) - 6 * count * sum(map(bytes_of, sizes))
    for s in sizes:
        if s == size: return dds(d[at + k * bytes_of(s):at + (k + 1) * bytes_of(s)], s)
        at += 6 * count * bytes_of(s)
def count_of(d): return (len(d)) // (6 * sum(max(1, s // 4) ** 2 * 16 for s in (4, 8, 16, 32, 64, 128, 256)))
if __name__ == "__main__":
    d = picture(sys.argv[1]); n = count_of(d)
    if len(sys.argv) > 2: Image.fromarray((np.hstack([side(d, n, int(sys.argv[2]) * 6 + f, 128) for f in range(6)]) * 255).astype(np.uint8)).save(sys.argv[3])
    else:
        for i in range(n): print(i, np.mean([side(d, n, i * 6 + f).mean((0, 1)) for f in range(6)], 0).round(3))

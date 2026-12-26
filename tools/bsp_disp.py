"""Displacements of a CS:GO map: real shape and collision flags.   python tools/bsp_disp.py MAP.bsp [TEXT of the material]
flags: 2 = no physics, 4 = no players, 8 = no bullets"""
import lzma, struct, sys
import numpy as np
def read(path):
    d = open(path, "rb").read()
    def lump(i):
        o, l = struct.unpack_from("<ii", d, 8 + 16 * i); b = d[o:o + l]
        if b[:4] != b"LZMA": return b
        a, c = struct.unpack_from("<II", b, 4); return lzma.decompress(b[12:17] + struct.pack("<Q", a) + b[17:17 + c], format=lzma.FORMAT_ALONE)
    F = lump(7) or lump(58); TI = lump(6); TD = lump(2); SD = lump(43); ST = np.frombuffer(lump(44), "<i4"); V = np.frombuffer(lump(3), "<f4").reshape(-1, 3); ED = np.frombuffer(lump(12), "<u2").reshape(-1, 2); SE = np.frombuffer(lump(13), "<i4"); DI = lump(26); DV = np.frombuffer(lump(33), "<f4").reshape(-1, 5)
    mat = lambda ti: SD[ST[struct.unpack_from("<i", TD, 32 * struct.unpack_from("<i", TI, 72 * ti + 68)[0] + 12)[0]]:].split(b"\0", 1)[0].decode().lower(); out = []
    for i in range(len(DI) // 176):
        start = np.array(struct.unpack_from("<3f", DI, 176 * i)); vs, _, power, flags = struct.unpack_from("<4i", DI, 176 * i + 12); face = struct.unpack_from("<H", DI, 176 * i + 36)[0]
        _, _, _, fe, ne, ti, disp = struct.unpack_from("<HBBihhh", F, 56 * face); P = np.array([V[ED[abs(SE[fe + k])][0 if SE[fe + k] >= 0 else 1]] for k in range(4)], float); k = int(np.argmin(np.linalg.norm(P - start, axis=1))); P = np.roll(P, -k, 0); n = 2 ** power + 1; q = []
        for r in range(n):
            a = P[0] + (P[1] - P[0]) * r / (n - 1); b = P[3] + (P[2] - P[3]) * r / (n - 1)
            for c in range(n): v = DV[vs + r * n + c]; q.append(a + (b - a) * c / (n - 1) + v[:3] * v[3])
        out.append(dict(material=mat(ti), power=power, flags=flags & 0x7fffffff if flags < 0 else 0, raw=flags, base=P, points=np.array(q).reshape(n, n, 3)))
    return out
if __name__ == "__main__":
    for x in read(sys.argv[1]):
        if len(sys.argv) < 3 or sys.argv[2] in x["material"]: p = x["points"].reshape(-1, 3); print(x["material"], "power", x["power"], "flags", hex(x["raw"] & 0xffffffff), "real shape", p.min(0).round(1).tolist(), p.max(0).round(1).tolist())

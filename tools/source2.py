"""Reads compiled CS2 maps without any other program: entities with their connections, and the collision shapes. Only to look and measure, never to copy parts of other people's maps.
    python tools/source2.py ents WORKSHOP_ID_OR_VPK [TEXT]     entities, how many of each kind, or all whose text contains TEXT
As a module: files(id) = {name: bytes} of the map, entities(files), shapes(files)"""
import glob, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vpk
WORKSHOP = "C:/Program Files (x86)/Steam/steamapps/workshop/content/730"
def lz4(s, out):
    i, n = 0, len(s)
    while i < n:
        t = s[i]; i += 1; l = t >> 4
        if l == 15:
            while True:
                c = s[i]; i += 1; l += c
                if c != 255: break
        out += s[i:i + l]; i += l
        if i >= n: break
        r = s[i] | s[i + 1] << 8; i += 2; m = (t & 15) + 4
        if m == 19:
            while True:
                c = s[i]; i += 1; m += c
                if c != 255: break
        b = len(out) - r
        if r >= m: out += out[b:b + m]
        else: p = bytes(out[b:]); out += (p * (m // r + 1))[:m]
    return out
def unpack(method, data, size):
    if method == 0: return bytes(data[:size])
    if method == 1: return bytes(lz4(bytes(data), bytearray()))
    from compression import zstd
    out, data = b"", bytes(data)       # one frame after the other. Other bytes may follow the last one, zstd.decompress would stop there with an error
    while data[:4] == b"\x28\xb5\x2f\xfd": z = zstd.ZstdDecompressor(); out += z.decompress(data); data = z.unused_data
    return out
class Buf:
    def __init__(s, d, p, n1, n2, n4, n8, after4=0):
        s.d = d; s.b1 = p; p += n1
        if n2: p += -p % 2
        s.b2 = p; p += n2 * 2
        if n4: p += -p % 4
        s.b4 = p; p += n4 * 4
        if n8: p += -p % 8
        s.b8 = p; p += n8 * 8; s.end = p
    def one(s): s.b1 += 1; return s.d[s.b1 - 1]
    def get(s, f, w): k = "b" + str(w); p = getattr(s, k); setattr(s, k, p + w); return struct.unpack_from(f, s.d, p)[0]
def kv3(d):
    """binary KV3, version 2 to 5 -> dicts, lists, numbers, texts, bytes"""
    ver = d[0]; assert d[1:4] == b"3VK" and ver >= 2, d[:4]; method, _, frame = struct.unpack_from("<IHH", d, 20); n1, n4, n8, nt, no, na, un, co, blocks, blob = struct.unpack_from("<IIIIHHIIII", d, 28); p = 64; n2 = 0; zs = 0
    if ver >= 4: n2, zs = struct.unpack_from("<II", d, p); p += 8
    if ver >= 5:
        u1, c1, u2, c2, m1, m2, m4, m8, _, o2, _, _ = struct.unpack_from("<12I", d, p); p += 48; A = unpack(method, d[p:p + c1] if method else d[p:p + u1], u1); p += c1 if method else u1; B = unpack(method, d[p:p + c2] if method else d[p:p + u2], u2); p += c2 if method else u2
        aux = Buf(A, 0, n1, n2, n4, n8); ns = aux.get("<i", 4); strings = []
        for _ in range(ns): e = A.index(0, aux.b1); strings.append(A[aux.b1:e].decode("utf8", "replace")); aux.b1 = e + 1
        lens = list(struct.unpack_from(f"<{o2}I", B, 0)); main = Buf(B, 4 * o2, m1, m2, m4, m8); T, tp, tail = B, main.end, main.end + nt; lens.reverse(); objlen = lens.pop; rest = d[p:]; blobs = None
    else:
        raw = d[p:p + co] if method else d[p:]; A = unpack(method, raw, un + (blob if not method else 0)); main = aux = Buf(A, 0, n1, n2, n4, n8); ns = main.get("<i", 4); q = main.end; start = q; strings = []
        for _ in range(ns): e = A.index(0, q); strings.append(A[q:e].decode("utf8", "replace")); q = e + 1
        T, tp, tail = A, q, start + nt if ver >= 2 else 0; objlen = None; B = A; rest = d[p + co:] if method else d[p + un:]; blobs = A[un:un + blob] if method != 1 else None
    if blocks:
        sizes = struct.unpack_from(f"<{blocks}I", B, tail)
        if blobs is None or ver >= 5:
            if method == 1:
                comp = struct.unpack_from(f"<{zs // 2}H", B, tail + 4 * blocks + 4); out = bytearray(); at = 0
                for c in comp: lz4(bytes(rest[at:at + c]), out); at += c
                blobs = bytes(out)
            elif method == 2: blobs = unpack(2, rest, blob)
            else: blobs = bytes(rest[:blob])
        assert len(blobs) >= sum(sizes), f'blobs {len(blobs)} of {sum(sizes)}'; left = [0, 0]
    cur = [main, aux]
    def kind():
        nonlocal tp
        t = T[tp]; tp += 1
        if t & 0x80: t &= 0x3F; tp += 1
        return t
    def value(t):
        b = cur[0]
        if t == 9: return {(lambda i: strings[i] if i >= 0 else "")(b.get("<i", 4)): value(kind()) for _ in range(objlen() if objlen else b.get("<i", 4))}
        if t == 6: i = b.get("<i", 4); return strings[i] if i >= 0 else ""
        if t == 8: return [value(kind()) for _ in range(b.get("<i", 4))]
        if t in (10, 24): n = b.one() if t == 24 else b.get("<i", 4); k = kind(); return many(k, n)
        if t == 25:
            n = b.one(); k = kind(); cur.reverse(); r = many(k, n); cur.reverse(); return r
        if t == 7:
            if blocks: n = sizes[left[0]]; left[0] += 1; r = blobs[left[1]:left[1] + n]; left[1] += n; return r
            n = b.get("<i", 4); r = b.d[b.b1:b.b1 + n]; b.b1 += n; return bytes(r)
        if t == 1: return None
        if t == 2: return bool(b.one())
        if t == 13: return True
        if t == 14: return False
        if t in (15, 26): return 0       # 26 and 27: only in newer maps, unsigned 0 and 1 (found by looking, no data behind them)
        if t in (16, 27): return 1
        if t == 17: return 0.0
        if t == 18: return 1.0
        if t == 23: return b.one()
        f, w = {3: ("<q", 8), 4: ("<Q", 8), 5: ("<d", 8), 11: ("<i", 4), 12: ("<I", 4), 19: ("<f", 4), 20: ("<h", 2), 21: ("<H", 2)}[t]; return b.get(f, w)
    def many(k, n):
        if k in (5, 11, 12, 19) and n > 8: f, w = {5: ("d", 8), 11: ("i", 4), 12: ("I", 4), 19: ("f", 4)}[k]; b = cur[0]; a = "b" + str(w); p = getattr(b, a); setattr(b, a, p + n * w); return list(struct.unpack_from(f"<{n}{f}", b.d, p))
        return [value(k) for _ in range(n)]
    r = value(kind()); assert tp == tail, f'types left {tail - tp}'; return r
def blocks(d): o, n = struct.unpack_from("<II", d, 8); return [(d[p:p + 4].decode(), d[p + 4 + a:p + 4 + a + s]) for p in range(8 + o, 8 + o + 12 * n, 12) for a, s in [struct.unpack_from("<II", d, p + 4)]]
def data(d, name="DATA"): return kv3(next(b for n, b in blocks(d) if n == name))
def outer(path):
    """the biggest maps/*.vpk of a Workshop item, also when it lies in several files"""
    best = max((q for q in vpk.read(path) if q[0].startswith("maps/") and q[0].endswith(".vpk") and "skybox" not in q[0]), key=lambda q: q[1]); n, t, pre, arc, off, size = best; f = path if arc == 0x7FFF else path.replace("_dir.vpk", f"_{arc:03d}.vpk")
    if arc != 0x7FFF:       # vpk.read counts from the _dir file, the parts begin at 0
        with open(path, "rb") as h: _, ver, tree = struct.unpack("<III", h.read(12)); off -= tree + (28 if ver == 2 else 12)
    with open(f, "rb") as h: h.seek(off); return n, pre + h.read(size)
def files(item, want=("vents_c", "world_physics.vmdl_c", "world_physics.vphys_c")):
    """the entity and collision files of a map: a Workshop number or the path of a .vpk"""
    path = str(item)
    if path.isdigit(): d = f"{WORKSHOP}/{path}"; path = next(iter(glob.glob(d + "/*_dir.vpk")), f"{d}/{path}.vpk")
    import io, tempfile; inner = None
    try: name, blob = outer(path)
    except ValueError: name, blob = path, open(path, "rb").read()
    t = tempfile.NamedTemporaryFile(delete=False, suffix=".vpk"); t.write(blob); t.close(); out = {}
    with open(t.name, "rb") as f:
        for n, total, pre, arc, off, size in vpk.read(t.name):
            if n.endswith(want): f.seek(off); out[n] = pre + f.read(size)
    os.unlink(t.name); out["name"] = name; return out
def murmur(s, seed=0x31415926):
    s = s.lower().encode(); m = 0x5bd1e995; h = (seed ^ len(s)) & 0xffffffff; i = 0
    while len(s) - i >= 4: k = struct.unpack_from("<I", s, i)[0] * m & 0xffffffff; k ^= k >> 24; k = k * m & 0xffffffff; h = h * m & 0xffffffff ^ k; i += 4
    r = s[i:]
    if len(r) == 3: h ^= r[2] << 16
    if len(r) >= 2: h ^= r[1] << 8
    if r: h = (h ^ r[0]) * m & 0xffffffff
    h ^= h >> 13; h = h * m & 0xffffffff; return h ^ h >> 15
KEYS = "classname targetname origin angles scales model target parentname message spawnflags speed damage delay wait lip movedir health startdisabled filtername landmark distance volume soundevent soundname rendercolor teamnum team teamnumber enabled lifetime text fontsize priority skin sequence defaultanim solid rendermode renderamt gravity maxdist effect_name start_active preset color brightness range hammeruniqueid buymenu weaponname ammo item_name entitytemplate template01 template02 template03 case01 case02 case03 case04 case05 case06 case07 case08 case09 case10 refiretime targetentityname minvalue maxvalue startvalue filterclass filterteam pushdir impulse_dir returndelay distancefromstart opendir spawnpos dmg forceclosed blockdamage world_text point_text worldname skyname mapname cspointscript cs_script vscripts".split(); HASH = {murmur(k): k for k in KEYS}
def old_values(b):
    """the older way: a small list of hashes"""
    v, n1, n2 = struct.unpack_from("<III", b, 0); p = 12; out = {}
    F = {1: "f", 3: "fff", 4: "ffff", 5: "i", 6: "B", 9: "BBBB", 26: "Q", 37: "I", 39: "fff", 45: "fff"}
    for j in range(n1 + n2):
        h, = struct.unpack_from("<I", b, p); p += 4; key = HASH.get(h, f"#{h:08x}")
        if j >= n1: e = b.index(0, p); key = b[p:e].decode("latin1"); p = e + 1
        t, = struct.unpack_from("<I", b, p); p += 4
        if t == 30: e = b.index(0, p); out[key] = b[p:e].decode("utf8", "replace"); p = e + 1
        else: q = struct.unpack_from("<" + F[t], b, p); p += struct.calcsize("<" + F[t]); out[key] = q[0] if len(q) == 1 else list(q)
    return out
def entities(f):
    out = []
    for n, d in f.items():
        if not n.endswith("vents_c"): continue
        for e in data(d).get("m_entityKeyValues", []):
            q = e.get("keyValues3Data") or e.get("m_keyValuesData") or e.get("keyValuesData")
            if isinstance(q, dict): v = {**(q.get("attributes") or {}), **(q.get("values") or q)}
            else: v = old_values(q)
            v = {k.lower(): x for k, x in v.items()}; v["_file"] = n.split("/")[-1][:-8]; v["_out"] = [(c["m_outputName"], c["m_targetName"], c["m_inputName"], c.get("m_overrideParam", ""), c.get("m_flDelay", 0)) for c in e.get("m_connections", [])]; out.append(v)
    return out
def shapes(f):
    """[(kind, attribute words, points (n,3), triangles (m,3) or None)]"""
    out = []
    for n, d in f.items():
        if "world_physics" not in n: continue
        b = dict(blocks(d)); q = kv3(b.get("PHYS") or b["DATA"]); at = [(a.get("m_CollisionGroupString", ""), tuple(a.get("m_InteractAsStrings") or a.get("m_PhysicsTagStrings") or ())) for a in q["m_collisionAttributes"]]
        num = lambda v, t: np.frombuffer(v, t) if isinstance(v, bytes) else np.array(v, t)
        for part in q["m_parts"]:
            s = part["m_rnShape"]
            for h in s["m_hulls"]: H = h["m_Hull"]; v = H.get("m_VertexPositions") or H["m_Vertices"]; out.append(("hull", at[h["m_nCollisionAttributeIndex"]], num(v, "f4").reshape(-1, 3), None))
            for m in s["m_meshes"]: M = m["m_Mesh"]; out.append(("mesh", at[m["m_nCollisionAttributeIndex"]], num(M["m_Vertices"], "f4").reshape(-1, 3), num(M["m_Triangles"], "i4").reshape(-1, 3)))
    return out
if __name__ == "__main__":
    from collections import Counter
    f = files(sys.argv[2]); E = entities(f); print(f["name"], len(E), "entities")
    if len(sys.argv) > 3: [print({k: v for k, v in e.items() if not k.startswith("#")}) for e in E if sys.argv[3].lower() in str(e).lower()]
    else: [print(n, c) for c, n in Counter(e.get("classname") for e in E).most_common()]

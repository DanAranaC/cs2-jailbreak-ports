"""One number for everything in a .vmap except its random ids: the same number = the same map. For checking that a change in a generator changed nothing else.
    python tools/fingerprint.py A.vmap [B.vmap ...]"""
import hashlib, sys
import vmap

if __name__ == "__main__":
    for f in sys.argv[1:]:
        E = vmap.load(f)["E"]; h = hashlib.sha256()
        for e in E: h.update(repr((e["t"], [(k, v) for k, v in sorted(e["a"].items()) if k != "referenceID"])).encode())
        print(h.hexdigest()[:16], len(E), "elements", f)

"""Did CS2 get the models as Blender made them? Compares size, direction and number of collision bodies of the compiled files.   python check_models.py CS2_FOLDER models.json"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
U, J = sys.argv[1], json.load(open(sys.argv[2])); D = U + "/game/csgo_addons/jail_sky_games/models/sky/"; num = lambda s: [float(v) for v in s.replace("\n", " ").split(",")]
def one(n):
    q = J[n]; f = f"{D}{n}.vmdl_c"
    if not os.path.exists(f): return [n + ": not compiled"], 0
    t = subprocess.run([U + "/game/bin/win64/resourceinfo.exe", "-i", f, "-all"], capture_output=True, text=True, errors="replace").stdout; k = t.find("m_hulls"); head = t if k < 0 else t[:k]; out = []
    lo, hi = [num(re.search(a + r"\s*=\s*\[([^\]]+)\]", head)[1]) for a in ("m_vMinBounds", "m_vMaxBounds")]
    if max(abs(a - b) for a, b in zip(lo + hi, q["lo"] + q["hi"])) > .1: out.append(f"{n}: Blender {q['lo']} {q['hi']}, CS2 {lo} {hi}")
    hulls = 0 if k < 0 else len(re.findall(r"m_vMinBounds", t[k:]))
    if hulls != q["hulls"]: out.append(f"{n}: {q['hulls']} hulls made, {hulls} in CS2")
    if "error" in t.lower().replace("m_flerror", "") and "models/dev/error" in t: out.append(n + ": error material")
    return out, os.path.getsize(f)
with ThreadPoolExecutor(8) as p: r = list(p.map(one, J))
bad = [b for q, _ in r for b in q]; [print("PROBLEM", b) for b in bad]; print(f"{len(J)} models checked in CS2 files, {sum(s for _, s in r) / 1e6:.2f} MB, {len(bad)} problems"); sys.exit(bool(bad))

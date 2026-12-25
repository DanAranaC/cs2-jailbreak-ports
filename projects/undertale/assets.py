"""Converts the textures, models and sounds packed in the original map into addon jail_undertale (CS2 formats, not compiled yet). The work is done by tools/source1_assets.py, here is only what is special in this map.
    python projects/undertale/assets.py      reads PAK, writes materials, models, sounds and WORK/assets.json. Then compile_assets.sh"""
import collections, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import source1_assets as A
from source1_assets import MATS, MODELS, materials, model, png, put, sounds, vmat
PAK = r"C:\Users\joaoc\Downloads\jb_undertale\info\pak.zip"; WORK = r"C:\Joao\undertale_import"
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; OUT = os.path.join(CS2, "content", "csgo_addons", "jail_undertale")

def special():
    """what the general rules can not know"""
    key = "effects/combineshield/comshieldwall3"; MATS[key] = dict(frames=1, mode="blend", w=256, h=256); f = f"materials/{key}"     # 31 frames of moving noise: a plain see-through purple instead
    put(f + "_color.png", png(np.full((16, 16, 3), (170, 80, 200), np.uint8), False)); put(f + "_trans.png", png(np.full((16, 16), 90, np.uint8), False))
    for g in (False, True): put(f"{f}{'_glow' if g else ''}.vmat", vmat("csgo_unlitgeneric.vfx" if g else "csgo_lightmappedgeneric.vfx", f + "_color.png", f + "_trans.png", "blend", "", g))
    for key, c in {"cs_italy/black": (.004,) * 3, "cs_havana/white": (.8,) * 3}.items():
        MATS[key] = dict(frames=1, mode="solid", w=64, h=64); a = np.full((16, 16, 3), round(255 * c[0] ** (1 / 2.2)), np.uint8); put(f"materials/{key}_color.png", png(a, False))
        for g in (False, True): put(f"materials/{key}{'_glow' if g else ''}.vmat", vmat("csgo_unlitgeneric.vfx" if g else "csgo_lightmappedgeneric.vfx", f"materials/{key}_color.png", "", "solid", "", g))

if __name__ == "__main__":
    A.setup(PAK, OUT, "undertale"); materials(); special(); print(len(MATS), "materials", collections.Counter(m["mode"] for m in MATS.values()), {k: m["frames"] for k, m in MATS.items() if m["frames"] > 1})
    for p, n, ch, s in [("brewstersmodels/undertale/napstablook", "napstablook", {}, 0), ("fn_gooddummy", "gooddummy", {}, 1), ("fn_maddummy", "maddummy", {}, 1), ("humin/snowdin/annoyingdog/standing", "dog_standing", {}, 1), ("humin/snowdin/annoyingdog/sleeping", "dog_sleeping", {}, 1),
                        ("props/jb_undertale/mettaton", "mettaton", {}, 1), ("undertale/flowey_bodygroups", "flowey", {}, 1), ("undertale/flowey_bodygroups", "flowey_face1", {0: 1}, 1)] + [(f"props/jb_undertale/pillar{i}", f"pillar{i}", {}, 1) for i in ("", 2, 3, 4)]: model(f"models/{p}.mdl", n, ch, bool(s))
    for n, m in MODELS.items(): print(n, m)
    json.dump(dict(mats=MATS, models=MODELS, sounds=sounds()), open(os.path.join(WORK, "assets.json"), "w")); print("done")

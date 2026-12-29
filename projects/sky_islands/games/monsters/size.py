"""How heavy are the twelve monsters in the game? Only files that the models really use. João: at most 50 MB (2026-12-28), else only 4 monsters"""
import glob, os, sys
G = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/game/csgo_addons/jail_sky_games/"; S = lambda *p: sum(os.path.getsize(f) for q in p for f in glob.glob(G + q)) / 1e6; all_ = 0
for n in "eye mask crown moth wolf spider serpent ram hand kraken whale dragon".split():
    m, t = (S("models/dragon/head.vmdl_c"), S("materials/dragon/*_c")) if n == "dragon" else (S(f"models/monsters/{n}.vmdl_c"), S(f"materials/monsters/{n}_*_c", f"materials/monsters/skin_{n}*_c")); all_ += m + t; print(f"{n:8} model {m:5.2f}  textures {t:5.2f} MB")
all_ += S("materials/monsters/m_*_c"); print(f"ALL {all_:.1f} MB", "OK" if all_ <= 50 else "TOO HEAVY"); sys.exit(all_ > 50)

"""The skin pictures for the game: a little lighter than in Blender. The materials use NAME_game.png, not NAME_color.png, so this must run after every bake (models.sh, build_monsters.py and build_jails.py do it).   python skins.py [CONTENT_FOLDER]"""
import glob, os, sys
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
GAIN = dict(hand=.42)          # darker or lighter skin of one monster. After a change delete its _game.png
def make(content):
    def one(p):
        q = p.replace("_color.png", "_game.png")
        if os.path.exists(q) and os.path.getmtime(q) >= os.path.getmtime(p): return
        a = (np.asarray(Image.open(p).convert("RGB")).astype("f4") / 255) ** 2.2; Image.fromarray((np.clip(a * np.array((1.12, 1.08, 1.05), "f4") * GAIN.get(os.path.basename(p)[:-10], 1), 0, 1) ** (1 / 2.2) * 255).astype("u1")).save(q, compress_level=1); print("skin for the game:", os.path.basename(q))
    with ThreadPoolExecutor(3) as e: list(e.map(one, glob.glob(os.path.join(content, "materials", "monsters", "*_color.png"))))
if __name__ == "__main__": make(sys.argv[1] if len(sys.argv) > 1 else "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games")

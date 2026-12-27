"""Pictures of single commands of Colors while they run. The map must be loaded (pictures.sh).    python projects/sky_islands/games/pictures/colors_demo.py OUT_FOLDER [kind:level ...]"""
import ctypes, glob, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../../../tools")); from cs2_console import Game
from PIL import Image
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; out = sys.argv[1]; os.makedirs(out, exist_ok=True); g = Game(); log = ""
WHAT = sys.argv[2:] or ["laser:1", "laser:3", "stars:2", "shade:0", "shade:2", "lights:0", "crates:1", "crates:3"]; LEVEL = ["easy", "medium", "hard", "extreme"]
U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
def do(*c, t=.15):
    global log
    for q in c: g.send(q); log += g.hear(t)
do("sv_cheats 1", "god", "cl_drawhud 1", "r_drawpanorama 1", "r_drawviewmodel 0", "cl_showfps 0", "jointeam 2 1", t=.3); do("say !bots 7", t=3); do("say !damage 0", "noclip 1")
for q in WHAT:
    k, l = q.split(":"); do("say !stop", t=.8); do(f"say !level {LEVEL[int(l)]}", f"say !order {k}", t=.8); do("setpos_exact -425 -425 185; setang_exact 20 45 0", t=.4); do("say !start", t=4.3)
    for i in range(5): do(f"jpeg_screenshot co_{k}{l}_{i} 90", t=2.1)
do("say !stop", t=1); do("say !kick", "say !order", "r_drawviewmodel 1", "noclip 0")
print("\n".join(l for l in log.splitlines() if "problem" in l)[:1500]); ims = []
for f in sorted(glob.glob(CS2 + r"\game\csgo*\**\screenshots\co_*.jp*g", recursive=True), key=os.path.getmtime): q = f"{out}/{os.path.basename(f)}"; shutil.move(f, q); ims.append(Image.open(q).convert("RGB"))
s = Image.new("RGB", (5 * 640, 360 * ((len(ims) + 4) // 5)))
for i, m in enumerate(ims): s.paste(m.resize((640, 360)), (640 * (i % 5), 360 * (i // 5)))
s.save(out + "/sheet.jpg", quality=86); print(len(ims), "pictures")

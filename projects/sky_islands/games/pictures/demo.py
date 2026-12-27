"""Pictures of a running Wipeout game: flight, race, finish, last one standing. The map must be loaded (pictures.sh).    python projects/sky_islands/games/pictures/demo.py OUT_FOLDER"""
import ctypes, glob, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../../../tools")); from cs2_console import Game
from PIL import Image
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; J = CS2 + r"\content\csgo_addons\jail_sky_games\maps\scripts\wipeout.js"; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
src = open(J, encoding="utf8").read(); g = Game()
U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
for c in ("sv_cheats 1", "noclip 0", "cl_drawhud 1", "r_drawpanorama 1", "r_drawviewmodel 1", "cl_showfps 0", "god", "jointeam 2 1"): g.send(c); g.hear(.2)
g.hear(3); log = ""
try:
    open(J, "w", encoding="utf8", newline="\n").write(src.replace("mixDoors(); run();", "mixDoors(); run();\n" + open(os.path.join(HERE, "wipeout_demo.js"), encoding="utf8").read())); t = time.time()
    while "DEMO 0" not in log and time.time() - t < 40: log += g.hear(.1)
    t = time.time(); print("began", "DEMO 0" in log)
    for n, s in (("film1", .9), ("film2", 3), ("start", 6.5), ("go", 9.0), ("ball", 11.5), ("punch", 15.8), ("doors", 18.9), ("river", 21.9), ("mill", 24.6), ("hill", 27.9), ("win", 31.2), ("last1", 41.5), ("last2", 44.5), ("last3", 46.5)):
        while time.time() - t < s: log += g.hear(.05)
        g.send(f"jpeg_screenshot demo_{n} 92")
    log += g.hear(3)
finally: open(J, "w", encoding="utf8", newline="\n").write(src); log += g.hear(3); g.send("bot_kick"); g.send("bot_stop 0")
print("\n".join(l for l in log.splitlines() if "problem" in l or "rror" in l)[:1500])
ims = []
for f in sorted(glob.glob(CS2 + r"\game\csgo*\**\screenshots\demo_*.jp*g", recursive=True), key=os.path.getmtime): n = os.path.basename(f)[5:].split("_")[0].split(".")[0].rstrip("0") ; q = f"{out}/{os.path.basename(f)}"; shutil.move(f, q); ims.append(Image.open(q).convert("RGB"))
s = Image.new("RGB", (1920, 600 * ((len(ims) + 1) // 2)))
for i, m in enumerate(ims): s.paste(m.resize((960, 600)), (960 * (i % 2), 600 * (i // 2)))
s.save(out + "/sheet.jpg", quality=86); print(len(ims), "pictures")

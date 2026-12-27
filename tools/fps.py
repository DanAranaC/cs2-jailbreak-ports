"""Frames per second of a map from fixed views. CS2 must run with -tools -insecure -netconport 29000. Its window comes to the front, do not touch the PC meanwhile.
    python tools/fps.py ADDON MAP VIEWS.txt [NAME ...] [--cmd "command" ...]      VIEWS.txt = lines NAME x y z pitch yaw (projects/sky_islands/games/pictures). About 4 s per view
The screen can cap the frames (felipe: 180), then fps says nothing. So it also prints the work per frame: gpu = milliseconds of the graphics card at 1900 MHz, cpu = processor time of cs2 over all cores.
fps_max is put back at the end."""
import ctypes, os, re, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cs2_console import Game
a = sys.argv[1:]; cmd = a[a.index("--cmd") + 1:] if "--cmd" in a else []; a = a[:a.index("--cmd")] if "--cmd" in a else a; addon, name, views, only = a[0], a[1], a[2], [q for q in a[3:] if q != "--stay"]
g = Game(); old = {}
for c in ("fps_max", "fps_max_tools"): g.send(c); m = re.search(c + r"\s*=\s*\"?([\d.]+)", g.hear(.4)); old[c] = m[1] if m else dict(fps_max="400", fps_max_tools="120")[c]
def front():
    U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
    if U.IsIconic(h): U.ShowWindow(h, 9)
gpu = []; smi = subprocess.Popen(["nvidia-smi", "--query-gpu=utilization.gpu,clocks.gr", "--format=csv,noheader,nounits", "-lms", "100"], stdout=subprocess.PIPE, text=True); threading.Thread(target=lambda: [gpu.append([float(v) for v in l.split(",")]) for l in smi.stdout], daemon=True).start()
K = ctypes.windll.kernel32; K.OpenProcess.restype = ctypes.c_void_p; pid = ctypes.c_ulong(); ctypes.windll.user32.FindWindowW.restype = ctypes.c_void_p; ctypes.windll.user32.GetWindowThreadProcessId(ctypes.c_void_p(ctypes.windll.user32.FindWindowW(None, "Counter-Strike 2")), ctypes.byref(pid)); proc = ctypes.c_void_p(K.OpenProcess(0x1000, False, pid))
def cpu(): t = [ctypes.c_ulonglong() for _ in range(4)]; K.GetProcessTimes(proc, *map(ctypes.byref, t)); return (t[2].value + t[3].value) / 1e4       # ms
def infront():
    U = ctypes.windll.user32; b = ctypes.create_unicode_buffer(200); U.GetForegroundWindow.restype = ctypes.c_void_p; U.GetWindowTextW(ctypes.c_void_p(U.GetForegroundWindow()), b, 200); return b.value == "Counter-Strike 2"
try:
    if "--stay" not in sys.argv: g.send(f"map_workshop {addon} {name}"); g.hear(14)
    for c in ["sv_cheats 1", "mp_warmup_end", "god", "noclip 1", "mp_roundtime 60", "mp_ignore_round_win_conditions 1", "fps_max 0", "fps_max_tools 0", "cl_showfps 1", *cmd]: g.send(c); g.hear(.15)
    front(); g.hear(2); all_ = []
    for q in open(views, encoding="utf8").read().split("\n"):
        q = q.split()
        if len(q) < 6 or only and q[0] not in only: continue
        n, x, y, z, p, w = q[:6]; best = None
        for _ in range(3):        # behind another window the game hardly draws: such a reading is thrown away
            if not infront(): front(); g.hear(1)
            g.send(f"setpos_exact {x} {y} {float(z) - 64}; setang_exact {p} {w} 0"); g.hear(.8); g.send("cl_resetfps"); gpu.clear(); c0, t0 = cpu(), time.time(); g.hear(2); c1, t1 = cpu(), time.time(); load = list(gpu); g.send("cl_printfps"); m = re.search(r"240 frames:\s*([\d.]+) fps, avg time:\s*([\d.]+)ms.*?max_time:\s*([\d.]+)ms.*?total frames: (\d+)", " ".join(g.hear(.3).split()))
            if m and int(m[4]) >= 80 and infront(): best = m; ms = float(m[2]); G = sum(u / 100 * k / 1900 for u, k in load) / max(1, len(load)) * ms; C = (c1 - c0) / (t1 - t0) / 1000 * ms; break
        if best: all_.append((float(best[2]), G, C))
        print(f"{n:10}", f"{float(best[1]):6.0f} fps {float(best[2]):6.2f} ms   slowest {float(best[3]):6.2f} ms   gpu {G:5.2f}   cpu {C:5.2f}" if best else "no reading, the game was not in front", flush=True)
    if all_: f, G, C = (sum(q[i] for q in all_) / len(all_) for i in range(3)); print(f"{'ALL':10} {1000 / f:6.0f} fps {f:6.2f} ms   gpu {G:5.2f}   cpu {C:5.2f}   {name}")
finally:
    smi.terminate()
    g.send("cl_showfps 0")
    for c, v in old.items(): g.send(f"{c} {v}")
    g.hear(.3)

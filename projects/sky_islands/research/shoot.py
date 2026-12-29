"""Starts CS2 with one installed Workshop map and takes the pictures of NAME_views.txt. Closes only the CS2 it started.
    python projects/sky_islands/research/shoot.py STUDY_FOLDER NAME [unpack]     unpack = through the local addon jail_study instead of directly, plain = without the tools"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, "../../../tools"); sys.path[:0] = [HERE, TOOLS]; import source2 as s2; from study import MAPS; from cs2_console import Game
EXE = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\cs2.exe"; out, name = sys.argv[1:3]; t0 = time.time()
if "cs2.exe" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout: sys.exit("CS2 IS OPEN")
if "unpack" in sys.argv: import unpack; m = unpack.unpack(MAPS[name]); addon = "jail_study"
else: addon = str(MAPS[name]); m = s2.files(MAPS[name], ())["name"][5:-4]
p = subprocess.Popen([EXE, *([] if "plain" in sys.argv else ["-addon", addon, "-tools", "-retail"]), "-steam", "-insecure", "-netconport", "29000"]); log = ""
def fail(why): open(f"{out}/{name}_console.txt", "w", encoding="utf8").write(log); print(name, "FAILED:", why, f"{time.time() - t0:.0f} s"); print("\n".join(l[:200] for l in log.splitlines() if "webm" not in l)[-1500:]); end()
def end(code=1):
    if p.poll() is None: subprocess.run(["powershell", "-NoProfile", "-Command", f"$q = Get-Process -Id {p.pid} -ErrorAction SilentlyContinue; if ($q) {{ [void]$q.CloseMainWindow(); if (-not $q.WaitForExit(12000)) {{ Stop-Process -Id {p.pid} -Force }} }}"])
    sys.exit(code)
g = None
while time.time() - t0 < 60 and not g:
    try: g = Game()
    except OSError: time.sleep(1)
if not g: fail("no console")
try:
    while "READY_77" not in log and time.time() - t0 < 70: g.send("echo READY_77"); log += g.hear(1)
    log += g.hear(6); log = ""; g.send(f"map_workshop {addon} {m}"); t = time.time()
    while time.time() - t < 45 and "loaded spawngroup" not in log.replace("<empty>", ""): log += g.hear(1.5); g.send("status"); tail = g.hear(.5); log += tail; 
    while time.time() - t < 45 and f"maps/{m}" not in tail and f": {m} |" not in tail: g.send("status"); tail = g.hear(1); log += tail
    if f": {m} |" not in tail and f"maps/{m}" not in tail: fail("not loaded")
    log += g.hear(5)
    for c in ("sv_cheats 1", "mp_warmup_end", "jointeam 2 1", "mp_roundtime 60", "mp_ignore_round_win_conditions 1", "mp_freezetime 0", "r_drawpanorama 0"): g.send(c); log += g.hear(.3)
    log += g.hear(2); g.send("god"); g.send("noclip 1"); log += g.hear(.5); g.s.close()
except OSError as e: fail(f"the game closed the connection ({e})")
V = [l.strip() for l in open(f"{out}/{name}_views.txt") if l.strip()]; r = subprocess.run([sys.executable, os.path.join(TOOLS, "cs2_shots.py"), f"{out}/shots/{name}", *V], capture_output=True, text=True, errors="replace", timeout=110, env={**os.environ, "COLS": "3", "WAIT": "1.0"}); print(name, m, len(V), "views", (r.stdout + r.stderr)[-300:].strip(), f"{time.time() - t0:.0f} s"); open(f"{out}/{name}_console.txt", "w", encoding="utf8").write(log); end(0)

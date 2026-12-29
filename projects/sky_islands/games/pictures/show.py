"""Pictures of a running game of survive.js (rope, lasers, dodge) and of tower, puzzle, kart: every trick, wave or part from the place of a player and from the side. The map must be loaded and be the build of now (pictures.sh). No bots, one player who can not be hit.
    python projects/sky_islands/games/pictures/show.py lasers OUT_FOLDER"""
import ctypes, glob, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../../../tools")); from cs2_console import Game
from PIL import Image
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; name, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); J = CS2 + rf"\content\csgo_addons\jail_sky_games\maps\scripts\{name}.js"
# kind: seconds after its start -> view (x y z pitch yaw). FORCE = how the script begins it
SHOTS = dict(
    tower=("game_.tick.climb = () => {}; const t = game.sides[0]; for (const q of Object.keys(NEED)) t.until[q] = now + 6; t.solved = { lever: true, code: true, lock: true }; const pl = MAP.things.find(s => s.side === 0 && s.key === 'plate'), b3 = t.balls.find(b => b.k === 3); b3.used = true; b3.at = [pl.x, pl.y, pl.z]; game.list[0].floor = +k[1] - 1; if (k === 'f8') t.balls.find(b => b.k === 2).by = game.list[0];", dict(f1=[(1.6, "-560 -350 92 -6 90")], f2=[(1.6, "-560 350 252 -6 270")], f3=[(1.6, "-560 -350 412 -6 90")], f4=[(1.6, "-560 350 588 -6 270")], f5=[(1.6, "-560 -350 748 -6 90")], f6=[(1.6, "-560 350 908 -6 270"), (2.6, "-420 62 914 4 90")], f7=[(1.6, "-560 -350 1068 -6 90")], f8=[(1.6, "-560 350 1244 -6 270")])),
    lasers=("game.force = k; game.wave = undefined; game.nextAt = 0;", dict(sweep=[(3.1, "-300 -380 90 6 60")], gates=[(5.2, "-380 -380 150 14 45")], spin=[(5, "-380 -380 170 18 45")], clock=[(5, "-380 -380 190 20 45")], cells=[(1.0, "-380 -380 210 24 45"), (2.05, "-380 -380 210 24 45")], freeze=[(2.4, "-300 -380 90 6 60")])),
    dodge=("game.force = k; game.part = undefined; game.nextAt = 0; game.parts = 4;", dict(walls=[(3, "-230 -60 66 0 0"), (4.2, "-420 -520 300 22 48")], logs=[(3.4, "-230 60 80 4 0")], rams=[(1.0, "-420 -420 260 24 45"), (1.75, "-420 -420 260 24 45")], blades=[(4.6, "-240 0 80 -8 0")], stones=[(1.1, "-420 -420 300 20 45"), (1.8, "-420 -420 300 20 45")], mix=[(4.2, "-420 -520 300 22 48")])),
    puzzle=("game_.tick.borders = () => {}; const side = game.list[0].side, my = stations.filter(s => s.side === side); if (k === 'work') { game.places = [0, 1, 2, 3]; my.forEach((s, i) => { s.t = 0; if (s.kind === 'cut' || s.kind === 'fire') s.item = part(i % 4); if (s.kind === 'table') s.item = i % 2 ? { parts: [part(0, 0), part(1, 1), part(2, 2), part(3, 1)] } : part(i % 4, i % 3); }); } if (k === 'gate') { options.adv.gates = 'on'; game.gateAt = 0; game.list[0].item = { parts: [part(1, 1), part(3, 2)] }; }", dict(work=[(1.0, "-340 60 66 4 90"), (2.2, "-340 -110 66 8 90"), (3.4, "-340 -120 66 14 -90"), (4.6, "-340 -700 420 32 90")], gate=[(1.5, "-560 -150 66 6 60")])),
    kart=("const m = game.list[0].kart; if (m) { m.auto = true; if (k === 'boost') m.boost = now + 3; }", dict(drive=[(.5, "own"), (3, "own"), (7, "own"), (11, "own"), (15, "own"), (19, "own")], boost=[(1.2, "own"), (5, "own")])),
    rope=("if (k === 'fall') { options.adv.floor = 'on'; game.fallAt = 0; } else { options.adv.floor = 'off'; game.turn = .5; game.ropes = 1; game.goal = 0; game.color = undefined; game.trick = undefined; if (k !== 'run') trick(k); }", dict(run=[(1.1, "-440 0 66 0 0")], back=[(.4, "0 -330 130 0 90")], double=[(3.2, "0 -330 160 2 90"), (3.7, "-440 0 66 0 0")], high=[(2.6, "0 -330 130 2 90")], fall=[(2.2, "-300 -330 200 14 60"), (4.0, "-300 -330 200 14 60")])))
force, kinds = SHOTS[name]; plan = []; t0 = 7.0
for k, l in kinds.items(): plan.append((k, t0, l)); t0 += max(s for s, _ in l) + 1.6
demo = "\n{ let begun = false; const go = () => { if (begun) return; begun = true; const me = players[0]; if (!me) { begun = false; return later(1, go, 'demo'); } game_.tick.players = () => { for (const p of game.list) { p.free = now + 99; p.lives = 3; } }; move(me, MAP.room.slots[0]); later(.5, () => { start(me); Console.Log('DEMO 0'); }, 'demo');\n" + "".join(f"later({at + .5}, () => {{ const k = '{k}'; {force} }}, 'demo');\n" for k, at, _ in plan) + "}; later(1.5, go, 'demo'); Instance.OnScriptReload({ after: () => { now = Instance.GetGameTime(); settings(); clean(); begun = false; later(4, go, 'demo'); } }); }\n"
src = open(J, encoding="utf8").read(); assert src.rstrip().endswith("run();") and "DEMO 0" not in src; g = Game(); log = ""
U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
for c in ("sv_cheats 1", "cl_drawhud 1", "r_drawpanorama 1", "r_drawviewmodel 0", "cl_showfps 0", "god", "jointeam 2 1"): g.send(c); g.hear(.2)
tag = f"show{int(time.time())}"; g.hear(2)
try:
    open(J, "w", encoding="utf8", newline="\n").write(src + demo); t = time.time()
    while "DEMO 0" not in log and time.time() - t < 40: log += g.hear(.05)
    t = time.time(); print("began", "DEMO 0" in log); i = 0; flying = False
    for k, at, l in plan:
        for s, view in l:
            own = view == "own"; x, y, z, p, w = ("0 " * 5 if own else view).split()        # own = what the player sees (kart: the camera of the game)
            while time.time() - t < at + s - .35: log += g.hear(.03)
            if not flying and not own: g.send("noclip 1"); flying = True
            if not own: g.send(f"setpos_exact {x} {y} {float(z) - 64}; setang_exact {p} {w} 0")
            while time.time() - t < at + s: log += g.hear(.02)
            g.send(f"jpeg_screenshot {tag}_{i:02d}_{k} 92"); i += 1
    log += g.hear(2)
finally: open(J, "w", encoding="utf8", newline="\n").write(src); log += g.hear(3); g.send("noclip 0"); g.send("r_drawviewmodel 1")
print("\n".join(l for l in log.splitlines() if "problem" in l or "rror" in l)[:1500]); ims = []
for f in sorted(glob.glob(CS2 + rf"\game\csgo*\**\screenshots\{tag}_*.jp*g", recursive=True), key=os.path.basename): q = os.path.join(out, "show_" + os.path.basename(f)[len(tag) + 1:]); shutil.move(f, q); ims.append(Image.open(q).convert("RGB"))
s = Image.new("RGB", (1600, 500 * ((len(ims) + 1) // 2)))
for i, m in enumerate(ims): s.paste(m.resize((800, 500)), (800 * (i % 2), 500 * (i // 2)))
s.save(os.path.join(out, "show.jpg"), quality=86); print(len(ims), "pictures")

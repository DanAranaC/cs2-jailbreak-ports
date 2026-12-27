// only for film_game.py: the film of the real game. It is put behind the script for some minutes and taken out again. Every second tick it asks film_game.py for a picture (a script can not take one itself), the game runs slowly meanwhile
{ const log = t => Console.Log("FILM " + t), me = () => players.find(p => !p.bot), only = /*ONLY*/"", STILL = /*STILL*/0;
const show_ = n => p => { const s = SHOWS.find(s => s[0] === n); demoScene(p, s[1], s[2]); }, moving = () => !!show3.busy && !show3.queue.length, table = what => p => { showTable(p, what); };
const demo8 = p => { clearScenes(); game.on = game.demo = false; game.no++; game.quiet = now + 60; game.what = "chess"; newBoard(START); scene(setup(game.g)); };
const L = [        // name, start, when the film begins, seconds, camera from, camera to: [eye, look at]
    ["open", demo8, () => !!show3.busy, 4.2, [[-760, -820, 640], [0, 0, 40]], [[-300, -470, 330], [0, 50, 20]]],
    ["queen", show_("QUEEN"), moving, 4.0, [[-150, -130, 170], [60, 60, 125]], [[-110, -150, 130], [55, 55, 115]]],
    ["rook", show_("ROOK"), moving, 2.7, [[150, -440, 150], [-48, -300, 60]], [[140, 130, 120], [-48, 340, 60]]],
    ["bishop", show_("BISHOP"), moving, 3.6, [[30, -20, 160], [-144, 140, 75]], [[-10, 0, 130], [-144, 144, 70]]],
    ["knight", show_("KNIGHT"), moving, 3.0, [[-150, -100, 190], [50, 45, 120]], [[-110, -130, 120], [50, 45, 60]]],
    ["checkers", table("checkers"), () => show3.queue.length < 4 && !!show3.busy, 4.0, [[-230, -400, 330], [-20, 10, 10]], [[-150, -380, 280], [0, 40, 10]]],
    ["reversi", table("reversi"), () => show3.queue.length === 1, 3.6, [[330, -420, 380], [20, 0, 0]], [[250, -430, 340], [0, 20, 0]]],
    ["four", table("four in a row"), () => show3.queue.length <= 2, 4.0, [[-280, -460, 320], [0, 0, 290]], [[-80, -475, 340], [0, 0, 290]]],
    ["grab", p => { clearScenes(); game.on = false; game.no++; game.quiet = now + 60; move(p, [-560, -640, MAP.floor + 4], 60); later(.6, () => scene(takeAway(p, 0))); }, () => !!show3.busy, 4.6, [[-660, -470, 262], [-560, -645, 225]], [[-640, -440, 330], [0, 0, 0]]],
    ["mate", p => game_.tests.mate(p), moving, 4.6, [[270, 130, 215], [48, 320, 80]], [[240, -150, 330], [20, 200, 20]]],
].filter(l => !only || only.split(",").includes(l[0]));
const look = (e, a) => { const d = sub(a, e); return { pitch: -Math.atan2(d[2], Math.hypot(d[0], d[1])) / RAD, yaw: Math.atan2(d[1], d[0]) / RAD, roll: 0 }; }; let seen, k = -1, state = "next", n = 0, t0 = 0, tick_ = 0, heard = [];
const old = sound; sound = (name, at) => { if (state === "run") heard.push([n / 32, name]); return old(name, at); };
game_.near = () => true;
game_.tick.film = () => {
    const p = me(); if (!p?.alive || now < 1) return; const c = p.pawn.GetCustomCamera(), aim = t => { const l = L[k], e = blend(l[4][0], l[5][0], ease(t)), a = l[0] === "grab" ? (seen = blend(seen ?? l[4][1], add(p.at, [0, 0, 55]), .12)) : blend(l[4][1], l[5][1], ease(t)), q = show3.shake * show3.shake * 22; if (c.GetMode() !== CustomCameraMode.CONTROLLED) c.SetMode(CustomCameraMode.CONTROLLED); p.camera = 3; c.Move({ position: V(...add(O, add(e, [rnd(-q, q), rnd(-q, q), rnd(-q, q)]))), angles: look(e, a) }); };
    if (state === "next") { if (++k >= L.length) { state = "end"; p.camera = 1; camera(p, 0); log("ALL DONE"); return; } if (L[k][0] !== "grab") move(p, [600, L[k][0] === "mate" ? -760 : -770, MAP.floor + 4], 90); L[k][1](p); state = "wait"; t0 = now; return; }
    if (state === "wait") { aim(0); if (now > t0 + .2 && L[k][2]()) { state = "run"; n = 0; tick_ = 0; heard = []; } else if (now > t0 + 25) { log("PROBLEM no start " + L[k][0]); state = "next"; } return; }
    if (state === "run") { aim(n / 32 / L[k][3]); if (tick_++ % 2) return; if (!STILL || n % STILL === 0) log(`PICTURE film_${L[k][0]}_${String(n).padStart(4, "0")}.`); if (++n / 32 >= L[k][3]) { log(`SHOT ${L[k][0]} ${n} ${JSON.stringify(heard)}`); state = "next"; } }
}; log("in"); }

// Kart race: a pure race without items on a road in the clouds. The players stand on the terrace, the script drives the karts and holds the cameras behind them. Road and places come from build_kart.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSMoveType, CustomCameraMode } from "cs_script/point_script";

const GAME = "kart", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // The final map moves it
const PLAY = [["mode", "Mode", ["race", "knockout"]], ["speed", "Speed", ["slow", "normal", "fast", "insane"], "normal"], ["laps", "Laps", ["2", "3", "5"], "3"], ["safe", "How many can be safe", ["1", "3", "5", "half"], "half"], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["rails", "Rails", ["on", "off"]], ["pads", "Golden arrows", ["on", "off"]], ["bump", "Karts push each other", ["on", "off"]], ["brain", "Computer drivers", ["normal", "easy", "hard"]], ["fill", "Karts at least", ["6", "none", "10", "16"]], ["high", "Camera", ["normal", "close", "far"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["mirror", "WRONG WAY ROUND", "left is right and right is left"], ["ice", "ICE", "the road is slippery"], ["float", "MOON", "long jumps"], ["wide", "HEAVY KARTS", "they push much harder"]];
/*INCLUDE ../core.js*/
const WHITE = [255, 250, 235], game = { phase: "off", list: [], karts: [], order: [] }, sent = {}, once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, forgetSent = () => { for (const k of Object.keys(sent)) delete sent[k]; }, visible = (name, on) => once("v" + name, !!on, () => show(name, !!on));
const running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn?.IsValid() && alive(p) && !p.gone, RAD = Math.PI / 180, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), lerp = (a, b, t) => a + (b - a) * t;
const ROAD = MAP.road, N = ROAD.length, W = MAP.half, GRID = MAP.karts, at = i => ROAD[(i % N + N) % N], laps = () => +options.play.laps, knockout = () => options.play.mode === "knockout";
const TOP = { slow: 560, normal: 720, fast: 880, insane: 1050 }, top = () => TOP[options.play.speed], TURN = 1.75, SLIDE = 2.5, SIZE = 27, FALL = 1.4, NAMES = ["Aurora", "Zephyr", "Orion", "Lyra", "Nova", "Sirius", "Vega", "Atlas", "Luna", "Helios", "Iris", "Castor", "Mira", "Rigel", "Selene", "Titan"];
// ---------------------------------------------------------------- the road: a ring of points [x, y, z]. A kart knows its own place s (point number with a fraction) and only looks near it, so nobody can cut from one part to another
const LEN = ROAD.map((p, i) => { const q = at(i + 1); return Math.hypot(q[0] - p[0], q[1] - p[1]); }), DIR = ROAD.map((p, i) => { const q = at(i + 1); return Math.atan2(q[1] - p[1], q[0] - p[0]); }), STEP = LEN.reduce((a, b) => a + b, 0) / N;
/** how sharp the road is here: 1 / radius */
const BEND = DIR.map((d, i) => Math.abs(wrap(DIR[(i + 2) % N] - DIR[(i - 2 + N) % N])) / (4 * STEP));
function place(x, y, s) { let best, off = 1e18; const c = Math.floor(s); for (let i = c - 6; i <= c + 6; i++) { const a = at(i), b = at(i + 1), k = (i % N + N) % N, dx = b[0] - a[0], dy = b[1] - a[1], t = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1), px = a[0] + dx * t, py = a[1] + dy * t, d = (x - px) ** 2 + (y - py) ** 2; if (d < off) { off = d; best = { s: ((i + t) % N + N) % N, side: (dx * (y - py) - dy * (x - px)) / LEN[k], z: lerp(a[2], b[2], t), yaw: DIR[k], slope: (b[2] - a[2]) / LEN[k], x: px, y: py }; } } return best; }
const spot = (s, side) => { const i = Math.floor(s), t = s - i, a = at(i), b = at(i + 1), d = DIR[(i % N + N) % N]; return { x: lerp(a[0], b[0], t) - Math.sin(d) * side, y: lerp(a[1], b[1], t) + Math.cos(d) * side, z: lerp(a[2], b[2], t), yaw: d }; };

// ---------------------------------------------------------------- one kart. vx vy = its real way, yaw = where it looks: the difference is the slide
function newKart(p, i, n) { const q = spot(N - 1.6 - 1.35 * Math.floor(i / 4), (i % 4 - 1.5) * 84); return { n: i, p, name: p ? p.name : NAMES[i % NAMES.length], ...q, vx: 0, vy: 0, vz: 0, s: N - 1.6 - 1.35 * Math.floor(i / 4), way: -1.6 - 1.35 * Math.floor(i / 4), steer: 0, charge: 0, boost: 0, lap: 0, air: false, roll: 0, camYaw: q.yaw, camZ: q.z, lane: (i % 4 - 1.5) * 70, skill: random(0, 100) / 100, laneAt: 0 }; }
const down = (p, k) => p.pawn.IsInputPressed(CSInputs[k]) ? 1 : 0;
function drive(k) {        // -> what the driver wants: gas, brake, steer (left is +), slide
    if (k.p && !k.done && !k.auto && !k.p.bot) { const p = k.p, f = options.mods.has("mirror") ? -1 : 1; return p.menu ? { gas: 0, brake: 0, steer: 0 } : { gas: down(p, "FORWARD"), brake: down(p, "BACK"), steer: f * (down(p, "LEFT") - down(p, "RIGHT")), slide: down(p, "JUMP") }; }
    const v = Math.hypot(k.vx, k.vy), look = 2.2 + v * .55 / STEP, skill = { easy: .74, normal: .85, hard: .94 }[options.adv.brain] + .06 * k.skill; if (now > k.laneAt) { k.laneAt = now + random(15, 45) / 10; k.lane = random(-100, 100) / 100 * (W - 80); }
    let bend = 0; for (let i = 1; i < 4 + v * .9 / STEP; i++) bend = Math.max(bend, BEND[Math.floor(k.s + i) % N]); const q = spot(k.s + look, k.lane), off = wrap(Math.atan2(q.y - k.y, q.x - k.x) - k.yaw), want = Math.min(top() * skill, bend > 1e-5 ? TURN * .8 / bend : 1e9); return { gas: v < want ? 1 : 0, brake: v > want * 1.12 ? 1 : 0, steer: clamp(off * 3.5, -1, 1), slide: 0 };
}
function runKart(k, dt) {
    if (k.lost) { if (now >= k.lost) back(k); else { k.vz -= 900 * dt; k.z += k.vz * dt; k.x += k.vx * dt; k.y += k.vy * dt; } return; }
    const c = game.phase === "run" ? drive(k) : { gas: 0, brake: 0, steer: 0 }, ice = options.mods.has("ice"), boosted = now < k.boost, max = top() * (boosted ? 1.38 : 1) * (k.done ? .7 : 1); k.steer += (c.steer - k.steer) * (1 - Math.exp(-dt * 9)); let ux = Math.cos(k.yaw), uy = Math.sin(k.yaw), f = k.vx * ux + k.vy * uy;
    const slide = !!c.slide && f > top() * .4 && !k.air && (k.slide || Math.abs(c.steer) > .3); if (slide) k.slide ||= Math.sign(c.steer) || 1; if (k.slide && !slide) { if (k.charge > .7) { k.boost = now + (k.charge > 1.6 ? 1.5 : .8); if (k.p) sound("boost", k.p.at); } k.slide = 0; k.charge = 0; } if (k.slide) k.charge += dt * (k.steer * k.slide > .2 ? 1 : .4);
    const turn = k.slide ? SLIDE * (.55 + .45 * k.steer * k.slide) * k.slide : TURN * k.steer; k.yaw = wrap(k.yaw + turn * dt * clamp(f / 220, -1, 1) * (k.air ? .4 : 1)); ux = Math.cos(k.yaw); uy = Math.sin(k.yaw); f = k.vx * ux + k.vy * uy; let l = -k.vx * uy + k.vy * ux; const v0 = Math.hypot(f, l);
    if (!k.air) { l *= Math.exp(-dt * (ice ? 1.1 : k.slide ? 3.2 : 9)); if (f > 0) f = Math.max(f, Math.sqrt(Math.max(0, v0 * v0 - l * l)) * (k.slide ? .9985 : .9995)); if (c.gas) f += (f < max ? (max * 1.04 - f) * (boosted ? 3 : .95) + 30 : -(f - max) * 1.6) * dt; else f -= Math.sign(f) * Math.min(Math.abs(f), (120 + .35 * Math.abs(f)) * dt); if (c.brake) f = f > 0 ? Math.max(f - 950 * dt, -1) : Math.max(f - 420 * dt, -220); }
    k.vx = ux * f - uy * l; k.vy = uy * f + ux * l; k.x += k.vx * dt; k.y += k.vy * dt; let r = place(k.x, k.y, k.s); const limit = W - SIZE;
    if (Math.abs(r.side) > limit && options.adv.rails === "on") { const g = Math.sign(r.side), nx = -Math.sin(r.yaw) * g, ny = Math.cos(r.yaw) * g, out = k.vx * nx + k.vy * ny; if (out > 0) { k.vx -= nx * out * 1.25; k.vy -= ny * out * 1.25; const keep = 1 - clamp(out / 900, 0, .5); k.vx *= keep; k.vy *= keep; if (out > 160 && k.p && now > (k.noise ?? 0)) { k.noise = now + .3; sound("bump", k.p.at); effect("spark", 6, [k.x, k.y, k.z + 14], .2); } k.yaw = wrap(k.yaw + wrap(r.yaw - k.yaw) * Math.min(1, dt * 6)); } const p = Math.abs(r.side) - limit; k.x -= nx * p; k.y -= ny * p; r = place(k.x, k.y, k.s); }
    let d = r.s - k.s; if (d > N / 2) d -= N; if (d < -N / 2) d += N; k.way += d; k.s = r.s; k.side = r.side; k.slope = r.slope;
    if (Math.abs(r.side) > W + 12) { k.lost = now + FALL; k.vz = Math.min(0, k.vz); if (k.p && !k.done) { sound("fall", k.p.at); hint(k.p, "You fell off the road", 1.2); } return; }
    const g = options.mods.has("float") ? 420 : 1100, rise = r.slope * (k.vx * Math.cos(r.yaw) + k.vy * Math.sin(r.yaw)); if (k.air) { k.vz -= g * dt; k.z += k.vz * dt; if (k.z <= r.z) { k.z = r.z; k.air = false; k.vz = rise; } } else { const fall = k.vz - g * dt; if (r.z < k.z + fall * dt - .5) { k.air = true; k.vz = fall; k.z += fall * dt; } else { k.z = r.z; k.vz = rise; } }
    if (options.adv.pads === "on" && !k.air) for (const p of MAP.pads) if (Math.abs(k.x - p[0]) < 90 && Math.abs(k.y - p[1]) < 90 && Math.hypot(k.x - p[0], k.y - p[1]) < 52 && now > (k.padAt ?? 0)) { k.padAt = now + 1; k.boost = Math.max(k.boost, now + 1.1); if (k.p && !k.done) sound("boost", k.p.at); }
}
/** fell off: back on the road, a little behind, standing still */
function back(k) { const q = spot(k.s - 1, 0); Object.assign(k, q, { vx: 0, vy: 0, vz: 0, lost: 0, air: false, slide: 0, charge: 0, steer: 0, boost: 0, camYaw: q.yaw, jump: true }); k.s = (k.s - 1 + N) % N; k.way -= 1; }
function runPush() {
    if (options.adv.bump === "off") return; const l = game.karts.filter(k => !k.lost && !k.out), hard = options.mods.has("wide") ? 260 : 90; for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) { const a = l[i], b = l[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1; if (d > 2 * SIZE || Math.abs(a.z - b.z) > 40) continue; const nx = dx / d, ny = dy / d, p = (2 * SIZE - d) / 2, v = Math.max(0, (a.vx - b.vx) * nx + (a.vy - b.vy) * ny) * .5 + (game.phase === "run" ? hard * .2 : 0); a.x -= nx * p; a.y -= ny * p; b.x += nx * p; b.y += ny * p; a.vx -= nx * v; a.vy -= ny * v; b.vx += nx * v; b.vy += ny * v; for (const k of [a, b]) if (k.p && !k.p.bot && v > 60 && now > (k.noise ?? 0)) { k.noise = now + .3; sound("bump", k.p.at); } }
}
// ---------------------------------------------------------------- the race
const ranking = () => [...game.order, ...game.karts.filter(k => !k.done && !k.out).sort((a, b) => b.way - a.way), ...game.karts.filter(k => k.out).sort((a, b) => b.outAt - a.outAt)];
const clock = s => `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, "0")}`;
function runRace(dt) {
    if (!running()) return; for (const k of game.karts) if (k.p && !still(k.p)) { k.p.out = true; release(k.p); k.p = undefined; } if (!game.karts.some(k => k.p)) return close(); const n = Math.max(1, Math.ceil(dt / .017)); for (let i = 0; i < n; i++) { for (const k of game.karts) if (!k.out) runKart(k, dt / n); runPush(); }
    if (game.phase !== "run") return; const rank = ranking(); rank.forEach((k, i) => k.rank = i + 1);
    for (const k of game.karts) if (!k.done && !k.out) {
        const lap = Math.floor(k.way / N) + 1; if (lap > k.lap) { k.lap = lap; const t = now - (k.lapAt ?? now); if (lap > 1) k.best = Math.min(k.best ?? 1e9, t); k.lapAt = now; if (k.p && lap > 1 && lap <= laps()) { sound("lap", k.p.at); big(k.p, knockout() ? `LAP ${lap}` : lap === laps() ? "LAST LAP" : `LAP ${lap} OF ${laps()}`, clock(t), 1.4); } if (knockout() && lap > 1) knock(lap); else if (!knockout() && lap > laps()) arrive(k); }
        if (k.p && !k.p.bot) { const v = k.vx * Math.cos(DIR[Math.floor(k.s) % N]) + k.vy * Math.sin(DIR[Math.floor(k.s) % N]); if (v < -80) { k.wrong ??= now; if (now > k.wrong + 1.2) { k.wrong = now + 1; hint(k.p, "WRONG WAY", 1.2); } } else k.wrong = undefined; }
    }
    if (!knockout() && (game.karts.every(k => k.done || !k.p) || game.last && now > game.last)) finish(); else if (now > game.began + 900) finish();
}
function arrive(k) { k.done = true; k.time = now - game.began; game.order.push(k); if (k.p) { const i = game.order.length; result(k.p, true, i === 1 ? "YOU WIN" : `PLACE ${i}`, clock(k.time), 3); sound("lap", k.p.at); } if (!game.last && k.p) { game.last = now + 30; big(game.karts.filter(q => q.p && !q.done).map(q => q.p), "30 SECONDS", "to reach the finish", 1.5); } }
/** knockout: the first one begins a new lap, the last one is out */
function knock(lap) { if (lap <= (game.knocked ?? 1)) return; game.knocked = lap; const l = game.karts.filter(k => !k.out).sort((a, b) => b.way - a.way); if (l.length > 1) { const k = l.at(-1); k.out = true; k.outAt = now; effect("spark", 6, [k.x, k.y, k.z + 20], .5); if (k.p) { result(k.p, false, "OUT", "you were the last one", 2.5); sound("fall", k.p.at); release(k.p); } big(game.karts.filter(q => q.p && q !== k).map(q => q.p), "", `${k.name.slice(0, 14)} is out`, 1.5); } const left = game.karts.filter(k => !k.out); if (left.length < 2 || !left.some(k => k.p)) finish(); }
const candidates = () => { const all = lobbyList(), t = all.filter(q => q.team === 2); return mixed(t.length > 1 ? t : all).slice(0, GRID); };
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const list = candidates(); if (!list.length) return hint(p, "Nobody is in the waiting room", 4); lockLobby(false); forget("party"); const n = clamp(options.adv.fill === "none" ? 0 : +options.adv.fill, list.length + (list.length === 1 && knockout() ? 1 : 0), GRID), all = mixed([...list, ...Array(n - list.length).fill(undefined)]);
    Object.assign(game, { phase: "count", list, order: [], size: list.length, alone: list.length === 1, last: 0, knocked: 1, began: now }); game.karts = all.map((q, i) => newKart(q, i, n)); game.karts.forEach(k => { if (k.p) hold(k); }); const c = +options.adv.count; for (let i = 0; i < c; i++) later(i + .01, () => { sound("beep"); big(undefined, String(c - i), i ? "" : knockout() ? "the last one of every lap is out" : `${laps()} laps`, .8); });
    later(c, () => { game.phase = "run"; game.began = now; sound("go"); big(undefined, "GO", "", .8); for (const k of game.karts) { k.lapAt = now; if (k.p && !k.p.bot && k.gasAt && now - k.gasAt < .45) { k.boost = now + 1.2; hint(k.p, "PERFECT START", 1.2); } } });
}
function runStart() { if (game.phase === "count") for (const k of game.karts) if (k.p && !k.p.bot) { if (down(k.p, "FORWARD")) k.gasAt ??= now; else k.gasAt = undefined; } }        // gas in the last moment before GO: a fast start
function finish() {
    const rank = ranking(), people_ = rank.filter(k => k.p).map(k => k.p).concat(game.list.filter(p => still(p) && !rank.some(k => k.p === p))), first = rank[0], n = people_.length, safe = game.alone ? 1 : clamp(options.play.safe === "half" ? Math.ceil(n / 2) : +options.play.safe, 1, Math.max(1, n - 1)), d = DAMAGES[options.play.damage], me = rank.find(k => k.p), alone = game.alone;
    Console.Log(`KART RACE ${Object.values(options.play).join(" ")}: ${game.size} players, ${game.karts.length} karts, winner ${first?.name}, ${first?.time ? clock(first.time) : ""}, best lap ${clock(Math.min(...game.karts.map(k => k.best ?? 1e9)))}`); const text = me ? `place ${rank.indexOf(me) + 1}${me.time ? "   " + clock(me.time) : ""}${me.best ? "   best lap " + clock(me.best) : ""}` : ""; close(); if (!n) return;
    toPodium(people_, safe); celebrate(people_[0], text); if (d && !alone) later(2.5, () => { for (const p of people_.slice(safe)) if (still(p)) hurt(p, d); }, "party");
}
function close() { forget("game"); for (const p of [...people.values()]) release(p); game.phase = "off"; game.list = []; game.karts = []; game.order = []; forgetSent(); lights(WHITE, 1); }
function stop() { if (!running()) return; const l = game.list.filter(still); close(); l.forEach((p, i) => toLobby(p, i)); big(undefined, "STOPPED", "", 1); }
// ---------------------------------------------------------------- the player stands on the terrace, his camera hangs behind his kart
function hold(k) { const p = k.p; if (p.menu) menu(p, false); card(p, false); p.kart = k; p.out = false; p.seat = MAP.watch[k.n % MAP.watch.length]; move(p, p.seat, 90); p.held = true; p.pawn.SetMoveType(CSMoveType.NONE); if (p.bot) return; p.camera = 3; const c = p.pawn.GetCustomCamera(); c.Teleport(view(k)); c.SetMode(CustomCameraMode.CONTROLLED); }
function release(p) { css(p, "run", "Off"); if (p.held) { p.held = false; if (p.pawn?.IsValid() && p.pawn.GetMoveType() === CSMoveType.NONE) p.pawn.SetMoveType(CSMoveType.WALK); } p.kart = undefined; if (p.camera === 3) camera(p, 0); }
const view = k => { const z = { close: .75, normal: 1, far: 1.4 }[options.adv.high], v = Math.hypot(k.vx, k.vy) / 720, back_ = (170 + 34 * v) * z; return { position: V(...add(O, [k.x - Math.cos(k.camYaw) * back_, k.y - Math.sin(k.camYaw) * back_, k.camZ + 78 * z])), angles: { pitch: 13, yaw: k.camYaw / RAD, roll: 0 } }; };
function runCameras(dt) {
    for (const k of game.karts) { k.camZ = k.camZ === undefined || k.jump ? k.z : k.camZ + (k.z - k.camZ) * (1 - Math.exp(-dt * 11)); k.camYaw = wrap(k.camYaw + wrap(k.yaw - k.camYaw) * (1 - Math.exp(-dt * 5.5))); const p = k.p; if (!p?.held || !alive(p)) continue; if (p.pawn.GetMoveType() !== CSMoveType.NONE) p.pawn.SetMoveType(CSMoveType.NONE); if (Math.hypot(p.at[0] - p.seat[0], p.at[1] - p.seat[1]) > 30) move(p, p.seat); if (p.bot) continue; const c = p.pawn.GetCustomCamera(); if (c.GetMode() !== CustomCameraMode.CONTROLLED) c.SetMode(CustomCameraMode.CONTROLLED); if (!k.lost) k.jump ? c.Teleport(view(k)) : c.Move(view(k)); }
}
function runLook(dt = 0) {
    for (let i = 0; i < GRID; i++) {
        const k = game.karts[i], on = !!k && !k.out, name = "kart_" + i; visible(name, on); visible("jet_" + i, on && now < k.boost && !k.lost); if (!on) { sent["at" + i] = false; continue; } k.roll += ((k.slide ? k.slide * 9 : k.steer * 5) - k.roll) * (1 - Math.exp(-dt * 8)); k.lean = (k.lean ?? 0) + ((k.air ? -k.vz / 60 : -Math.atan(k.slope ?? 0) / RAD) - (k.lean ?? 0)) * (1 - Math.exp(-dt * 10));
        const o = { position: V(...add(O, [k.x, k.y, k.z + 9 + (k.lost ? 0 : 1.6 * Math.sin(now * 5 + i))])), angles: { pitch: clamp(k.lean, -35, 35), yaw: (k.yaw + (k.slide ? k.slide * .22 : 0)) / RAD, roll: -k.roll } }, far = k.jump || !sent["at" + i]; for (const n of [name, "jet_" + i]) for (const e of named(n)) far ? e.Teleport(o) : e.Move(o); sent["at" + i] = true; k.jump = false;
    }
    visible("rails", options.adv.rails === "on"); visible("pads", options.adv.pads === "on");
}
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const on = running(), rank = on ? ranking() : [], t = game.phase === "run" ? now - game.began : 0;
    for (const p of players) if (near(p)) { const k = p.kart; css(p, "run", "Off", !on || !k); if (!on || !k) continue; const v = Math.hypot(k.vx, k.vy); say(p, "place", `${rank.indexOf(k) + 1}`); say(p, "of", `OF ${rank.length}`); say(p, "lap", knockout() ? `LAP ${Math.max(1, k.lap)}` : `LAP ${clamp(k.lap, 1, laps())}/${laps()}`); say(p, "time", clock(k.done ? k.time : t).slice(0, -2)); say(p, "speed", String(Math.round(v / 6))); css(p, "slide", "Off", !(k.charge > .15)); css(p, "slide", "One", k.charge > .7); css(p, "slide", "Two", k.charge > 1.6); }
    const lines = on ? ["KART RACE", knockout() ? `lap ${Math.max(1, ...game.karts.map(k => k.lap))}, ${rank.filter(k => !k.out).length} left` : `${laps()} laps   ${clock(t).slice(0, -2)}`, ...rank.slice(0, 5).map((k, i) => `${i + 1}   ${k.name.slice(0, 14)}${k.time ? "   " + clock(k.time) : ""}`)] : ["KART RACE", "walk into the waiting room", "press E at the golden desk"]; for (let i = 0; i < MAP.lines; i++) once("b" + i, lines[i] ?? "", () => tell("board_" + i, "SetMessage", lines[i] ?? ""));
}
function runBorders() {        // a script that was loaded anew does not remember whom it held: let everybody go who is not in a race
    for (const p of players) if (p.alive && !p.held) { if (p.pawn.GetMoveType() === CSMoveType.NONE) p.pawn.SetMoveType(CSMoveType.WALK); if (p.at[2] < MAP.low) move(p, pick(MAP.watch), 90); }
}
const gone = p => { for (const k of game.karts) if (k.p === p) k.p = undefined; p.held = false; p.kart = undefined; p.out = true; };
const game_ = {
    near: p => Math.abs(p.at[0]) < 1300 && p.at[1] > -1400 && p.at[1] < 300 && Math.abs(p.at[2]) < 1200,
    help: ["W: drive. A and D: steer. S: brake.", "SPACE while you steer: slide through the curve. The longer, the more boost afterwards.", "Golden arrows on the road make you fast.", "Press W just before GO: perfect start.", "Without rails you can fall off. Knockout: the last one of every lap is out.", "To play: walk into the waiting room. The golden desk starts it."],
    about: () => lobbyNames() + (knockout() ? "The last one of every lap is out." : `${laps()} laps, the fastest win.`), start, stop, locked: key => running() && ["mode", "speed", "laps", "fill"].includes(key), changed: () => {},
    abort: () => { for (const p of people.values()) p.out = p.gone = false; close(); }, reset: () => { forgetSent(); runLook(); }, spawned: gone, left: p => { p.gone = true; gone(p); },
    tick: { start: runStart, race: runRace, look: runLook, cameras: runCameras, borders: runBorders, screens: runScreens },
    tests: { last: p => { if (p.kart) p.kart.way = (laps() - 1) * N + p.kart.way % N; }, boost: p => { if (p.kart) p.kart.boost = now + 3; }, auto: p => { if (p.kart) p.kart.auto = !p.kart.auto; } },
};
run();

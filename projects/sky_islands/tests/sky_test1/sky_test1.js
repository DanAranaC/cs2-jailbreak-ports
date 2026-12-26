// Test map 1 of our own map. Questions T1 to T8 of projects/sky_islands/PLAN.md. Places and names come from build_sky_test1.py
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags } from "cs_script/point_script";

const MAP = /*MAPDATA*/{};
const SETTINGS = {
    sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, sv_jump_precision_enable: false, sv_gravity: 800,
    mp_freezetime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0,
    mp_respawn_on_death_t: true, mp_respawn_on_death_ct: true, mp_solid_teammates: 0, bot_quota: 0, mp_autoteambalance: false, mp_limitteams: 0,
};
const SPEEDS = { calm: [170, 4], normal: [210, 2.5], fast: [235, 2.5] };        // speed of the head, seconds until a piece dies
const WEATHER = {       // fog: start, end, strongest, color
    clear: { fog: [3000, 15000, .35, [190, 215, 255]] }, clouds: { fog: [60, 1300, .97, [225, 235, 245]] }, storm: { fog: [300, 6500, .85, [84, 94, 112]] },
    moon: { fog: [2000, 14000, .5, [150, 140, 230]], gravity: 320 }, wind: { fog: [3000, 15000, .35, [215, 225, 205]], wind: 1.5 },
};
const GLIDE = { top: 430, up: 160, down: 95 }, WARDEN = 235, BLINK = 5, WAIT = 3, SHAKE = .7;

// ---------------------------------------------------------------- helpers
const V = (x, y, z) => ({ x, y, z }), arr = v => [v.x, v.y, v.z], add = (a, b) => a.map((x, i) => x + b[i]), sub = (a, b) => a.map((x, i) => x - b[i]), mul = (a, k) => a.map(x => x * k), dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0), size = a => Math.hypot(...a), unit = a => mul(a, 1 / (size(a) || 1));
const mix = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t), pick = list => list[Math.floor(Math.random() * list.length)], clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const reported = new Set(), people = new Map(); let now = 0, last = 0, players = [], waiting = [], found = new Map(), news = [];
function safely(what, action) { try { return action(); } catch (error) { if (!reported.has(what)) Console.Log(`sky: ${what} problem: ${error}`); reported.add(what); } }
function say(text, time = 6) { Console.Log(`sky: ${text}`); news.push({ text, end: now + time }); if (news.length > 5) news.shift(); }
function named(name) { let list = found.get(name); if (!list?.length || list.some(e => !e?.IsValid())) found.set(name, list = Entities.FindByName(name).filter(e => e?.IsValid())); return list; }
function tell(name, input, value) { const order = { input }; if (value !== undefined) order.value = value; for (const e of named(name)) e.FireInput(order); }
const show = (name, on = true) => tell(name, on ? "Enable" : "Disable"), put = (name, at) => { for (const e of named(name)) e.Teleport({ position: V(...at) }); };
function sound(name, at) { if (at) put("snd_" + name, at); tell("snd_" + name, "StartSound"); }
function later(seconds, action, group = "") { waiting.push({ time: now + seconds, action, group }); }
function runWaiting() { for (;;) { let first; for (const w of waiting) if (w.time <= now + 1e-4 && (!first || w.time < first.time)) first = w; if (!first) return; waiting.splice(waiting.indexOf(first), 1); safely("later " + first.group, first.action); } }
const person = pawn => { const slot = pawn.GetPlayerController()?.GetPlayerSlot() ?? -1; let p = people.get(slot); if (!p) people.set(slot, p = { slot, free: 0, fell: 0 }); p.pawn = pawn; p.at = arr(pawn.GetAbsOrigin()); return p; };
function look(p) { const a = p.pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180; return { e: arr(p.pawn.GetEyePosition()), d: [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)] }; }
function aims(p, at, radius, far) { const { e, d } = look(p), v = sub(at, e), l = dot(v, d); return l > 0 && l < far && size(sub(v, mul(d, l))) < radius ? l : undefined; }
function move(p, at, yaw = 0) { p.ride = undefined; p.pawn.Teleport({ position: V(...at), angles: { pitch: 0, yaw, roll: 0 }, velocity: V(0, 0, 0) }); }
const flat = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

// ---------------------------------------------------------------- the shuffle: islands glide between a far place in the clouds and a dock
const DOCK = MAP.docks.map(d => d.slice(1)), islands = MAP.islands.map(([name, how], i) => ({ name, how, i, dock: i, at: DOCK[i], state: "home" }));
let shuffling = false, coming = false;      // coming = the second half, on the way to the docks
function newOrder(old) { for (;;) { const o = [0, 1, 2, 3, 4, 5]; for (let i = 5; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } if (o.every((d, i) => d !== old[i])) return o; } }
const entityOf = s => named("island_" + s.name)[0];
function place(s, at, smooth) {
    s.at = at; const e = entityOf(s); if (!e) return;
    if (s.how === "move" && smooth) e.Move({ position: V(...at) }); else e.Teleport({ position: V(...at) });
}
function start(s, from, to, state) {
    Object.assign(s, { from, to, state, d: 0, v: 0, length: size(sub(to, from)), way: unit(sub(to, from)) });
    if (s.how !== "train") { place(s, from); return; }
    const name = "island_" + s.name; s.at = from; tell(name, "TeleportToPathNode", `way_${s.dock}_${state === "in" ? "far" : "dock"}`); tell(name, state === "in" ? "StartForward" : "StartBackward"); tell(name, "SetSpeedReal", 5);
}
function arrive(s) {
    if (s.state === "out") { s.state = "away"; return; }
    s.state = "home"; if (s.how === "train") { tell("island_" + s.name, "Stop"); tell("island_" + s.name, "TeleportToPathNode", `way_${s.dock}_dock`); s.at = s.to; } else place(s, s.to);
    safely("radar", () => put("radar_" + s.i, add(s.to, [0, 0, 100])));
}
function updateIslands(dt) {
    for (const s of islands) if (s.state === "in" || s.state === "out") {
        let left = s.length - s.d; s.v = Math.min(s.v + GLIDE.up * dt, GLIDE.top, Math.sqrt(2 * GLIDE.down * Math.max(0, left)) + 6);
        if (s.how === "train") {        // the engine moves it, the script only sets the speed
            const e = entityOf(s); if (e) s.at = arr(e.GetAbsOrigin()); const real = dot(sub(s.at, s.from), s.way); s.still = real > s.d + .01 ? 0 : (s.still ?? 0) + dt; s.d = Math.max(s.d, real);
            if (Math.abs((s.told ?? 0) - s.v) > 4 || s.v < 12) tell("island_" + s.name, "SetSpeedReal", s.told = s.v);
            if (s.still > 3) { say(`island ${s.name} (train) stopped on its way, put in place`); s.d = s.length; }
        } else { s.d = Math.min(s.length, s.d + s.v * dt); place(s, add(s.from, mul(s.way, s.d)), true); }
        if (s.length - s.d < 1.5) { s.still = 0; arrive(s); }
    }
    if (!shuffling) return;
    if (islands.every(s => s.state === "away")) return flyIn();
    if (coming && islands.every(s => s.state === "home")) { shuffling = coming = false; tablePlaces(); sound("horn", [1000, 330, 500]); say("The islands are here: " + islands.map(s => `${MAP.docks[s.dock][0]} ${s.name}`).sort().join("   ")); }
}
function flyIn() { const order = newOrder(islands.map(s => s.dock)); islands.forEach((s, i) => { s.dock = order[i]; start(s, MAP.far[s.dock], DOCK[s.dock], "in"); }); shuffling = coming = true; }
function shuffle() {
    if (shuffling) return say("The islands are still moving"); shuffling = true; for (const r of roads) if (r.kind === "warden") closeRoad(r, true);
    say("The islands leave in 3 seconds. Stay on one to ride it"); sound("horn", [1000, 330, 500]); later(3, () => { for (const s of islands) start(s, DOCK[s.dock], MAP.far[s.dock], "out"); }, "shuffle");
}
function tablePlaces() { for (const [i, d] of MAP.docks.entries()) { const s = islands.find(q => q.dock === i); tell("padtext_" + i, "SetMessage", shuffling ? d[0] : `${d[0]}: ${s.name}`); } }

// ---------------------------------------------------------------- living roads
const roads = MAP.roads.map(r => ({ ...r, state: "off", live: [] })); let speed = "normal";
const pieceName = (r, i) => `${r.name}_${i}`, middle = q => mix(q.a, q.b, .5), from = (r, q) => (r.back ? r.length - q.e : q.s);
function headAt(r, h) { const s = r.back ? r.length - h : h; let best = r.pieces[0]; for (const q of r.pieces) if (q.s <= s && (q.w > 60) && q.s >= best.s) best = q; return mix(best.a, best.b, clamp((s - best.s) / (best.e - best.s), 0, 1)); }
function grow(r, back = false) {
    clearRoad(r); Object.assign(r, { state: "grow", start: now, back, rate: r.kind === "warden" ? WARDEN : SPEEDS[speed][0], tail: r.kind === "warden" ? Infinity : SPEEDS[speed][1], count: 0, runners: new Map() });
    for (const p of players) if (flat(p.at, r.ends[back ? 1 : 0]) < 420) r.runners.set(p.slot, now); show("bud_" + r.name);
}
function clearRoad(r) { for (let i = 0; i < r.pieces.length; i++) if (r.live[i]) show(pieceName(r, i), false); r.live = []; r.state = "off"; show("bud_" + r.name, false); }
function closeRoad(r, soon) { if (r.state === "off" || r.state === "blink") return; r.state = "blink"; r.gone = now + (soon ? 2 : BLINK); show("bud_" + r.name, false); color(r, "200 90 60"); }
function toggleRoad(i) { const r = roads[i]; if (shuffling) return say("Wait until the islands stand still"); if (r.state === "off") { grow(r); say(`The road ${MAP.docks[i][0]} grows`, 3); } else { closeRoad(r); say(`The road ${MAP.docks[i][0]} falls in ${BLINK} seconds`, 3); } }
function color(r, text) { const i = roads.indexOf(r); if (i > 5) return; const [x, y, z] = text.split(" ").map(Number); for (const e of named("pad_" + i)) e.SetColor({ r: x, g: y, b: z }); }
function shake(r, i, amount) { put(pieceName(r, i), add(middle(r.pieces[i]), [0, 0, amount])); }
function updateRoad(r) {
    if (r.state === "wait") { const left = r.go - now; if (left <= 0) grow(r, r.back); else if (Math.ceil(left) !== r.shown) { r.shown = Math.ceil(left); sound("note" + (WAIT - r.shown), r.ends[r.back ? 1 : 0]); say(`${r.name.toUpperCase()}: ${r.shown}`, 1); } return; }
    if (r.state === "off" || r.state === "rest") return;
    if (r.state === "blink") {
        const left = r.gone - now; for (let i = 0; i < r.pieces.length; i++) if (r.live[i]) { const order = from(r, r.pieces[i]) / r.length; if (left < -1.2 * (1 - order)) { show(pieceName(r, i), false); shake(r, i, 0); r.live[i] = undefined; } else shake(r, i, Math.sin(now * 40 + i) * (left < 1.5 ? 1.5 : .7)); }
        if (!r.live.some(Boolean)) { r.state = "off"; color(r, "120 120 120"); } return;
    }
    const h = (now - r.start) * r.rate; let left = 0, fresh;
    r.pieces.forEach((q, i) => {
        const s = from(r, q); if (h < s) { left++; return; }
        if (r.live[i] === undefined) { r.live[i] = now; show(pieceName(r, i)); fresh = q; }
        const age = now - r.live[i]; if (r.live[i] === 0 || r.tail === Infinity) return;
        left++; if (age > r.tail) { show(pieceName(r, i), false); shake(r, i, 0); r.live[i] = 0; } else if (age > r.tail - SHAKE) shake(r, i, Math.sin(now * 45 + i) * 1.2);
    });
    if (fresh) sound("note" + [0, 2, 4, 5, 7, 5, 4, 2][r.count++ % 8], middle(fresh));
    if (h < r.length) put("bud_" + r.name, add(headAt(r, h), [0, 0, 34])); else if (r.state === "grow") { r.state = "done"; show("bud_" + r.name, false); if (r.kind === "warden") color(r, "110 230 90"); }
    for (const p of players) if (r.runners.has(p.slot) && flat(p.at, r.ends[r.back ? 0 : 1]) < 90 && Math.abs(p.at[2]) < 60) { say(`${r.name.toUpperCase()}: you made it! ${(now - r.runners.get(p.slot)).toFixed(1)} s, speed ${speed}`); r.runners.delete(p.slot); }
    if (r.kind === "wild" && !left) { r.state = "rest"; r.go = undefined; later(3, () => { r.state = "off"; r.live = []; }, "rest"); r.live = []; }
}
function seed(r, j) { if (r.state !== "off") return say("This road is not ready yet", 2); r.back = j === 1; r.state = "wait"; r.go = now + WAIT; r.shown = undefined; }

// ---------------------------------------------------------------- wind streams, mushroom, falling rocks
let weather = "clear", plants = true;
const windPower = () => WEATHER[weather].wind ?? 1, onLine = (r, d) => { const n = r.line.length - 1, k = clamp(d / r.length * n, 0, n), i = Math.min(n - 1, Math.floor(k)); return mix(r.line[i], r.line[i + 1], k - i); };
function updateWind(p, dt) {
    if (p.ride) {
        const { r } = p.ride, v = r.speed * windPower(); p.ride.d += v * dt; const there = onLine(r, p.ride.d), off = size(sub(there, p.at));
        if (p.ride.d >= r.length || off > 220 || (p.pawn.IsDucked() && p.ride.d > 60)) { const way = unit(sub(onLine(r, r.length), onLine(r, r.length - 60))); if (p.ride.d >= r.length) p.pawn.Teleport({ velocity: V(way[0] * 260, way[1] * 260, 0) }); p.ride = undefined; p.free = now + 1; return; }
        const want = sub(onLine(r, p.ride.d + v * .06), p.at), power = Math.min(size(want) / .06, v * 1.6); p.pawn.Teleport({ velocity: V(...mul(unit(want), power)) }); return;
    }
    if (now < p.free) return;
    for (const r of MAP.rides) if (flat(p.at, r.pad) < 58 && p.at[2] > r.pad[2] - 12 && p.at[2] < r.pad[2] + 40) { p.ride = { r, d: 0 }; sound("wind", p.at); return; }
}
function updateLeaves() { for (const r of MAP.rides) for (let i = 0; i < MAP.leaves; i++) { const d = (now * r.speed * .6 * windPower() + i * r.length / MAP.leaves) % r.length; put(`leaf_${r.name}_${i}`, add(onLine(r, d), [Math.sin(now * 3 + i * 2) * 26, Math.cos(now * 2.3 + i * 3) * 26, 34])); } }
function updateMushroom(p) {
    const m = MAP.mushroom; if (now < (p.bounce ?? 0) || flat(p.at, m) > 62 || p.at[2] < m[2] - 26 || p.at[2] > m[2] + 8) return; const v = arr(p.pawn.GetAbsVelocity()); if (v[2] > 60) return;
    p.bounce = now + .4; p.pawn.Teleport({ velocity: V(v[0], v[1], 955 * Math.sqrt((WEATHER[weather].gravity ?? 800) / 800)) }); sound("boing", m);
}
const rocks = MAP.rocks.map((at, i) => ({ at, i, state: "up", time: 0 }));
function dropRock(k, wait = .6) { if (k.state !== "up") return; k.state = "shake"; k.time = now + wait; sound("crack", k.at); }
function updateRocks() {
    for (const k of rocks) {
        const name = "rock_" + k.i, t = now - k.time;
        if (k.state === "up") { for (const p of players) if (Math.abs(p.at[0] - k.at[0]) < 64 && Math.abs(p.at[1] - k.at[1]) < 64 && Math.abs(p.at[2] - k.at[2]) < 6) dropRock(k); }
        else if (k.state === "shake") { if (t < 0) put(name, add(k.at, [Math.sin(now * 50) * 1.5, 0, 0])); else k.state = "fall"; }
        else if (k.state === "fall") { put(name, add(k.at, [0, 0, -500 * t * t])); if (t > 1.6) { k.state = "gone"; show(name, false); } }
        else if (t > 8) { put(name, k.at); show(name); k.state = "up"; for (const e of named(name)) e.Unglow?.(); }
    }
}
function strike() { if (weather !== "storm") return; const k = pick(rocks.filter(q => q.state === "up")); later(7, strike, "storm"); if (!k) return; for (const e of named("rock_" + k.i)) e.Glow({ r: 255, g: 60, b: 40 }); later(2, () => { sound("thunder", k.at); dropRock(k, 0); }, "storm"); }
function setWeather(name) {
    weather = name; const w = WEATHER[name], [a, b, most, c] = w.fog; waiting = waiting.filter(q => q.group !== "storm");
    for (const [input, value] of [["SetFogStartDistance", a], ["SetFogEndDistance", b], ["SetFogMaxOpacity", most], ["SetFogColor", { r: c[0], g: c[1], b: c[2], a: 255 }]]) tell("sky_fog", input, value);
    Console.SetConvar("sv_gravity", w.gravity ?? 800); if (name === "storm") { sound("thunder", [0, 0, 900]); later(3, strike, "storm"); } if (name === "wind") sound("wind", [0, 0, 200]);
}

// ---------------------------------------------------------------- E, chat
function use(p) {
    let best, far = 1e9; const offer = (at, radius, reach, act) => { const l = aims(p, at, radius, reach); if (l !== undefined && l < far) { far = l; best = act; } };
    for (const [id, at] of Object.entries(MAP.pads)) offer(at, 11, 130, () => { sound("click", at); if (id === "shuffle") shuffle(); else if (id === "weather") nextWeather(); else if (id === "speed") nextSpeed(); else toggleRoad(Number(id)); });
    for (const r of roads) r.seeds?.forEach((at, j) => offer(add(at, [0, 0, 20]), 34, 130, () => seed(r, j)));
    for (const s of islands) if (s.state !== "away") for (const side of [-11]) offer(add(s.at, [0, side, 80]), 28, 130, () => { sound("click", p.at); say(`The button of island ${s.name} works${s.state === "home" ? "" : ", even while it moves"}`); });
    best?.();
}
function nextWeather() { const all = Object.keys(WEATHER); setWeather(all[(all.indexOf(weather) + 1) % all.length]); say("Weather: " + weather); }
function nextSpeed() { const all = Object.keys(SPEEDS); speed = all[(all.indexOf(speed) + 1) % all.length]; say("Speed of the wild roads: " + speed); }
const GO = { main: [[-200, 0, 4], 0], table: [[260, -110, 4], 90], cell: [[-1100, -560, 4], 270], east: [[1560, 0, 6], 0], west: [[-1560, 0, 6], 180], mushroom: [[520, -460, 4], 0], wind: [[-1300, 330, 4], 180], hut: [[420, 120, 4], 90], ledge: [[-600, -1200, -694], 270], tower: [[1000, 330, 620], 180], surf: [[-4060, 0, 6], 0], far: [[3700, 0, 6], 180] };
function go(p, where) {
    const s = islands.find(q => q.name.toLowerCase() === where); if (s) { if (s.state !== "home") return say("This island is moving"); return move(p, add(s.at, [0, -180, 6]), 90); }
    if (where === "rocks") { const n = islands.find(q => q.dock === 1); return move(p, add(n.at, [640, 0, 6]), 0); }
    if (GO[where]) return move(p, ...GO[where]); say("!go " + Object.keys(GO).join(" ") + " rocks a b c d e f", 12);
}
const wanted = () => [...islands.flatMap(s => ["island_" + s.name, "panel_" + s.name]), ...roads.flatMap(r => [...r.pieces.map((_, i) => pieceName(r, i)), "bud_" + r.name, ...(r.seeds ?? []).map((_, j) => `seed_${r.name}_${j}`)]), ...rocks.map(k => "rock_" + k.i), ...MAP.rides.flatMap(r => Array.from({ length: MAP.leaves }, (_, i) => `leaf_${r.name}_${i}`)),
    ...Object.keys(MAP.pads).flatMap(i => ["pad_" + i, "padtext_" + i]), ...MAP.docks.flatMap((_, i) => [`way_${i}_far`, `way_${i}_dock`, `radar_${i}`]), "sky_fog", "plant", ...["wind", "crack", "thunder", "horn", "click", "boing", "note0", "note7"].map(n => "snd_" + n)];
function check() {
    const missing = wanted().filter(n => !named(n).length); say(missing.length ? `MISSING ${missing.length}: ${missing.slice(0, 12).join(" ")}` : `All ${wanted().length} parts are there`, 15); if (missing.length) Console.Log("sky: missing " + missing.join(" "));
    for (const s of islands) { const e = entityOf(s), c = named("panel_" + s.name)[0]; if (!e || !c) continue; const at = arr(e.GetAbsOrigin()), off = size(sub(at, s.at)), child = size(sub(sub(arr(c.GetAbsOrigin()), at), [0, -11, 80])); say(`island ${s.name} ${s.how}: ${s.state}, wrong by ${off.toFixed(1)}, its button by ${child.toFixed(1)}`, 15); }
}
const ORDERS = {
    go: (p, v) => go(p, v), shuffle, check, weather: (p, v) => { if (!WEATHER[v]) return nextWeather(); setWeather(v); say("Weather: " + v); }, speed: (p, v) => { if (!SPEEDS[v]) return nextSpeed(); speed = v; say("Speed of the wild roads: " + v); },
    road: (p, v) => { const i = MAP.docks.findIndex(d => d[0].toLowerCase() === v); if (i >= 0) toggleRoad(i); else say("!road n   nw ne s sw se"); }, all: () => { if (!shuffling) for (const r of roads.slice(0, 6)) if (r.state === "off") grow(r); },
    plants: () => { plants = !plants; tell("plant", plants ? "TurnOn" : "TurnOff"); say(`Plants on the 6 moving islands: ${plants ? "on" : "off"}`); },
    ride: (p, v) => { const s = islands.find(q => q.name.toLowerCase() === (v ?? "a")); if (!s || shuffling) return say("!ride a b c d e f, when the islands stand still"); go(p, s.name.toLowerCase()); shuffle(); },
    where: p => say(`${p.at.map(x => Math.round(x)).join(" ")}   look ${Math.round(p.pawn.GetEyeAngles().yaw)}`, 12), help: () => say("!go !shuffle !ride a !road n !all !speed !weather !plants !check !where", 12),
};
Instance.OnPlayerChat(({ player, text }) => safely("chat", () => { const [word, value] = text.trim().toLowerCase().split(/\s+/), pawn = player?.GetPlayerPawn(); if (!word.startsWith("!") || !pawn?.IsValid() || !pawn.IsAlive()) return; now = Instance.GetGameTime(); wake(); (ORDERS[word.slice(1)] ?? ORDERS.help)(person(pawn), value); }));

// ---------------------------------------------------------------- loop
function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    now = Instance.GetGameTime(); Instance.SetNextThink(now); const dt = clamp(now - last, 0, .1); last = now;
    safely("players", () => { players = Instance.GetAllPlayerControllers().map(c => c?.GetPlayerPawn()).filter(p => p?.IsValid() && p.IsAlive() && !p.IsNoclipping()).map(person); });
    runWaiting(); safely("islands", () => updateIslands(dt)); for (const r of roads) safely("road", () => updateRoad(r)); safely("rocks", updateRocks); safely("leaves", updateLeaves);
    for (const p of players) {
        safely("wind", () => updateWind(p, dt)); safely("mushroom", () => updateMushroom(p)); safely("use", () => { if (p.pawn.WasInputJustPressed(CSInputs.USE)) use(p); });
        if (p.at[2] < MAP.death) safely("fall", () => { p.fell++; p.ride = undefined; p.pawn.TakeDamage({ damage: 9999, damageTypes: CSDamageTypes.GENERIC, damageFlags: CSDamageFlags.IGNORE_ARMOR }); });
    }
    safely("text", () => {
        news = news.filter(n => n.end > now); const p = players[0]; if (!p) return; const v = arr(p.pawn.GetAbsVelocity()), lines = [`weather ${weather}   road speed ${speed}   your speed ${Math.round(Math.hypot(v[0], v[1]))}`, ...news.map(n => n.text)];
        if (shuffling) lines.splice(1, 0, "THE ISLANDS ARE MOVING"); Instance.DebugScreenText({ text: lines.join("\n"), x: 560, y: 110, duration: .05 });
    });
});
function reset() {
    now = last = Instance.GetGameTime(); wake(); waiting = []; news = []; found = new Map(); shuffling = coming = false; plants = true; for (const p of people.values()) Object.assign(p, { ride: undefined, free: 0, bounce: 0 });
    for (const [name, value] of Object.entries(SETTINGS)) safely(name, () => Console.SetConvar(name, value));
    for (const r of roads) { r.live = r.pieces.map(() => 1); safely("clear", () => clearRoad(r)); r.pieces.forEach((_, i) => safely("still", () => shake(r, i, 0))); safely("color", () => color(r, "120 120 120")); }
    for (const k of rocks) { k.state = "up"; safely("rock", () => { put("rock_" + k.i, k.at); show("rock_" + k.i); }); }
    safely("weather", () => setWeather("clear")); safely("plants", () => tell("plant", "TurnOn")); safely("fly in", () => { flyIn(); tablePlaces(); }); say("Look at the sky: the islands arrive.   !help shows all commands", 10);
}
Instance.OnActivate(reset);
Instance.OnRoundStart(reset);
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => { if (player?.IsValid()) person(player).ride = undefined; })); });
Instance.OnScriptReload({ after: reset });

// node three_games.sim.mjs : plays Simon, 9 Colors and the Dodge course with fake players and fake doors. Run build_three_games.py first
import fs from "node:fs";
const src = fs.readFileSync("C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_ramp_test/maps/scripts/three_games.js", "utf8").replace(/^import .*$/m, "");
const vmap = fs.readFileSync("C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_ramp_test/maps/three_games.vmap", "latin1");
const dt = 1 / 64, ok = (name, c) => { console.log(c ? "ok  " : "FAIL", name); if (!c) process.exitCode = 1; };
function world(count = 1) {
    const w = { now: 0, said: [], errors: [], on: {}, names: new Set(), heard: [], shown: [], cb: {}, players: [], broken: {} }; let think;
    const TRACKS = { dodge_track1: [160, 228], laser_track1: 2036, laser_track3: "hide", laser_track6: -894.5, laser_track5: "hide" };
    const trains = { dodge_platform: { x: 160, y: 3384, z: 228, v: 0, dir: 1 }, color_laser_y: { x: -640, y: 2472, z: -16, v: 0 }, color_laser_x: { x: -468, y: 2300, z: -16, v: 0 } }, movers = { simon_door: { z: -41, a: 40, d: -81, to: 1, at: 1, s: 100 } };
    const M = JSON.parse(src.match(/const MAP = (\{.*?\});\s+\/\//)[1]); for (const p of M.pistons) movers[p.name] = { x: (p.lo[0] + p.hi[0]) / 2, y: (p.lo[1] + p.hi[1]) / 2, a: p.z, d: 296, to: 1, at: 1, s: 1000 };
    const entity = name => ({ IsValid: () => true, Teleport: o => { if (name === "snd_piston") w.speaker = { name, ...o.position }; }, GetAbsOrigin: () => { const t = trains[name], m = movers[name]; return t ? { x: t.x, y: t.y, z: t.z + (name === "dodge_platform" ? w.lift ?? 0 : 0) } : m ? { x: m.x ?? 0, y: m.y ?? 0, z: m.a + m.d * m.at } : { x: 0, y: 0, z: 0 }; },
        FireInput: o => { w.names.add(name); const t = trains[name], m = movers[name], i = o.input; if (w.broken[name]) return;
            if (i === "Enable" || i === "Disable") { w.on[name] = i === "Enable"; if (w.on[name]) w.shown.push([w.now, name]); } if (i === "StartSound") w.heard.push([w.now, name]); if (m) m.to = i === "Open" ? 1 : 0;
            if (t) { if (i === "StartForward") { t.dir = 1; t.v ||= 300; } if (i === "StartBackward") { t.dir = -1; t.v = 300; } if (i === "Stop") t.v = 0; if (i === "SetSpeedReal") t.v = o.value;
                if (i === "TeleportToPathNode") { t.v = 0; const p = TRACKS[o.value]; if (p === undefined) throw Error("no track " + o.value); if (name === "dodge_platform") { t.x = 160; t.z = 228; } else if (p === "hide") t.z = -16; else if (name === "color_laser_y") { t.y = p; t.z = 66; } else { t.x = p; t.z = 18; } } } } });
    const Instance = new Proxy({ GetGameTime: () => w.now, SetNextThink() {}, SetThink: f => think = f, DebugScreenText() {}, QueueAfterThinks: f => f(), GetAllPlayerControllers: () => w.players.map(p => p.ctl) }, { get: (t, k) => t[k] ?? (f => { w.cb[k] = f; }) });
    const Console = { Log: t => { if (/problem:/.test(t)) w.errors.push(t); }, ServerCommand: c => w.said.push(c.slice(4)), SetConvar() {} }, Entities = { FindByName: n => [entity(n)] };
    for (let slot = 0; slot < count; slot++) { const p = { p: { x: -2166, y: 3000, z: 4 }, a: { pitch: 0, yaw: 90 }, hp: 100, duck: false, keys: new Set(), items: [] };
        p.pawn = { IsValid: () => true, IsAlive: () => p.hp > 0, IsNoclipping: () => false, IsDucked: () => p.duck, GetAbsOrigin: () => ({ ...p.p }), GetEyePosition: () => ({ ...p.p, z: p.p.z + 64 }), GetEyeAngles: () => p.a, GetPlayerController: () => p.ctl, WasInputJustPressed: k => p.keys.has(k), GiveNamedItem: n => p.items.push(n), TakeDamage: o => { p.hp -= o.damage; }, Teleport: o => { if (o.position) p.p = { ...o.position }; if (o.angles) p.a = o.angles; } };
        p.ctl = { GetPlayerPawn: () => p.pawn, GetPlayerSlot: () => slot }; w.players.push(p); }
    new Function("Instance", "Console", "Entities", "CSInputs", "CSDamageTypes", "CSDamageFlags", src)(Instance, Console, Entities, { USE: "use", LOOK_AT_WEAPON: "look" }, {}, {});
    w.trains = trains; w.movers = movers; w.M = M; w.ride = new Set();
    w.tick = (seconds = dt, each) => { for (let n = Math.round(seconds / dt); n-- > 0;) { w.now += dt; each?.();
        for (const m of Object.values(movers)) { const s = m.s * dt / Math.abs(m.d); m.at = m.to > m.at ? Math.min(m.to, m.at + s) : Math.max(m.to, m.at - s); }
        trains.color_laser_y.y += trains.color_laser_y.v * dt; trains.color_laser_x.x += trains.color_laser_x.v * dt;
        const t = trains.dodge_platform, step = t.v * dt, bx = t.x, bz = t.z; // the original track, with its speeds
        if (step) { if (t.dir > 0) { if (t.z > -343) { t.z = Math.max(-343, t.z - step); if (t.z === -343) t.v = 75; } else { t.x = Math.min(4352, t.x + step); if (bx < 2368 && t.x >= 2368) t.v = 250; if (bx < 3457 && t.x >= 3457) t.v = 75; if (t.x === 4352) t.v = 0; } }
            else if (t.x > 160) { t.x = Math.max(160, t.x - step); if (t.x === 160) t.v = 300; } else { t.z = Math.min(228, t.z + step); if (t.z === 228) t.v = 0; } }
        for (const p of w.ride) { p.p.x += t.x - bx; p.p.z += t.z - bz; }
        think(); for (const p of w.players) p.keys.clear(); } };
    w.chat = (p, text) => w.cb.OnPlayerChat({ player: p.ctl, text }); w.cb.OnRoundStart(); w.tick(.1); return w;
}
const all = []; const X = [-2454, -2262, -2070, -1878], COLORS = ["green", "red", "blue", "yellow"];
function look(p, x, y, z) { const e = { x: p.p.x, y: p.p.y, z: p.p.z + 64 }, dx = x - e.x, dy = y - e.y, dz = z - e.z; p.a = { yaw: Math.atan2(dy, dx) * 180 / Math.PI, pitch: -Math.atan2(dz, Math.hypot(dx, dy)) * 180 / Math.PI }; }
function press(p, b, c) { look(p, X[b] + (c === "red" || c === "yellow" ? 8 : -8), 3635, c === "green" || c === "red" ? 64 : 48); p.keys.add("use"); }

// ---- Simon: a perfect player, a wrong one, a slow one, one outside the booths
{
    const w = world(4), [a, b, c, d] = w.players; all.push(w); [a, b, c].forEach((p, i) => p.p = { x: X[i], y: 3570, z: 2 }); d.p = { x: -1952, y: 4300, z: 108 }; look(d, -1952, 4351, 156); d.keys.add("use");
    const seen = [], raise = []; let last = 0, done = 0, prev = {}, t0 = w.now, round = 0, wrongAt = 0; const barsSeen = [];
    w.tick(250, () => { if (w.said.some(s => /finished|stopped|over/.test(s))) return;
        for (const k of COLORS) { const on = !!w.on["lit_" + k + "_1"]; if (on && !prev[k] && !a.mine) { seen.push(k); last = w.now; } prev[k] = on; if (!on) a.mine = a.mine === k ? "" : a.mine; }
        const n = Object.entries(w.on).filter(([k, v]) => /^bar_/.test(k) && v).length; if (n && !raise.at(-1)?.open) raise.push({ open: true, at: w.now, count: n, list: [...seen] }); if (!n && raise.at(-1)?.open) { raise.at(-1).open = false; raise.at(-1).len = w.now - raise.at(-1).at; seen.length = 0; done = 0; }
        const r = raise.at(-1); if (r?.open && w.now > r.at + .1 && done < r.list.length && Math.round(w.now * 64) % 8 === 0) { a.mine = r.list[done]; press(a, 0, r.list[done]); if (raise.length === 1 && !wrongAt) { wrongAt = w.now; press(b, 1, COLORS.find(x => x !== r.list[0])); } done++; } });
    ok(`Simon: ${raise.length} rounds, colors shown ${raise.map(r => r.list.length).join()}`, raise.length === 15 && raise.every((r, i) => r.list.length === i + 1));
    ok("Simon: answer time is n/2 + 2.5 s: " + raise.map(r => r.len.toFixed(1)).join(), raise.every((r, i) => Math.abs(r.len - ((i + 1) / 2 + 2.5)) < .04));
    ok("Simon: messages " + w.said.join(" | "), /booth 2: wrong color in round 1, loser/.test(w.said[0]) && /booth 3: too slow in round 1, 3rd/.test(w.said[1]) && /finished: 1 player\(s\) got all 15/.test(w.said[2]) && w.said.length === 3);
    ok("Simon: losers stand on their steps, winner stays", b.p.x === -2752 && c.p.x === -2688 && a.p.x === X[0] && d.p.x === -1952); ok("Simon: doors open again", w.movers.simon_door.at === 1 && !COLORS.some(k => w.on["lit_" + k + "_1"]));
}
{ // answering at once: the whole sequence is pressed from the moment the last color shows
    const w = world(1), p = w.players[0]; all.push(w); p.p = { x: X[0], y: 3570, z: 2 }; w.chat(p, "!round 4"); const list = []; w.tick(.05); let wait = 0;
    w.tick(6, () => { list.length = 0; for (const [, n] of w.heard) { const m = n.match(/^snd_(\w+)_1$/); if (m) list.push(m[1]); } if (list.length >= 4 && wait < 4) { press(p, 0, list[wait]); wait++; } });
    w.tick(1.2); ok(`Simon: answers right after the last color count (${list.length} notes: 4 shown + 4 pressed) ` + w.said.join(), wait === 4 && !w.said.length && list.slice(0, 4).join() === list.slice(4, 8).join());
}
// ---- 9 Colors: every order kills exactly the players on the wrong place
{
    const TILE = { Orange: [-768, 2172], White: [-768, 2300], Blue: [-768, 2428], Purple: [-640, 2172], Red: [-640, 2300], Yellow: [-640, 2428], Green: [-512, 2172], Black: [-512, 2300], Brown: [-512, 2428] }, names = Object.keys(TILE), bad = [];
    const RULE = { Front: n => TILE[n][0] < -704, Back: n => TILE[n][0] > -576, Right: n => TILE[n][1] > 2364, Left: n => TILE[n][1] < 2236, Middle: n => n === "Red", Corner: n => TILE[n][0] !== -640 && TILE[n][1] !== 2300 };
    for (const o of [...names, ...Object.keys(RULE)]) { const w = world(9); all.push(w); w.players.forEach((p, i) => p.p = { x: TILE[names[i]][0], y: TILE[names[i]][1], z: 0 }); w.chat(w.players[0], "!order " + o); w.tick(2.9); if (!w.on["say_" + o] || w.players.some(p => p.hp < 100)) bad.push(o + " early"); w.tick(.8);
        const alive = names.filter((n, i) => w.players[i].hp > 0), want = names.filter(n => RULE[o] ? RULE[o](n) : n === o); if (alive.join() !== want.join()) bad.push(`${o}: alive ${alive}, expected ${want}`); if (w.on["say_" + o] || w.on["wall_" + o]) bad.push(o + " not hidden"); }
    ok("9 Colors: 15 places and colors, nobody dies early or wrongly " + bad.join("; "), !bad.length);
    const one = (order, act) => { const w = world(2); all.push(w); const [p, q] = w.players; p.p = { x: -640, y: 2300, z: 0 }; q.p = { x: -768, y: 2428, z: 0 }; w.chat(p, "!order " + order); let t = 0; w.tick(6, () => { t += dt; act(p, t); }); return p.hp > 0 && q.hp <= 0; };
    ok("9 Colors: crouch", one("crouch", p => p.duck = true)); ok("9 Colors: ladder", one("ladder", (p, t) => { if (t > 1.5 && t < 4) p.p = { x: -640, y: 2476, z: 110 }; else if (t >= 4) p.p.z = 0; }));
    ok("9 Colors: two jumps", one("triple", (p, t) => { p.p.z = Math.max(0, 55 * Math.sin(t * 5)); })); ok("9 Colors: one jump is not enough", !one("triple", (p, t) => { p.p.z = t > .3 && t < .9 ? 50 : 0; }));
    let high = 0, low = 0; for (let i = 0; i < 40; i++) { const w = world(1), p = w.players[0]; p.p = { x: -640, y: 2300, z: 0 }; w.chat(p, "!order lasers"); w.tick(.1); const y = w.trains.color_laser_y.z > 0; y ? high++ : low++; let min = 1e9;
        w.tick(5, () => { const t = y ? w.trains.color_laser_y : w.trains.color_laser_x, d = y ? t.y - p.p.y : t.x - p.p.x; if (i % 2) { if (y) p.duck = Math.abs(d) < 60; else p.p.z = Math.abs(d) < 60 ? 50 : 0; } }); if ((p.hp > 0) !== !!(i % 2)) bad.push(`laser ${y ? "high" : "low"} hp ${p.hp}`); if (!i) all.push(w); }
    ok(`9 Colors: duck under or jump over the lasers (${high} high, ${low} low) ` + bad.join("; "), !bad.length && high && low);
    const w = world(1), p = w.players[0]; all.push(w); p.p = { x: -640, y: 1900, z: 0 }; w.tick(.1); p.p = { x: -532, y: 1610, z: 0 }; look(p, -532, 1569, 64); p.keys.add("use"); const start = w.now; w.tick(110); const times = w.shown.filter(s => s[1].startsWith("say_")).map(s => s[0] - start);
    const gap = times.slice(1).map((t, i) => t - times[i]); ok(`9 Colors: speeds ${[gap[3], gap[15], gap.at(-1)].map(g => g?.toFixed(2))}, first order after ${times[0].toFixed(2)} s, second speed starts at ${times[10]?.toFixed(1)} s`, Math.abs(gap[3] - 3.5) < .04 && Math.abs(gap[15] - 2.5) < .04 && Math.abs(gap.at(-1) - 2) < .04);
    p.p = { x: -900, y: 2300, z: -160 }; const alive = p.hp; w.tick(.1); ok("9 Colors: the lava next to the tiles kills", alive === 100 && p.hp <= 0);
}
// ---- Dodge course
{
    const w = world(4), [a, b, c, d] = w.players; all.push(w); w.tick(.1); for (const p of w.players) p.p = { x: 160, y: 3384, z: 236 }; d.p = { x: 140, y: 2750, z: 236 }; look(d, 140, 2782, 300); d.keys.add("use");
    for (const p of [a, b, c]) w.ride.add(p); let beams = 0, hits = 0, sawClimb = false, warn = 0; const before = {};
    a.hp = 1e9; b.p.y = 3200; // stands where a lava fall comes down
    w.tick(200, () => { const t = w.trains.dodge_platform; if (w.said.some(s => /finished/.test(s))) return; const out = t.dir > 0 && t.x < 4352;
        a.p.z = t.x > 1950 && out ? Math.max(t.z + 8, -304) : a.p.z; if (!out) a.p.z = t.z + 8; if (t.x > 500 && t.x < 1800) { const f = w.M.falls.filter(f => f[0][0] > a.p.x - 20 && f[0][0] < a.p.x + 40), free = [3150, 3300, 3384, 3420, 3480, 3600].find(y => f.every(q => y < q[0][1] - 17 || y > q[1][1] + 17)); if (free) a.p.y = free; }
        c.p.z = t.z + 8; for (let i = 1; i <= 6; i++) { if (w.on["beam_" + i] && !before[i]) beams++; if (w.on["warn_" + i]) warn++; before[i] = w.on["beam_" + i]; } });
    ok("Dodge: " + w.said.join(" | "), /finished in 1[12]\d s/.test(w.said.at(-1))); ok(`Dodge: lava fall kills (${b.hp}), lava under the climb kills (${c.hp}), the guard is fine (${d.hp})`, b.hp <= 0 && c.hp <= 0 && d.hp === 100);
    ok(`Dodge: ${beams} laser shots with warnings, after the way back they are off`, beams > 10 && warn > beams * 50 && ![1, 2, 3, 4, 5, 6].some(i => w.on["beam_" + i])); const hitsAt = w.heard.filter(h => h[1] === "snd_piston"); ok(`Dodge: ${hitsAt.length} smashes, one every 1.5 s, heard at a piston (${Math.round(w.speaker.x)}, ${w.speaker.y})`, hitsAt.length > 5 && Math.abs(hitsAt[1][0] - hitsAt[0][0] - 1.5) < .04 && w.speaker.z < -300);
    w.chat(d, "!smash 3"); ok("Dodge: " + w.said.at(-1), /smash sound 3: barrel/.test(w.said.at(-1))); ok("Dodge: the smash is the metal door alone", hitsAt.every(h => !w.heard.some(q => q[1] === "snd_button" && q[0] === h[0]))); ok("Dodge: climb is back for the next game", w.on.dodge_climb);
    const v = world(1), p = v.players[0]; all.push(v); p.p = { x: 160, y: 3384, z: 236 }; v.tick(.1); v.chat(p, "!start"); v.ride.add(p); v.tick(10); const away = v.trains.dodge_platform.x; v.chat(p, "!stop"); v.ride.clear(); ok("Dodge: stop brings players and platform back", away > 300 && p.p.x === 160 && p.p.z === 240 && v.trains.dodge_platform.z === 228 && v.trains.dodge_platform.v === 0);
    p.p = { x: 4590, y: 3146, z: -350 }; p.keys.add("look"); v.tick(); ok("Dodge: secret health shot", p.items[0] === "weapon_healthshot");
    const u = world(1), q = u.players[0]; all.push(u); q.p = { x: 160, y: 3384, z: 236 }; u.tick(.1); u.chat(q, "!start"); u.tick(71); const m = u.M.pistons[4]; let struck = 0; q.p = { x: (m.lo[0] + m.hi[0]) / 2, y: (m.lo[1] + m.hi[1]) / 2, z: -335 }; u.tick(7, () => { if (q.hp <= 0) struck ||= u.now; }); ok("Dodge: a piston kills whoever is under it", struck > 0);
}
// ---- !check, with everything working and with a broken door
for (const broken of [false, true]) { const w = world(1), p = w.players[0]; if (!broken) all.push(w); if (broken) { w.broken.piston_3 = true; } w.ride.add(p); w.chat(p, "!check"); w.tick(140); const end = w.said.at(-1);
    if (!broken) for (const s of w.said) console.log("     " + s); if (!broken) ok("!check rides without traps", !w.heard.some(h => /piston|laser_\d/.test(h[1]))); ok(`!check ${broken ? "finds a broken piston" : "is clean"}: ${end}`, broken ? /finished: 1 problem/.test(end) && w.said.some(s => /PROBLEM piston_3/.test(s)) : /finished: 0 problem/.test(end) && p.hp === 100); }
{ const w = world(1), p = w.players[0]; w.lift = 5; w.ride.add(p); w.chat(p, "!check"); w.tick(140); ok("!check goes on when the platform is 5 too high, and reports it: " + w.said.at(-1), /finished: 5 problem/.test(w.said.at(-1)) && w.said.some(s => /PROBLEM platform height at the end: -338.00, should be -343/.test(s))); }
// ---- script and map know the same names
const names = new Set(all.flatMap(w => [...w.names])), missing = [...names].filter(n => !vmap.includes(n + "\0")); ok(`${names.size} names used by the script exist in the map ` + missing.join(), !missing.length);
const errors = all.flatMap(w => w.errors); ok("no script errors " + [...new Set(errors)].join(" "), !errors.length);

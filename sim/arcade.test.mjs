// Simulated match for projects/arcade/jail_arcade.js. Run: node sim/arcade.test.mjs
// Without a word behind it, it runs its five parts at the same time: rest, easy, medium, hard, extreme (the 200 Colors games of each level).
import { copyFileSync, readFileSync, existsSync } from "node:fs";
import { W, Ent, Player, fire } from "cs_script/point_script";
import { spawn } from "node:child_process"; import { fileURLToPath } from "node:url";
const at = (p) => new URL(p, import.meta.url), PART = process.argv[2];
if (!PART) {
    const runs = await Promise.all(["rest", "easy", "medium", "hard", "extreme"].map((part) => new Promise((done) => {
        let out = ""; const child = spawn(process.execPath, [fileURLToPath(import.meta.url), part]); child.stdout.on("data", (d) => out += d); child.stderr.on("data", (d) => out += d); child.on("close", (code) => done({ part, out, code }));
    })));
    for (const { part, out } of runs) console.log(`== ${part}\n${out.trim()}`);
    const pictures = new Set(runs.flatMap(({ out }) => (out.match(/^pictures (.*)$/m)?.[1] ?? "").split(",").filter(Boolean))), all = pictures.size === 26;
    console.log(all ? "ok  " : "FAIL", "all 26 pictures were used", all ? "" : [...pictures].join());
    const bad = runs.filter(({ code }) => code !== 0).length + (all ? 0 : 1); console.log(bad ? `${bad} PARTS FAILED` : "all parts passed"); process.exit(bad ? 1 : 0);
}
copyFileSync(at("../projects/arcade/jail_arcade.js"), at(`./_arcade_under_test_${PART}.js`));
let failed = 0; const check = (what, ok, seen = "") => { console.log(ok ? "ok  " : "FAIL", what, ok ? "" : JSON.stringify(seen)); if (!ok) failed++; };
const source = readFileSync(at("../projects/arcade/jail_arcade.js"), "utf8"); const SIGNS = eval("(" + source.match(/\/\*SIGNS\*\/([\s\S]*?)\/\*END\*\//)[1] + ")");
const brush = {}; for (const [n, s] of Object.entries(SIGNS)) for (let i = 0; i < s.frames; i++) { const e = new Ent({ name: `${n}__f${i}`, classname: "func_brush" }); e.last = i === s.first ? "Enable" : "Disable"; brush[e.k.name] = e; W.ents.push(e); }
const lit = (n) => Array.from({ length: SIGNS[n].frames }, (_, i) => i).filter((i) => brush[`${n}__f${i}`].last === "Enable");
const thing = (name) => { const e = new Ent({ name }); W.ents.push(e); return e; };
for (const k of ["parachute", "exojump", "helmet", "swirl", "bolt", "virus"]) { const e = new Ent({ name: `piece_${k}_maker`, makes: "piece_" + k }); W.ents.push(e); }
const rope = thing("rope"); for (const l of ["easy", "medium", "hard"]) for (const k of ["line_%_horizontal", "line_%_vertical", "circle_%", "ladder_brush_%"]) thing("colors_" + k.replace("%", l)); const ladder = thing("colors_ladder");
const T = (slot, x, y, z) => { const p = new Player(slot); p.team = 2; p.o = { x, y, z }; p.w = {}; return p; };
let players = []; const join = (...ps) => { players = ps; W.ctrl = ps.map((p) => ({ GetPlayerPawn: () => p, GetPlayerSlot: () => p.slot, GetMoneySpendableNow: () => p.money ?? 10000, AddMoneySpendableNow: (n) => { p.money = (p.money ?? 10000) + n; } })); };
await import(`./_arcade_under_test_${PART}.js`); fire("OnActivate");
const run = (s, each) => { for (let i = 0, n = Math.round(s * 64); i < n; i++) { W.t += 1 / 64; each?.(); W.think(); } };
const press = (n, activator) => { if (!W.inputs[n]) throw Error("no input " + n); W.inputs[n]({ activator }); };

if (PART !== "rest") {
// Colors: read the order from the wall pictures, let one player obey and one refuse
const PIC = { go: { 12: 0, 10: 1, 11: 2, 9: 3 }, face: { 8: 90, 6: 0, 7: -90, 5: 180 }, color: { 21: 0, 15: 1, 22: 2, 20: 3, 23: 4, 19: 5, 18: 6, 16: 7, 17: 8 } };
const level0 = PART, seen = new Set(); const both = { ok: 0, bad: 0, n: 0 };
for (const level of [PART]) for (let game = 0; game < 200; game++) {
    fire("OnRoundStart"); press("colors_" + level); press("colors_auto_off"); const good = T(0, 1424, 1632, -512), lazy = T(1, 1424, 1632, -512); join(good, lazy); press("colors_start"); let tries = 0;
    while (!lit("colors_commands_middle").concat(lit("colors_commands_left")).filter(Boolean).length && tries++ < 600) run(1 / 64);
    const m = lit("colors_commands_middle")[0], pics = [m, lit("colors_commands_left")[0], lit("colors_commands_right")[0]].filter(Boolean); const centre = (c) => ({ x: 1296 + (c % 3) * 128, y: 1504 + Math.floor(c / 3) * 128 });
    const has = (q) => pics.includes(q), shown = W.ents.filter((e) => /^colors_(line|circle)/.test(e.k.name) && e.last === "Enable"), target = shown[0], flat = shown.find((e) => /horizontal/.test(e.k.name)), up = shown.find((e) => /vertical/.test(e.k.name));
    lazy.o = { x: 1424, y: 1632, z: -512 }; lazy.v = { x: 160, y: 0, z: 0 }; lazy.eye = { pitch: 0, yaw: 45 }; let jump = false;
    for (const q of pics) {
        seen.add(q); if (q in PIC.go) Object.assign(good.o, [{ x: 1424, y: 1760 }, { x: 1560, y: 1632 }, { x: 1424, y: 1500 }, { x: 1290, y: 1632 }][PIC.go[q]]);
        if (q in PIC.color) Object.assign(good.o, centre(PIC.color[q])); if (q in PIC.face) { good.eye = { pitch: 0, yaw: PIC.face[q] }; lazy.eye = { pitch: 0, yaw: PIC.face[q] + 180 }; } if (q === 4) Object.assign(good.o, centre(0)); if (q === 14) good.duck = true; if (q === 13) jump = true;
        if (q === 3) good.o.z = -400; if (q === 25) good.v = { x: 250, y: 0, z: 0 }; if (q === 1) { good.o.x = target.o.x + 8; good.o.y = target.o.y + 8; } if (q === 26) { good.o.x = up.o.x + 8; good.o.y = flat.o.y + 8; } if (q === 2) { good.o.x = target.o.x; good.o.y = target.o.y; }
    }
    if (has(24)) lazy.v = { x: 250, y: 0, z: 0 }; if (has(1) || has(2) || has(26)) { lazy.o.x = target.o.x > 1424 ? 1240 : 1608; lazy.o.y = target.o.y > 1632 ? 1448 : 1816; if (has(1) && flat) lazy.o.x = 1424; if (has(1) && up) lazy.o.y = 1632; if (has(26)) { if (game % 2) { lazy.o.x = up.o.x + 8; lazy.o.y = flat.o.y > 1632 ? 1448 : 1816; } else { lazy.o.y = flat.o.y + 8; lazy.o.x = up.o.x > 1424 ? 1240 : 1608; } } } // cross: on one of the two lines is not enough
    if (pics.includes(4) || pics.some((q) => q in PIC.color)) { const c = pics.filter((q) => q in PIC.color).map((q) => PIC.color[q]); if (c.includes(4)) Object.assign(lazy.o, centre(c.includes(0) ? 8 : 0)); }
    if (jump) { const floor = good.o.z; good.o.z = -455; run(1 / 64); good.o.z = floor; if (good.move === 0) check("jumping does not freeze", false, [level, pics]); }
    run({ easy: 4.5, medium: 4, hard: 3.5, extreme: 5 }[level] + 0.55); both.n++; if (good.hp === 100) both.ok++; else console.log("  good player hurt", level, pics, good.o); if (lazy.hp === 50) both.bad++; else console.log("  lazy player", lazy.hp, level, pics, lazy.o);
}
check(`Colors: ${both.n} orders, obeying is safe`, both.ok === both.n, both); check("Colors: refusing costs 50", both.bad === both.n, both);
// a long game: every kind of order comes back often, and on extreme the pictures go away early after 6 orders
{ fire("OnRoundStart"); press("colors_" + level0); press("colors_auto_off"); const p = T(0, 1424, 1632, -512); p.hp = 1e9; join(p); press("colors_start"); const kinds = new Map(), times = []; let was = "", from = 0;
  run(240, () => { const now = ["middle", "left", "right"].map((q) => lit("colors_commands_" + q)[0] ?? 0).join(); if (now === was) return; if (was && was !== "0,0,0") times.push(W.t - from); if (now !== "0,0,0") { from = W.t; for (const q of now.split(",")) if (+q) kinds.set(+q, (kinds.get(+q) ?? 0) + 1); } was = now; });
  const need = { corners: [4], walk: [24], run: [25], cross: [26], "go to": [9, 10, 11, 12] }, few = Object.entries(need).filter(([, l]) => l.reduce((s, q) => s + (kinds.get(q) ?? 0), 0) < 1).map(([k]) => k); check("Colors: corners, walk, run, go to and cross all come in one game", few.length === 0, few);
  if (level0 === "extreme") check("extreme: first 10 orders stay, later pictures go after 2 s", times.slice(0, 10).every((t) => t > 3.9) && times.length > 20 && times.slice(10).every((t) => t > 1.9 && t < 2.15), times.map((t) => +t.toFixed(2))); } console.log("pictures " + [...seen].join());
const errors = W.log.filter((l) => /problem/.test(l)); check("no script errors", errors.length === 0, errors); console.log(failed ? `${failed} FAILED` : "all passed"); process.exit(failed ? 1 : 0);
}

// map <-> script
const list = at("../projects/arcade/data/script_inputs.json"); if (existsSync(list)) { const miss = JSON.parse(readFileSync(list)).filter((n) => !W.inputs[n]); check("every input the map sends exists in the script", miss.length === 0, miss); }

check("round time 10, freeze 3, air accelerate 300", W.convars?.mp_roundtime === 10 && W.convars.mp_freezetime === 3 && W.convars.sv_airaccelerate === 300, W.convars);

// armory
const a = T(0, 2256, 1760, -160); join(a); press("armory_2", a); check("armory gives the AK", a.given.join() === "weapon_ak47", a.given);
press("armory_2", a); check("no second AK within 5 s", a.given.length === 1); press("armory_armor", a); check("armor, helmet and grenade", a.armor === 100 && a.helmet && a.given.includes("weapon_hegrenade"), a.given);

// fall damage
const fall = (p, type = 32) => W.cb.OnModifyPlayerDamage[0]({ player: p, damageTypes: type, damage: 50 });
a.o = { x: 1400, y: -1000, z: -600 }; check("no fall damage at the bottom of a climb", fall(a)?.abort === true); check("bullets still hurt there", fall(a, 2) === undefined); a.o = { x: 0, y: 0, z: 0 }; check("normal fall damage elsewhere", fall(a) === undefined);

// jumprope: spin 0.25 * 600 = 150 degrees per second, jump physics from CS (301 up, gravity 800)
let ang = 0, speed = 0; const spin = () => { ang += speed / 64; rope.ang = { pitch: ang, yaw: 0, roll: 0 }; };
const jumper = (p, jumps) => { p.vz ??= 0; const g = -159.97, left = (360 - (((ang % 360) + 360) % 360)) / speed; if (jumps && p.o.z <= g && left < 0.33 && left > 0.28) p.vz = 301; if (p.o.z > g || p.vz > 0) { p.o.z += p.vz / 64; p.vz -= 800 / 64; if (p.o.z <= g) { p.o.z = g; p.vz = 0; } } };
for (const part of [0.25, 0.39, 0.55, 0.72, 0.9]) {
    fire("OnRoundStart"); ang = 40; rope.ang = { pitch: 40, yaw: 0, roll: 0 }; speed = part * 600; const good = T(1, 4504, -300, -159.97), bad = T(2, 4504, -200, -159.97), third = T(3, 4504, -100, -159.97); join(good, bad, third);
    press("jr_speed_" + ([0.1, 0.25, 0.39, 0.55, 0.72, 0.9].indexOf(part) + 1)); check(`rope gets speed ${part}`, rope.last === "SetSpeed");
    const jumping = () => { spin(); jumper(good, true); jumper(third, true); }; run(part === 0.9 ? 0.6 : 360 / speed * 3, () /* at 0.9 the rope comes round faster than a jump lasts (0.67 s against 0.75 s) */ => jumping());
    const lived = good.hp === 100 && third.hp === 100; if (part === 0.9) { run(0.7, jumping); good.hp = third.hp = 100; }
    check(`speed ${part}: standing still dies on the second hit, jumping lives`, bad.hp <= 0 && bad.hits >= 2 && lived, [bad.hp, good.hp, third.hp]);
    third.hp = 0; run(0.1, spin); check(`speed ${part}: last terrorist stops the rope`, rope.last === "StopAtStartPos", rope.last);
}
for (const part of [0.1, 0.9]) { fire("OnRoundStart"); ang = 200; rope.ang = { pitch: 200, yaw: 0, roll: 0 }; speed = part * 600; const one = T(1, 4504, -300, -159.97), two = T(2, 4504, -200, -159.97); join(one, two); press(part === 0.1 ? "jr_speed_1" : "jr_speed_6"); run(270 / speed, spin); check(`speed ${part}: one pass is one hit of 60`, one.hp === 40 && one.hits === 1, [one.hp, one.hits]); }
const outside = T(4, 4300, -300, -160); fire("OnRoundStart"); join(outside); press("jr_speed_6"); speed = 540; run(2, spin); check("rope never hurts outside its area", outside.hp === 100);
const flipped = T(5, 4504, -300, -159.97); join(flipped); ang = 170; fire("OnRoundStart"); press("jr_speed_2"); speed = 150; run(0.5, () => { ang += speed / 64; rope.ang = { pitch: 180 - ang, yaw: 180, roll: 180 }; }); check("flipped angles: rope overhead is safe", flipped.hp === 100, flipped.hp);

// jumprope colors
fire("OnRoundStart"); const f = [0, 1, 2, 3].map((i) => T(i, 4504, [-527, -381, -236, -91][i], -159.97)); join(...f); press("jr_colors"); run(1); check("floors dark for the first second", lit("jr_floor1").length === 0); run(0.2);
const shown = [1, 2, 3, 4].map((i) => lit("jr_floor" + i)[0]), wall = lit("jr_wall")[0]; check("four different floors, wall shows one of them", new Set(shown).size === 4 && shown.includes(wall), [shown, wall]);
run(3.6); check("nobody hurt before 5 s", f.every((p) => p.hp === 100)); run(0.4); check("only the right floor survives", f.every((p, i) => p.hp === (shown[i] === wall ? 100 : 40)), f.map((p) => p.hp));

fire("OnRoundStart"); const z = T(0, 1424, 1632, -512); z.hp = 1e9; join(z); press("colors_start"); run(75); check("level rises by itself", lit("colors_easy")[0] === 0, [lit("colors_easy"), lit("colors_medium"), lit("colors_hard")]); run(120); press("colors_end"); check("end clears the walls", ["middle", "left", "right"].every((s) => !lit("colors_commands_" + s).some(Boolean))); const hp = z.hp; run(20); check("no damage after the end", z.hp === hp);
fire("OnRoundStart"); press("colors_damage_more"); press("colors_damage_more"); press("colors_damage_more"); check("damage sign stops at 100", lit("colors_damage_sign").join() === "8", lit("colors_damage_sign"));

// a round restart in the middle of an order leaves nothing behind
let left = 0; for (let i = 0; i < 80; i++) { fire("OnRoundStart"); press("colors_start"); run(5.6); fire("OnRoundStart"); left += W.ents.filter((e) => /^colors_(line|circle|ladder)/.test(e.k.name) && e.last === "Enable").length + ["middle", "left", "right"].filter((q) => lit("colors_commands_" + q).some(Boolean)).length; } check("restart in the middle of an order cleans up", left === 0, left);
// button test in the console
const u = T(0, 0, 0, 0); join(u); u.just = 128; u.GetEyePosition = () => ({ x: 0, y: 0, z: 64 }); W.trace = { fraction: 0.4, didHit: true, hitEntity: brush.jr_wall__f0 }; run(1 / 64); u.just = 0;
check("test mode is off: E presses are not written to the console", !W.log.some((l) => /E pressed, looking at func_brush "jr_wall__f0", 40 units/.test(l)), W.log.slice(-3));
// see-through players
const g = T(0, 4504, -300, -160); fire("OnRoundStart"); join(g); run(0.1); check("no gun in the rope area = see-through", g.color?.a === 25); g.w[0] = {}; run(0.1); check("with a gun visible", g.color.a === 255); g.w = {}; run(0.1); g.o.x = 4000; run(0.1); check("visible again outside", g.color.a === 255);
for (const e of ["OnActivate", "OnRoundStart", "OnPlayerJump"]) { W.wakes = 0; fire(e); check(e + " restarts the main loop", W.wakes > 0); }
const errors = W.log.filter((l) => /problem/.test(l)); check("no script errors", errors.length === 0, errors); console.log(failed ? `${failed} FAILED` : "all passed"); process.exitCode = failed ? 1 : 0;

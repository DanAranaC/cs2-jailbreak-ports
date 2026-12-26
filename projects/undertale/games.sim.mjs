// Plays the games of the whole map with undertale.js.   node games.sim.mjs [part of 4]     bash all_sims.sh runs all parts side by side
import { world, ok, E, DATA } from "./sim_world.mjs";
const part = process.argv[2], tests = [];
const test = (name, run) => tests.push([name, run]);
const mid = b => [0, 1, 2].map(i => (b[i] + b[i + 3]) / 2);
const into = (w, p, t, up = 0) => { const e = typeof t === "string" ? w.ent(t) : t, b = w.script.boxOf(e), c = mid(b); w.put(p, c[0], c[1], Math.min(c[2], b[2] + 8) + up); };
const near = (p, o, r = 6) => Math.hypot(p.p.x - o[0], p.p.y - o[1], p.p.z - o[2]) < r;
const all = (w, re, c) => w.script.ENTS.filter(e => e && re.test(e.name) && (!c || e.c === c));
const shown = (w, e, f) => w.state.get(f === undefined ? "e" + e.id : `e${e.id}_f${f}`);
const clean = (w, what) => ok(`${what}: no script errors, nothing left out ${w.errors[0]?.slice(0, 200) ?? ""} ${[...w.script.strange]}`, !w.errors.length && !w.script.strange.size);

test("quiet round", () => {
    const w = world([2, 3]), [t, ct] = w.players; w.tick(8); ok("nobody gets hurt or moved in the cells", !t.hits && !ct.hits && t.hp === 100);
    ok("cells are closed at the start", all(w, /^celldoor$/).every(e => e.exists)); const b = w.ent("celldoors"); ok(`cell button is ${b.locked ? "locked" : "free"} after 8 s`, true);
    w.tick(60); console.log("   cell button after 68 s", b.locked ? "locked" : "free", "doors", all(w, /^celldoor$/).filter(e => e.exists).length); clean(w, "quiet round");
});
test("cells open by themselves", () => {
    const w = world([2, 3]), [, ct] = w.players, closed = () => all(w, /^celldoor$/).every(e => e.exists); w.tick(55); ok("closed after 55 s, with a warning", closed() && w.said.some(q => /10 seconds/.test(q))); w.tick(10); ok("open after 63 s", all(w, /^celldoor$/).every(e => !e.exists)); w.tick(8); ok("the same things happen as with the button", all(w, /^celllasers_laser/).every(e => !e.on));
    const n = w.said.length; w.round(); w.tick(40); w.press(ct, "celldoors"); w.tick(1); ok("opened by a guard", !closed()); w.tick(40); ok("then no message and no second opening", !w.said.slice(n).some(q => /by themselves|One minute/.test(q))); clean(w, "cells open by themselves");
});
test("cord, sounds of the buttons", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); const cord = w.ent("armory_vent_climb"), z = () => w.moves.get("e" + cord.id) ?? 30; w.moves = new Map(); const heard = () => { const l = w.inputs.filter(i => /^fx_/.test(i[1]) && i[2] === "StartSound").map(i => i[1].slice(3, -1)); w.inputs.length = 0; return l; }; heard();
    w.press(ct, cord); w.tick(.6); const half = z(); w.tick(1); ok(`the cord goes up (${half.toFixed(1)}, ${z()})`, half > 31 && half < 35 && z() === 36); ok("with its own sound", heard().includes("cord")); w.tick(5); ok("stays up", z() === 36); w.tick(8); ok("and comes down again", z() === 30);
    w.press(ct, cord); w.tick(2); w.round(); w.tick(.5); ok("new round: down", z() === 30); w.tick(4); heard();
    w.press(ct, "piano_button5"); w.tick(.1); ok("piano: only its own note", !heard().length); w.press(ct, "spleef_start"); w.tick(.1); ok("start button", heard()[0] === "start"); w.tick(1); w.press(ct, "spleef_start"); w.tick(.1); ok("locked button: refused", heard()[0] === "refuse"); w.tick(4); w.press(ct, "spleef_stop"); w.tick(.1); ok("stop button", heard()[0] === "off"); w.press(ct, "gun_button_1"); w.tick(.1); ok("gun", heard()[0] === "gun"); clean(w, "sounds");
});
test("dropper: no legs, no knife", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); t.pawn.GiveNamedItem("weapon_knife"); const knives = () => t.items.filter(i => i === "weapon_knife").length, has = knives(); w.put(t, -3716, 2990, 240); w.tick(.1); ok("on the platform: legs and knife", (t.color?.a ?? 255) === 255 && has > 0);
    w.put(t, -3520, 2600, -100); w.tick(.05); ok(`falling: no legs, no knife (${t.color?.a}, ${t.items})`, t.color?.a === 254 && !knives()); into(w, t, "strafe_jump_win_teleport"); w.tick(.3); ok(`out: legs and one knife (${t.color?.a}, ${t.items})`, t.color?.a === 255 && knives() === 1); clean(w, "dropper");
});
test("nine colors: damage and stop", () => {
    const run = (damage, stop, n) => { const w = world([3, ...Array(n).fill(2)]), [ct, ...ts] = w.players; w.tick(4); ts.forEach((p, i) => w.put(p, -800 + i * 60, 2300, 4)); w.press(ct, "colors_damage_" + damage); for (let i = 0; i < stop; i++) { w.press(ct, "colors_stop_more"); w.tick(.4); } const lit = [...new Set(w.inputs.filter(i => /^colors_on_/.test(i[1])).map(i => i[1]))].filter(n => w.inputs.filter(i => i[1] === n).at(-1)[2] === "Enable").sort().join(); ok(`yellow on the wall: ${lit}`, lit === `colors_on_dmg_${damage},colors_on_stop_${stop}`); w.press(ct, "ninecolorson"); w.tick(.1); return { w, ct, ts, hurtBox: w.ent("hurt_back"), on: () => w.ent("ninecolorson").locked }; };
    const quiet = w => ["z_time", "z_time2", "z_time3", "z_difficulty_timer", "z_difficulty_timer2"].forEach(z => w.script.named(z).forEach(e => { e.on = false; }));
    for (const [d, left] of [["0", 100], ["25", 75], ["50", 50], ["ik", 0]]) { const { w, ts: [a], hurtBox } = run(d, 0, 1); quiet(w); a.hp = 100; w.put(a, -700, 2300, 4); hurtBox.on = true; w.tick(.5); hurtBox.on = false; w.tick(.1); ok(`damage ${d}: ${a.hp} health left`, d === "ik" ? a.hp <= 0 : a.hp === left); if (d === "25") { w.tick(1); hurtBox.on = true; w.tick(.5); hurtBox.on = false; ok("the next order hurts again", a.hp === 50); w.round(); w.tick(1); ok("new round: death again", w.script.COLORS.damage === 999); } clean(w, "damage " + d); }
    { const { w, ts, hurtBox, on } = run("ik", 3, 5); quiet(w); const kill = p => { p.hp = 0; w.tick(.1); }; w.put(ts[4], 0, 0, 2000); w.tick(.1); ok("one leaves: goes on", on() && w.script.COLORS.on); kill(ts[0]); ok("four alive: goes on", w.script.COLORS.on); kill(ts[1]); ok("three alive: stops, with a message", !w.script.COLORS.on && w.said.some(q => /only 3 left/.test(q)));
        hurtBox.on = true; w.put(ts[2], -700, 2300, 4); w.tick(.4); ok("nobody is hurt after the stop", ts[2].hp === 100); hurtBox.on = false; w.tick(4); ok("the start button is free again", !on()); clean(w, "stop with 3"); }
    { const { w, ts } = run("ik", 3, 2); quiet(w); w.tick(2); ok("fewer players than the number: it still starts", w.script.COLORS.on); clean(w, "few players"); }
});
test("spleef: no legs, no knife", () => {
    const w = world([3, 2, 2]), [ct, a, b] = w.players, legs = p => p.color?.a; w.tick(4); for (const p of [a, b]) { p.pawn.GiveNamedItem("weapon_knife"); into(w, p, w.script.ENTS[198]); w.tick(.1); } w.put(a, 800, 5400, 237); w.put(b, 1000, 5400, 237); w.tick(.5); ok("before the start: legs and knife", legs(a) !== 254 && a.items.includes("weapon_knife"));
    w.press(ct, "spleef_start"); w.tick(2); ok(`game: no legs, a gun, no knife (${a.items})`, legs(a) === 254 && legs(b) === 254 && !a.items.includes("weapon_knife") && a.items.length > 0); w.put(a, 1440, 4400, 240); w.tick(.3); ok(`out: legs and knife are back (${a.items})`, legs(a) === 255 && a.items.includes("weapon_knife")); w.tick(1.5); ok("the last one wins: legs and knife too", legs(b) === 255 && b.items.includes("weapon_knife"));
    w.press(ct, "spleef_stop"); w.tick(1); ok("stop: legs and one knife", legs(b) === 255 && b.items.filter(i => i === "weapon_knife").length === 1); clean(w, "spleef legs");
});
test("laser body", () => {
    const w = world([2]), [t] = w.players; w.tick(4); const hit = (x, y, z = 1, duck = false) => { t.duck = duck; w.put(t, x, y, z); w.tick(.1); return Math.hypot(t.p.x - x, t.p.y - y) > 1; };
    ok("standing in a line hits", hit(-2172, 298)); ok("13 away hits, 15 away is free", hit(-2172 - 13, 298) && !hit(-2200, 298)); ok("a corner 15 x 15 away is free", !hit(-2187, 313)); for (const x of [-2160, -2136, -2112, -2088]) ok(`nobody fits between two lines, x ${x}`, hit(x, 298)); clean(w, "laser body");
});
test("cells", () => {
    const w = world([2, 3]), [t, ct] = w.players; w.tick(1); let at; for (let s = 0; s < 40 && !at; s += .5) { w.tick(.5); if (!w.ent("celldoors").locked) at = s; } ok(`cell button opens by itself (${at} s)`, at !== undefined);
    w.press(ct, "celldoors"); w.tick(1); ok("button breaks all cell doors", all(w, /^celldoor$/).length > 0 && all(w, /^celldoor$/).every(e => !e.exists)); w.tick(8); ok("lasers of the vents are off", all(w, /^celllasers_laser/).every(e => !e.on));
    w.round(); w.tick(2); ok("doors are back in the next round", all(w, /^celldoor$/).every(e => e.exists)); clean(w, "cells");
});
test("simon", () => {
    const w = world([3, 2, 2]), [ct, a, b] = w.players; w.tick(4); w.press(ct, "simon_start_button"); let shownAt = [], free; const seq = []; const t0 = w.now;
    const read = () => all(w, /^simon_red_button_1$/)[0].locked; for (let i = 0; i < 64 * 40 && free === undefined; i++) { w.tick(); if (!read()) free = w.now - t0; }
    ok(`answer buttons open by themselves (${free?.toFixed(2)} s after start)`, free !== undefined); const count = w.heard.filter(h => h[0] > t0 + .2).length; console.log("   sounds", count, "round", w.ent("simon_player_round_1").max); clean(w, "simon");
});
test("simon with answers", () => {
    const C = [0, "green", "red", "blue", "yellow"];
    for (const quick of [false, true]) {
        const w = world([3, 2, 2, 2]), [ct, a, b, c] = w.players; w.tick(4); const sit = (p, i) => into(w, p, w.script.TRIGGERS.find(e => e.name === "simon_teleport_" + i)); w.press(ct, "simon_start_button"); w.put(ct, 0, 0, 3000); [a, b, c].forEach((p, i) => { sit(p, i + 1); p.tp = 0; });
        const say = [], order = n => w.ent(`simon_round_value_${n}_1`).value, answer = (p, s, col) => { const q = w.ent(`simon_${C[col]}_button_${s}`); for (let i = 0; i < 20 && w.now < q.ready; i++) w.tick(); const l = q.locked; w.press(p, q); sit(p, s); if (l && s !== 2) say.push(`locked ${C[col]} ${s}`); }; let rounds = 0;
        for (let round = 1; round <= 5; round++) {
            let n = 0; while (w.ent("simon_red_button_1").locked && n++ < 64 * 14) w.tick(); if (n > 64 * 13) { say.push("no buttons in round " + round); break; } if (!quick) w.tick(1); rounds++; const seen = w.ent("simon_player_round_1").max; if (seen !== round) say.push(`round ${round} has ${seen} colors`);
            for (let k = 1; k <= round; k++) { answer(a, 1, order(k)); if (!b.tp) answer(b, 2, round === 3 && k === 2 ? order(k) % 4 + 1 : order(k)); if (!(round === 4)) if (!c.tp) answer(c, 3, order(k)); w.tick(.1); }
            if (round === 3) { w.tick(.6); ok(`${quick ? "quick" : "slow"}: a wrong color sends away, only that player (${a.tp} ${b.tp} ${c.tp})`, !a.tp && b.tp && !c.tp); } let m = 0; while (!w.ent("simon_red_button_1").locked && m++ < 64 * 20) w.tick(); if (round === 4) { w.tick(.7); ok(`${quick ? "quick" : "slow"}: no answer in time sends away`, !!c.tp && !a.tp); }
        }
        ok(`${quick ? "quick" : "slow"}: the player with good answers stays for ${rounds} rounds ${say.slice(0, 4)}`, rounds === 5 && !a.tp && !say.length); clean(w, "simon answers");
    }
});
test("nine colors", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); w.put(t, -640, 2300, 4); w.press(ct, "ninecolorson"); w.put(ct, 0, 0, 2000); const n = w.inputs.length; w.tick(25); const pics = new Set(w.inputs.slice(n).filter(i => i[2] === "Enable").map(i => w.script.ENTS[Number(i[1].match(/\d+/)[0])]?.name).filter(q => /^togglesay/.test(q))); ok(`game runs: ${pics.size} different pictures`, pics.size > 3); console.log("   player on the field: hp", t.hp, "teleports", t.tp ?? 0);
    ok("wrong places kill", t.hp <= 0 || t.tp > 0); w.press(ct, "ninecolorsoff"); w.tick(6); ok("stop frees the start button", !w.ent("ninecolorson").locked); const m = w.inputs.length; w.tick(10); ok("nothing changes after stop", w.inputs.slice(m).every(i => /sans/.test(w.script.ENTS[Number(i[1].match(/\d+/)[0])]?.name))); clean(w, "nine colors");
});
test("dodge", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); w.press(ct, "dodge_start"); w.tick(.2); w.put(t, 160, 3384, w.plat.z + 9); t.ride = true; let end; for (let s = 0; s < 80; s += .25) { t.hp = 100; w.tick(.25); if (w.plat.x > 4351) { end = s; break; } } ok(`lift reaches the end (${end} s, hp ${t.hp})`, end !== undefined);
    t.ride = false; w.tick(9); const kill = "e" + w.script.ENTS.find(e => e?.name === "by_piston1_1").id; w.put(t, 3504, 3560, -343); ok("the lasers in the tunnel hurt", t.hits > 0); t.hp = 100; let slams = 0, died; for (let i = 0; i < 64 * 14; i++) { const was = w.movers[kill].to; w.tick(); if (w.movers[kill].to < was) slams++; if (t.hp <= 0 && !died) died = w.movers[kill].at; } ok(`the first piston comes down (${slams}x) and kills on the way (at ${died?.toFixed(2)})`, slams > 0 && died !== undefined); ok("smash sound", w.heard.some(h => h[1].startsWith("fx_smash")));
    w.press(ct, "dodge_stop"); w.tick(2); ok("stop brings the lift back", Math.abs(w.plat.x - 160) < 1 && w.plat.v === 0); clean(w, "dodge");
});
test("surf", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); for (const [mode, vis] of [["surf_easy", "surf_easyramp"], ["surf_hard", "surf_hardramp"], ["surf_supereasy", "surf_supereasyramp"]]) { w.press(ct, mode); w.tick(1); ok(`${mode}: ramps ${["surf_supereasyramp", "surf_easyramp", "surf_hardramp"].filter(n => w.on(n)).join("+")}`, w.on(vis)); }
    w.press(ct, "surf_gate_button"); w.tick(.5); console.log("   gate", w.on("surf_gate")); const win = all(w, /^surf.*win/, "trigger_teleport")[0] ?? w.script.TRIGGERS.find(e => [...e.outs.values()].flat().some(o => o.target === "surf_winners")); into(w, t, win); w.tick(.1); ok("finish teleports the winner", (t.tp ?? 0) > 0); clean(w, "surf");
});
test("strafe", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); w.script.named("celldoors_disablegames").forEach(e => w.cb.OnPlayerChat({ player: ct.ctl, text: "x" })); w.press(ct, "strafe_hard"); w.tick(.5); console.log("   before the cells open, hard:", w.on("strafe_hardbrushes"));
    w.tick(30); w.press(ct, "celldoors"); w.tick(2); w.press(ct, "strafe_hard"); w.tick(.5); ok("hard course appears", w.on("strafe_hardbrushes") && !w.on("strafe_easybrushes")); w.press(ct, "strafe_easy"); w.tick(.5); ok("easy course appears", w.on("strafe_easybrushes") && !w.on("strafe_hardbrushes"));
    const spots = []; for (let i = 0; i < 3; i++) { t.tp = 0; into(w, t, "strafe_jump_win_teleport"); w.tick(.1); spots.push(`${t.p.x.toFixed()} ${t.p.y.toFixed()}`); } ok(`three winners get three places (${spots.join(" | ")})`, new Set(spots).size === 3);
    w.press(ct, "strafe_damage_10"); w.tick(.2); const h = all(w, /^strafe.*damage/, "trigger_hurt")[0]; if (h) { t.hp = 100; into(w, t, h); w.tick(.1); console.log("   lava damage per hit", 100 - t.hp); } clean(w, "strafe");
});
test("decathlon", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); const gate = w.on("decathlon_gate"); w.press(ct, "decathlon_start"); w.tick(.2); ok("start opens the gate", gate && !w.on("decathlon_gate")); const lava = all(w, /^decathlon_damage$/, "trigger_hurt")[0];
    const per = b => { w.press(ct, b); w.tick(.2); t.hp = 100; into(w, t, lava); w.tick(1 / 64); w.tick(.03); const d = 100 - t.hp; w.put(t, 0, 0, 3000); w.tick(1); return d; }; const [z, f, x] = ["decathlon_damage_0", "decathlon_damage_5", "decathlon_damage_10"].map(per); ok(`lava takes ${z}, ${f}, ${x} health per hit`, z === 0 && f === 5 && x === 10);
    t.hp = 100; into(w, t, "decathlon_winner_tp"); w.tick(.1); ok("finish teleports", t.tp > 0); w.press(ct, "decathlon_stop"); w.tick(.5); ok("stop closes the gate", w.on("decathlon_gate")); clean(w, "decathlon");
});
test("spleef", () => {
    const w = world([3, 2, 2]), [ct, a, b] = w.players; w.tick(4); const floor = all(w, /^spleef-floor/).filter(e => e.exists); ok(`floor has ${floor.length} plates`, floor.length > 10); const zone = w.ent("spleef_weapon_trigger"), sb = w.script.boxOf(zone), spots = [[.3, .5], [.7, .5]].map(([x, y]) => [sb[0] + (sb[3] - sb[0]) * x, sb[1] + (sb[4] - sb[1]) * y, sb[2] + 10]);
    for (const p of [a, b]) { into(w, p, w.script.ENTS[198]); w.tick(.1); } w.put(a, ...spots[0]); w.put(b, ...spots[1]); w.tick(.2); w.press(ct, "spleef_start"); w.tick(.4); ok(`players get a gun (${a.items})`, a.items.length >= 1 && b.items.length >= 1 && w.script.people.get(1).name === "hasgun");
    const plate = floor[0], c = mid(plate.d.b[0]); const g = a.last; w.put(a, c[0] + 60, c[1], plate.d.b[0][5] + 40); const shots = []; for (let i = 0; i < 12 && plate.exists; i++) { w.shoot(a, c[0], c[1], plate.d.b[0][5], g); w.tick(.25); shots.push(1); } ok(`a plate breaks after ${shots.length} hits`, !plate.exists); ok("it breaks with a sound", w.heard.some(h => /fx_(glass|breaks)/.test(h[1])));
    w.tick(1.5); w.press(ct, "spleef_stop"); w.tick(2.5); ok("stop puts the floor back", all(w, /^spleef-floor/).filter(e => e.exists).length === floor.length); console.log("   after stop", a.items.join(), "|", w.script.people.get(1).name); clean(w, "spleef");
});
test("spleef gun choice", () => {
    const w = world([3, 2]), [ct] = w.players; w.tick(4); const shown = () => [23, 24, 25, 175, 186, 187].filter(i => w.script.ENTS[i].on).join(), seen = [shown()]; w.put(ct, 1440, 4427, 236);
    for (let i = 0; i < 3; i++) { w.look(ct, 1503, 4439, 300); w.press(ct, "spleef_weapon"); w.tick(1); seen.push(shown()); } ok(`the button changes the shown gun (${seen.join(" | ")})`, seen[0] === "23,187" && seen[1] === "24,186" && seen[2] === "25,175" && seen[3] === seen[0]);
});
test("jump rope", () => {
    const w = world([3, 2, 2]), [ct, t] = w.players; w.tick(4); const h = w.script.ENTS[DATA.ropehurt], b = h.d.b[0], root = w.script.ENTS[DATA.rope]; w.press(ct, "jr_difficulty3"); w.tick(.1); ok("rope turns", w.rope.v > 0); w.put(ct, 0, 0, 3000); const floor = w.trace({ start: { x: root.o[0], y: root.o[1], z: root.o[2] }, end: { x: root.o[0], y: root.o[1], z: root.o[2] - 400 } }).end.z; w.put(t, root.o[0], root.o[1], floor); const L = Math.hypot(mid(b)[0] - root.o[0], mid(b)[2] - root.o[2]); console.log("   rope center", root.o, "radius", L.toFixed(), "floor", floor.toFixed());
    w.tick(4); ok(`standing still kills or hurts (hp ${t.hp}, hits ${t.hits})`, t.hits > 0); t.hp = 100; t.hits = 0; w.tick(4, () => { const a = ((w.rope.a % 360) + 360) % 360; t.p.z = floor + (t.jump = Math.min(Math.abs(((a - w.low + 540) % 360) - 180), 180) < 40 ? 55 : 0); }); 
    w.press(ct, "jr_stop"); w.tick(.5); ok("stop puts the rope back", w.rope.v === 0 && w.rope.a === 0); t.hp = 100; t.hits = 0; w.tick(2); ok("a stopped rope does not hurt", !t.hits); w.press(ct, "jr_togglecolors"); w.tick(16); console.log("   color game: wall", w.on("jr_wall"), "hits", t.hits ?? 0); clean(w, "jump rope");
});
test("volleyball", () => {
    const w = world([3, 2, 2]), [ct, a, b] = w.players; w.tick(4); into(w, a, "volleyball_detectplayers_square1"); into(w, b, "volleyball_detectplayers_square3"); w.tick(.5); console.log("   counter", w.ent("volleyball_detectplayers_counter").value, "start", w.ent("volleyball_start_relay").on); w.press(ct, "volleyball_start"); w.tick(1); const ball = w.ent("volleyball_ball"); ok("ball appears", ball.exists && !!ball.box); w.press(ct, "volleyball_stop"); w.tick(.5); ok("stop takes the ball away", !ball.exists); clean(w, "volleyball");
});
test("four square", () => {
    const w = world([3, 2, 2, 2, 2]), ct = w.players[0]; w.tick(4); w.press(ct, "4square_start"); w.tick(3); console.log("   4square entities on:", all(w, /4square/).filter(e => e.on && e.exists).map(e => e.name).filter((v, i, l) => l.indexOf(v) === i).join(" ").slice(0, 500)); w.tick(10); clean(w, "four square");
});
test("climb", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); for (const n of ["climb_teleport", "climb_teleport_hard", "climb_teleport_supereasy"]) { t.tp = 0; const s = []; for (let i = 0; i < 2; i++) { into(w, t, n); w.tick(.1); s.push(`${t.p.x.toFixed()} ${t.p.y.toFixed()}`); } ok(`${n}: winners get different places (${s.join(" | ")})`, s[0] !== s[1]); }
    const heal = w.ent("easy_climb_heal"); w.press(ct, "climbheal"); w.tick(.3); const was = heal.on; w.tick(3.5); w.press(ct, "climbheal"); w.tick(.3); ok(`heal button switches the healing (${was} -> ${heal.on})`, was !== heal.on); if (!heal.on) { w.tick(3.5); w.press(ct, "climbheal"); w.tick(.3); } t.hp = 20; into(w, t, heal); w.tick(2); ok(`healing place heals (${t.hp})`, t.hp > 20 && t.hp <= 100); w.press(ct, "climbreset"); w.tick(1); clean(w, "climb");
});
test("backwards", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); for (let i = 1; i <= 4; i++) { w.press(ct, `backwards_course${i}_button`); w.tick(1); ok(`course ${i} is the only one`, [1, 2, 3, 4].every(k => w.on("backwards_course" + k) === (k === i || false))); }
    const area = w.script.TRIGGERS.find(e => [...e.outs.values()].flat().some(o => /inbackwardsjumparea/.test(o.param))); w.press(ct, "backwards_course1_button"); w.tick(1); t.tp = 0; w.put(t, -3073, 4500, 2); t.a = { pitch: 0, yaw: -90, roll: 0 }; w.tick(.5); const back = w.script.people.get(1).name, tp = t.tp ?? 0; t.a = { pitch: 0, yaw: 90, roll: 0 }; w.tick(1); ok(`looking forward sends back (looking back "${back}", then moved ${(t.tp ?? 0) - tp}x, hp ${t.hp})`, (t.tp ?? 0) > tp || t.hp <= 0); ok("walking backwards is fine", tp === 0); clean(w, "backwards");
});
const ink = w => (w.dots ?? []).filter(d => d.IsValid() && d.kind < 9), hold = (w, p, on) => (on ? p.held.add("use") : p.held.delete("use"));
const drawPath = (w, p, pts) => { w.look(p, pts[0][0], 4090, pts[0][1]); w.tick(.1); hold(w, p, true); for (const [x, z] of pts) { w.look(p, x, 4090, z); w.tick(.05); } hold(w, p, false); w.tick(.1); };
const covered = (w, [x, z], STEPS) => ink(w).some(d => { const o = d.GetAbsOrigin(), a = d.GetAbsAngles().roll * Math.PI / 180, L = STEPS[d.kind] * (d.scale ?? 1), u = [-Math.cos(a), Math.sin(a)], v = [x - o.x, z - o.z], t = Math.max(0, Math.min(L, v[0] * u[0] + v[1] * u[1])); return Math.hypot(v[0] - u[0] * t, v[1] - u[1] * t) <= (d.scale ?? 1) + .15; });
test("paint", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4);
    for (const [side, n, X] of [["draw_start_left", 0, 1064], ["draw_start_right", 1, 704]]) {
        w.dots = []; const c = w.script.canvas[n]; w.press(t, side); w.tick(.5); ok(`${side}: painter chosen, paper is there`, c.artist?.slot === 1 && w.dots.some(d => d.kind === 9)); w.put(t, X, 4250, 236);
        w.look(t, X, 4090, 400); w.tick(.5); ok("looking alone does not draw", !ink(w).length);
        const straight = Array.from({ length: 40 }, (_, i) => [X - 90 + i * 4.5, 300 + i * 3]); drawPath(w, t, straight); ok(`straight line without gaps, ${ink(w).length} pieces`, straight.every(q => covered(w, q, DATA.steps)) && ink(w).length <= 4);
        const circle = Array.from({ length: 90 }, (_, i) => [X + 60 * Math.cos(i / 14), 376 + 60 * Math.sin(i / 14)]); drawPath(w, t, circle); ok(`circle without gaps, ${ink(w).length} pieces`, circle.every(q => covered(w, q, DATA.steps)) && ink(w).length < 130);
        ok("no picture outside the paper", ink(w).every(d => { const o = d.GetAbsOrigin(); return o.x >= c.x[0] && o.x <= c.x[1] && o.z >= 248 && o.z <= 504; }));
        t.keys.add("reload"); w.tick(.2); ok("R opens the menu with a cursor", w.hud.mouse[1] === true && w.hud.cls["1 menu Off"] === false); w.click(t, "undo"); ok(`undo takes the circle away, ${ink(w).length} left`, ink(w).length <= 4 && ink(w).length > 0 && ink(w).length === c.pieces);
        w.click(t, "col16"); w.click(t, "col3"); w.tick(.2); ok("a color closes the menu", c.color === 16 && !w.hud.mouse[1]); drawPath(w, t, [[X, 300], [X + 20, 300]]); ok("new color is used", ink(w).at(-1).skin === 16);
        t.keys.add("reload"); w.tick(.2); w.click(t, "eraser"); drawPath(w, t, [[X, 300], [X + 20, 300]]); ok("eraser paints like the paper", ink(w).at(-1).skin === c.paper && ink(w).at(-1).scale === 5); w.press(ct, `draw_color_red_${n + 1}`); w.tick(.5); ok(`wall button red works (${c.color})`, c.color === 0 && !c.rubber);
        t.keys.add("reload"); w.tick(.2); w.click(t, "fill"); ok("fill colors the paper, then the brush is a color you can see", c.paper === 0 && w.dots.find(d => d.kind === 9).skin === 0 && !c.rubber && c.color !== c.paper); ok("lines are in front of the paper, the paper in front of the canvas copy (4090.2)", w.dots.find(d => d.kind === 9).GetAbsOrigin().y > 4090.4 && ink(w).every(d => d.GetAbsOrigin().y > 4090.65)); t.keys.add("reload"); w.tick(.2); w.click(t, "clear"); ok("clear", !ink(w).length && !c.pieces); w.click(t, "close");
        w.press(ct, side); w.tick(.5); ok("nobody can take the place of a painter", c.artist?.slot === 1); w.put(t, X, 4600, 236); w.tick(.3); ok("walking away stops", !c.artist);
    }
    w.press(t, "draw_start_left"); w.tick(.5); w.put(t, 1064, 4250, 236); const c = w.script.canvas[0]; for (let i = 0; i < 2600 && c.pieces < 1500; i++) { w.look(t, 1064 + 100 * Math.sin(i * 1.7), 4090, 376 + 100 * Math.cos(i * 2.9)); t.held.add("use"); w.tick(.05); } ok(`a full paper stops at ${c.pieces}`, c.pieces <= 1502 && ink(w).length === c.pieces); w.round(); w.tick(.5); ok("new round: empty paper", !ink(w).length && !c.artist); clean(w, "paint");
});
test("paint camera, inspect, R", () => {
    const w = world([3, 2, 2]), [, t, o] = w.players, c = w.script.canvas[0], me = () => w.script.people.get(1); w.tick(4);
    const aim = (x, z) => { const e = me().cam ? { x: me().cam.at[0], y: me().cam.at[1], z: me().cam.at[2] } : t.pawn.GetEyePosition(), dx = x - e.x, dy = 4090 - e.y, dz = z - e.z; t.a = { pitch: -Math.atan2(dz, Math.hypot(dx, dy)) * 180 / Math.PI, yaw: Math.atan2(dy, dx) * 180 / Math.PI, roll: 0 }; };
    const click = (s = .1) => { t.keys.add("use"); t.held.add("use"); w.tick(s); t.held.delete("use"); w.tick(.1); }, cam = () => t.camera?.mode ?? 0;
    w.press(t, "draw_start_left"); w.tick(.5); ok("the first E only takes the paper", c.artist === me() && !me().cam && !cam()); w.put(t, 1064, 4180, 236); w.tick(.1); aim(1064, 376);
    click(); ok(`a short click on E: camera in the middle, view by the player (${JSON.stringify(t.camera?.position)})`, cam() === 2 && t.camera.position.x === 1064 && Math.abs(t.camera.position.z - 376) < 1 && t.camera.angles.yaw === 270 && !ink(w).length && !c.pieces);
    ok("the player stands still behind the camera, inside the room", t.p.y > t.camera.position.y + 20 && t.p.y < 4420 && t.move !== undefined); const at = t.p, free = [-15, 15].every(a => !w.trace({ start: { x: at.x + a, y: at.y - 15, z: at.z + 1 }, end: { x: at.x + a, y: at.y + 15, z: at.z + 71 } }, true).didHit); ok("not in a wall", free);
    aim(1000, 300); w.tick(.05); t.held.add("use"); t.keys.add("use"); for (let i = 0; i <= 20; i++) { aim(1000 + 5 * i, 300 + 4 * i); w.tick(.05); } t.held.delete("use"); w.tick(.1);
    ok("holding E draws where the middle of the screen is", me().cam && c.strokes.length === 1 && Math.abs(c.strokes[0][0].a[0] - 1000) < 3 && Math.abs(c.strokes[0].at(-1).b[0] - 1100) < 6 && Math.abs(c.strokes[0].at(-1).b[1] - 380) < 6);
    t.held.add("attack"); aim(1150, 450); w.tick(.05); t.held.delete("attack"); w.tick(.1); ok("left click makes a dot", c.strokes.length === 2);
    t.keys.add("use"); t.held.add("use"); for (let i = 0; i < 4; i++) { aim(960 + 15 * i, 480); w.tick(.04); } t.held.delete("use"); w.tick(.1); ok("a quick line stays and is not a camera click", c.strokes.length === 3 && !!me().cam);
    t.keys.add("look"); w.tick(.3); ok(`inspect: eraser (${w.hud.text["1 helptext"]})`, c.rubber && /brush/.test(w.hud.text["1 helptext"])); t.keys.add("look"); w.tick(.1); ok("inspect again: brush", !c.rubber);
    aim(1244, 320); click(); ok(`E on a wall color works from the camera (${c.color}) and does not end it`, c.color === 0 && !!me().cam);
    t.keys.add("reload"); w.tick(.2); ok("R opens", me().menu === "menu" && w.hud.mouse[1]); t.keys.add("reload"); w.tick(.2); ok("R closes", !me().menu && !w.hud.mouse[1] && !!me().cam);
    aim(1064, 376); click(); ok("click again: normal view, can walk", !me().cam && cam() === 0 && t.move !== 0 && c.strokes.length === 3); w.put(t, 1064, 4180, 236); w.tick(.1); aim(1064, 376); click(.6); ok("a long press is no camera click", !me().cam);
    w.put(o, 1064, 4345, 236); w.tick(.1); click(); ok("somebody stands there: another free place", !!me().cam && Math.abs(t.p.x - 1064) + Math.abs(t.p.y - 4345) > 32); w.put(t, 0, 0, 0); w.tick(.2); ok("away from the paper: camera off", !me().cam && cam() === 0);
    w.press(t, "draw_start_left"); w.tick(.5); w.put(t, 1064, 4180, 236); w.tick(.1); aim(1064, 376); click(); ok("on again", !!me().cam); w.round(); w.tick(.5); ok("new round: camera off", !me().cam && cam() === 0);
    const again = () => { w.press(t, "draw_start_left"); w.tick(.5); w.put(t, 1064, 4180, 236); w.tick(.1); aim(1064, 376); click(); return !!me().cam && cam() === 2; }, walks = () => cam() === 0 && t.pawn.GetMoveType() === 2;
    ok("on for the restart", again()); w.script.people.clear(); w.cb.OnScriptReload.after(); w.tick(.5); ok("script restarted during the camera: free again", walks());
    ok("on for the death", again()); t.hp = 0; w.cb.OnPlayerKill?.({ player: t.pawn }); t.camera.mode = 2; w.tick(.3); t.hp = 100; w.put(t, -2057, 563, 3); w.cb.OnPlayerReset({ player: t.pawn }); w.tick(.5); ok("died during the camera, new life: free again", walks());
    ok("on for noclip", again()); const nc = t.pawn.IsNoclipping; t.pawn.IsNoclipping = () => true; w.tick(.3); t.pawn.IsNoclipping = nc; w.tick(.3); ok("noclip during the camera: free again", walks()); clean(w, "paint camera");
});
test("draw and guess", () => {
    const w = world([3, 2, 2, 2]), [ct, a, b, far] = w.players, q = w.script.quiz; w.tick(4); const room = [ct, a, b]; room.forEach((p, i) => w.put(p, 900 + 60 * i, 4250, 236)); w.tick(.3); const plain = s => s.normalize("NFD").replace(/[̀-ͯ]/g, "");
    ok(`${w.script.WORDS.length} words, all in two languages`, w.script.WORDS.length > 150 && w.script.WORDS.every(x => x.length === 2 && x[0] && x[1])); ok("no word twice", new Set(w.script.WORDS.map(x => x[0])).size === w.script.WORDS.length);
    w.press(ct, "draw_start_left"); w.tick(.5); w.put(ct, 1064, 4250, 236); w.look(ct, 1064, 4090, 376); ct.keys.add("reload"); w.tick(.2); w.click(ct, "play"); w.tick(.3); ok("game starts, first painter picks", q.on && q.state === "choose" && q.artist.slot === 0 && w.hud.mouse[0] && w.hud.cls["0 words Off"] === false); w.click(a, "word1"); ok("others can not pick", q.state === "choose");
    w.click(ct, "word1"); w.tick(.3); const word = w.script.answers(); ok(`painter sees "${w.hud.text["0 clue"]}", others "${w.hud.text["1 clue"]}"`, w.hud.text["0 clue"] === word.join(" / ") && !/[a-z]/i.test(w.hud.text["1 clue"].replace(/-/g, ""))); ok("cursor is gone", !w.hud.mouse[0]); ok("somebody outside sees nothing", w.hud.cls["3 bar Off"] !== false);
    drawPath(w, ct, [[1000, 300], [1100, 400]]); ok("painter can draw", ink(w).length > 0); w.chat(far, word[0]); ok("outside the room does not count", q.state === "draw"); w.chat(a, "xxxxxx"); ok("wrong word", q.state === "draw"); const last = plain(word.at(-1)).toUpperCase(); w.chat(a, last); w.tick(.2);
    ok(`right word without accents (${last}): ${q.points.get(1)} and ${q.points.get(0)} points`, q.state === "show" && q.points.get(1) >= 5 && q.points.get(0) === 5); w.tick(5.5); ok("next painter, clean paper", q.state === "choose" && q.artist.slot === 1 && !ink(w).length); w.tick(15.5); ok("picks by itself after 15 s", q.state === "draw");
    w.tick(45); ok(`a free letter: ${w.hud.text["2 clue"]}`, /[a-záàâãéêíóôõúç]/i.test(w.hud.text["2 clue"])); w.tick(36); ok("time is over", q.state === "show" && /Nobody/.test(q.result)); w.tick(6); w.click(b, "word0"); w.tick(.2); w.chat(b, `it is a ${w.script.answers()[0]}`); ok("painter who writes the answer gets nothing", q.state === "show" && !q.points.get(2)); w.tick(5.5);
    let turns = 0; while (q.on && turns++ < 30) { if (q.state === "choose") w.click(room[q.artist.slot], "word0"); w.tick(.2); if (q.state === "draw") w.chat(room[(q.artist.slot + 1) % 2 === q.artist.slot ? 2 : (q.artist.slot + 1) % 2], w.script.answers()[0]); w.tick(5.5); } ok(`somebody wins after ${turns} turns: ${w.said.at(-1)}`, !q.on && /wins with/.test(w.said.at(-1))); w.tick(.3); ok("screens are closed", ["0 bar Off", "1 bar Off", "2 scores Off"].every(k => w.hud.cls[k] === true) && !w.hud.mouse[0] && !w.hud.mouse[1]);
    w.press(a, "draw_start_left"); w.tick(.5); w.put(a, 1064, 4250, 236); w.look(a, 1064, 4090, 376); a.keys.add("reload"); w.tick(.2); w.click(a, "play"); w.tick(.2); room.forEach(p => w.put(p, 0, 0, 0)); w.tick(.5); ok("everybody left: game ends", !q.on); w.round(); w.tick(1); clean(w, "draw and guess");
});
test("piano", () => {
    const w = world([3, 2]), [, t] = w.players; w.tick(4); let good = 0; const keys = all(w, /^piano_button\d+$/), bad = []; for (const k of keys) { const b = k.d.b[0], from = w.now; w.put(t, 2740, (b[1] + b[4]) / 2, 0); let hit = false; for (const x of [2779, 2781, 2784, 2788]) { if (hit) break; w.look(t, x, (b[1] + b[4]) / 2, b[5]); const e = t.pawn.GetEyePosition(); w.tick(.3); const r = k.ready; t.keys.add("use"); w.tick(); hit = k.ready !== r; } if (hit) good++; else bad.push(k.name); } ok(`${good} of ${keys.length} piano keys work from the stool side ${bad}`, good === keys.length); clean(w, "piano");
});
test("disco", () => {
    const w = world([3, 2]), [ct] = w.players; w.tick(4); w.press(ct, "disco_button1"); w.tick(1); ok("song 1 plays", w.ent("disco_song1").playing); w.press(ct, "disco_button2"); w.tick(1); ok("button 2 changes the song", !w.ent("disco_song1").playing && w.ent("disco_song2").playing); console.log("   floor timer", w.ent("disco_floor_timer").on); w.press(ct, "disco_button2"); w.tick(.5); ok("again: silence", !w.ent("disco_song2").playing); clean(w, "disco");
});
test("armory", () => {
    const w = world([3, 2]), [ct] = w.players; w.tick(4); const got = []; for (const b of all(w, /^gun_button_\d+$/)) { const g = w.guns.length; w.press(ct, b); w.tick(1.6); got.push(`${b.name.slice(11)}:${w.guns.slice(g).map(q => q.cls.slice(7)).join("+") || "NOTHING"}`); } console.log("   " + got.join(" ")); ok("every gun button gives a gun", !got.some(g => /NOTHING/.test(g))); w.press(ct, "armor_button"); w.tick(.2); ok("armor", ct.armor === 100);
    w.press(ct, "armorydoor_button"); w.tick(2); const d = "e" + w.ent("armorydoor").id; ok("armory door opens", w.movers[d].at > .9); w.tick(8); ok("and closes by itself", w.movers[d].at < .1); clean(w, "armory");
});
test("basketball", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); w.press(ct, "basketball_start"); w.tick(2); into(w, t, all(w, /basket/, "trigger_multiple")[0] ?? "basketball_start"); w.tick(1); console.log("   items", t.items.join(), "names", w.script.people.get(1).name); w.press(ct, "basketball_color"); w.tick(1); w.press(ct, "basketball_stop"); w.tick(1); w.press(ct, "basketball_reset"); w.tick(1); clean(w, "basketball");
});
const nade = (w, p, at) => { let live = true, o = at; const g = { IsValid: () => live, GetGrenadeType: () => 0, GetThrower: () => p.pawn, GetAbsOrigin: () => ({ x: o[0], y: o[1], z: o[2] }), Teleport: q => { if (q.position) { o = Object.values(q.position); g.tp = true; } } }; w.cb.OnGrenadeThrow({ projectile: g }); return { g, boom: () => { live = false; } }; };
test("basketball score", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); w.press(ct, "basketball_start"); w.put(t, -64, -1700, 10); w.tick(2.5); ok(`players on the field get grenades (${t.items})`, t.items.includes("weapon_hegrenade")); const board = w.script.ENTS[2587], hoop = mid(board.d.b[0]);
    for (let i = 0; i < 2; i++) { const n = nade(w, t, [hoop[0], hoop[1], hoop[2] + 40]); w.tick(.2); n.boom(); w.tick(1); } ok(`two hits, two points (${w.ent("atw_scorecounter_1").value}), the target is back`, w.ent("atw_scorecounter_1").value === 2 && board.exists); const far = nade(w, t, [-64, -1700, 10]); w.tick(.2); far.boom(); w.tick(1); ok("a grenade on the floor scores nothing", w.ent("atw_scorecounter_1").value === 2 && w.ent("atw_scorecounter_2").value === 0);
    w.press(ct, "basketball_reset"); w.tick(1); ok("reset", w.ent("atw_scorecounter_1").value === 0); w.press(ct, "basketball_color"); w.tick(.3); w.put(t, -64, -1000, 10); w.tick(1); console.log("   color", JSON.stringify(t.color)); clean(w, "basketball score");
});
test("roulette", () => {
    let guard = 0, prisoners = 0; for (let g = 0; g < 14; g++) { const w = world([3, 2, 2, 2, 2]), [ct, ...T] = w.players; w.tick(.5); T.forEach((p, i) => { const b = w.ent("4square_hurt_" + (i + 1)).d.b[0]; w.put(p, (b[0] + b[3]) / 2, (b[1] + b[4]) / 2, b[2] + 2); }); w.press(ct, "4square_start"); w.tick(9); const dead = T.filter(p => p.hp <= 0).length; if (ct.hp <= 0) guard++; prisoners += dead; if (dead + (ct.hp <= 0) !== 1) ok(`one victim (prisoners ${dead}, guard hp ${ct.hp})`, false); if (g === 0) clean(w, "roulette"); } ok(`14 games: ${prisoners} prisoners and ${guard} guards lost`, prisoners + guard === 14 && prisoners > 0);
});
test("crowns", () => {
    const tr = world([2]).script.TRIGGERS.filter(e => e.name === "crown_trigger").map(e => e.id); let good = 0, bad = []; for (const id of tr) { const w = world([3, 2]), t = w.players[1]; w.tick(1); into(w, t, w.script.ENTS[id]); w.tick(.4); const c = w.script.ENTS.find(e => /^crown_c4/.test(e?.name) && e.exists), at = c?.at3 ?? c?.owner?.at; if (c) { w.put(t, 0, 0, 3000); w.tick(2); if (!c.owner) { w.put(t, ...c.at3); w.tick(.2); } } if (c?.owner && w.script.people.get(1).item === c && !w.errors.length) good++; else bad.push(`${id} ${c?.name} ${at}`); } ok(`${good} of ${tr.length} cell games give a crown that can be worn ${bad}`, good === tr.length);
});
test("cells: no fall damage, always a prize, no chat", () => {
    const w = world([3, 2, 2]), [ct, t] = w.players; w.tick(3); const fall = (p, d) => p.pawn.TakeDamage({ damage: d, damageTypes: 32 }); let hurtIn = 0;
    for (const x of [-3480, -3087, -2732, -2412, -2092, -1772, -1661, -1452, -1132, -812]) for (const y of [70, 300, 563]) for (const z of [3, 200, 400]) { w.put(t, x, y, z); w.script.people.get(1).noFall = false; t.hp = 100; fall(t, 40); if (t.hp !== 100) hurtIn++; }
    ok(`no fall damage in the cells (${hurtIn})`, hurtIn === 0); w.put(t, -2057, 800, 3); w.script.people.get(1).noFall = false; t.hp = 100; fall(t, 40); ok(`outside it still hurts (${t.hp})`, t.hp === 60);
    const names = ["1", "2", "2b", "3", "4", "5", "6", "7", "8", "9"], got = { teleport: 0, gun: 0, health: 0, nothing: 0 }, bad = [];
    for (let g = 0; g < 30; g++) { const v = world([3, 2, 2, 2, 2, 2]); v.tick(3 + g * .13);
        for (let k = 0; k < 5; k++) { const n = names[(g * 3 + k * 2 + (k > 2 ? 1 : 0)) % 10], q = v.players[k + 1], f = v.ent("cellvent" + n).d.b[0], c = v.script.TRIGGERS.filter(e => e.name === "crown_trigger").map(e => e.d.b[0]).find(b => b[0] < f[3] && b[3] > f[0] && b[1] < f[4] && b[4] > f[1] && b[2] < f[5] && b[5] > f[2]), at = g % 2 ? [(c[0] + c[3]) / 2, (c[1] + c[4]) / 2, c[5] - 1] : [(f[0] + f[3]) / 2, (f[1] + f[4]) / 2, f[2] + 1], before = [...q.items], gun = v.ent("cellvent" + n + "_gun"), had = gun.exists;
            v.put(q, ...at); v.tick(1.1); const far = Math.hypot(q.p.x - at[0], q.p.y - at[1], q.p.z - at[2]) > 300, shot = q.items.length > before.length && q.items.includes("weapon_healthshot"), r = far ? "teleport" : gun.exists && !had ? "gun" : shot ? "health" : "nothing"; got[r]++; if (r === "nothing") bad.push(`${g} cell ${n}`); if (far && shot) bad.push(`two prizes ${g} ${n}`); }
        if (process.env.BASE && v.chatted.length || v.errors.length) bad.push(v.chatted[0] ?? v.errors[0]); }
    { const v = world([3, 2]), q = v.players[1], b = v.ent("cellvent6").d.b[0]; v.tick(3); v.put(q, (b[0] + b[3]) / 2, 68, b[2] + 1); for (let i = 0; i < 40; i++) { v.put(q, (b[0] + b[3]) / 2, 68, b[2] + 1); v.tick(.5); } ok(`waiting in the finish gives one health shot at most (${q.items.filter(i => i === "weapon_healthshot").length})`, q.items.filter(i => i === "weapon_healthshot").length <= 1); }
    ok(`five winners per round, each wins something ${JSON.stringify(got)} ${bad.slice(0, 5)}`, !bad.length); clean(w, "cells");
});
test("genocide and pacifist", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(3); t.pawn.GiveNamedItem("weapon_mag7"); for (const [n, hits] of [["dog", 20], ["flowey", 20], ["dummy", 20], ["mettaton", 20], ["sans", 30]]) { const f = w.ent(`genocide_${n}_damage_filter`); for (let i = 0; i < hits; i++) { w.script.BUTTONS; f && w.script.tell(f, "testactivator", "", w.script.people.get(1)); w.tick(.05); } }
    w.tick(1); const c = w.ent("genocide_c4"); ok("beating all five brings the genocide item", c.exists); w.put(t, ...(c.at3 ?? c.o)); w.tick(.3); ok("worn, speed 1.2", c.owner?.slot === 1 && w.script.people.get(1).speed === 1.2); w.put(t, -2057, 563, 3); w.put(ct, -2010, 563, 3); w.tick(2); ok(`knives hurt a guard next to it (hp ${ct.hp}), slow ${w.script.people.get(0).speed}`, ct.hp < 100); clean(w, "genocide");
    const v = world([3, 2, 2]), p = v.players[1], f = v.players[2]; v.tick(3); for (const n of ["dog", "flowey", "dummy", "sans"]) { into(v, p, `pacifist_${n}_trigger`); v.tick(7); } v.script.tell(v.ent("pacifist_mettaton_relay"), "trigger", "", v.script.people.get(1)); v.tick(1); const q = v.ent("pacifist_c4"); ok("being nice to all brings the pacifist item", q.exists); v.put(p, ...(q.at3 ?? q.o)); v.tick(.3); ok("worn", q.owner?.slot === 1); v.put(p, -2057, 563, 3); v.put(f, -2207, 563, 3); f.hp = p.hp = 40; v.tick(3); ok(`it heals friends around, not the wearer (${f.hp}, ${p.hp})`, f.hp > 40 && p.hp === 40); clean(v, "pacifist");
});
test("sans, secrets", () => {
    const w = world([3, 2]), [, t] = w.players; w.tick(4); const s = w.ent("sans_button"), c = mid(s.d.b[0]); t.last ??= undefined; t.pawn.GiveNamedItem("weapon_mag7"); const eye = w.spot(s) ?? { x: c[0], y: c[1] + 60, z: c[2] }; w.put(t, eye.x, eye.y, eye.z - 64); w.shoot(t, ...c); w.tick(.1); ok("shooting Sans makes him angry", w.on("sans_mad") && !w.on("sans_normal")); w.tick(2); ok("and he calms down", w.on("sans_normal"));
    w.put(t, -1824, 4320, 110); w.chat(t, "Notice me senpai Thorgot"); w.tick(1); for (let i = 0; i < 6; i++) { w.press(t, "rocketjump_button"); w.tick(1.2); } ok("5 presses free the second hidden button", !w.ent("rocketjump_button2").locked); w.put(t, -1824, 4320, 110); w.chat(t, "Notice me senpai Thorgot"); w.tick(1); const rg = w.ent("rocket_jump_gun"); ok("then the words give the rocket gun", !!rg.weapon); if (rg.weapon) { w.take(t, rg.id); w.put(t, 0, 0, 50); w.shoot(t, 5, 5, 0, rg.weapon); ok(`a shot at the floor throws up (${t.v.z.toFixed()})`, t.v.z > 400); } w.put(t, -3996, 568, 2); w.chat(t, "the blood is the life"); w.tick(1); const v = w.ent("vampire_gun"); ok("vampire words do nothing before the cells open", !v.weapon); w.tick(30); w.press(w.players[0], "celldoors"); w.tick(3); w.put(t, -3996, 568, 2); w.chat(t, "The blood is the life"); w.tick(1); ok("vampire gun appears", !!v.weapon);
    w.put(t, 0, 0, 100); w.take(t, v.id); w.tick(.1); t.hp = 40; w.cb.OnPlayerDamage({ player: w.players[0].pawn, damage: 60, attacker: t.pawn, weapon: v.weapon }); ok(`it heals the shooter (${t.hp})`, t.hp === 50); w.cb.OnPlayerDamage({ player: t.pawn, damage: 60, attacker: w.players[0].pawn, weapon: v.weapon }); clean(w, "secrets");
});
test("wearables", () => {
    const w = world([3, 2]), [ct, t] = w.players; w.tick(4); w.script.tell(w.ent("mettaton_model_cage"), "break"); w.tick(3); const items = w.script.ENTS.filter(e => e?.c === "weapon_c4"), here = items.filter(e => e.exists); console.log("   items on the map", here.map(e => e.name || e.id).join(" "), "| made later", items.filter(e => !e.exists).map(e => e.name || e.id).join(" "));
    if (here[0]) { const e = here[0]; w.put(ct, ...e.at3); w.tick(.1); ok("a guard can not take it", !e.owner); w.put(ct, 0, 0, 3000); w.put(t, ...e.at3); w.tick(.1); ok(`a prisoner wears ${e.name}`, e.owner?.slot === 1); w.put(t, -2144, 300, 4); w.tick(.1); const at = w.script.place(e).p; ok("it follows", Math.hypot(at[0] - t.p.x, at[1] - t.p.y) < 5); t.pawn.TakeDamage({ damage: 200 }); w.tick(1); ok(`it falls on death and stays on the floor (z ${e.at3[2].toFixed(1)})`, !e.owner && e.at3[2] > -2 && e.at3[2] < 8); } clean(w, "wearables");
});
test("special movement", () => {
    const w = world([3, 2]), [, t] = w.players; w.tick(4); t.held.add("jump"); let jumps = 0; t.v = { x: 300, y: 0, z: 0 }; for (let i = 0; i < 40; i++) { t.ground = false; t.v.z = -300; w.tick(.3); t.ground = true; t.v = { x: 250, y: 0, z: 0 }; w.tick(3 / 64); if (t.v.z > 300 && t.v.x === 300) jumps++; else if (t.v.z > 300) jumps += .01; t.v = { x: 300, y: 0, z: 0 }; } ok(`auto bhop: ${jumps} of 40 landings keep the speed`, jumps === 40);
    t.held.clear(); const f = w.script.ENTS[1509]; into(w, t, f); t.a = { pitch: 0, yaw: -90, roll: 0 }; t.held.add("forward"); t.ground = true; t.v = { x: 0, y: -250, z: 0 }; w.tick(.05); ok(`jump pad: running into it gives 250 + 650 (${t.v.y.toFixed()})`, t.v.y < -890 && t.v.y > -980);
    t.held.clear(); w.put(t, 0, 0, 2000); w.tick(.2); into(w, t, f); t.ground = false; t.v = { x: 0, y: -250, z: 0 }; w.tick(.1); ok(`jump pad: in the air it adds once (${t.v.y.toFixed()})`, Math.abs(t.v.y + 900) < 5); t.ground = true;
    t.last = undefined; const g = w.ent("rocket_jump_gun"); console.log("   rocket gun exists at start", !!g?.weapon); clean(w, "movement");
});
test("three rounds", () => { const w = world([3, 2]); w.tick(5); const count = () => [...w.state].filter(([n, v]) => v && !n.startsWith("colors_on_") && !/^backwards_/.test(w.script.ENTS[n.match(/\d+/)[0]]?.name)).length, first = count(); /* the backwards course is picked at random */  for (const b of ["dodge_start", "surf_hard", "simon_start_button", "spleef_start", "jr_difficulty6"]) { w.press(w.players[0], b); w.tick(1); } w.round(); w.state.clear(); w.tick(5); const again = count(); ok(`the second round starts the same (${first} and ${again} pieces shown)`, first === again); clean(w, "rounds"); });
tests.forEach(([name, run], i) => { if (part !== undefined && !(Number(part) === i % 4 || name === part)) return; console.log("== " + name); try { run(); } catch (e) { ok(`${name}: test ran to the end: ${e.stack.split("\n").slice(0, 3).join(" ")}`, false); } });

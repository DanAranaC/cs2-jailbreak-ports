// Fifth simulated match for jail_arcade.js: places of the winners, auto bhop, cell games and rewards, secrets.
// Run: node sim/arcade5.test.mjs
import { copyFileSync, readFileSync } from "node:fs";
import { W, Ent, Player, fire } from "cs_script/point_script";
const at = (p) => new URL(p, import.meta.url); copyFileSync(at("../projects/arcade/jail_arcade.js"), at("./_arcade5_under_test.js"));
let failed = 0; const check = (what, ok, seen = "") => { console.log(ok ? "ok  " : "FAIL", what, ok ? "" : JSON.stringify(seen)); if (!ok) failed++; };
const ent = {}; const thing = (name, o, more = {}) => { const e = new Ent({ name, ...more }); if (o) e.o = { ...o }; W.ents.push(e); (ent[name] ??= []).push(e); return e; };
const source = readFileSync(at("../projects/arcade/jail_arcade.js"), "utf8"), SIGNS = eval("(" + source.match(/\/\*SIGNS\*\/([\s\S]*?)\/\*END\*\//)[1] + ")");
const engineReset = () => { for (const [n, s] of Object.entries(SIGNS)) for (let i = 0; i < s.frames; i++) (ent[`${n}__f${i}`]?.[0] ?? thing(`${n}__f${i}`)).last = i === s.first ? "Enable" : "Disable"; };
engineReset(); const lit = (n) => Object.keys(ent).filter((k) => k.startsWith(n + "__f") && ent[k][0].last === "Enable").map((k) => +k.split("__f")[1]).join();
for (const k of ["disc", "face", "tile"]) thing(`piece_${k}_maker`, undefined, { makes: "piece_" + k });
for (const n of ["arcade_hud", "blob_timer_text0", "blob_warmup_sound", "blob_start_sound", "cycle_warmup_sound", "cycle_start_sound", "bee_start_sound", "bee_timer", "bee_currentword", "entryhall_tp_surf", "entryhall_tp_climb", "escalator1_up", "escalator1_down", "escalator2_up", "escalator2_down", "secret_teleportation_sound", "secret_concussion_sound", "secret_concussion_template", "secret_teleportation_template"]) thing(n);
for (let i = 1; i <= 16; i++) thing("bee_input" + i); for (let i = 1; i <= 5; i++) thing("bee_currentdefinition" + i); for (let i = 1; i <= 3; i++) { thing("surf_timer_score" + i); thing("surf_timer_record" + (i - 1)); } for (let i = 1; i <= 7; i++) thing("rogue_text" + i);
thing("surf_start_tp_dest", { x: 1177, y: 3488, z: -511 }); thing("surf_button_tpdest", { x: 1, y: 2, z: 3 }); thing("climb_t_tp_dest", { x: 4224, y: -1120, z: -158 }); thing("climb_ct_tp_dest", { x: 4, y: 5, z: 6 });
const T = (slot, x, y, z, team = 2) => { const p = new Player(slot); p.team = team; p.o = { x, y, z }; return p; };
const join = (...ps) => { W.ctrl = ps.map((p) => ({ GetPlayerPawn: () => p, GetPlayerSlot: () => p.slot, GetMoneySpendableNow: () => 10000, AddMoneySpendableNow() {} })); };
W.save = JSON.stringify({ "other map": 7, "arcade surf 1": [30, 0, 0] }); await import("./_arcade5_under_test.js"); fire("OnActivate");
const run = (s, each) => { for (let i = 0, n = Math.round(s * 64); i < n; i++) { W.t += 1 / 64; each?.(); W.think(); } };
const press = (n, activator) => { if (!W.inputs[n]) throw Error("no input " + n); W.inputs[n]({ activator }); };
const key = (p, k) => { p.just = k; run(1 / 64); p.just = 0; }; const say = (n) => ent[n][0].got?.SetMessage; const last = (n) => ent[n][0].last;
const round = () => { engineReset(); fire("OnRoundStart"); }; const live = (n) => W.ents.filter((e) => e.ok && e.k.name === n);
const status = (p) => { const s = ent.arcade_hud[0].panel(p.slot, "status"); return s.classes.has("Hidden") ? "" : s.vars.text; }, help = (p) => { const s = ent.arcade_hud[0].panel(p.slot, "help"); return s.classes.has("Hidden") ? "" : s.vars.title; };

const page = (p) => { const s = ent.arcade_hud[0].panel(p.slot, "page"); return s.classes.has("Hidden") ? "" : s.vars.title; };
const K = { F: 1, B: 2, L: 4, R: 8, DUCK: 32, JUMP: 64, USE: 128, A1: 256, A2: 512 }, near = (p, [x, y, z], r = 12) => Math.hypot(p.o.x - x, p.o.y - y, p.o.z - z) < r;
const gun = (name, owner) => { const w = thing(name); w.owner = owner; fire("OnWeaponPickup", { weapon: w }); return w; };
for (const n of ["cell_lasers_beams", "fidgetspinner_model", "lightning_item_template", "secret_car_model", "lightning_sound1", "lightning_sound2", "rocketjump_sound"]) if (!ent[n]) thing(n);
thing("rocketjump_template", undefined, { makes: "rocketjump_copy" }); thing("secret_car_box", { x: 0, y: 0, z: 0 });

// winners of the climb go to their own step, one order for all ways
const STEPS = [[3743, -832, 73], [3807, -832, 1], [3871, -832, -71], [3936, -832, -143]], five = [0, 1, 2, 3, 4].map((i) => T(i, 4224, -1120, -158)); round(); join(...five); run(0.1);
["normal", "hard", "supereasy", "strafe", "normal"].forEach((way, i) => { const p = five[i]; p.o = { x: 3743, y: -832, z: 73 }; press("climb_winner_" + way, p); run(0.3); check(`climb winner ${i + 1} on step ${Math.min(i, 3) + 1}`, near(p, STEPS[Math.min(i, 3)]), p.o); });
check("the winner reads the place", /5th/.test(status(five[4])), status(five[4])); press("climb_winners_reset"); run(1.2); five[2].o = { x: 3743, y: -832, z: 73 }; press("climb_winner_normal", five[2]); run(0.2); check("Reset: first place again", near(five[2], STEPS[0]), five[2].o);
// the same without any help from the map: only the teleport itself
round(); five.forEach((p) => { p.o = { x: 4224, y: -1120, z: -158 }; }); run(1.2);
[[3870, -2800, 380], [4990, -2820, 960], [5720, -1130, 280]].forEach((from, i) => { const p = five[i], [x, y, z] = from; p.o = { x, y, z }; run(0.1); p.o = { x: 3743, y: -832, z: 73 }; run(0.3); check(`noticed without the map: winner ${i + 1}`, near(p, STEPS[i]), p.o); });
const walker = five[3]; walker.o = { x: 3743, y: -780, z: 73 }; run(0.1); walker.o = { x: 3743, y: -832, z: 73 }; run(0.3); check("just standing on the step is not winning", near(walker, STEPS[0]), walker.o);
round(); five.forEach((p) => { p.o = { x: -2460, y: 6100, z: -4600 }; }); run(1.2); const podium = []; for (const p of five.slice(0, 3)) { p.o = { x: -2460, y: 6100, z: -4650 }; run(0.05); const e = eval(source.match(/const PODIUM = (\[\[.*?\]\])/)[1]); p.o = { x: e[0][0], y: e[0][1], z: e[0][2] }; press("surf_winner", p); run(0.3); podium.push(near(p, e[podium.length])); } check("surf winners: one count each, three steps", podium.join() === "true,true,true", podium);

// auto bhop
const h = T(0, 0, 3000, -700); const hop = () => { h.ground = false; h.v = { x: 500, y: 0, z: -200 }; run(0.1); h.ground = true; h.v = { x: 300, y: 0, z: 0 }; h.keys = K.JUMP; run(1 / 64); return h.v; };
round(); join(h); run(0.1); check("surf: always on, speed kept", hop().z > 295 && h.v.x === 500, h.v); h.o = { x: 4500, y: -2000, z: 300 }; h.keys = 0; run(0.5); check("climb: off at the start", hop().z === 0 && lit("climb_bhop") === "0", h.v);
h.keys = 0; press("climb_bhop"); run(0.5); check("climb: on with the button", hop().z > 295 && lit("climb_bhop") === "1", h.v); h.keys = 0; run(0.5); h.v = { x: 0, y: 0, z: 0 }; h.keys = K.JUMP; run(0.5); check("standing with jump held does nothing extra", h.v.z === 0, h.v); h.keys = 0;
h.o = { x: 2000, y: 0, z: -511 }; run(0.1); check("not in the rest of the map", hop().z === 0, h.v); h.keys = 0; round(); check("new round: off", lit("climb_bhop") === "0");

// lasers
const a = T(0, -450, 1074, -678), b = T(1, 2000, 0, -511); round(); join(a, b); check("beams are on", last("cell_lasers_beams") === "Enable"); a.duck = false; run(0.3); check("the start is safe", a.o.y === 1074, a.o); a.o = { x: -450, y: 1196, z: -690 }; run(0.05); check("beam sends back to the first start", near(a, [-450, 1074, -678]), a.o);
a.o = { x: -450, y: 1240, z: -704 }; run(0.05); check("between two beams nothing happens", a.o.y === 1240, a.o); a.o = { x: -194, y: 1740, z: -690 }; run(0.05); check("other half: second start", near(a, [-194, 1862, -678]), a.o);
const laser = (x, y, z, duck = false) => { a.duck = duck; a.o = { x, y, z }; run(0.05); const hit = a.o.y !== y; a.duck = false; return hit; };
check("laser: 12 units beside a beam is safe", !laser(-450, 1208, -704)); check("laser: 6 units beside it hits", laser(-450, 1202, -704)); check("laser: crouch under the beam at 58", !laser(-194, 1740, -704, true)); check("laser: standing there hits", laser(-194, 1740, -704));
check("laser: jump just over a beam", !laser(-450, 1196, -668)); check("laser: feet too low hits", laser(-450, 1196, -671)); { const eye = a.GetEyePosition; a.GetEyePosition = () => ({ x: a.o.x, y: a.o.y, z: a.o.z + 54 }); check("laser: half way down in a crouch counts the real height", !laser(-194, 1740, -704)); a.GetEyePosition = eye; }
press("cells_opened"); a.o = { x: -450, y: 1196, z: -690 }; run(0.1); check("open cells: off", a.o.y === 1196 && last("cell_lasers_beams") === "Disable"); round(); check("on again next round", last("cell_lasers_beams") === "Enable");
// no jump
a.o = { x: -1500, y: 600, z: -900 }; a.v = { x: 200, y: 0, z: 300 }; fire("OnPlayerJump", { player: a }); check("jump is cancelled", a.v.z < 0 && a.v.x === 200, a.v); a.v.z = 280; run(0.05); check("also right after", a.v.z < 0); b.v = { x: 0, y: 0, z: 300 }; fire("OnPlayerJump", { player: b }); check("others may jump", b.v.z === 300);
// swimming
a.o = { x: -1500, y: -400, z: -1000 }; a.v = { x: 0, y: 0, z: 0 }; a.eye = { yaw: 0, pitch: 0 }; a.keys = K.F; a.ground = false; run(1, () => { a.v.z -= 12.5; }); check("swims forward and stays up", a.v.x > 150 && Math.abs(a.v.z) < 40, a.v); a.keys = K.JUMP; run(1, () => { a.v.z -= 12.5; }); check("jump swims up", a.v.z > 100, a.v); a.keys = 0;
// rewards: over many rounds each kind appears, once per player
const kinds = { armory: 0, map: 0, gun: 0, decoy: 0 }; let twice = 0; for (let i = 0; i < 400; i++) { round(); a.given = []; a.o = { x: -190, y: 1030, z: -660 }; run(0.05); const s = status(a); if (/armory/.test(s)) kinds.armory++; else if (/out of/.test(s)) kinds.map++; else if (/pistol/.test(s)) kinds.gun++; else if (/decoy/.test(s)) kinds.decoy++; const n = a.given.length, o = { ...a.o }; a.o = { x: -190, y: 1030, z: -660 }; run(0.05); if (a.given.length !== n || a.o.x !== -190) twice++; }
check("every reward happens, once per player", twice === 0 && Object.values(kinds).every((n) => n > 0) && Object.values(kinds).reduce((x, y) => x + y) === 400, [kinds, twice]); console.log("  ", JSON.stringify(kinds)); round(); press("cells_opened"); a.given = []; a.o = { x: -190, y: 1030, z: -660 }; run(0.1); check("no rewards after the cells open", a.o.x === -190 && !a.given.length);

// secrets
const s = T(0, 2000, 0, -511, 2), e1 = T(1, 2200, 0, -511, 3), e2 = T(2, 2300, 0, -511, 3), mate = T(3, 2100, 100, -511, 2); round(); join(s, e1, e2, mate); s.eye = { yaw: 0, pitch: 0 }; run(1);
let w = gun("secret_lunge_item", s); run(1); s.v = { x: 0, y: 0, z: 0 }; key(s, K.A1); check("lunge", s.v.x > 890, s.v); s.v = { x: 0, y: 0, z: 0 }; key(s, K.A1); check("lunge waits 3 seconds", s.v.x === 0); w.owner = undefined; run(3.2); s.v = { x: 0, y: 0, z: 0 }; key(s, K.A1); check("dropped: no power", s.v.x === 0);
w = gun("secret_flight_c4", s); s.ground = false; run(0.1); check("flight pushes along the view", s.v.x > 590, s.v); run(1); check("flight does not fall", s.v.z > 0); key(s, K.A2); s.v = { x: 0, y: 0, z: 0 }; run(2.5); check("right click: off", s.v.x === 0, s.v); w.owner = undefined; s.ground = true; run(0.1);
w = gun("secret_grab_item", s); run(0.1); e1.o = { x: 2064, y: 0, z: -479 }; key(s, K.A2); s.eye = { yaw: 90, pitch: 0 }; run(0.05); check("grabbed player follows the view", e1.v.y > 100 && e1.v.x < -100, e1.v); key(s, K.A2); e1.v = { x: 0, y: 0, z: 0 }; run(0.05); check("let go", e1.v.x === 0); w.owner = undefined; e1.o = { x: 2200, y: 0, z: -511 }; s.eye = { yaw: 0, pitch: 0 }; run(0.1);
w = gun("poison_item", s); run(0.6); key(s, K.A1); run(6); check("poison: 5 times 3", e1.hp === 85 && e2.hp === 100 && mate.hp === 100, [e1.hp, e2.hp, mate.hp]); w.owner = undefined; run(0.1);
w = gun("lightning_item", s); run(0.6); key(s, K.A1); check("lightning: 20, and 10 for the next", e1.hp === 65 && e2.hp === 90 && mate.hp === 100, [e1.hp, e2.hp]); w.owner = undefined; run(0.1);
w = gun("rocket_jump_gun", s); s.eye = { yaw: 0, pitch: 89 }; s.v = { x: 0, y: 0, z: 0 }; run(0.1); fire("OnGunFire", { weapon: w }); check("rocket jump", s.v.z > 590, s.v); w.owner = undefined; run(0.1); s.v.z = 0;
w = gun("secret_sj_item", s); run(0.6); check("glow", !!s.glow); w.owner = undefined; run(0.1); check("glow ends", !s.glow); w = gun("fidgetspinner_item", s); s.v = { x: 250, y: 0, z: 0 }; run(3); check("spinner turns", ent.fidgetspinner_model[0].got.SetSpeed > 0.3); w.owner = undefined; s.v.x = 0;
w = gun("secret_car_item", s); s.eye = { yaw: 0, pitch: 0 }; s.keys = K.F; run(0.5); check("car: faster, and the car comes along", s.v.x > 330 && ent.secret_car_model[0].o.x === s.o.x, s.v); s.keys = 0; w.owner = undefined; run(0.1); check("car is with the item again", ent.secret_car_model[0].parent === w); press("secret_car"); check("car item moves to its place", Math.round(w.o.x) === -63, w.o);
w = gun("secret_compass_c4", s); run(9); check("compass shows an arrow", /^Compass: ./.test(status(s)) || /Stand here|Secret/.test(status(s)), status(s)); for (let i = 0; i < 4000 && !live("rocketjump_copy").length; i++) { const t = status(s), k = "↑↖←↙↓↘→↗".indexOf(t.slice(-1)); if (k >= 0) { s.o.x += Math.cos(k * Math.PI / 4) * 12; s.o.y += Math.sin(k * Math.PI / 4) * 12; } run(0.12); } check("following the arrow finds the gun", live("rocketjump_copy").length === 1); w.owner = undefined; run(0.1);
s.o = { x: 1164.5, y: 2705, z: -335 }; run(0.1); check("lightning spot is closed", !last("lightning_item_template")); press("secret_lightning"); run(0.1); check("open after the button", last("lightning_item_template") === "ForceSpawn");
s.o = { x: 1864, y: 1088, z: -112 }; key(s, K.USE); s.o = { x: 2000, y: 0, z: 0 }; s.ground = false; s.v = { x: 0, y: 0, z: -600 }; run(0.05); check("parachute closed: falls", s.v.z === -600); s.keys = K.USE; run(0.05); check("parachute: hold E", s.v.z === -130); s.keys = 0; s.ground = true;
s.o = { x: 3618, y: -575, z: -504 }; key(s, K.USE); s.v = { x: 200, y: 0, z: 300 }; s.keys = K.DUCK; fire("OnPlayerJump", { player: s }); run(0.05); check("exojump", s.v.z === 480 && s.v.x === 280, s.v); s.keys = 0; s.o = { x: 4709, y: -817, z: 616 }; key(s, K.USE); check("helmet", s.armor === 100 && s.helmet === true);
round(); s.o = { x: 2000, y: 0, z: -511 }; s.v = { x: 200, y: 0, z: 300 }; s.keys = K.DUCK; fire("OnPlayerJump", { player: s }); run(0.05); check("new round: the powers are gone", s.v.z === 300); s.keys = 0;

const errors = W.log.filter((l) => /problem/.test(l)); check("no script errors", errors.length === 0, errors); console.log(failed ? `${failed} FAILED` : "all passed"); process.exitCode = failed ? 1 : 0;

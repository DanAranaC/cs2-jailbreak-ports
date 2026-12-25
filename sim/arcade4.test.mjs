// Fourth simulated match for jail_arcade.js: button pictures, dropper, low gravity, simple maths, Portuguese, Change, typing, faces, tutorial page, picture wall.
// Run: node sim/arcade4.test.mjs
import { copyFileSync, readFileSync } from "node:fs";
import { W, Ent, Player, fire } from "cs_script/point_script";
const at = (p) => new URL(p, import.meta.url); copyFileSync(at("../projects/arcade/jail_arcade.js"), at("./_arcade4_under_test.js"));
let failed = 0; const check = (what, ok, seen = "") => { console.log(ok ? "ok  " : "FAIL", what, ok ? "" : JSON.stringify(seen)); if (!ok) failed++; };
const ent = {}; const thing = (name, o, more = {}) => { const e = new Ent({ name, ...more }); if (o) e.o = { ...o }; W.ents.push(e); (ent[name] ??= []).push(e); return e; };
const source = readFileSync(at("../projects/arcade/jail_arcade.js"), "utf8"), SIGNS = eval("(" + source.match(/\/\*SIGNS\*\/([\s\S]*?)\/\*END\*\//)[1] + ")");
const engineReset = () => { for (const [n, s] of Object.entries(SIGNS)) for (let i = 0; i < s.frames; i++) (ent[`${n}__f${i}`]?.[0] ?? thing(`${n}__f${i}`)).last = i === s.first ? "Enable" : "Disable"; };
engineReset(); const lit = (n) => Object.keys(ent).filter((k) => k.startsWith(n + "__f") && ent[k][0].last === "Enable").map((k) => +k.split("__f")[1]).join();
for (const k of ["disc", "face", "tile", "parachute", "exojump", "helmet", "swirl", "bolt"]) thing(`piece_${k}_maker`, undefined, { makes: "piece_" + k });
for (const n of ["arcade_hud", "blob_timer_text0", "blob_warmup_sound", "blob_start_sound", "cycle_warmup_sound", "cycle_start_sound", "bee_start_sound", "bee_timer", "bee_currentword", "entryhall_tp_surf", "entryhall_tp_climb", "escalator1_up", "escalator1_down", "escalator2_up", "escalator2_down", "secret_teleportation_sound", "secret_concussion_sound", "secret_concussion_template", "secret_teleportation_template"]) thing(n);
for (let i = 1; i <= 16; i++) thing("bee_input" + i); for (let i = 1; i <= 5; i++) thing("bee_currentdefinition" + i); for (let i = 1; i <= 3; i++) { thing("surf_timer_score" + i); thing("surf_timer_record" + (i - 1)); } for (let i = 1; i <= 7; i++) thing("rogue_text" + i);
thing("surf_start_tp_dest", { x: 1177, y: 3488, z: -511 }); thing("surf_button_tpdest", { x: 1, y: 2, z: 3 }); thing("climb_t_tp_dest", { x: 4224, y: -1120, z: -158 }); thing("climb_ct_tp_dest", { x: 4, y: 5, z: 6 });
const T = (slot, x, y, z, team = 2) => { const p = new Player(slot); p.team = team; p.o = { x, y, z }; return p; };
const join = (...ps) => { W.ctrl = ps.map((p) => ({ GetPlayerPawn: () => p, GetPlayerSlot: () => p.slot, GetMoneySpendableNow: () => 10000, AddMoneySpendableNow() {} })); };
W.save = JSON.stringify({ "other map": 7, "arcade surf 1": [30, 0, 0] }); await import("./_arcade4_under_test.js"); fire("OnActivate");
const run = (s, each) => { for (let i = 0, n = Math.round(s * 64); i < n; i++) { W.t += 1 / 64; each?.(); W.think(); } };
const press = (n, activator) => { if (!W.inputs[n]) throw Error("no input " + n); W.inputs[n]({ activator }); };
const key = (p, k) => { p.just = k; run(1 / 64); p.just = 0; }; const say = (n) => ent[n][0].got?.SetMessage; const last = (n) => ent[n][0].last;
const round = () => { engineReset(); fire("OnRoundStart"); }; const live = (n) => W.ents.filter((e) => e.ok && e.k.name === n);
const status = (p) => { const s = ent.arcade_hud[0].panel(p.slot, "status"); return s.classes.has("Hidden") ? "" : s.vars.text; }, help = (p) => { const s = ent.arcade_hud[0].panel(p.slot, "help"); return s.classes.has("Hidden") ? "" : s.vars.title; };

const page = (p) => { const s = ent.arcade_hud[0].panel(p.slot, "page"); return s.classes.has("Hidden") ? "" : s.vars.title; };
// button pictures: the map puts its brushes back before, during or a bit after the script's round start
fire("OnRoundStart"); engineReset(); run(1.2); check("start pictures come back after a late reset", lit("strafe_easy") === "1" && lit("surf_easybutton") === "1" && lit("surf_tp_close") === "1" && lit("colors_end") === "1" && lit("sj_winners_sign") === "4", [lit("strafe_easy"), lit("surf_tp_close"), lit("sj_winners_sign")]);
engineReset(); press("sign_strafe_easy_1"); press("sign_sj_stop_1"); check("pressing the button that is already on makes it blue too", lit("strafe_easy") === "1" && lit("sj_stop") === "1");
for (const [on, off] of [["medium", "easy"], ["hard", "medium"], ["easy", "hard"]]) { press(`sign_strafe_${on}_1`); press(`sign_strafe_${off}_0`); check(`dropper ${on} is blue, ${off} is not`, lit("strafe_" + on) === "1" && lit("strafe_" + off) === "0"); }

// dropper
round(); const d = T(0, 1600, -1048, -510), dc = T(1, 1300, -1000, -900, 3); for (const p of [d, dc]) p.GiveNamedItem("weapon_knife"); join(d, dc); run(0.1); check("knife stays at the start point", !!d.w[2]); d.o = { x: 1300, y: -1000, z: -900 }; run(0.1); check("dropper: no knife, no legs", !d.w[2] && d.color?.a === 0, d.color); check("guard keeps the knife", !!dc.w[2] && dc.color?.a !== 0);
d.o = { x: 1600, y: -1048, z: -510 }; run(0.1); check("still without at the next try", !d.w[2]); d.o = { x: 1856, y: -832, z: -207 }; run(0.1); check("winner gets both back", !!d.w[2] && d.color.a === 255); d.o = { x: 1300, y: -6400, z: 3000 }; run(0.1); check("second part counts too", !d.w[2]); round(); check("new round gives the knife back", !!d.w[2] && d.color.a === 255); d.o = { x: 1300, y: -1000, z: -900 }; run(0.1); d.hp = 0; run(0.1); d.hp = 100; d.o = { x: 0, y: 0, z: 0 }; run(0.1); check("dying there breaks nothing", true);

// low gravity
round(); const c = T(0, 4500, -2000, 300); c.ground = false; join(c); const fall = () => { c.v.z = 0; run(1, () => { c.v.z -= 12.5; }); return Math.round(c.v.z); }; check("normal gravity", fall() === -800); press("climb_lowgrav"); check("low gravity 40%", fall() === -320 && lit("climb_lowgrav") === "1", c.v.z); c.move = 6; check("not on ladders", fall() === -800); c.move = 1; c.o.y = -600; check("not in the next room", fall() === -800); c.o.y = -2000; round(); check("new round: off", fall() === -800 && lit("climb_lowgrav") === "0");

// Spelling Bee
round(); const P = T(0, 3850, 2304, -511), Q = T(1, 3850, 2112, -511), O = T(2, 0, 0, 0); join(P, Q, O); const chat = (p, text) => fire("OnPlayerChat", { player: { GetPlayerPawn: () => p }, text, team: 2 });
press("bee_math"); const bad = [], kinds = [new Set(), new Set(), new Set()]; let big = 0; for (let i = 0; i < 1500; i++) { press("bee_word_" + (1 + i % 3)); const q = say("bee_currentword").slice(0, -1), a = eval(q); big = Math.max(big, a); kinds[i % 3].add(q.replace(/\d+/g, "n")); if (!Number.isInteger(a) || a < 1 || a > 130) bad.push(q); }
check("maths is simple", bad.length === 0 && [...kinds[0]].join() === "n+n" && [...kinds[1]].sort().join() === "n*n,n+n" && [...kinds[2]].sort().join() === "n*n+n,n+n*n,n+n+n", [bad, kinds.map((k) => [...k])]); console.log("   biggest answer:", big);
press("bee_word_2"); press("bee_time_more"); const t0 = say("bee_timer"); let same = 0, last0 = say("bee_currentword"); for (let i = 0; i < 100; i++) { press("bee_change"); const q = say("bee_currentword"); if (q === last0) same++; last0 = q; if (q.split(/[*+]/).length !== 2) bad.push(q); } check("Change: always another one, same difficulty and time", same === 0 && bad.length === 0 && say("bee_timer") === t0, [same, bad, t0, say("bee_timer")]);
press("bee_spell"); press("bee_lang"); check("Portuguese button", lit("bee_lang") === "1"); const words = new Set(); for (let i = 0; i < 600; i++) { press("bee_word_" + (1 + i % 3)); words.add(say("bee_currentword")); } check("Portuguese words", words.has("irmão") && words.has("exceção") && [...words].every((w) => w.length <= 15), words.size); console.log("   Portuguese words seen:", words.size);
press("bee_word_1"); while (say("bee_currentword") !== "irmão") press("bee_change"); press("bee_damage_more"); chat(P, "irmao"); press("bee_start"); press("bee_lang"); check("no language change while it runs", say("bee_currentword") === "irmão" && lit("bee_lang") === "1"); check("before the bell nothing counts", say("bee_input1").startsWith("_"));
chat(P, "irmao"); check("typing is off: chat is only chat", say("bee_input1").startsWith("_")); press("bee_typing"); chat(P, "Irmão"); chat(Q, "irma"); chat(O, "irmao"); check("typing on: chat fills the booth", lit("bee_typing") === "1" && say("bee_input1").startsWith("irmao") && say("bee_input2").startsWith("irma_"), [say("bee_input1"), say("bee_input2")]); run(16); check("right lives, wrong is hurt", P.hp === 100 && Q.hp === 75, [P.hp, Q.hp]); check("answer with accents", status(Q) === "Correct spelling: irmão", status(Q));
press("bee_math"); press("bee_word_3"); const a3 = String(eval(say("bee_currentword").slice(0, -1))); press("bee_start"); chat(P, " = " + a3 + "!"); run(30); check("maths in the chat", P.hp === 100 && Q.hp === 50, [P.hp, Q.hp]); round(); check("language and typing stay for the next round", lit("bee_lang") === "1" && lit("bee_typing") === "1"); press("bee_lang"); press("bee_word_1"); check("English again", /^[a-z ]+$/.test(say("bee_currentword")) && lit("bee_lang") === "0");

// tutorial page: every cell explains its own game. Players stand 40 units in front of the real buttons.
round(); const cells = [["Strafe Climb", 920, -656], ["Climb", 404, -656], ["Ice Climb", -108, -656], ["Water Race", -656, -264], ["Surf", -920, -32], ["No Jump", -656, 200], ["Lasers", -108, 588], ["Bunny Hop", 404, 588], ["Long Jump", 920, 588]], j = T(0, 0, 0, -690), k = T(1, 404, -656, -690); join(j, k); const wrongCell = [];
for (const [title, x, y] of cells) { j.o = { x, y, z: -690 }; run(0.1); press("tutorial", j); if (page(j) !== title || page(k)) wrongCell.push([title, page(j)]); press("tutorial", j); if (page(j)) wrongCell.push([title, "not closed"]); } check("each cell shows its own game, E again closes it", wrongCell.length === 0, wrongCell);
press("tutorial", j); j.keys = 128; run(3.2); check("holding E closes the page", page(j) === ""); j.keys = 0; press("tutorial", j); j.o.x -= 200; run(0.1); check("walking away closes it", page(j) === ""); press("tutorial", j); round(); check("new round closes it", page(j) === "");

// wall with all Colors pictures
const names = ["Line", "Circle", "Ladders", "Corners", "Jump", "Crouch", "Walk", "Run", "Look at", "Go to", "Color"], w = T(0, 1300, 1220, -511); join(w); const miss = []; const look = (y, z) => { const e = w.GetEyePosition(), dx = 1153 - e.x, dy = y - e.y, dz = z - e.z; w.eye = { yaw: Math.atan2(dy, dx) * 180 / Math.PI, pitch: -Math.atan2(dz, Math.hypot(dx, dy)) * 180 / Math.PI }; run(0.25); };
names.forEach((n, i) => { look(1140 + (i % 4) * 56, -352 - Math.floor(i / 4) * 56); if (help(w) !== "Colors: " + n) miss.push([n, help(w)]); }); check("looking at a picture explains it", miss.length === 0, miss); w.eye = { yaw: 0, pitch: 0 }; run(0.25); check("looking away hides it", help(w) === "", help(w)); look(1140, -200); check("wall above the pictures: nothing", help(w) === "");

const errors = W.log.filter((l) => /problem/.test(l)); check("no script errors", errors.length === 0, errors); console.log(failed ? `${failed} FAILED` : "all passed"); process.exitCode = failed ? 1 : 0;

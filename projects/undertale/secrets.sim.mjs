// Every secret from start to reward, played only with the !go names and what their hints say.
// node secrets.sim.mjs [PART]     PART 0-3 = a quarter of the tests, all_sims.sh runs them side by side
import { world, ok } from "./sim_world.mjs"; import fs from "node:fs";
const part = process.argv[2] === undefined ? undefined : Number(process.argv[2]); let count = 0;
const src = fs.readFileSync(new URL("undertale.js", import.meta.url), "utf8"), S = eval("({" + src.match(/const SECRETS = \{[^\n]*\n([\s\S]*?)\n\};/)[1] + "})");
const V = (x, y, z) => ({ x, y, z }), mid = b => [0, 1, 2].map(i => (b[i] + b[i + 3]) / 2), AIR = ["halo", "temmie", "taser"], LOW = ["pianogun"], used = new Set();
const T = (name, f) => { if (part !== undefined && count++ % 4 !== part) return; try { f(); } catch (x) { ok(`${name}: ${x.stack.split("\n").slice(0, 3).join(" ")}`, false); } };
function start(open = true) { const w = world([2]), [t] = w.players; w.tick(4); if (open) { w.chat(t, "!open"); w.tick(4); } return [w, t]; }
const go = (w, t, n) => { used.add(n); t.v = V(0, 0, 0); t.duck = LOW.includes(n); w.chat(t, "!go " + n); w.tick(.1); };
const aim = (w, t, name) => { const e = typeof name === "string" ? w.ent(name) : name; w.look(t, ...mid(w.script.boxOf(e))); w.tick(.1); t.keys.add("use"); w.tick(.05); };
const move = (w, t, to, seconds = .5) => { const a = { ...t.p }, n = Math.round(seconds * 64); for (let i = 1; i <= n; i++) { t.p = V(a.x + (to[0] - a.x) * i / n, a.y + (to[1] - a.y) * i / n, a.z + (to[2] - a.z) * i / n); w.tick(); } };
const have = (w, n) => w.script.ENTS.some(e => e && e.name === n && e.exists && (e.weapon || e.at3));
const inspect = (w, t) => { t.keys.add("look"); w.tick(.5); };

for (const [n, [x, y, z]] of Object.entries(S)) T(n, () => {         // the place itself
    const [w, t] = start(); go(w, t, n); const near = Math.hypot(t.p.x - x, t.p.y - y, t.p.z - z) < 1; t.hits = 0; w.tick(.5); const tall = LOW.includes(n) ? 53 : 71, at = (a, b, c) => V(x + a, y + b, z + c); let free = true;
    for (const [a, b] of [[0, 0], [15, 15], [-15, 15], [15, -15], [-15, -15]]) if (w.trace({ start: at(a, b, 1), end: at(a, b, tall) }, true).didHit) free = false;
    for (const c of [2, 30, tall - 1]) for (const s of [1, -1]) if (w.trace({ start: at(-15, -15 * s, c), end: at(15, 15 * s, c) }, true).didHit) free = false;
    const down = w.trace({ start: at(0, 0, 1), end: at(0, 0, -400) }, true), gap = z - down.end.z; ok(`!go ${n}: ${free ? "free" : "BLOCKED"}, floor ${down.didHit ? gap.toFixed(1) : "none"} below, hits ${t.hits}`, near && free && !t.hits && (AIR.includes(n) || down.didHit && gap >= 0 && gap < 12));
});
const five = (w, t) => { go(w, t, "rocket"); for (let i = 0; i < 5; i++) { aim(w, t, "rocketjump_button"); w.tick(1.2); } };
T("rocket", () => { const [w, t] = start(); five(w, t); go(w, t, "phrase"); w.chat(t, "notice me senpai thorgot"); w.tick(1); ok("rocket gun with the words", have(w, "rocket_jump_gun")); });
T("rocket 2", () => { const [w, t] = start(); five(w, t); go(w, t, "rocket2"); move(w, t, [505, 864, 55], .3); aim(w, t, "rocketjump_button2"); ok("second button from a jump", w.ent("rocketjump_button3").on); go(w, t, "rocket3"); move(w, t, [-876, 1688, 145]); w.tick(1); ok("rocket gun with the third button", have(w, "rocket_jump_gun")); });
T("vampire", () => { const [w, t] = start(); go(w, t, "vampire"); w.chat(t, "the blood is the life"); w.tick(1); ok("vampire gun", have(w, "vampire_gun")); });
T("confetti", () => { const [w, t] = start(); go(w, t, "confetti"); for (let i = 1; i < 7; i++) { const c = mid(w.script.boxOf(w.ent("stone_secret" + i))); move(w, t, [c[0], c[1], c[2] - 1], 1); } w.tick(9); move(w, t, [2806, -416, 1500], .1); w.tick(1); ok("confetti gun", have(w, "confetti_knife")); });
for (const [n, button, gun] of [["pianogun", "easy_climb_button", "decathlon_gun_template"], ["health1", "secret_healthshot", "secret_healthshot_shot"], ["health2", "secret_healthshot1", "secret_healthshot_shot1"], ["health3", "secret_healthshot2", "secret_healthshot_shot2"], ["health4", "secret_healthshot3", "secret_healthshot_shot3"], ["trash", "trashcan_button", "trashcan_smokegrenade"]])
    T(n, () => { const [w, t] = start(); go(w, t, n); const before = have(w, gun); if (n === "health2") { w.look(t, 1000, 4055, 600); w.tick(.1); t.keys.add("use"); w.tick(.05); } else aim(w, t, button); w.tick(1); ok(`${n}: the button gives it`, !before && have(w, gun)); });
T("five", () => { const [w, t] = start(); go(w, t, "fiveseven"); aim(w, t, "secret_fiveseven_button"); w.tick(6); go(w, t, "fiveseven2"); move(w, t, [-2508, 3651, 130], .4); w.tick(1); ok("five-seven", have(w, "secret_fiveseven")); });
T("cz", () => { const [w, t] = start(); w.tick(15);      // the cells clear the name of the player up to 13 s after the start
    go(w, t, "cz"); move(w, t, [-664, -1568, 52], .3); w.look(t, -640, -1568, 206); w.tick(.05); t.keys.add("use"); w.tick(.05); w.tick(1); go(w, t, "cz2"); aim(w, t, "disco_vent2"); w.tick(1); ok("cz75 with both buttons", have(w, "discovent_template")); const [w2, t2] = start(); go(w2, t2, "cz2"); aim(w2, t2, "disco_vent2"); w2.tick(1); ok("the second button alone gives nothing", !have(w2, "discovent_template")); });
T("temmie", () => { const [w, t] = start(); go(w, t, "temmie"); move(w, t, [1487.5, 4360, 237]); w.tick(1); ok("p250 of Temmie", have(w, "secret_p250_weapon")); });
T("ventgun", () => { const [w, t] = start(); go(w, t, "ventgun"); aim(w, t, "decathlon_vent_button"); w.tick(.2); ok("waiting place does not hurt", t.hp === 100); go(w, t, "ventgun2"); w.tick(33); move(w, t, [576, 1352, 515]); w.tick(1); ok("p250 of the vent", have(w, "decathlon_vent_weapon")); });
T("deagle", () => { const [w, t] = start(); go(w, t, "deagle"); move(w, t, [-57, 2944, 152]); w.tick(1); ok("deagle", have(w, "secret_deagle")); });
T("fire", () => { const [w, t] = start(); go(w, t, "fire"); w.look(t, 1000, 4055, 600); w.tick(.1); t.keys.add("use"); w.tick(.5); move(w, t, [1008, 4040, 507]); w.tick(1); ok("fire gun", have(w, "fire_weapon")); });
for (const [n, i] of [["halo", 466], ["scout", 315], ["pistol", 40], ["glock", 313], ["taser", 303], ["taser2", 314], ["longjump", 590]]) T(n, () => { const [w] = start(), e = w.script.ENTS[i], far = Math.hypot(e.o[0] - S[n][0], e.o[1] - S[n][1]); ok(`${n}: the gun is there, ${far.toFixed()} away`, e.exists && !!e.weapon && far < 80); });
T("corner", () => { const [w, t] = start(); go(w, t, "corner"); inspect(w, t); w.tick(1); ok("dodge corner", have(w, "dodge_secret_weapon")); });
T("cheese", () => { const [w, t] = start(); go(w, t, "cheese"); inspect(w, t); go(w, t, "mouse"); aim(w, t, "mousehole_button"); w.tick(1); ok("cheese", have(w, "cheese_weapon")); });
T("dog", () => { const [w, t] = start(); go(w, t, "dog"); w.tick(17); for (let i = 0; i < 3; i++) inspect(w, t); w.tick(1); ok("dog to hold", have(w, "model_dog_weapon")); });
T("flower", () => { const [w, t] = start(); go(w, t, "flower"); move(w, t, [2395, -531, 1]); w.tick(1); ok("echo flower", have(w, "echoflower_weapon")); });
T("nice", () => { const [w, t] = start(); let n = 0; for (const c of ["sans", "flowey", "dummy", "dog"]) { go(w, t, c); w.tick(7); ok(`${c} talks at !go ${c}`, w.ent("pacifist_counter").value === ++n); } });
T("vents", () => { for (const [n, b, x] of [["ventclimb", "armory_vent_climb", 2786], ["ventroulette", "armory_vent_roulette", 1536]]) { const [w, t] = start(); go(w, t, n); aim(w, t, b); w.tick(6); ok(`${n} takes you away`, Math.abs(t.p.x - x) < 5); } });
T("vent doors", () => { for (const [n, i, panel] of [["ventdisco", 1641], ["ventstrafe", 1643], ["paneldisco", 1639, 1638], ["panelstrafe", 1644, 1637]]) { const [w, t] = start(), e = w.script.ENTS[i]; go(w, t, n); if (panel) { aim(w, t, e); ok(`${n}: closed behind the panel`, !e.open); w.script.tell(w.script.ENTS[panel], "break"); w.tick(.2); } aim(w, t, e); w.tick(.5); ok(`${n}: the door opens`, !!e.open); } });
T("holes", () => { for (const [n, i, x] of [["hole1", 599, -3742], ["hole2", 1396, 472], ["hole3", 1400, -1984]]) { const [w, t] = start(), e = w.script.ENTS[i], c = mid(w.script.boxOf(e)); go(w, t, n); w.script.tell(e, "break"); move(w, t, [c[0], c[1], t.p.z]); for (let d = 0; d < 40 && Math.abs(t.p.x - x) > 5; d++) { t.p.z -= 5; w.tick(); } ok(`${n} takes you to x ${t.p.x.toFixed()}`, Math.abs(t.p.x - x) < 5); } });
T("cage", () => {
    const [w, t] = start(), e = w.ent("mettaton_weapon"), brush = n => w.script.named("mettaton_ex" + n).some(q => q.c === "func_brush" && q.on); w.tick(5); ok(`Mettaton stays in the cage (z ${e.at3[2].toFixed()})`, e.at3[2] > 500); go(w, t, "mettaton"); move(w, t, [-2066, -1568, 2]); w.tick(1); ok("nobody can take it from the cage", !e.owner);
    w.put(t, -2560, -1500, 3); for (let i = 0; i < 60 * 8 && !w.ent("mettaton_model_relay").on; i++) { const n = ["", 1, 2, 3, 4, 6].find(brush); if (n !== undefined) w.put(t, ...mid(w.script.boxOf(w.script.named("mettaton_ex" + n).find(q => q.c === "trigger_once") ?? e)).map((v, k) => (k === 2 ? v - 30 : v))); w.tick(.125); } ok("Mettaton talked", w.ent("mettaton_model_relay").on);
    w.press(t, "disco_button4"); w.put(t, 0, 0, 3000); w.tick(3); ok(`after button 4 it lies on the floor (z ${e.at3[2].toFixed(1)})`, e.at3[2] < 8); go(w, t, "mettaton"); move(w, t, [-2066, -1568, 2]); w.tick(.5); ok("and a prisoner wears it", e.owner?.slot === 0);
    w.round(); w.tick(3); ok("next round: back in the cage", w.ent("mettaton_weapon").at3[2] > 500 && !w.ent("mettaton_weapon").owner);
});

// ---- play test of 2026-12-25: these three did not work in the game
T("cheese on the table can be taken", () => {
    const [w, t] = start(); go(w, t, "cheese"); inspect(w, t); go(w, t, "mouse"); aim(w, t, "mousehole_button"); w.tick(1); const e = w.ent("cheese_weapon"), gap = () => { const g = e.weapon.GetAbsOrigin(); return Math.hypot(g.x - t.p.x, g.y - t.p.y, g.z - t.p.z); };
    ok("the cheese waits on the table", gap() > 30); w.put(t, -544, 1440, 1); w.tick(.3); ok(`touching the table brings it to the player (${gap().toFixed(0)} away)`, gap() < 12);
});
T("genocide with a knife: the ghost does not hide the real item", () => {
    const [w, t] = start(), me = () => w.script.people.get(t.ctl.GetPlayerSlot()), mid = b => [0, 1, 2].map(i => (b[i] + b[i + 3]) / 2); let ghost = false;
    for (const n of ["dog", "flowey", "dummy", "mettaton", "sans"]) { const tr = w.ent(`pacifist_${n}_trigger`); if (tr) { const b = w.script.boxOf(tr), c = mid(b); w.put(t, c[0], c[1], b[2] + 8); } for (let i = 0; i < (n === "sans" ? 30 : 20); i++) { w.script.tell(w.ent(`genocide_${n}_damage_filter`), "testactivator", "", me()); w.tick(.5); ghost ||= w.ent("neutral_c4").exists; } }
    const g = w.ent("genocide_c4"); ok("a slow genocide brings the ghost first", ghost); w.tick(6); ok("then only the genocide item is there", g.exists && !w.ent("neutral_c4").exists && !w.ent("neutral_c4_model").exists);
    const bomb = () => w.state.get("bomb_genocide_c4"); ok("its bomb is visible", bomb() === true); w.put(t, ...g.at3); w.tick(.4); ok("worn: fast, bomb hidden", g.owner === me() && me().speed === 1.2 && bomb() === false);
});
T("genocide with real shots: Mettaton only on his screens, the game says who is missing", () => {
    const [w, t] = start(), N = n => w.ent(`genocide_${n}_counter`).value, mid = b => [0, 1, 2].map(i => (b[i] + b[i + 3]) / 2), hit = e => { const c = e.brush ? mid(w.script.boxOf(e)) : [e.o[0], e.o[1], e.o[2] + 20]; w.put(t, c[0] + (c[0] < -2500 ? 40 : -40), c[1], Math.max(3, c[2] - 60)); w.cb.OnBulletImpact({ weapon: t.last, position: { x: c[0], y: c[1], z: c[2] }, hitEntity: { IsValid: () => true, GetEntityName: () => "e" + e.id } }); };
    t.pawn.GiveNamedItem("weapon_mag7");
    for (const [n, names] of [["dog", ["model_dog_standing", "model_dog_playingdead"]], ["flowey", ["model_flowey"]], ["dummy", ["model_gooddummy", "model_maddummy"]], ["sans", ["sans_button"]]]) for (let i = 0; i < 60 && N(n) < w.ent(`genocide_${n}_counter`).max; i++) { const e = names.map(x => w.ent(x)).find(x => x.exists && x.on); if (e) hit(e); w.tick(.2); }
    ok("four killed, the game names Mettaton", w.ent("genocide_counter").value === 4 && w.said.some(s => /GENOCIDE: 4 of 5.*Mettaton.* 0\/20/.test(s)) && !w.said.some(s => /4 of 5.*Sans/.test(s)));
    w.script.tell(w.ent("pacifist_mettaton_relay"), "trigger", "", w.script.people.get(t.ctl.GetPlayerSlot())); w.put(t, -2560, -1500, 3); w.tick(7); const g = w.ent("neutral_c4"); ok("he talked: the ghost is there", g.exists); w.put(t, ...g.at3); w.tick(.4); ok("worn, and the game says genocide is still possible", w.said.some(s => /still possible.*Mettaton/.test(s)));
    w.put(t, -2560, -1500, 3); for (let i = 0; i < 900 && N("mettaton") < 20; i++) { const b = w.script.ENTS.find(e => e && /^mettaton_button\d?$/.test(e.name) && e.exists && !e.locked); if (b) hit(b); else w.put(t, -2560, -1500, 3); w.tick(.2); }
    w.tick(1); const c = w.ent("genocide_c4"); ok(`Mettaton killed (${N("mettaton")}): genocide item, ghost gone`, c.exists && !w.ent("neutral_c4").exists); w.put(t, ...c.at3); w.tick(.4); ok("worn: fast, knives visible", c.owner && w.script.people.get(t.ctl.GetPlayerSlot()).speed === 1.2 && w.ent("knife_model").alpha === 255);
});
T("route items can be swapped", () => {
    const [w, t] = start(), me = () => w.script.people.get(t.ctl.GetPlayerSlot()), spawn = n => { w.script.tell(w.ent(n + "_template"), "forcespawn", "", me()); w.tick(.5); }, P = w.ent("pacifist_c4"), G = w.ent("genocide_c4");
    spawn("pacifist_c4"); w.put(t, ...P.at3); w.tick(.3); ok("pacifist worn", P.owner === me()); const heart = w.ent("pacifist_c4_hearts3"); w.put(t, -1500, 1040, 3); w.tick(.3); const m = mid(w.script.boxOf(heart)); ok(`the hearts go with the player (${m.map(Math.round)})`, Math.hypot(m[0] + 1500, m[1] - 1040) < 200);
    spawn("genocide_c4"); w.put(t, ...G.at3); w.tick(.3); ok("genocide replaces pacifist", G.owner === me() && !P.owner && !!P.at3); w.tick(4); ok("no swapping back and forth while standing there", G.owner === me());
    const k = w.ent("knife_model"); ok("the knives are visible and turn around the player", k.alpha === 255 && k.on && k.exists && w.inputs.some(i => i[1] === "e" + k.id && i[2] === "Enable") && Math.hypot(w.script.place(k).p[0] - t.p.x, w.script.place(k).p[1] - t.p.y) < 80);
    const a = w.script.place(k).p; w.tick(.3); const b = w.script.place(k).p; ok("they really move", Math.hypot(a[0] - b[0], a[1] - b[1]) > 10); w.put(t, -1500, 1040, 3); w.tick(.5); w.put(t, ...P.at3); w.tick(.3); ok("walking back takes pacifist again", P.owner === me());
});
T("vent panels break through the closed door", () => {
    for (const [n, door, panel, stand] of [["disco", 1639, 1638, [-3035, -1088, 177]], ["strafe", 1644, 1637, [-3744, 2372, 236]]]) {
        const [w, t] = start(), d = w.script.ENTS[door], p = w.script.ENTS[panel], [x, y, z] = mid(w.script.boxOf(d)); w.put(t, ...stand); t.pawn.GiveNamedItem("weapon_cz75a"); let shots = 0; while (p.exists && p.hp > 0 && shots < 20) { w.shoot(t, x, y, z, t.last); w.tick(.2); shots++; } ok(`${n}: CZ75 breaks the panel after ${shots} shots`, shots > 1 && shots < 20); w.tick(.3); ok(`${n}: the door is unlocked`, !d.locked);
        const [v, s] = start(), q = v.script.ENTS[panel], o = v.script.ENTS[door]; v.put(s, ...stand); v.look(s, x, y, z); s.pawn.GiveNamedItem("weapon_knife"); let cuts = 0; while (q.exists && q.hp > 0 && cuts < 20) { v.cb.OnKnifeAttack({ weapon: s.last }); v.tick(.5); cuts++; } ok(`${n}: the knife too, after ${cuts} cuts`, cuts > 1 && cuts < 20);
        const [u, r] = start(), wall = u.script.ENTS[panel]; u.put(r, ...stand); r.pawn.GiveNamedItem("weapon_cz75a"); u.shoot(r, x, y, z + 45, r.last); u.tick(.2); ok(`${n}: shots beside the panel do nothing`, wall.hp === 100);
    }
});

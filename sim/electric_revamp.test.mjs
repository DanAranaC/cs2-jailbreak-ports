// Simulated match for jail_electric.js. Copy this file as the starting point for another map's script.
import { W, Ent, Player, fire } from "cs_script/point_script";
let failed = 0;
const check = (what, ok, seen = "") => { console.log(ok ? "ok  " : "FAIL", what, ok ? "" : JSON.stringify(seen)); if (!ok) failed++; };
const near = (a, b, d = 2) => Math.abs(a - b) <= d;

const ball = new Ent({ name: "foot_ball_end" }); W.ents.push(ball);
const p = new Player(0); W.ctrl = [{ GetPlayerPawn: () => p }];
await import("./_script_under_test.js"); fire("OnActivate");
const run = (s) => { for (let i = 0; i < s * 64; i++) { W.t += 1 / 64; for (const c of "xyz") ball.o[c] += ball.v[c] / 64; ball.v.z -= 12.5; if (ball.o.z < 79) { ball.o.z = 79; ball.v.z = Math.abs(ball.v.z) * .5; } W.think(); } };
const knife = (attackType) => fire("OnKnifeAttack", { weapon: { GetOwner: () => p }, attackType });
const home = () => { ball.o = { x: -2764, y: -1024, z: 80 }; ball.v = { x: 0, y: 0, z: 0 }; p.o = { x: -2764, y: -1070, z: 64 }; p.v = { x: 0, y: 0, z: 0 }; W.t += 5; W.think(); };

home(); knife(1); check("left knife shoots forward", near(ball.v.y, 950) && ball.v.z > 50, ball.v);
home(); knife(2); check("right knife lobs", near(ball.v.y, 560) && near(ball.v.z, 520), ball.v);
home(); p.keys = 4; knife(1); p.keys = 0; run(.6); check("holding A curves left", ball.v.x < -50, ball.v);
home(); p.just = 128; W.think(); check("E pops the ball up", near(ball.v.z, 400), ball.v);
let pops = 0; for (let i = 0; i < 128; i++) { W.t += 1 / 64; ball.o = { x: -2764, y: -1024, z: 80 }; ball.v = { x: 0, y: 0, z: 0 }; W.think(); if (ball.v.z > 300) pops++; } p.just = 0;
check("E can be repeated about every 0.28 s", pops >= 6 && pops <= 8, pops);
home(); p.o.y = -1050; p.v = { x: 0, y: 250, z: 0 }; W.think(); check("running dribbles", near(ball.v.y, 300, 5), ball.v);
home(); ball.v = { x: 300, y: 0, z: 0 }; p.o.y = -1050; p.duck = true; W.think(); p.duck = false; check("CTRL stops the ball", near(ball.v.x, 30), ball.v);
home(); ball.o.z = 125; p.o.y = -1040; p.ground = false; W.think(); p.ground = true; check("header", ball.v.y > 600, ball.v);
home(); p.o.y = -1400; knife(1); check("too far away does nothing", ball.v.y === 0, ball.v);
home(); W.breakSpawn = true; ball.o = { x: -2764, y: -1860, z: 79 }; W.think(); check("goal resets the ball even if sounds and texts fail", near(ball.o.y, -1024) && ball.o.z === 75.2, ball.o); W.breakSpawn = false;
W.t += 5; p.o = { x: -300, y: 2650, z: 106 }; p.v = { x: 0, y: 0, z: 0 }; W.think(); check("trampoline", p.v.z === 955, p.v);
p.o = { x: -555, y: -1044, z: 110 }; p.hp = 50; W.t += 1; W.think(); check("bed heals", p.hp === 75, p.hp); p.hp = 100;

W.inputs.give_ak47({ activator: p }); p.w[0] = undefined; W.inputs.give_ak47({ activator: p }); const early = p.given.length; W.t += 5.1; W.inputs.give_ak47({ activator: p }); check("weapon cooldown", early === 1 && p.given.length === 2, p.given);
for (let i = 0; i < 5; i++) { const s = new Ent({ classname: "info_player_counterterrorist" }); s.o = { x: i * 60, y: 0, z: 64 }; W.ents.push(s); }
fire("OnPlayerReset", { player: p }); check("random spawn and knife", p.o.y === 0 && p.o.x % 60 === 0 && !!p.w[2], p.o);

const colors = ["red", "orange", "yellow", "green", "blue", "purple", "pink"]; const lamps = colors.map((c) => new Ent({ name: "disco_rainbow_" + c })); W.ents.push(...lamps); const lit = () => lamps.filter((l) => l.last === "Enable").length;
W.inputs.disco_on({}); W.t += .3; W.think(); check("disco lights two colors", lit() === 2, lit()); fire("OnRoundStart"); check("new round turns the disco off", lit() === 0, lit());
for (const e of ["OnActivate", "OnRoundStart", "OnPlayerJump"]) { W.wakes = 0; fire(e); check(e + " restarts the main loop", W.wakes > 0); }

for (const [name, x, y, axis, center, reach] of [["soccer_door", -1550, -930, "x", -1544, 20], ["armory_door", -490, -1300, "x", -496, 20], ["disco_door", -1100, -1596, "y", -1593.5, 21.5]]) {
    const d = new Ent({ name }); d.o.z = 235; W.ents.push(d); p.o = { x, y, z: 64 }; p.v = { x: 0, y: 0, z: 0 }; let touched = 0;
    for (let i = 0; i < 300; i++) { W.t += 1 / 64; d.o.z = Math.max(128, d.o.z - 100 / 64); if (Math.abs(p.o[axis] - center) < reach && d.o.z - 64 < p.o.z + 72) touched++; p.v[axis] *= .8; W.think(); for (const q of "xy") p.o[q] += p.v[q] / 64; }
    check(name + " pushes the player out before touching", touched === 0, touched); d.ok = false;
}
const pool = new Ent({ name: "pool_door" }); pool.o = { x: 482, y: 1999, z: -3 }; W.ents.push(pool);
for (const x of [476, 482, 490]) {
    pool.o.z = -3; p.o = { x, y: 2000, z: 64 }; W.t += .1; W.think(); check("open pool door leaves the player alone", p.o.x === x, p.o);
    for (let i = 0; i < 100; i++) { W.t += 1 / 64; pool.o.z = Math.min(130, pool.o.z + 100 / 64); W.think(); }
    check("closing pool door moves the player out", Math.abs(p.o.x - 482) >= 18 && Math.abs(p.o.x - 482) < 20, p.o);
}
p.o = { x: 464, y: 2000, z: 64 }; W.think(); check("standing against the closed pool door is fine", p.o.x === 464, p.o);
pool.o.z = 0; W.think(); p.o = { x: 482, y: 2000, z: 66 }; pool.o.z = -1; W.think(); check("walking over it while it opens is fine", p.o.x === 482, p.o);
const hurt = (inflictor) => W.cb.OnModifyPlayerDamage[0]({ player: p, damage: 100, damageTypes: 1, inflictor });
check("pool door never hurts", hurt(pool)?.abort === true); check("other damage still works", hurt(ball) === undefined && hurt(undefined) === undefined);
const errors = W.log.filter((l) => /problem|could not/.test(l) && !/spawn failed/.test(l)); check("no script errors", errors.length === 0, errors);
console.log(failed ? `${failed} FAILED` : "all passed"); process.exitCode = failed ? 1 : 0;

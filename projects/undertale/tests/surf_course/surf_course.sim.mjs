// node surf_course.sim.mjs : checks difficulty, timer, finish and !auto with a fake player. Run build_surf_course.py first
import fs from "node:fs";
const src = fs.readFileSync("C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_ramp_test/maps/scripts/surf_course2.js", "utf8").replace(/^import .*$/m, "");
let think, now = 0, said = [], fired = []; const cb = {}, errors = [], dt = 1 / 64;
const Instance = new Proxy({ GetGameTime: () => now, SetNextThink() {}, SetThink: f => think = f, DebugScreenText() {}, GetAllPlayerControllers: () => [ctl] }, { get: (t, k) => t[k] ?? (f => { cb[k] = f; }) });
const logs = []; const Console = { Log: t => { logs.push(t); if (/problem/.test(t)) errors.push(t); }, ServerCommand: c => said.push(c), SetConvar() {}, GetConvarNumber: () => 800 }, Entities = { FireInput: o => fired.push(`${o.input} ${o.name}`) };
const P = { p: { x: -608, y: 2840, z: 240 }, v: { x: 0, y: 0, z: 0 }, g: {} };
const pawn = { IsValid: () => true, IsAlive: () => true, IsNoclipping: () => false, GetAbsOrigin: () => ({ ...P.p }), GetAbsVelocity: () => ({ ...P.v }), GetGroundEntity: () => P.g, Teleport: o => { if (o.position) P.p = { ...o.position }; if (o.velocity) P.v = { ...o.velocity }; } };
const ctl = { GetPlayerPawn: () => pawn, GetPlayerSlot: () => 0 };
new Function("Instance", "Console", "Entities", src)(Instance, Console, Entities);
const ok = (name, c) => { console.log(c ? "ok  " : "FAIL", name); if (!c) process.exitCode = 1; }, tick = (n = 1, f = () => {}) => { for (let i = 0; i < n; i++) { f(); now += dt; think(); } }, chat = text => cb.OnPlayerChat({ player: ctl, text });
cb.OnRoundStart(); ok("round starts in super easy", fired.join() === "Disable surf_hardramp,Enable surf_supereasyramp,Enable surf_easyramp");
fired = []; chat("!hard"); ok("!hard switches the ramps", fired.join() === "Disable surf_supereasyramp,Disable surf_easyramp,Enable surf_hardramp"); chat("!easy");
tick(5); P.g = undefined; P.p = { x: -608, y: 3200, z: 100 }; tick(64 * 20); P.p = { x: -2200, y: 6600, z: -3311 }; said = []; tick(2);
ok("finish: place 1, about 20 s, moved to the winner place: " + said[0], /FINISH easy: place 1, time 20\.\d s/.test(said[0]) && P.p.x === -928 && P.p.z === 518);
tick(5); P.p = { x: -608, y: 3200, z: 100 }; tick(5); P.p = { ...{ x: -608, y: 2840, z: 240 } }; said = []; tick(2); ok("falling into lava ends the run", /fell/.test(said.join()));
const ride = (airTicks) => { chat("!r"); P.p = { x: 600, y: 4950, z: -800 }; P.v = { x: 1300, y: 0, z: 0 }; P.g = undefined; const slide = () => { P.v.z -= 300 * dt; }, air = () => { P.v.z -= 800 * dt; };
    tick(30, slide); if (airTicks) { tick(airTicks, air); tick(8, slide); } said = []; logs.length = 0; P.v.x -= 90; tick(1, slide); };
ride(0); ok("loss while sliding is counted, with detail", /SPEED LOSS [89]\d/.test(said.join()) && logs.some(x => /DETAIL .*NOW/.test(x)));
ride(4); ok("loss right after a jump is only logged as a landing", !said.length && logs.some(x => /LANDING .* 4 of the last 16/.test(x)));
for (const d of ["supereasy", "easy", "hard"]) {
    chat("!" + d); said = []; chat("!auto"); let n = 0;
    while (!said.some(x => /finished/.test(x)) && n++ < 1e5) tick(1, () => { P.v.z -= 460 * dt; });
    ok(`${said[0].slice(4, 60)} | ${said.at(-1).slice(4)}`, / 0 STOPS, 0 speed losses/.test(said.at(-1)));
}
ok("player is back at the start", P.p.y === 2840); ok("no script errors " + errors, !errors.length);

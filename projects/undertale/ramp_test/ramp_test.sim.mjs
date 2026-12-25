// node ramp_test.sim.mjs : checks the counter and !auto with a fake player on a perfect ramp. Run build_ramp_test.py first (it fills in the joints)
import fs from "node:fs";
const src = fs.readFileSync("C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_ramp_test/maps/scripts/ramp_test2.js", "utf8").replace(/^import .*$/m, "").replaceAll("export function", "function");
let think, now = 0, said = []; const cb = {};
const Instance = new Proxy({ GetGameTime: () => now, SetNextThink() {}, SetThink: f => think = f, DebugScreenText() {}, GetAllPlayerControllers: () => [ctl] }, { get: (t, k) => t[k] ?? (f => { cb[k] = f; }) });
const errors = []; const Console = { Log: t => { if (/problem/.test(t)) errors.push(t); }, ServerCommand: c => said.push(c), SetConvar() {}, GetConvarNumber: () => 800 };
const P = { p: { x: -640, y: 0, z: 564 }, v: { x: 0, y: 0, z: 0 }, g: {} };
const pawn = { IsValid: () => true, IsAlive: () => true, IsNoclipping: () => false, GetAbsOrigin: () => ({ ...P.p }), GetAbsVelocity: () => ({ ...P.v }), GetGroundEntity: () => P.g, Teleport: o => { if (o.position) { P.p = { ...o.position }; P.g = {}; } P.v = { ...o.velocity }; } };
const ctl = { GetPlayerPawn: () => pawn, GetPlayerSlot: () => 0 };
const api = new Function("Instance", "Console", src + "; return { probes, STATIONS, LANES };")(Instance, Console);
const dt = 1 / 64, tick = (f, n) => { for (let i = 0; i < n; i++) { f(i); P.p.x += P.v.x * dt; P.p.z += P.v.z * dt; now += dt; think(); } };
const ok = (name, c) => { console.log(c ? "ok  " : "FAIL", name); if (!c) process.exitCode = 1; };
const fall = () => { P.v.z -= 800 * dt; }, slide = () => { P.v.z -= 460 * dt; P.v.x += 2; };
function run(y, bug) {
    P.p = { x: -400, y, z: 480 }; P.v = { x: 250, y: 0, z: 0 }; P.g = undefined; said = [];
    tick(fall, 20); P.v.x -= 60; P.v.z += 200;       // hard landing: must NOT count
    tick(slide, 40); if (bug) P.v.x -= 150; tick(slide, 40); tick(fall, 200); return said.join("\n");
}
let r = run(1800, false); ok("landing is not counted, player returned to lane 1", !/SPEED LOSS/.test(r) && /Lane 1.*speed losses 0/.test(r) && P.p.y === 1800 && P.p.x === -640);
r = run(0, true); ok("sudden loss counted once in lane 3", (r.match(/SPEED LOSS/g) || []).length === 1 && /Lane 3.*speed losses 1/.test(r));
said = []; cb.OnPlayerChat({ player: ctl, text: "!score" }); ok("!score lists 5 lanes", said.length === 5 && /1 speed losses/.test(said[2]));
// --- !auto on a frictionless ramp made of the same planes
const { probes, STATIONS, LANES } = api, planes = STATIONS.slice(1).flatMap((b, i) => [-1, 1].map(side => {
    const a = STATIONS[i], d = [b[0] - a[0], 0, b[1] - a[1]], e = [b[2] - b[0], side * 192, b[3] - b[1]];
    let n = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]; const l = Math.hypot(...n) * Math.sign(n[2]); n = n.map(x => x / l);
    return { side, n, w: n[0] * b[0] + n[2] * b[1], out: 16 * Math.abs(n[0]) + 16 * Math.abs(n[1]) };
}));
const gap = (p, lane, side) => Math.min(...planes.filter(q => q.side === side).map(q => q.n[0] * p.x + q.n[1] * (p.y - LANES[lane].y) + q.n[2] * p.z - q.w - q.out));
const L = probes(), g = L.map(q => gap(q.position, q.lane, q.side));
ok(`${L.length} launches start outside the ramp, gap ${Math.min(...g).toFixed(2)} to ${Math.max(...g).toFixed(2)}`, Math.min(...g) > 0.2 && Math.max(...g) < 6);
function auto(stopAt) {
    said = []; cb.OnPlayerChat({ player: ctl, text: "!auto" }); let n = 0;
    while (!said.some(x => /finished/.test(x)) && n++ < 5e4) {
        now += dt; think(); const lane = LANES.findIndex(l => Math.abs(l.y - P.p.y) < 400), side = Math.sign(P.p.y - LANES[lane].y);
        P.v.z -= 800 * dt;
        for (const q of planes) if (q.side === side) { const at = { x: P.p.x + P.v.x * dt, y: P.p.y + P.v.y * dt, z: P.p.z + P.v.z * dt }, dist = q.n[0] * at.x + q.n[1] * (at.y - LANES[lane].y) + q.n[2] * at.z - q.w - q.out, into = q.n[0] * P.v.x + q.n[1] * P.v.y + q.n[2] * P.v.z; if (dist < 0 && into < 0) { P.v.x -= q.n[0] * into; P.v.y -= q.n[1] * into; P.v.z -= q.n[2] * into; } }
        P.p.x += P.v.x * dt; P.p.y += P.v.y * dt; P.p.z += P.v.z * dt;
        if (stopAt && lane === stopAt.lane && P.p.x > stopAt.x && P.p.x < stopAt.x + 40) P.v = { x: 0, y: 0, z: 0 };
    }
    console.log("     " + (n / 64).toFixed(0) + " s | " + said.slice(-5).join("\n     ")); return said.slice(-5);
}
r = auto(); ok("perfect ramp: no stops, no losses", r.every(x => / 0 STOPS, 0 speed losses/.test(x)));
ok("nearly every launch touches the ramp", r.every(x => { const m = x.match(/(\d+) launches, (\d+) on/); return m[2] / m[1] > 0.95; }));
r = auto({ lane: 1, x: 110 }); ok("a stop put in lane 2 is counted only there", r.filter(x => !/ 0 STOPS/.test(x)).length === 1 && !/ 0 STOPS/.test(r[1]));
ok("no script errors " + errors.join(), !errors.length);

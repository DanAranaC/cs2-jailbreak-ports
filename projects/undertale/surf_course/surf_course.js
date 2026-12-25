// The surf game of jb_undertale for CS2: difficulty, run timer, winner places, plus a counter for ramp bugs and !auto.
import { Instance, Console, Entities } from "cs_script/point_script";

const START = { position: { x: -608, y: 2840, z: 240 }, angles: { pitch: 0, yaw: 90, roll: 0 }, velocity: { x: 0, y: 0, z: 0 } };
const WINNER_PLACES = [{ x: -928, y: 3000, z: 518 }, { x: -928, y: 2936, z: 398 }, { x: -928, y: 2872, z: 318 }, { x: -928, y: 2808, z: 239 }];
const FINISH = { x: [-2275, -2120], y: [6100, 7180], z: [-3316, -3200] };
const GATE_Y = 3045;        // the run starts when the player leaves the platform
const DIFFICULTIES = {      // same as the relays of the original map
    supereasy: { bit: 1, on: ["surf_supereasyramp", "surf_easyramp"], off: ["surf_hardramp"] },
    easy: { bit: 2, on: ["surf_easyramp"], off: ["surf_supereasyramp", "surf_hardramp"] },
    hard: { bit: 4, on: ["surf_hardramp"], off: ["surf_supereasyramp", "surf_easyramp"] },
};
const SETTINGS = {
    sv_airaccelerate: 300,  // value from the original map's cfg
    sv_enablebunnyhopping: true, sv_falldamage_scale: 0, sv_jump_precision_enable: false, sv_surf_sounds: true,
    mp_freezetime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, bot_quota: 0,
};
const LAUNCHES = /*LAUNCHES*/[];     // filled in by build_surf_course.py
const LOSS = 25, SLIDE_TICKS = 6, IGNORE_TICKS = 3, SPEEDS = [500, 1000];

let difficulty = "supereasy", winners = 0, auto = null;
const state = new Map(), reported = new Set();
const speedOf = v => Math.hypot(v.x, v.y, v.z);
const where = p => `x ${p.x.toFixed(0)} y ${p.y.toFixed(0)} z ${p.z.toFixed(0)}`;
const inside = (p, b) => p.x > b.x[0] && p.x < b.x[1] && p.y > b.y[0] && p.y < b.y[1] && p.z > b.z[0] && p.z < b.z[1];
function safely(what, action) {
    try { action(); } catch (error) {
        if (!reported.has(what)) Console.Log(`surf: ${what} problem: ${error}`);
        reported.add(what);
    }
}
function say(text) { Console.Log(`surf: ${text}`); Console.ServerCommand(`say ${text}`); }

function apply(name) {
    difficulty = name; winners = 0; const d = DIFFICULTIES[name];
    for (const n of d.off) Entities.FireInput({ name: n, input: "Disable" });
    for (const n of d.on) Entities.FireInput({ name: n, input: "Enable" });
}
function setup() { for (const [name, value] of Object.entries(SETTINGS)) safely(name, () => Console.SetConvar(name, value)); }
function toStart(pawn, slot) { state.delete(slot); pawn.Teleport(START); }

function track(pawn, slot, now, gravity) {
    const p = pawn.GetAbsOrigin(), v = pawn.GetAbsVelocity(), speed = speedOf(v);
    let s = state.get(slot);
    if (!s) state.set(slot, s = { v, speed, time: now, slide: 0, top: 0, bugs: 0, start: 0, log: [] });
    const dt = now - s.time;
    if (dt > 0) {
        const onStart = p.y < GATE_Y && p.z > 200;
        if (onStart) { if (s.start) { s.start = 0; say(`fell, top speed ${Math.round(s.top)}`); } s.top = 0; s.bugs = 0; s.slide = 0; }
        else if (!s.start) s.start = now;
        const touching = !onStart && !pawn.GetGroundEntity() && Math.abs((v.z - s.v.z) + gravity * dt) > 2, lost = s.speed - speed;
        if (s.slide >= SLIDE_TICKS && lost > LOSS && !onStart && !pawn.IsNoclipping()) {
            // in the air shortly before = the player landed on the ramp, which costs speed in every game
            const air = s.log.filter(t => t.air).length, text = `${Math.round(lost)} (${Math.round(s.speed)} to ${Math.round(speed)}) ${difficulty}, ${where(p)}`;
            s.slide = 0;
            if (air) Console.Log(`surf: LANDING ${text}, ${air} of the last ${s.log.length} ticks in the air`);
            else { s.bugs++; say(`SPEED LOSS ${text}`); }
            const row = (q, w) => `${where(q)} v ${w.x.toFixed(0)} ${w.y.toFixed(0)} ${w.z.toFixed(0)}`;
            Console.Log(`surf: DETAIL ${s.log.slice(-4).map(t => row(t.p, t.v)).join(" | ")} | NOW ${row(p, v)}`);
        } else s.slide = touching ? s.slide + 1 : 0;
        s.log.push({ p, v, air: !touching }); if (s.log.length > 16) s.log.shift();
        s.top = Math.max(s.top, speed); s.v = v; s.speed = speed; s.time = now;
        if (s.start && inside(p, FINISH)) {
            const place = Math.min(winners++, WINNER_PLACES.length - 1);
            say(`FINISH ${difficulty}: place ${winners}, time ${(now - s.start).toFixed(1)} s, top speed ${Math.round(s.top)}, speed losses ${s.bugs}`);
            state.delete(slot); pawn.Teleport({ position: WINNER_PLACES[place], angles: { pitch: 0, yaw: 0, roll: 0 }, velocity: { x: 0, y: 0, z: 0 } }); return;
        }
    }
    const time = s.start ? (now - s.start).toFixed(1) : "0.0";
    Instance.DebugScreenText({ text: `${difficulty}   speed ${Math.round(speed)}   top ${Math.round(s.top)}   time ${time}`, x: 760, y: 130, duration: 0.05 });
}

// ---- !auto : launch the player over every ramp joint of the current difficulty
function startAuto(slot) {
    const bit = DIFFICULTIES[difficulty].bit, list = LAUNCHES.filter(q => q.m & bit).flatMap(q => SPEEDS.map(speed => ({ ...q, speed, ticks: Math.min(18, Math.ceil(140 / speed * 64)) })));
    auto = { slot, list, i: 0, tick: -1, stop: 0, loss: 0, touched: 0, last: 0, vz: 0, touch: false };
    say(`AUTO TEST ${difficulty}: ${list.length} launches, about ${Math.ceil(list.reduce((a, q) => a + q.ticks + 1, 0) / 64)} seconds. Do not press anything. Write !stop to end it`);
}
function finishAuto(pawn, message) {
    say(`${message} ${difficulty}: ${auto.i} launches, ${auto.touched} on ramp, ${auto.stop} STOPS, ${auto.loss} speed losses`);
    const slot = auto.slot; auto = null; toStart(pawn, slot);
}
function autoTick(pawn, gravity) {
    const q = auto.list[auto.i];
    if (!q) return finishAuto(pawn, "AUTO TEST finished");
    if (auto.tick < 0) {
        const velocity = { x: q.d[0] * q.speed, y: q.d[1] * q.speed, z: q.d[2] * q.speed };
        pawn.Teleport({ position: { x: q.p[0], y: q.p[1], z: q.p[2] }, angles: { pitch: 0, yaw: 0, roll: 0 }, velocity });
        auto.tick = 0; auto.last = q.speed; auto.vz = velocity.z; auto.touch = false; return;
    }
    auto.tick++;
    const p = pawn.GetAbsOrigin(), v = pawn.GetAbsVelocity(), speed = speedOf(v), lost = auto.last - speed;
    if (Math.abs(v.z - auto.vz + gravity / 64) > 2) auto.touch = true;
    let end = auto.tick >= q.ticks;
    if (auto.tick > IGNORE_TICKS && lost > LOSS) {
        const stop = speed < 50; if (stop) auto.stop++; else auto.loss++;
        Console.Log(`surf: AUTO ${stop ? "STOP" : "LOSS"} ${difficulty} ramp ${q.id} height ${q.h} speed ${Math.round(auto.last)} to ${Math.round(speed)} at ${where(p)}`);
        end = true;
    }
    auto.last = speed; auto.vz = v.z;
    if (end) { if (auto.touch) auto.touched++; auto.i++; auto.tick = -1; }
    else pawn.Teleport({ velocity: { x: v.x + q.u[0], y: v.y + q.u[1], z: v.z } });    // like holding A or D into the ramp
}

function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    const now = Instance.GetGameTime();
    Instance.SetNextThink(now);
    const gravity = Console.GetConvarNumber("sv_gravity") ?? 800;
    for (const controller of Instance.GetAllPlayerControllers()) safely("track", () => {
        const pawn = controller?.GetPlayerPawn();
        if (!pawn?.IsValid() || !pawn.IsAlive()) return;
        const slot = controller.GetPlayerSlot();
        if (auto?.slot === slot) {
            Instance.DebugScreenText({ text: `AUTO TEST ${auto.i} / ${auto.list.length}`, x: 760, y: 130, duration: 0.05 });
            autoTick(pawn, gravity);
        } else track(pawn, slot, now, gravity);
    });
});
Instance.OnActivate(() => { wake(); setup(); safely("difficulty", () => apply(difficulty)); });
Instance.OnRoundStart(() => { wake(); setup(); state.clear(); auto = null; safely("difficulty", () => apply(difficulty)); });
Instance.OnPlayerReset(() => wake());
Instance.OnPlayerChat(({ player, text }) => safely("chat", () => {
    const word = text.trim().toLowerCase(), pawn = player?.GetPlayerPawn(), slot = player?.GetPlayerSlot();
    if (!pawn) return;
    if (word.startsWith("!") && DIFFICULTIES[word.slice(1)] && !auto) {
        apply(word.slice(1)); say(`difficulty: ${difficulty}`);
        for (const c of Instance.GetAllPlayerControllers()) { const q = c?.GetPlayerPawn(); if (q?.IsValid() && q.IsAlive()) toStart(q, c.GetPlayerSlot()); }
    }
    if (word === "!r" && !auto) toStart(pawn, slot);
    if (word === "!auto" && !auto) startAuto(slot);
    if (word === "!stop" && auto) finishAuto(pawn, "AUTO TEST ended early");
}));
Instance.OnScriptReload({ before: () => difficulty, after: memory => { wake(); setup(); safely("difficulty", () => apply(DIFFICULTIES[memory] ? memory : difficulty)); } });

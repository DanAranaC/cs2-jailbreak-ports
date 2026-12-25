// Surf ramp test for jb_undertale: 5 lanes, speed meter, a counter for sudden speed loss (ramp bugs), and !auto: the script launches the player at every joint of the ramp.
import { Instance, Console } from "cs_script/point_script";

const LANES = [{ y: 1800, name: "1 original pieces" }, { y: 900, name: "2 smooth clip" }, { y: 0, name: "3 convex hulls" }, { y: -900, name: "4 fine clip" }, { y: -1800, name: "5 fine hulls" }];
const STATIONS = /*STATIONS*/[];   // joints of the ramp: ridge x, ridge z, edge x, edge z. Filled in by build_ramp_test.py
const START = { x: -640, z: 564 };
const RAMP_START_X = -480, RAMP_END_X = 2048, FALL_Z = -250;
const LOSS = 25;            // units/s lost in ONE tick while already sliding = counted as a bug
const SLIDE_TICKS = 6;      // must have been sliding this long, so a landing is not counted

const SETTINGS = {
    sv_airaccelerate: 300,  // value from the original map's cfg
    sv_enablebunnyhopping: true,
    sv_falldamage_scale: 0,
    sv_jump_precision_enable: false,
    sv_surf_sounds: true,
    mp_freezetime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0,
    bot_quota: 0,
};

const total = LANES.map(() => ({ runs: 0, finished: 0, bugs: 0, worst: 0 }));
const state = new Map();
const speedOf = v => Math.hypot(v.x, v.y, v.z);
const reported = new Set();
function safely(what, action) {
    try { action(); } catch (error) {
        if (!reported.has(what)) Console.Log(`ramp_test: ${what} problem: ${error}`);
        reported.add(what);
    }
}
function say(text) { Console.Log(`ramp_test: ${text}`); Console.ServerCommand(`say ${text}`); }

export function laneOf(y) { let best = 0; LANES.forEach((l, i) => { if (Math.abs(y - l.y) < Math.abs(y - LANES[best].y)) best = i; }); return best; }

function settings() {
    for (const [name, value] of Object.entries(SETTINGS)) safely(name, () => Console.SetConvar(name, value));
}

function summary() {
    LANES.forEach((l, i) => { const t = total[i]; say(`Lane ${l.name}: ${t.runs} runs, ${t.finished} to the end, ${t.bugs} speed losses, worst ${Math.round(t.worst)}`); });
}

function endRun(pawn, slot, s, lane) {
    if (s.run) {
        const t = total[lane]; t.runs++; if (s.finished) t.finished++;
        say(`Lane ${LANES[lane].name}: ${s.finished ? "END REACHED" : "fell off"}, top speed ${Math.round(s.top)}, speed losses ${s.bugs}`);
    }
    state.delete(slot);
    pawn.Teleport({ position: { x: START.x, y: LANES[lane].y, z: START.z }, angles: { pitch: 0, yaw: 0, roll: 0 }, velocity: { x: 0, y: 0, z: 0 } });
}

function track(pawn, slot, now, gravity) {
    const p = pawn.GetAbsOrigin(), v = pawn.GetAbsVelocity(), speed = speedOf(v), lane = laneOf(p.y);
    let s = state.get(slot);
    if (!s) state.set(slot, s = { v, speed, time: now, slide: 0, bugs: 0, top: 0, run: false, finished: false });
    const dt = now - s.time;
    if (dt > 0) {
        const ground = pawn.GetGroundEntity(), onRampX = p.x > RAMP_START_X && p.x < RAMP_END_X + 16;
        // free fall changes vertical speed by exactly gravity. Any other change while not on ground = touching the ramp
        const touching = !ground && onRampX && Math.abs((v.z - s.v.z) + gravity * dt) > 2;
        const lost = s.speed - speed;
        if (s.slide >= SLIDE_TICKS && lost > LOSS && !pawn.IsNoclipping()) {
            s.bugs++; total[lane].bugs++; total[lane].worst = Math.max(total[lane].worst, lost);
            say(`SPEED LOSS ${Math.round(lost)} (${Math.round(s.speed)} to ${Math.round(speed)}) lane ${lane + 1}, ${where(p, lane)}`);
            s.slide = 0;
        } else s.slide = touching ? s.slide + 1 : 0;
        if (touching) s.run = true;
        if (s.run) { s.top = Math.max(s.top, speed); if (p.x > RAMP_END_X) s.finished = true; }
        s.v = v; s.speed = speed; s.time = now;
    }
    Instance.DebugScreenText({ text: `lane ${lane + 1}   speed ${Math.round(speed)}   top ${Math.round(s.top)}   losses ${s.bugs}`, x: 760, y: 130, duration: 0.05 });
    if (p.z < FALL_Z) endRun(pawn, slot, s, lane);
}

const where = (p, lane) => `x ${p.x.toFixed(1)} side ${(p.y - LANES[lane].y).toFixed(1)} z ${p.z.toFixed(1)}`;

// ---- !auto : launch the player along the ramp at every joint, both sides, several heights and speeds
const HEIGHTS = [0.3, 0.5, 0.7, 0.9, 1.02], SPEEDS = [500, 1000], BEFORE = 60, PUSH = 30, PROBE_TICKS = 14, IGNORE_TICKS = 3;
let auto = null;

export function probes() {
    const list = [];
    for (let lane = 0; lane < LANES.length; lane++) for (let joint = 1; joint < STATIONS.length - 1; joint++) for (const side of [-1, 1]) for (const h of HEIGHTS) for (const speed of SPEEDS) {
        const at = i => { const [rx, rz, ex, ez] = STATIONS[i]; return { x: rx + (ex - rx) * h, z: rz + (ez - rz) * h }; };
        const a = at(joint - 1), b = at(joint), len = Math.hypot(b.x - a.x, b.z - a.z), d = { x: (b.x - a.x) / len, z: (b.z - a.z) / len };
        // surface normal = ramp direction x line from ridge to edge
        const [rx, rz, ex, ez] = STATIONS[joint], e = { x: ex - rx, y: side * 192, z: ez - rz };
        let n = { x: -d.z * e.y, y: d.z * e.x - d.x * e.z, z: d.x * e.y }; const l = Math.hypot(n.x, n.y, n.z) * Math.sign(n.z); n = { x: n.x / l, y: n.y / l, z: n.z / l };
        const lift = (16 * Math.abs(n.x) + 16 * Math.abs(n.y) + 2) / n.z;   // the player is a box 32 wide, origin at the feet
        list.push({ lane, joint, side, h, speed, position: { x: b.x - d.x * BEFORE, y: LANES[lane].y + side * 192 * h, z: b.z - d.z * BEFORE + lift }, velocity: { x: d.x * speed, y: 0, z: d.z * speed } });
    }
    return list;
}

function startAuto(slot) {
    auto = { slot, list: probes(), i: 0, tick: -1, last: 0, result: LANES.map(() => ({ done: 0, touched: 0, loss: 0, stop: 0, joints: {} })) };
    say(`AUTO TEST: ${auto.list.length} launches, about ${Math.ceil(auto.list.length * (PROBE_TICKS + 1) / 64 / 60)} minutes. Do not press anything. Write !stop to end it`);
}

function finishAuto(pawn, message) {
    say(message);
    auto.result.forEach((r, i) => say(`AUTO lane ${LANES[i].name}: ${r.done} launches, ${r.touched} on ramp, ${r.stop} STOPS, ${r.loss} speed losses. Joints ${JSON.stringify(r.joints)}`));
    auto = null; state.clear();
    pawn.Teleport({ position: { x: START.x, y: 0, z: START.z }, velocity: { x: 0, y: 0, z: 0 } });
}

function autoTick(pawn, gravity) {
    const q = auto.list[auto.i], r = auto.result[q.lane];
    if (auto.tick < 0) {
        pawn.Teleport({ position: q.position, angles: { pitch: 0, yaw: 0, roll: 0 }, velocity: q.velocity });
        auto.tick = 0; auto.last = q.speed; auto.vz = q.velocity.z; auto.touch = false; return;
    }
    auto.tick++;
    const p = pawn.GetAbsOrigin(), v = pawn.GetAbsVelocity(), speed = speedOf(v), lost = auto.last - speed;
    if (Math.abs(v.z - auto.vz + gravity / 64) > 2) auto.touch = true;
    let end = auto.tick >= PROBE_TICKS;
    if (auto.tick > IGNORE_TICKS && lost > LOSS) {
        const stop = speed < 50; if (stop) r.stop++; else r.loss++;
        r.joints[q.joint] = (r.joints[q.joint] ?? 0) + 1;
        Console.Log(`ramp_test: AUTO ${stop ? "STOP" : "LOSS"} lane ${q.lane + 1} joint ${q.joint} height ${q.h} speed ${Math.round(auto.last)} to ${Math.round(speed)} at ${where(p, q.lane)}`);
        end = true;
    }
    auto.last = speed;
    if (end) {
        r.done++; if (auto.touch) r.touched++;
        auto.i++; auto.tick = -1;
        if (auto.i >= auto.list.length) finishAuto(pawn, "AUTO TEST finished");
    } else {
        const push = { x: v.x, y: v.y - q.side * PUSH, z: v.z };   // like holding A or D into the ramp
        auto.last = speed; auto.vz = v.z; pawn.Teleport({ velocity: push });
    }
}

function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    const now = Instance.GetGameTime();
    Instance.SetNextThink(now);
    const gravity = Console.GetConvarNumber("sv_gravity") ?? 800;
    for (const controller of Instance.GetAllPlayerControllers()) safely("track", () => {
        const pawn = controller?.GetPlayerPawn();
        if (!pawn?.IsValid() || !pawn.IsAlive()) return;
        if (auto?.slot === controller.GetPlayerSlot()) {
            Instance.DebugScreenText({ text: `AUTO TEST ${auto.i} / ${auto.list.length}   lane ${auto.list[auto.i].lane + 1}`, x: 760, y: 130, duration: 0.05 });
            autoTick(pawn, gravity);
        } else track(pawn, controller.GetPlayerSlot(), now, gravity);
    });
});
Instance.OnActivate(() => { wake(); settings(); });
Instance.OnRoundStart(() => { wake(); settings(); state.clear(); auto = null; });
Instance.OnPlayerReset(() => wake());
Instance.OnPlayerChat(({ player, text }) => safely("chat", () => {
    const word = text.trim().toLowerCase();
    if (word === "!score") summary();
    if (word === "!auto" && !auto && player) startAuto(player.GetPlayerSlot());
    if (word === "!stop" && auto && player?.GetPlayerPawn()) finishAuto(player.GetPlayerPawn(), "AUTO TEST ended early");
}));
Instance.OnScriptReload({ after: () => { wake(); settings(); } });

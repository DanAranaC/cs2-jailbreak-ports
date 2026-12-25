
// ---- surf ramps in the real engine: bots slide over every joint. python projects/arcade/surf.py test   then   bash projects/arcade/tests/engine_test.sh projects/arcade/tests/engine_surf_now.js 100
{ const LAUNCHES = /*LAUNCHES*/[]; const SPEEDS = /*SPEEDS*/[500, 1000, 1500], MODE = { 1: "easy", 2: "medium", 4: "hard" };
const log = (...x) => Console.Log("ETEST " + x.map((v) => typeof v === "string" ? v : JSON.stringify(v)).join(" ")), len = (v) => Math.hypot(v.x, v.y, v.z);
const bots = () => [...Array(64).keys()].map((i) => Instance.GetPlayerController(i)?.GetPlayerPawn()).filter((p) => p?.IsValid() && p.IsAlive());
let base, ready = false, phase = 0, wait = 0, todo = [], total, runs = []; const blocked = new Set(); const order = [1, 2, 4];
const next = (now) => { const m = order[phase]; if (!m) { log("done"); phase = 99; return; } for (const [b, n] of [[1, "easy"], [2, "medium"], [4, "hard"]]) tell(`surf_${n}brush`, b === m ? "Enable" : "Disable"); todo = SPEEDS.flatMap((s) => LAUNCHES.filter((q) => q.m === m).map((q) => ({ ...q, s }))); todo = todo.map((q, i) => [i * 7919 % 10007, q]).sort((x, y) => x[0] - y[0]).map((x) => x[1]); total = { launches: todo.length, onRamp: 0, blocked: 0, stops: 0, losses: 0 }; wait = now + 0.5; };
const orig = updateSecrets; updateSecrets = (p, now) => { orig(p, now); try { step(now); } catch (e) { log("ERR", String(e)); } };
function step(now) {
    if (base === undefined) { base = now; for (const c of ["bot_join_after_player 0", "bot_quota_mode normal", "bot_quota 10", "bot_stop 1", "mp_warmup_end", "mp_ignore_round_win_conditions 1", "mp_solid_teammates 0", "bot_dont_shoot 1"]) Instance.ServerCommand(c); return; }
    if (now - base < 14 || phase > 9) return;
    if (!ready) { ready = true; runs = bots().map((pawn) => ({ pawn })); log("bots", runs.length); next(now); return; }
    if (now < wait) return;
    for (const r of runs) {
        const pawn = r.pawn; if (!pawn.IsValid() || !pawn.IsAlive()) { if (r.q) { todo.push(r.q); r.q = undefined; } continue; }
        if (!r.q) { const free = todo.findLastIndex((t) => runs.every((o) => !o.q || Math.hypot(o.q.p[0] - t.p[0], o.q.p[1] - t.p[1], o.q.p[2] - t.p[2]) > 450) && runs.every((o) => { if (o === r || !o.pawn.IsValid()) return true; const w = o.pawn.GetAbsOrigin(); return Math.hypot(w.x - t.p[0], w.y - t.p[1], w.z - t.p[2]) > 150; })); if (free < 0) { pawn.Teleport({ position: { x: 2000 + 70 * runs.indexOf(r), y: 200, z: -505 }, velocity: { x: 0, y: 0, z: 0 } }); continue; } r.q = todo.splice(free, 1)[0]; const q = r.q, c = { x: q.p[0], y: q.p[1], z: q.p[2] }; const wall = Instance.TraceBox({ start: c, end: { x: c.x + 24 * q.d[0], y: c.y + 24 * q.d[1], z: c.z + 24 * q.d[2] }, mins: { x: -16, y: -16, z: 0 }, maxs: { x: 16, y: 16, z: 72 }, ignoreEntity: pawn, ignorePlayers: true }); if (wall.startedInSolid || wall.didHit && Math.abs(wall.normal.z) < 0.05) { total.blocked++; blocked.add(q.id); r.q = undefined; continue; } r.v = { x: q.d[0] * q.s, y: q.d[1] * q.s, z: q.d[2] * q.s }; r.n = 0; r.last = q.s; r.touch = false; r.vz = r.v.z; r.ticks = Math.min(18, Math.ceil(140 / q.s * 64)); pawn.Teleport({ position: { x: q.p[0], y: q.p[1], z: q.p[2] }, angles: { pitch: 0, yaw: 0, roll: 0 }, velocity: r.v }); continue; }
        const q = r.q, v = pawn.GetAbsVelocity(), o = pawn.GetAbsOrigin(), s = len(v), lost = r.last - s; r.n++;
        if (Math.abs(v.z - r.vz + 12.5) > 2) r.touch = true;
        let end = r.n >= r.ticks;
        if (r.n > 3 && lost > 25) { total[s < 50 ? "stops" : "losses"]++; log(s < 50 ? "STOP" : "loss", MODE[q.m], "piece", q.id, "height", q.h, "launch", q.s, "tick", r.n, "speed", Math.round(r.last), "to", Math.round(s), "at", Math.round(o.x), Math.round(o.y), Math.round(o.z)); end = true; }
        r.last = s; r.vz = v.z;
        if (end) { if (r.touch) total.onRamp++; r.q = undefined; } else pawn.Teleport({ velocity: { x: v.x + q.u[0], y: v.y + q.u[1], z: v.z } });
    }
    if (!todo.length && runs.every((r) => !r.q)) { log("RESULT", MODE[order[phase]], total, "starts inside a wall:", [...blocked]); phase++; next(now); }
}
}


// ---- can a player jump the way to the Lunge secret? A bot jumps like a player (302 up, 250 forward), crouches in the air, steers to the target, and has to stand on the next ledge
{ const log = (...x) => Console.Log("ETEST " + x.map((v) => typeof v === "string" ? v : JSON.stringify(v)).join(" ")), cmd = (c) => Instance.ServerCommand(c), R = (q) => [q.x, q.y, q.z].map((n) => Math.round(n * 10) / 10);
const JUMPS = [ // name, from, to (where the feet should be), plain = jump without crouching, fall = no jump
 ["console box from the balcony", [1890, -2300, -160], [1850, -2300, -100]],
 ["step 1", [1846, -2334, -100], [1845, -2334, -68], "plain"],
 ["step 2", [1845, -2334, -68], [1829, -2334, -36], "plain"],
 ["step 3", [1829, -2334, -36], [1813, -2334, -4], "plain"],
 ["step 4", [1813, -2334, -4], [1797, -2334, 28], "plain"],
 ["step 5", [1797, -2334, 28], [1781, -2334, 60], "plain"],
 ["Rocket Tron sign", [1781, -2334, 60], [1748, -2334, 92], "plain"],
 ["walk along the sign", [1745, -2334, 92], [1245, -2334, 92], "walk"],
 ["from the sign to the edge along the wall", [1235, -2334, 92], [1042, -2240, -176]],
 ["same without a jump", [1235, -2334, 92], [1042, -2300, -176], "fall"],
 ["walk to the secret over the Simpsons poster", [1042, -2300, -176], [1042, -1586, -176], "walk"] ];
let base, t0, i = -1, phase = 0, a, tryN = 0, best = 0, hp; const V = (p) => ({ x: p[0], y: p[1], z: p[2] });
const go = (now) => { const j = JUMPS[i]; if (phase === 0) { cmd("bot_crouch 0"); a.Teleport({ position: { x: j[1][0], y: j[1][1], z: j[1][2] + 1 }, velocity: { x: 0, y: 0, z: 0 } }); phase = 1; t0 = now; return; }
 const o = a.GetAbsOrigin(), v = a.GetAbsVelocity(), dx = j[2][0] - o.x, dy = j[2][1] - o.y, d = Math.hypot(dx, dy);
 if (phase === 1) { if (now - t0 < .5) return; const s = !!a.GetGroundEntity() && Math.abs(o.z - j[1][2]) < 2; if (!s) { log("FAIL", j[0], "can not stand at the start", R(o)); next(); return; } best = o.z; hp = a.GetHealth(); if (!j[3]) cmd("bot_crouch 1"); a.Teleport({ velocity: { x: 250 * dx / d, y: 250 * dy / d, z: j[3] === "walk" || j[3] === "fall" ? 0 : 302 } }); phase = 2; t0 = now; return; }
 best = Math.max(best, o.z); const left = now - t0, sp = Math.min(250, d * 12); if (!a.GetGroundEntity() || left < .1) { a.Teleport({ velocity: { x: d > 1 ? sp * dx / d : 0, y: d > 1 ? sp * dy / d : 0, z: v.z } }); if (left < 3) return; } else if (j[3] === "walk" && d > 6 && left < 5) { a.Teleport({ velocity: { x: 250 * dx / d, y: 250 * dy / d, z: v.z } }); return; }
 log(a.GetGroundEntity() && Math.abs(o.z - j[2][2]) < 3 ? "ok  " : "FAIL", j[0], "lands at", R(o), "wanted", j[2], "highest", Math.round(best * 10) / 10, "health", hp, "to", a.GetHealth()); next(); };
const next = () => { i++; phase = 0; if (i >= JUMPS.length) { cmd("bot_crouch 0"); log("done"); a = undefined; } };
const orig = updateSecrets; updateSecrets = (p, n) => { orig(p, n); try { if (base === undefined) { base = n; for (const c of ["bot_join_after_player 0", "bot_quota_mode normal", "bot_quota 2", "bot_stop 1", "mp_warmup_end", "mp_ignore_round_win_conditions 1"]) cmd(c); cmd("bot_add_t"); } if (i < 0 && n - base > 13) { a = alivePawns().find((q) => q.GetTeamNumber() === 2); if (!a) { log("ERR no bot"); base = n; return; } next(); } else if (a) go(n); } catch (e) { log("ERR", String(e)); a = undefined; } };
}

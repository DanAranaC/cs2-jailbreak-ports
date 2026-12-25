
// ---- the games in the real engine, played by bots.   python projects/arcade/tests/engine_games.py   then   bash projects/arcade/tests/engine_test.sh projects/arcade/tests/engine_games_now.js 100
{ const BUTTONS = /*BUTTONS*/{}; const got = new Map(); globalThis.etestInput = (n) => got.set(n, (got.get(n) ?? 0) + 1);
const log = (...x) => Console.Log("ETEST " + x.map((v) => typeof v === "string" ? v : JSON.stringify(v)).join(" ")); let good = 0, bad = 0; const ok = (what, yes, seen = "") => { yes ? good++ : bad++; log(yes ? "ok  " : "FAIL", what, yes ? "" : seen); };
const bots = () => [...Array(64).keys()].map((i) => Instance.GetPlayerController(i)?.GetPlayerPawn()).filter((p) => p?.IsValid() && p.IsAlive()); const cmd = (c) => Instance.ServerCommand(c);
let t = [], g = []; const at = (p) => { const o = p.GetAbsOrigin(); return [Math.round(o.x), Math.round(o.y), Math.round(o.z)]; }, put = (p, x, y, z, yaw = 0, v = STILL) => p.Teleport({ position: { x, y, z }, angles: { pitch: 0, yaw, roll: 0 }, velocity: v });
const by = (p, [x, y, z], r = 40) => { const o = p.GetAbsOrigin(); return Math.hypot(o.x - x, o.y - y) < r && Math.abs(o.z - z) < 60; }, press = (n, p = g[0]) => { if (!pressButton(n, p)) log("FAIL no button " + n); }, heal = () => { for (const p of [...t, ...g]) if (p.IsAlive()) p.SetHealth(100); };
const S = []; const step = (wait, f) => S.push([wait, f]); let memo = {};
step(0, () => { for (const c of ["bot_join_after_player 0", "bot_quota_mode normal", "bot_quota 10", "bot_stop 1", "mp_warmup_end", "mp_ignore_round_win_conditions 1", "mp_teammates_are_enemies 0", "mp_solid_teammates 0"]) cmd(c); });
step(14, () => { const all = bots(); t = all.filter((p) => p.GetTeamNumber() === 2); g = all.filter((p) => p.GetTeamNumber() === 3); ok(`bots join: ${t.length} terrorists, ${g.length} guards`, t.length >= 3 && g.length >= 1); ok("nothing missing for !check", checkMap().length === 0); });
// a new round: what the map does by itself (fix_rounds.py)
step(0.1, () => cmd("mp_restartgame 1")); step(3, () => { t = bots().filter((p) => p.GetTeamNumber() === 2); g = bots().filter((p) => p.GetTeamNumber() === 3); const wall = (a, b) => { const h = Instance.TraceLine({ start: { x: a[0], y: a[1], z: a[2] }, end: { x: b[0], y: b[1], z: b[2] } }); return h.didHit && h.hitEntity?.GetEntityName(); };
    for (const n of ["surf_gate", "sj_gate", "decathlon_gate", "bee_door", "blob_door", "sj_part2", "sj_hard_brush", "sj_medium_brush", "cell_blocking_brush"]) { const hit = Entities.FindByName(n).filter((e) => { const o = e.GetAbsOrigin(); return [[70, 0, 0], [0, 70, 0], [0, 0, 70]].some(([x, y, z]) => wall([o.x - x, o.y - y, o.z - z], [o.x + x, o.y + y, o.z + z]) === n); }); ok(`round start: ${n} is open`, !hit.length); }
    ok("cells: closed at first", !cells.open); heal(); put(t[0], 700, 960, -480); }); step(0.5, () => ok("cell game: the goal gives a reward", cells.won.has(slotOf(t[0]))));
// lightning: button, then stand on the lamp
step(0, () => { press("lightning_button1", t[1]); }); step(0.2, () => goTo(t[1], "lightning2")); step(1, () => ok("lightning: the lamp gives the weapon", Entities.FindByName("lightning_item").length > 0 || carry.has("lightning"), at(t[1])));
// every !go place: free, with a floor
const names = [...Object.keys(PLACES), ...Object.keys(SECRET_PLACES)]; let free = 0;
for (let i = 0; i < names.length; i += 3) {
    step(0.05, () => { heal(); names.slice(i, i + 3).forEach((n, k) => { if (t[k]?.IsAlive()) goTo(t[k], n); }); });
    step(0.12, () => names.slice(i, i + 3).forEach((n, k) => { const p = t[k], to = PLACES[n] ?? SECRET_PLACES[n]; if (!p?.IsAlive()) return ok(`!go ${n}: the player died`, false); const o = p.GetAbsOrigin(), far = Math.hypot(o.x - to[0], o.y - to[1]);
        const c = { x: to[0], y: to[1], z: to[2] + 1 }, box = Instance.TraceBox({ start: c, end: { ...c, z: c.z + 1 }, mins: { x: -15.5, y: -15.5, z: 0 }, maxs: { x: 15.5, y: 15.5, z: 71 }, ignoreEntity: p, ignorePlayers: true }); const down = Instance.TraceLine({ start: c, end: { ...c, z: c.z - 700 }, ignoreEntity: p });
        if (box.startedInSolid && !box.hitEntity?.GetClassName().startsWith("weapon_") || !down.didHit) ok(`!go ${n}`, false, `${box.startedInSolid ? "inside a wall" : "free"}, floor ${down.didHit ? Math.round(down.fraction * 700) + " below" : "none"}, moved ${Math.round(far)}`); else free++; }));
}
step(0.1, () => ok(`!go places are free and have a floor: ${free} of ${names.length}`, free === names.length));
// winners
const FIN = { surf: [-2465, 6144, -4668, PODIUM], decathlon: [1832, 4184, -130, PODIUM], sj: [1280, -1056, -16040, SJ_PODIUM] };
for (const [n, [x, y, z, steps]] of Object.entries(FIN)) for (const k of [0, 1]) { step(0.4, () => { heal(); if (n === "surf" && !k) records[0] = 0; if (n === "surf" && !k) surfing.set(slotOf(t[0]), Instance.GetGameTime() - 30); put(t[k], x, y, z + (n === "sj" ? 0 : 40)); }); step(1.1, () => ok(`${n}: ${k + 1}. place at ${steps[k]}`, by(t[k], steps[k]), at(t[k]))); }
step(0.1, () => ok(`surf: a time of about 30 seconds is on the wall (${records[0]?.toFixed(1)})`, records[0] > 29 && records[0] < 33));
[[3876, -2816, 420], [4992, -2817, 1000], [5728, -1128, 320]].forEach(([x, y, z], k) => { step(0.2, () => { heal(); put(t[k], x, y, z); }); step(1, () => ok(`climb way ${k + 1}: winner on step ${k + 1}`, by(t[k], CLIMB_STEPS[k]), at(t[k]))); });
// surf: gate, falling, difficulties
step(0.1, () => { press("surf_start"); press("surf_hardbutton"); }); step(0.3, () => { ok("surf: Hard is lit", shown.surf_difficulty_sign === 2 || shown.surf_hardbutton === 1, shown); put(t[0], -400, 6144, -5480); }); step(0.8, () => ok("surf: falling brings you back to the start", by(t[0], [1177, 3488, -511], 80), at(t[0]))); step(0, () => press("surf_easybutton"));
// teleport doors
for (const [n, y] of [["surf", 797], ["climb", -733]]) { step(0.1, () => press(n + "_tp_open")); step(0.2, () => { heal(); put(t[1], 1504, y, -155); put(g[0], 1504, y, -155); }); step(0.5, () => { const near = (p, team) => Entities.FindByName(DOORS[n].to[team]).some((e) => { const o = e.GetAbsOrigin(); return by(p, [o.x, o.y, o.z], 100); }); ok(`teleport door ${n}: terrorist to the game, guard to the buttons`, near(t[1], 2) && near(g[0], 3), [at(t[1]), at(g[0])]); press(n + "_tp_close"); }); }
// jumprope
step(0.1, () => { heal(); put(t[0], 4504, -500, -157); put(t[1], 4504, -200, -157); press("jr_difficulty3"); }); step(4.5, () => { ok("jumprope: hits a player who does not jump", !t[0].IsAlive() || t[0].GetHealth() < 100, t[0].GetHealth()); press("jr_stop"); });
step(0.3, () => { heal(); t = t.filter((p) => p.IsAlive()); ok("jumprope: stops", !rope.on); });
// colors
step(0.1, () => { t.slice(0, 2).forEach((p, i) => put(p, 1400 + 40 * i, 1632, -510, 180)); memo.hp = t[0].GetHealth(); memo.signs = 0; press("colors_hard"); press("colors_start"); }); step(12, () => { ok(`colors: gives orders (${colors.round})`, colors.round > 0); ok("colors: standing still costs health", !t[0].IsAlive() || t[0].GetHealth() < 100 || !t[1].IsAlive() || t[1].GetHealth() < 100, [t[0].GetHealth()]); press("colors_end"); }); step(0.2, () => ok("colors: ends", !colors.on && !colors.order));
// games that run at the same time in their own rooms
step(0.2, () => { t = t.filter((p) => p.IsAlive()); heal(); put(t[0], 2048, -3000, -500, 270); put(t[1] ?? t[0], 2200, -3100, -500, 90); press("blob_start"); press("tapper_start"); press("disco_button3"); press("dodge_start"); memo.y = Entities.FindByName("by_platform")[0]?.GetAbsOrigin().z; memo.balls = Entities.FindByName("by_ball_hit").map((e) => e.GetAbsOrigin()); press("bee_math"); press("bee_randomword_easy"); press("bee_starttimer"); });
step(6, () => { ok(`agar.io: runs with ${blob.players.size} players and ${blob.pellets.length} dots`, blob.on && blob.players.size >= 1 && blob.pellets.length > 100); ok("Tapper: runs", tapper.active || tapper.left < 44, [tapper.left]); ok("disco: song 3 plays", disco.song === 3); const y = Entities.FindByName("by_platform")[0]?.GetAbsOrigin().z; const swing = Entities.FindByName("by_ball_hit").map((e, k) => { const o = e.GetAbsOrigin(), w = memo.balls[k]; return Math.round(Math.hypot(o.x - w.x, o.y - w.y, o.z - w.z)); }); ok(`dodge course: the balls move (${swing})`, swing.length > 0 && swing.some((d) => d > 10), swing); ok(`dodge course: the platform goes down (${Math.round(Math.abs(y - memo.y))} units in 6 s)`, Math.abs(y - memo.y) > 200); ok(`maths: ${bee.question} = ${bee.answer}, clock runs`, bee.running && bee.answer !== "" && bee.time < bee.limit);
    press("blob_reset"); press("tapper_reset"); press("dodge_stop"); press("bee_pausetimer"); });
step(0.4, () => { ok("agar.io: stops and cleans up", !blob.on && blob.pellets.length === 0); TRON_SEATS.forEach((s, i) => { if (t[i]) put(t[i], s.x, s.y, -505, 270); }); }); step(0.5, () => press("cycle_start")); step(5, () => { ok(`Tron: runs with ${tron.players.length} cycles, ${tron.board.size} tiles`, tron.players.length >= 1 && tron.board.size > 4, [t.map(at)]); press("cycle_stop"); }); step(0.3, () => ok("Tron: stops", !tron.on && tron.board.size === 0));
// 45 seconds after the round start the map presses the cells button
const round = () => Instance.GetGameTime() - (memo.round ?? 0); step(0, () => log("round time", Math.round(round()))); S.push(["cells", () => {}]);
step(0.5, () => ok(`cells: open by themselves after 45 s (${Math.round(round())} s), lasers off`, cells.open && !Entities.FindByName("celldoors").some((e) => e.IsValid())));
// every button of the map that talks to the script
const list = Object.entries(BUTTONS).filter(([n]) => n !== "disco_button7"), silent = []; let heard;
step(0.3, () => { t.concat(g).forEach((p, i) => p.IsAlive() && put(p, 2000 + 60 * i, 200, -505)); }); for (const [n, wants] of list) { step(0, () => { heard = new Map(got); press(n, wants.length ? g[0] : g[0]); }); step(0.08, () => { const miss = wants.filter((w) => (got.get(w) ?? 0) === (heard.get(w) ?? 0)); if (miss.length) silent.push(n); }); }
step(0.3, () => { const never = silent.filter((n) => BUTTONS[n].some((w) => !got.has(w))); ok(`${list.length} buttons reach the script`, !never.length, never); ok("no script problems", reported.size === 0, [...reported]); log(`RESULT ${good} ok, ${bad} failed`); log("done"); });
const rc = resetCells; resetCells = () => { rc(); memo.round = Instance.GetGameTime(); }; let i = 0, next; const orig = updateSecrets; updateSecrets = (p, now) => { orig(p, now); next ??= now;
    while (i < S.length && (S[i][0] === "cells" ? round() > 46 : now >= next + S[i][0])) { next = now; const f = S[i++][1]; try { f(); } catch (e) { ok("step " + i, false, String(e) + e.stack?.split("\n")[1]); } } };
}

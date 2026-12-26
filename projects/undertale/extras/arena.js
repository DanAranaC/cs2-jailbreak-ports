// The arena with 4 squares: VOLLEYBALL and RISKY RALPH'S ROULETTE. The first mode of both is the original logic, untouched.
// The ball never comes down to the players: an invisible floor for physics things (z 328 to 336) holds it over their heads. New modes keep that floor, "the ball lands" = it touches it.
const X0 = 800, X1 = 1312, Y0 = 3288, Y1 = 3800, MX = 1056, MY = 3544, FLOOR = 246, LOW = 342, NAMES = ["", "Red", "Blue", "Green", "Yellow"], TINT = [0, K.color.red, K.color.blue, K.color.green, K.color.yellow], RGB = [[255, 255, 255], [255, 60, 60], [80, 120, 255], [60, 255, 60], [255, 230, 60]];
const ROOM = [544, 2787, 230, 1568, 4056, 736], one = name => named(name)[0], rnd = (a, b) => a + Math.random() * (b - a), any = list => list[Math.floor(Math.random() * list.length)], who = slot => people.get(slot);
const squareAt = at => (at[0] < X0 || at[0] > X1 || at[1] < Y0 || at[1] > Y1 ? 0 : (at[0] < MX ? 1 : 2) + (at[1] < MY ? 0 : 2)), squareOf = p => (p.at[2] > 225 && p.at[2] < 480 ? squareAt(p.at) : 0), center = n => [n % 2 ? 928 : 1184, n < 3 ? 3416 : 3672];
const inSquares = () => K.all().filter(squareOf), BALL = one("volleyball_ball"), BALL2 = one("volleyball_ball2"), DOOR = one("4square_door"), START_V = one("volleyball_start"), START_R = one("4square_start"), STOP = one("volleyball_stop");
const short = list => (list.length > 2 ? `${playerName(list[0])} +${list.length - 1}` : list.map(playerName).join(", "));
let V, R;                        // the running game of a new mode: volleyball, roulette. Only one of them at a time
function fence(on) { setOn(DOOR, on); if (on) { post(now, "4square_door_tp", "enable", ""); post(now + .1, "4square_door_tp", "disable", ""); } }     // like the original: the fence goes up and everybody stands in the middle of the square
function own(on) { START_V.locked = START_R.locked = on; STOP.locked = !on; if (on) STOP.ready = now; }
// while a new mode runs, the original logic must not touch the ball, the damage or the fence
for (const [name, input] of [["volleyball_hurt_*", "enable"], ["volleyball_clip_square*", "enable"], ["volleyball_tp_square*", "enable"], ["volleyball_ball", "kill"], ["volleyball_ball2_template", "forcespawn"]]) before(name, input, () => !!V);
before("4square_door", "disable", () => !!(V?.up || R?.up));
function endOriginal() { if (STOP.locked || V || R) return; for (const b of [BALL, BALL2]) if (b.exists) remove(b); for (let n = 1; n < 5; n++) tell(one("volleyball_hurt_" + n), "disable"); setOn(DOOR, false); START_R.locked = false; STOP.locked = true; }

// ================================================================ volleyball
const vb = K.game({
    id: "volleyball", title: "VOLLEYBALL", goal: "Four squares, one ball. Keep it away from your side.",
    area: [[672, 2660, 230, 790, 2786, 330], ROOM],
    help: [
        ["How to play", "Stand in one of the 4 squares. A fence goes up.", "The ball rolls and flies just over your head.", "Original: jump under the ball to push it away.", "New modes: E hits it, the knife hits it hard.", "Look at the square where the ball should go.", "The ring on the floor shows where it lands."],
        ["The original game", "2 squares or more need a player to start.", "The ball over your square takes 4 health,", "again and again, two times per second.", "So jump and push it to another square fast.", "3 squares or more: hit the ball with the knife", "or shoot it, and a second ball comes.", "The guard presses STOP to end the game."],
        ["Hits in the new modes", "E: a high pass to the square you look at.", "Knife: a fast and low ball.", "Jump + knife: a smash, very fast.", "Crouch + E: the ball goes up over you.", "Jump into the ball: a header, no button needed.", "You can only hit it over your own square.", "4 touches in a row on one side is a fault."],
        ["Modes 1", "Points: it lands on a side, the last hitter scores.", "A fault without another hitter: all others score.", "Knockout: 3 hearts for each side. Last side wins.", "Hot potato: the ball is a bomb. Listen to the ticks!", "The side under the bomb is out when it explodes.", "It may touch the ground. Send it away with E."],
        ["Modes 2", "Kick ups: all together, keep it in the air.", "Power smash: every touch makes the ball faster.", "Crazy ball: a new rule every 8 seconds.", "Two against two: Red + Green against Blue + Yellow."],
        ["For guards", "START: people in the squares play. Nobody there?", "Then it waits 20 seconds for players.", "STOP: ends the game and opens the fence.", "Ghosts play in the empty squares if you want.", "Alone in the game, ghosts come by themselves.", "Faults: only the score, 10 damage, or out = dead."],
    ],
    modes: [{ id: "normal", name: "Original", about: "The ball hurts the side under it" }, { id: "points", name: "Points", about: "It lands on a side: a point for the last hitter" }, { id: "knock", name: "Knockout", about: "3 hearts, the last side wins" }, { id: "hot", name: "Hot potato", about: "The ball is a bomb. Do not keep it!" },
        { id: "kick", name: "Kick ups", about: "All together: keep it in the air" }, { id: "smash", name: "Power smash", about: "Every touch makes it faster" }, { id: "crazy", name: "Crazy ball", about: "A new rule every 8 seconds" }, { id: "team", name: "Two against two", about: "Red + Green against Blue + Yellow" }],
    options: [{ id: "goal", name: "Points to win", values: [3, 5, 7, 10], start: 1 }, { id: "ring", name: "Ring on the floor", values: [["new", "in new modes"], ["all", "always"], ["off", "off"]] }, { id: "speed", name: "Ball", values: [[1.5, "normal"], [1.15, "fast"], [1.95, "slow"]] },
        { id: "ghosts", name: "Ghosts in empty squares", values: [["alone", "only for one player"], ["all", "always"], ["off", "never"]] }, { id: "fault", name: "Fault", values: [[0, "only the score"], [10, "10 damage"], [400, "out = dead"]] }],
    actions: [{ id: "start", name: "Start", run: p => { if (!press(START_V, p)) pop(p, "Locked: a game is running here, or wait a moment"); } }, { id: "stop", name: "Stop", run: p => { if (!press(STOP, p)) pop(p, "Nothing to stop"); } }],
    tour: [{ at: [1056, 3110, 560], look: [1056, 3544, 290], text: "Four squares. Stand in one of them to play.", time: 4 }, { at: [860, 3340, 300], look: [1150, 3640, 350], text: "The ball flies just over your head. Jump, press E or use the knife.", time: 5 }, { at: [1056, 3500, 620], look: [1056, 3544, 246], text: "A ring on the floor shows where the ball lands.", time: 4 }, { at: [700, 2660, 330], look: [700, 2783, 318], text: "Guards start and stop here. Hold F for modes and options.", time: 4 }],
    status: () => volleyStatus(), board: () => volleyBoard(), recordLines: () => [K.topLine(vb, "kickteam", "Kick ups together", String), K.topLine(vb, "kickone", "Kick ups alone", String)],
    onMode() { if (V) stopVolley("The mode was changed"); else endOriginal(); }, onReset() { V = undefined; trace.v = undefined; trace.clear(); },
});
const RULES = [["moon", "MOON BALL", "slow and high"], ["rocket", "ROCKET BALL", "very fast"], ["wind", "GHOST WIND", "it turns in the air"], ["aim", "BAD AIM", "nobody knows where it goes"], ["double", "DOUBLE POINTS", "every point counts twice"], ["high", "HIGH JUMPS", "you are light"]];
const SCORED = new Set(["points", "smash", "crazy", "team"]);

pressed("volleyball_start", (e, p) => { if (vb.mode === "normal") return; if (!p) return true; if (!isGuard(p)) { pop(p, "Only guards start the new modes"); return true; } startVolley(p); return true; });
pressed("volleyball_stop", (e, p) => { if (V) { stopVolley(`${p ? playerName(p) : "A guard"} stopped the game`); return true; } if (R) { stopRoulette(`${p ? playerName(p) : "A guard"} stopped the game`); return true; } });

function startVolley(p) {
    if (V || R) return; endOriginal(); V = { mode: vb.mode, by: p.slot, phase: "wait", end: now + 20, sides: [], flight: 0, touches: 0, rally: 0, hits: new Map(), text: "" }; own(true); say(`VOLLEYBALL (${K.modeName(vb)}): go into the squares!`);
}
const humans = () => V.sides.filter(s => !s.out && !s.ghost), active = () => V.sides.filter(s => !s.out), units = () => [...new Set(active().map(s => s.u))], team = s => [...s.slots].map(who).filter(Boolean), unitName = u => u.name ?? (u.sides[0].ghost ? `Ghost ${NAMES[u.sides[0].n]}` : short(u.sides.flatMap(team)) || NAMES[u.sides[0].n]);
function volleyBegin() {         // the players that stand in the squares now are in the game
    const all = inSquares(), taken = new Set(all.map(squareOf)), ghosts = V.mode !== "kick" && (vb.opt.ghosts === "all" || vb.opt.ghosts === "alone" && (taken.size === 1 || V.mode === "team" && taken.size === 2 && [...taken][0] % 2 === [...taken][1] % 2));
    for (let n = 1; n < 5; n++) if (taken.has(n) || ghosts) V.sides.push({ n, slots: new Set(all.filter(p => squareOf(p) === n).map(p => p.slot)), ghost: !taken.has(n), out: false });
    if (V.mode === "team") { const U = [{ name: "Red + Green", score: 0, hearts: 3, sides: [] }, { name: "Blue + Yellow", score: 0, hearts: 3, sides: [] }]; for (const s of V.sides) { s.u = U[s.n % 2 ? 0 : 1]; s.u.sides.push(s); } } else for (const s of V.sides) s.u = { score: 0, hearts: 3, sides: [s] };
    V.up = true; fence(true); for (const n of [1, 2, 3, 4]) { tell(one("volleyball_clip_square" + n), "disable"); tell(one("volleyball_tp_square" + n), "disable"); tell(one("volleyball_hurt_" + n), "disable"); }
    for (const s of V.sides) { const [x, y] = center(s.n); K.box(vb, [x - 118, y - 118, FLOOR, x + 118, y + 118, 300], 2, TINT[s.n]); if (s.ghost) s.marks = ghostMarks(x, y); }
    if (units().length < 2 && V.mode !== "kick") return stopVolley(V.mode === "team" ? "Both teams need a player, or turn on the ghosts" : "It needs players in 2 squares, or turn on the ghosts"); create(BALL); V.count = V.sides.filter(s => !s.ghost).reduce((n, s) => n + s.slots.size, 0); serve(any(humans()), 2.2);
}
function ghostMarks(x, y) { const f = unit([MX - x, MY - y, 0]), side = [-f[1], f[0], 0], at = [x, y, 300], front = add(at, f.map(v => v * 1.5)); return [K.disc(vb, at, 16, K.color.white, f), ...[-6, 6].map(d => K.disc(vb, add(front, [side[0] * d, side[1] * d, 3]), 3, K.color.black, f))]; }

// ---- the ball: the script plans every flight and leads the ball along it. If something is in the way, the flight is planned again from there
const ballAt = () => BALL.box ? [0, 1, 2].map(i => (BALL.box[i] + BALL.box[i + 3]) / 2) : [MX, MY, LOW], ballBody = () => engine("e" + BALL.id);
function hold(at) { const b = ballBody(); V.plan = undefined; V.low = false; BALL.box = [...at.map(v => v - 8), ...at.map(v => v + 8)]; if (!b) return; b.FireInput({ input: "DisableMotion" }); b.Teleport({ position: xyz(at), velocity: { x: 0, y: 0, z: 0 } }); }
function fly(to, time, high) {   // time in the air and height of the curve give the gravity of this flight
    const from = ballAt(), g = 8 * high / time ** 2, x = Math.max(832, Math.min(1280, to[0])), y = Math.max(3320, Math.min(3768, to[1])); V.plan = { from, t: now, time, g, v: [(x - from[0]) / time, (y - from[1]) / time, (LOW - from[2]) / time + g * time / 2], to: [x, y] }; V.low = false; V.flight++;
    const b = ballBody(); if (!b) return; b.FireInput({ input: "EnableMotion" }); b.FireInput({ input: "Wake" }); b.Teleport({ velocity: xyz(V.plan.v) });
}
function lead() {
    const at = ballAt(), f = V.plan, b = ballBody(); V.speed = V.was && tickTime ? sub(at, V.was).map(v => v / tickTime) : [0, 0, 0]; V.was = at; if (!f || !b) return; const t = now - f.t;
    const want = [f.from[0] + f.v[0] * t, f.from[1] + f.v[1] * t, f.from[2] + f.v[2] * t - f.g * t * t / 2], v = [f.v[0], f.v[1], f.v[2] - f.g * t], off = sub(want, at);
    if (t > .1 && len(off) > 40) {   // it hit a head or a wall
        const s = V.speed.map(q => Math.max(-500, Math.min(500, q))), time = Math.max(.2, (s[2] + Math.sqrt(s[2] ** 2 + 2 * f.g * Math.max(0, at[2] - LOW))) / f.g); V.plan = { ...f, from: at, t: now, time, v: s, to: [Math.max(832, Math.min(1280, at[0] + s[0] * time)), Math.max(3320, Math.min(3768, at[1] + s[1] * time))] }; return;
    }
    if (t >= f.time + .3 || t > .15 && v[2] < 0 && (at[2] < LOW + 6 || t >= f.time)) { V.plan = undefined; V.low = true; return true; }
    b.Move({ velocity: xyz(add(v, off.map(q => q * 6))) });
}
const pace = () => vb.opt.speed * Math.max(.5, (V.mode === "smash" ? .92 : .97) ** V.rally) * (V.rule === "moon" ? 1.5 : V.rule === "rocket" ? .7 : 1);
function serve(s, wait = 1.8) { V.phase = "serve"; V.end = now + wait; V.server = s; V.last = V.lastBy = V.row = undefined; V.rally = 0; V.touches = 0; V.text = `Ball for ${s.ghost ? "a ghost" : short(team(s))}`; if (V.mode === "hot") { V.boom = now + wait + rnd(12, 25); V.beep = 0; } const [x, y] = center(s.n); hold([x, y, 440]); K.banner(vb, NAMES[s.n].toUpperCase() + " SERVES", s.ghost ? "a ghost" : short(team(s)), wait, "White"); }
function hit(s, p, kind) {
    const others = active().filter(q => q !== s); let to = s;
    if (kind !== "up" && others.length) { if (V.rule === "aim" || !p) to = !p && V.rule !== "aim" ? any(others.filter(q => q.u !== s.u).length ? others.filter(q => q.u !== s.u) : others) : any(others); else { const yaw = p.pawn.GetEyeAngles().yaw * RAD, at = center(s.n); to = others.map(q => { const c = center(q.n), v = [c[0] - at[0], c[1] - at[1]]; return [q, (v[0] * Math.cos(yaw) + v[1] * Math.sin(yaw)) / Math.hypot(...v)]; }).sort((a, b) => b[1] - a[1])[0][0]; } }
    const same = p && V.lastBy === p.slot; V.last = s; V.lastBy = p?.slot; V.rally++; V.row = V.row?.u === s.u ? { u: s.u, n: V.row.n + 1 } : { u: s.u, n: 1 };
    if (SCORED.has(V.mode) || V.mode === "knock") { if (V.row.n > 3) return fault(s.u, "4 touches in a row"); }
    if (V.mode === "kick") { if (!same || V.count === 1) V.touches++; else pop(p, "Two times in a row does not count"); if (V.touches && V.touches % 10 === 0) { K.banner(vb, V.touches, "touches", 1.2, "Gold"); K.sound("power", ballAt()); } }
    const [x, y] = center(to.n), wide = kind === "smash" ? 85 : V.mode === "kick" ? Math.min(95, 25 + V.touches * 2) : 60, air = p && !p.pawn.GetGroundEntity(), smash = kind === "smash" && V.mode !== "kick"; fly([x + rnd(-wide, wide), y + rnd(-wide, wide)], pace() * (smash ? (air ? .5 : .72) : 1), smash ? 45 : 130); V.bend = V.rule === "wind" && others.length > 1; V.target = to;
    K.sound(smash ? "whoosh" : "boing", ballAt());
}
function reach(p) {              // the side of this player, if the ball is close enough for a hit
    const s = V.sides.find(q => !q.out && q.slots.has(p.slot) && q.n === squareOf(p)); if (!s) return; const b = ballAt(), d = sub(b, p.at), [x, y] = center(s.n); if (Math.hypot(d[0], d[1]) > 95 || d[2] < 30 || d[2] > 210 || Math.abs(b[0] - x) > 150 || Math.abs(b[1] - y) > 150) return; return s;
}
function tryHit(p, kind) { if (V?.phase !== "play" || !p.alive) return; if (now < (V.hits.get(p.slot) ?? 0)) return; const s = reach(p); if (!s) return; V.hits.set(p.slot, now + .45); for (const q of s.slots) if (q !== p.slot) V.hits.set(q, Math.max(V.hits.get(q) ?? 0, now + .25)); hit(s, p, kind); return true; }
on("use", p => { if (!V || !["play", "serve", "pause"].includes(V.phase) || !V.sides.some(s => s.slots.has(p.slot))) return; tryHit(p, p.pawn.IsInputPressed(CSInputs.DUCK) || p.pawn.GetEyeAngles().pitch < -65 ? "up" : "pass"); return true; });
on("knife", p => { if (V) tryHit(p, "smash"); });

function punish(u, out) { const f = vb.opt.fault; for (const s of u.sides) for (const p of team(s)) if (p.alive && squareOf(p)) { if (f === 10) hurt(p, 10); else if (f === 400 && out) hurt(p, 400); } }
function fault(u, why) {
    if (!V || V.phase === "over") return; const other = V.last && V.last.u !== u ? V.last.u : undefined, n = V.rule === "double" ? 2 : 1; V.plan = undefined; K.sound("wrong", ballAt());
    if (V.mode === "kick") return endVolley();
    if (V.mode === "knock" || V.mode === "hot") {
        u.hearts = V.mode === "hot" ? 0 : u.hearts - 1; K.banner(vb, u.hearts ? `${u.hearts} HEARTS LEFT` : "OUT!", `${unitName(u)}: ${why}`, 1.7, "Bad"); if (!u.hearts) { say(`Volleyball: ${unitName(u)} is out`); drop(u); }
    } else { for (const q of other ? [other] : units().filter(q => q !== u)) q.score += n; K.banner(vb, other ? `POINT: ${unitName(other)}` : "FAULT!", `${unitName(u)}: ${why}`, 1.7, "Good"); }
    punish(u, !u.hearts); V.phase = "pause"; V.end = now + 1.6; V.next = u; hold([MX, MY, 440]);
}
function drop(u) { for (const s of u.sides) { s.out = true; for (const m of s.marks ?? []) m?.remove(); } }
function volleyNext() {          // after a point: is there a winner? If not, the side that lost it gets the ball
    const left = units(), top = Math.max(...left.map(u => u.score)), best = left.filter(u => u.score === top); if (left.length < 2) return endVolley(left[0]); if (SCORED.has(V.mode) && top >= vb.opt.goal && best.length === 1) return endVolley(best[0]); if (!humans().length) return endVolley(best[0]);
    const sides = active().filter(s => s.u === V.next); serve(any(sides.length ? sides : active()));
}
function endVolley(u) {
    if (V.mode === "kick") {
        const n = V.touches, list = V.sides.flatMap(team).filter(p => p.alive), key = V.count === 1 ? "kickone" : "kickteam", old = K.top(vb, key)[0]?.[1] ?? 0; if (n) for (const p of list) K.record(vb, key, p, n, false); const best = n > old;
        say(`Kick ups: ${n} touches${best && n ? ". NEW RECORD!" : `. The record is ${old}`}`); K.banner(vb, `${n} TOUCHES`, best && n ? "NEW RECORD!" : `record ${old}`, 4, best && n ? "Gold" : "White"); K.sound(best && n ? "record" : "lose", ballAt()); if (n >= 10) for (const p of list) emit("win", p, vb, 1);
    } else { const list = u ? u.sides.flatMap(team).filter(p => p.alive) : []; if (list.length) for (const p of list) K.win(p, vb, 3, "wins at volleyball"); else { say(u ? `Volleyball: ${unitName(u)} wins. Boo!` : "Volleyball: nobody is left"); K.banner(vb, "GAME OVER", u ? `${unitName(u)} wins` : "", 3, "White"); } }
    closeVolley();
}
function stopVolley(why) { if (!V) return; say(`Volleyball: ${why}`); closeVolley(); }
function closeVolley() {
    for (const s of V.sides) for (const p of team(s)) if (V.rule === "high") kitOf(p).pull = undefined; V = undefined; trace.clear(); K.clean(vb); if (BALL.exists) remove(BALL); if (BALL2.exists) remove(BALL2); setOn(DOOR, false); own(false);
    for (const n of [1, 2, 3, 4]) if (!one("volleyball_detectplayers_square" + n).inside.size) tell(one("volleyball_clip_square" + n), "enable");      // empty squares keep the ball out, as the original wants it
}
function volleyTick() {
    if (V.phase === "wait") { const all = inSquares(), ready = new Set(all.map(squareOf)).size >= (solo || V.mode === "kick" || vb.opt.ghosts !== "off" ? 1 : 2); if (ready) { V.phase = "count"; K.banner(vb, "GET READY", K.modeName(vb), 2.8, "White"); V.end = now + 3; } else if (now >= V.end) stopVolley("not enough players in the squares"); return; }
    if (V.phase === "count") { if (!inSquares().length) { V.phase = "wait"; V.end = now + 20; } else if (now >= V.end) volleyBegin(); return; }
    // who is still here?
    for (const s of active()) if (!s.ghost) { for (const slot of [...s.slots]) { const p = who(slot); if (!p?.alive || squareOf(p) !== s.n) { if (V.rule === "high" && p) kitOf(p).pull = undefined; s.slots.delete(slot); } } if (!s.slots.size) { s.out = true; say(`Volleyball: ${NAMES[s.n]} is empty now`); } }
    if (!humans().length) return stopVolley("everybody left"); if (V.mode !== "kick" && units().length < 2) return endVolley(units()[0]);
    if (V.phase === "pause") { if (now >= V.end) volleyNext(); return; }
    if (V.phase === "serve") { if (V.server.out) return serve(any(active())); if (now >= V.end) { V.phase = "play"; V.was = undefined; const [x, y] = center(V.server.n); fly([x + rnd(-30, 30), y + rnd(-30, 30)], Math.max(1.1, vb.opt.speed * .9), 110); } return; }
    if (V.mode === "crazy" && now >= (V.ruleEnd ?? 0)) { const was = V.rule, next = any(RULES.filter(r => r[0] !== was)); V.rule = next[0]; V.ruleEnd = now + 8; V.ruleName = next[1]; K.banner(vb, next[1], next[2], 1.6, "Gold"); K.sound("power", ballAt()); for (const s of humans()) for (const p of team(s)) K.pull(p, next[0] === "high" ? .8 : undefined); }      // .8: high, but not over the fence
    const down = lead(), at = ballAt();
    if (V.bend && V.plan && now - V.plan.t > V.plan.time * .45) { V.bend = false; const s = any(active().filter(q => q !== V.target)); if (s) { const [x, y] = center(s.n); fly([x, y], V.plan.time * .7, 60); K.sound("whoosh", at); } }
    if (V.mode === "hot") {
        const left = V.boom - now; if (now >= V.beep) { V.beep = now + Math.max(.12, Math.min(1, left / 14)); K.sound("tick", at); }
        if (left <= 0) { const s = active().find(q => q.n === squareAt(at)) ?? V.last ?? any(active()); K.sound("smash", at); K.confetti(at); return fault(s.u, "the bomb exploded there"); }
    } else if (down) { const s = active().find(q => q.n === squareAt(at)); return fault((s ?? V.last ?? V.server).u, s ? "the ball landed there" : "out"); }
    for (const s of active()) if (s.ghost && s.n === squareAt(at) && at[2] < 400 && (V.low || V.plan && now - V.plan.t > V.plan.time * .5)) {     // a ghost tries once per flight. A bomb on the floor: again and again
        if (s.tried === V.flight && !(V.low && now >= s.again)) continue; s.tried = V.flight; s.again = now + rnd(.5, 1.2); if (Math.random() < Math.max(.4, .88 - V.rally * .012)) { hit(s, undefined, Math.random() < .25 ? "smash" : "pass"); if (V?.phase !== "play") return; }
    }
    for (const s of humans()) for (const p of team(s)) if (!p.pawn.GetGroundEntity()) { const d = sub(at, p.at); if (Math.hypot(d[0], d[1]) < 34 && d[2] > 55 && d[2] < 100 && tryHit(p, "pass")) return; }       // a header
}
function volleyStatus() {
    if (!V) return; if (V.phase === "wait") return { big: "GO INTO THE SQUARES", small: `${Math.ceil(V.end - now)} seconds`, part: (V.end - now) / 20 }; if (V.phase === "count") return { big: String(Math.max(1, Math.ceil(V.end - now))), small: K.modeName(vb) };
    const keys = "E: hit   Knife: hard   Crouch + E: up"; if (V.mode === "kick") return { big: `${V.touches} TOUCHES`, small: keys }; if (V.mode === "hot") return { big: V.phase === "play" ? "TICK TICK TICK" : "NEW BOMB", small: "E: send the bomb away" };
    return { big: V.rule ? V.ruleName : V.text, small: keys, part: V.rule ? Math.max(0, (V.ruleEnd - now) / 8) : undefined };
}
function volleyBoard() {
    if (!V?.sides.length) return; const U = [...new Set(V.sides.map(s => s.u))], row = u => { const c = u.name ? "" : NAMES[u.sides[0].n] + ": ", gone = u.sides.every(s => s.out); return V.mode === "kick" ? c + unitName(u) : `${gone ? "out" : V.mode === "knock" ? u.hearts + " hearts" : V.mode === "hot" ? "in" : u.score}   ${c}${unitName(u)}`; };
    return { title: V.mode === "kick" ? "PLAYERS" : SCORED.has(V.mode) ? `FIRST TO ${vb.opt.goal}` : "LAST SIDE WINS", lines: [...U.sort((a, b) => b.score - a.score || b.hearts - a.hearts).map(row), ...(V.row && V.mode !== "kick" && V.mode !== "hot" ? [`touches in a row: ${V.row.n} of 3`] : []), ...(V.mode === "kick" ? [] : [`rally: ${V.rally}`])] };
}
// the ring: where the ball lands (ring) and what is under it now (disc)
const trace = { clear() { trace.ring?.remove(); trace.dot?.remove(); trace.ring = trace.dot = trace.at = trace.was = trace.color = undefined; } };
function ringTick() {
    const on = BALL.exists && BALL.box && (V ? V.phase === "play" || V.phase === "serve" : true) && (vb.opt.ring === "all" || vb.opt.ring === "new" && V); if (!on) { if (trace.ring) trace.clear(); return; }
    const at = ballAt(); let to = V?.plan?.to; if (!to) { to = [at[0], at[1]]; if (!V && trace.was && tickTime) { const v = sub(at, trace.was).map(q => q / tickTime), t = at[2] > LOW + 12 ? Math.min(2, (v[2] + Math.sqrt(Math.max(0, v[2] ** 2 + 1600 * (at[2] - LOW)))) / 800) : 0; to = [Math.max(824, Math.min(1288, at[0] + v[0] * t)), Math.max(3312, Math.min(3776, at[1] + v[1] * t))]; } } trace.was = at;
    if (!trace.ring) { trace.ring = K.ring(vb, [to[0], to[1], FLOOR + .6], 30, 2.5, K.color.white, [0, 0, 1], 8); trace.dot = K.disc(vb, [at[0], at[1], FLOOR + 1], 9, K.color.white); trace.at = to; }
    trace.dot?.to([at[0], at[1], FLOOR + 1]); if (Math.hypot(to[0] - trace.at[0], to[1] - trace.at[1]) > 3) { trace.at = to; trace.ring?.to([to[0], to[1], FLOOR + .6]); } const c = TINT[squareAt(to)] || K.color.white; if (c !== trace.color) { trace.color = c; trace.ring?.paint(c); }
}

// ================================================================ Risky Ralph's Roulette
const DARES = `Jump 10 times|Walk backwards around your square 3 times|Dance: crouch 8 times, fast|Look at the sky for 15 seconds|Turn around 5 times, then walk straight|Be a statue: do not move for 15 seconds|Say in the chat: I am a small potato|Say in the chat: Papyrus is the best cook|Say something nice to a guard|Say something nice to the player next to you|Sing one line of a song|Tell a joke. Somebody must laugh|Speak like a robot until the next round|Speak like a pirate for one minute|Make the sound of a cow|Make the sound of a chicken and jump|Bark like the annoying dog|Count from 10 to 0 in another language|Say your name backwards|Whisper for one minute|Look at the floor for 20 seconds|Follow the wall of your square, 2 laps|Write a poem with 2 lines in the chat|Say sorry to the ball|Tell the guards why they are great|Do a weather report for this jail|Sell your knife like on TV|Tell a story with a cat and a pizza|Crouch and stand up, 10 times, and count loud|Be the news speaker: what happens here?|Say the alphabet as far as you can in 10 seconds|Pretend that you are asleep for 15 seconds|Explain how to cook spaghetti|Laugh like a bad guy|Say 3 times fast: red ralph rolls right|Give everybody here a funny name`.split("|");
const TRUTHS = `What is your favorite map?|What is the worst food in the world?|Who here is the best player?|What was your most stupid death today?|Pizza or hamburger, and why?|Which game do you play too much?|Would you be a good guard? Why?|What did you do to come to this jail?|Which song do you hear in secret?|Are you afraid of spiders?|What is your plan to escape?|What is the best thing you ate this week?|How late did you go to bed yesterday?|Which guard is the nicest?|What animal would you like to be?|What was your first video game?|What makes you laugh every time?|Who would you take to an island?|Did you ever blame lag for a bad shot?|What is your secret talent?`.split("|");
const WHEEL = [["heal", "FULL HEALTH", 3], ["moon", "MOON JUMP", 2], ["glow", "GOLDEN LIGHT", 2], ["fast", "FAST FEET", 2], ["gold", "3 G FOR YOU", 2], ["ouch", "OUCH! 15 DAMAGE", 2], ["slow", "HEAVY FEET", 1], ["swap", "CHANGE PLACES", 2], ["none", "NOTHING AT ALL", 2]], SPAN = 20;
const rr = K.game({
    id: "roulette", title: "RISKY RALPH'S ROULETTE", goal: "Ralph picks one of you. Nobody knows who.",
    area: [[600, 2660, 230, 672, 2786, 500], ROOM],
    help: [
        ["How to play", "Stand in one of the 4 squares. A fence goes up.", "Ralph takes one square after the other.", "A green light: you are safe.", "The last one gets the red light and dies.", "Careful, guard: you are number 5!", "There is nothing to do but hope."],
        ["How Ralph chooses", "Original: there are always 5 places,", "4 squares and the guard who pressed START.", "The chance is 1 of 5 for each place.", "An empty square can lose too: then all live.", "New modes: only people who are there can lose,", "and everybody has the same chance.", "Everybody in a square has an own chance there."],
        ["Modes 1", "Russian roulette: 6 chambers, 1 bullet.", "Your turn: E pulls the trigger,", "R gives the turn away, one time per game.", "Truth or dare: a funny task. The guard says", "if it was good.", "Wheel of fortune: good and bad surprises."],
        ["Modes 2", "Double or nothing: take the gold or risk it.", "Lucky loser: one loses, all others get 1 G.", "Hot seat: the light is on you? Press E, fast!", "Who has it when the time is over is out.", "Last one standing: one out each time,", "until only one is left."],
        ["For guards", "START begins. STOP (volleyball) ends new modes.", "Guard plays too: turn it off to be safe.", "Loser: only a red light, 25 damage, or dead.", "Rounds: how many people get picked.", "Last one standing always goes to the end.", "Truth or dare: after 12 seconds a question comes", "for you: did they do it?"],
    ],
    modes: [{ id: "normal", name: "Original", about: "1 of 5 dies, the guard too" }, { id: "russian", name: "Russian roulette", about: "6 chambers, 1 bullet, E pulls the trigger" }, { id: "dare", name: "Truth or dare", about: "The light picks, then a funny task" }, { id: "wheel", name: "Wheel of fortune", about: "Good and bad surprises" },
        { id: "double", name: "Double or nothing", about: "Take the gold or risk it" }, { id: "lucky", name: "Lucky loser", about: "One loses, all others get 1 G" }, { id: "hot", name: "Hot seat", about: "Press E to give the light away" }, { id: "last", name: "Last one standing", about: "One out each time, one winner" }],
    options: [{ id: "guard", name: "The guard plays too", values: [[true, "yes"], [false, "no"]] }, { id: "loser", name: "The loser", values: [[0, "gets a red light"], [25, "gets 25 damage"], [400, "dies"]] }, { id: "rounds", name: "Rounds", values: [1, 3, 5] }, { id: "speed", name: "Speed", values: [[1, "normal"], [.6, "fast"], [1.5, "slow and mean"]] }],
    actions: [{ id: "start", name: "Start", run: p => { if (!press(START_R, p)) pop(p, "Locked: a game is running here, or wait a moment"); } }, { id: "stop", name: "Stop", run: p => { if (R) stopRoulette(`${playerName(p)} stopped the game`); else pop(p, "Nothing to stop. The original ends by itself"); } }, { id: "done", name: "The task was good", run: () => judge(true) }, { id: "bad", name: "The task was not done", run: () => judge(false) }],
    tour: [{ at: [1056, 3110, 560], look: [1056, 3544, 290], text: "Everybody stands in a square. A fence goes up.", time: 4 }, { at: [1056, 3500, 640], look: [1056, 3544, 246], text: "The light jumps from player to player and gets slower.", time: 4 }, { at: [928, 3300, 330], look: [928, 3416, 270], text: "Green is good. Red is you.", time: 3 }, { at: [652, 2660, 330], look: [652, 2783, 318], text: "The guard starts it here, and can be picked too.", time: 4 }],
    status: p => rouletteStatus(p), board: () => rouletteBoard(), recordLines: () => [K.topLine(rr, "streak", "Rounds survived in a row", String)],
    onMode() { if (R) stopRoulette("The mode was changed"); }, onReset() { R = undefined; gifts.clear(); streak.clear(); asking = undefined; },
});
const gifts = new Map(), streak = new Map(); let asking;      // gifts: slot -> effects that must end. Only what the gift changed goes back: the speed of an Undertale route stays
function gift(p, seconds, kind) { const old = gifts.get(p.slot); if (old) giftEnd(p, old); const e = { until: now + seconds, kind, had: p.speed, speed: kind === "fast" ? 1.25 : kind === "slow" ? .6 : undefined }; if (e.speed) p.speed = e.speed; if (kind === "moon") K.pull(p, .35); gifts.set(p.slot, e); }
function giftEnd(p, e) { gifts.delete(p.slot); if (e.speed && p.speed === e.speed) p.speed = e.had; if (e.kind === "moon") K.pull(p, undefined); K.glow(p); }
const NEXT = { russian: () => turnStart(), last: () => pick(), dare: () => pick(), wheel: () => pick(), double: () => pick(), lucky: () => pick(), hot: () => hotStart() };
pressed("4square_start", (e, p) => { if (rr.mode === "normal") return; if (!p) return true; if (!isGuard(p)) { pop(p, "Only guards start this game"); return true; } startRoulette(p); return true; });
function startRoulette(p) { if (V || R) return; endOriginal(); R = { mode: rr.mode, by: p.slot, phase: "wait", end: now + 20, slots: new Set(), round: 1, passed: new Set(), left: 6, text: "", log: [] }; own(true); say(`ROULETTE (${K.modeName(rr)}): go into the squares!`); }
const plays = p => p?.alive && (squareOf(p) > 0 || p.slot === R.by && rr.opt.guard), inGame = () => [...R.slots].map(who).filter(plays);
const cone = (n, color) => { for (let i = 0; i < 5; i++) for (const c of ["red", "green"]) setOn(one(`4square_${c}_${i}`), i === n && c === color); };
function light(p, color = "green") {       // the light of this moment: a mark under the feet, a line over the head and the lamp of the original
    if (R.lit !== p.slot || !R.mark || R.mark.gone) { R.mark?.remove(); R.beam?.remove(); R.mark = K.square(rr, add(p.at, [0, 0, 2.5]), 72, K.color.yellow); R.beam = K.beam(rr, add(p.at, [0, 0, 84]), add(p.at, [0, 0, 180]), 2, K.color.yellow); R.lit = p.slot; } if (R.tone !== color) for (const m of [R.mark, R.beam]) m?.paint(color === "red" ? K.color.red : K.color.yellow); R.tone = color;
    cone(p.slot === R.by && !squareOf(p) ? 0 : squareOf(p), color);
}
function dark() { R.mark?.remove(); R.beam?.remove(); R.lit = R.mark = R.beam = R.tone = undefined; cone(-1); }
function spin(then) {            // the choice is made first, then the light runs around and stops there
    const list = inGame(); if (!list.length) return stopRoulette("everybody left"); R.phase = "spin"; R.chosen = any(list).slot; R.hops = 14 + Math.floor(Math.random() * 6); R.hop = 0; R.next = now; R.then = then; R.text = "Who will it be?";
}
function spinTick() {
    if (now < R.next) return; const list = inGame(); if (!list.length) return stopRoulette("everybody left"); let at = list.findIndex(p => p.slot === R.chosen); if (at < 0) { at = Math.floor(Math.random() * list.length); R.chosen = list[at].slot; }
    const left = R.hops - R.hop, p = list[((at - left) % list.length + list.length) % list.length]; dark(); light(p); K.sound(left ? "tick" : "beep", p); if (!left) { const f = R.then; R.phase = "show"; return f(p); } R.hop++; R.next = now + (.07 + .5 * (R.hop / R.hops) ** 3) * rr.opt.speed;
}
const pause = (seconds, then) => { R.phase = "hold"; R.end = now + seconds; R.then = then; };        // a pause that dies together with the game
function lose(p, why) {
    light(p, "red"); K.sound("zap", p); K.sound("lose", p); K.glow(p, [255, 40, 40]); gift(p, 6); K.banner(rr, playerName(p), why, 2.5, "Bad"); say(`Roulette: ${playerName(p)} ${why}`); streak.set(p.slot, 0); for (const q of inGame()) if (q !== p) { const n = (streak.get(q.slot) ?? 0) + 1; streak.set(q.slot, n); K.record(rr, "streak", q, n, false); }
    if (rr.opt.loser) { const sort = rr.opt.loser; pause(1, () => { if (p.alive) hurt(p, sort); after(); }); } else pause(2.5, after); if (R.mode !== "lucky") R.slots.delete(p.slot); R.loser = p.slot; R.log.unshift(`${R.mode === "lucky" ? "lost" : "out"}: ${playerName(p)}`);
}
function after() {               // one round is over
    if (!R) return; const list = inGame(); dark(); if (!list.length) return finish(list); const cuts = R.mode === "russian" || R.mode === "last" || R.mode === "hot";
    if (cuts && list.length === 1 || R.mode !== "last" && R.round >= rr.opt.rounds) return finish(cuts ? list : []); R.round++; NEXT[R.mode]();
}
function finish(list) { if (list.length === 1) K.win(list[0], rr, 2, "survived Risky Ralph"); else if (list.length) { say(`Roulette: ${list.length} players survived, +1 G each`); for (const p of list) emit("win", p, rr, 1); K.banner(list, "SAFE!", "", 2.5, "Good"); } else K.banner(rr, "THE END", "", 2, "White"); closeRoulette(); }
function stopRoulette(why) { if (!R) return; say(`Roulette: ${why}`); closeRoulette(); }
function closeRoulette() {
    dark(); const wins = R.prizes ?? []; for (const slot of [asking?.slot, asking?.judge]) { const q = who(slot); if (q && kitOf(q).ask) K.close(q); } asking = undefined; R = undefined; K.clean(rr); setOn(DOOR, false); own(false);
    for (const [slot, kind] of wins) { const p = who(slot); if (p?.alive) { gift(p, SPAN, kind); K.glow(p, [255, 210, 40]); K.pop(p, `${SPAN} seconds: ${kind === "moon" ? "jump high!" : kind === "fast" ? "run!" : kind === "slow" ? "so heavy" : "you shine"}`); } }       // these start when the fence is open
}
function pick() { spin(p => ({ last: () => lose(p, "is out"), lucky: () => { lose(p, "is the lucky loser"); for (const q of inGame()) if (q !== p) { emit("win", q, rr, 1); K.pop(q, "+1 G"); } }, dare: () => dare(p), wheel: () => wheel(p), double: () => { R.pot = 1; double(p); } })[R.mode]()); }

// ---- Russian roulette
function turnStart() { R.left = 6; R.bullet = 1 + Math.floor(Math.random() * 6); R.shot = 0; R.text = "One bullet in 6 chambers"; spin(p => turn(p)); }
function turn(p) { R.turn = p.slot; R.phase = "turn"; R.end = now + 7; dark(); light(p); K.sound("click", p); K.banner(p, "YOUR TURN", R.passed.has(p.slot) ? "E: pull the trigger" : "E: pull the trigger   R: give it away", 3, "Gold"); }
function passTurn(p) { const list = inGame(); if (!list.length) return stopRoulette("everybody left"); turn(list.find(q => q.slot > p.slot) ?? list[0]); }
function pull(p) { R.phase = "pull"; R.shot++; const t = rr.opt.speed, bang = R.shot === R.bullet, ticks = [0, .35, .85, 1.5].map(v => v * t); R.text = `Chamber ${R.shot} ...`; K.banner(rr, "...", `${playerName(p)} pulls the trigger`, 2 * t, "White"); const ticket = R; ticks.forEach(d => later(d, () => { if (R === ticket && p.alive) K.sound("tick", p); }, "roulette")); pause(2.2 * t, () => { if (!p.alive || !plays(p)) return passTurn(p); if (bang) return lose(p, "found the bullet"); R.left--; R.text = "Click. Nothing!"; K.sound("click", p); K.banner(rr, "CLICK", `${playerName(p)} lives. ${R.left} chambers left`, 1.4, "Good"); pause(1.3, () => passTurn(p)); }); }
on("use", p => {
    if (!R || !["turn", "hot", "pull", "spin", "hold", "show"].includes(R.phase) || !R.slots.has(p.slot) || !plays(p)) return; if (p.slot === R.by && !squareOf(p) && R.turn !== p.slot && R.lit !== p.slot) return;       // the guard at the wall keeps the buttons
    if (R.phase === "turn" && R.turn === p.slot) { pull(p); return true; } if (R.phase === "hot" && R.lit === p.slot && now >= R.free) { pass(p); return true; } return squareOf(p) ? true : undefined;
});

// ---- hot seat
function hotStart() { spin(p => { R.phase = "hot"; R.boom = now + rnd(9, 20); R.beep = 0; R.free = now + .4; R.text = "The light must go away!"; K.banner(p, "PRESS E!", "give the light away", 1.5, "Gold"); }); }
function pass(p) { const others = inGame().filter(q => q !== p); K.sound("whoosh", p); dark(); if (!others.length) { R.back = now + rnd(.6, 2); return; } const q = any(others); light(q); R.free = now + .35; K.banner(q, "PRESS E!", "give the light away", 1, "Gold"); }     // alone: it comes back after a moment
function hotTick() {
    const list = inGame(); if (!list.length) return stopRoulette("everybody left"); if (R.back) { if (now < R.back) return; R.back = 0; light(list[0]); R.free = now + .2; } let p = list.find(q => q.slot === R.lit); if (!p) { dark(); light(p = any(list)); R.free = now + .3; }
    if (now >= R.beep) { R.beep = now + Math.max(.12, Math.min(.9, (R.boom - now) / 12)); K.sound("tick", p); } if (now >= R.boom) lose(p, "had the hot seat");
}

// ---- truth or dare
function dare(p) {
    K.banner(rr, playerName(p), "Truth or dare?", 3, "Gold"); asking = { slot: p.slot }; K.ask(p, "TRUTH OR DARE?", ["Truth", "Dare", "Ralph decides"], (q, j) => { if (asking?.slot === q.slot && R?.phase === "hold" && !R.task) task(q, j === 2 ? Math.floor(Math.random() * 2) : j); }); R.task = undefined; R.text = "Truth or dare?"; pause(10, () => { if (kitOf(p).ask) K.close(p); task(p, Math.floor(Math.random() * 2)); });
}
function task(p, kind) { if (!p.alive || !plays(p)) return after(); const list = kind ? DARES : TRUTHS, old = R.told ??= new Set(), t = any(list.filter(q => !old.has(q))); old.add(t); R.task = { slot: p.slot, text: t, kind, ask: now + 12 }; R.text = t; say(`${playerName(p)}, ${kind ? "DARE" : "TRUTH"}: ${t}`); K.banner(rr, kind ? "DARE" : "TRUTH", t, 7, "Gold"); K.sound("power", p); pause(60, () => judge(true)); }
function judge(good) {
    const t = R?.task; if (!t) return; const p = who(t.slot), g = who(asking?.judge); if (g && kitOf(g).ask) K.close(g); asking = undefined; R.task = undefined; if (!p?.alive || !plays(p)) { return pause(.5, after); } R.log.unshift(`${good ? "did it" : "refused"}: ${playerName(p)}`);
    if (good) { say(`Roulette: ${playerName(p)} did it. +1 G`); emit("win", p, rr, 1); K.sound("win", p); K.banner(rr, "WELL DONE", playerName(p), 2, "Good"); pause(2.2, after); } else { const keep = new Set(R.slots); lose(p, "did not do the task"); R.slots = keep; R.log.shift(); }
}
function dareTick() { const t = R.task, g = who(R.by); if (t && now >= t.ask && !t.asked && g?.alive) { t.asked = true; asking = { slot: t.slot, judge: g.slot }; K.ask(g, `Did ${playerName(who(t.slot) ?? g)} do it?`, ["Yes, +1 G", "No"], (q, j) => { if (R?.task === t) judge(j === 0); }); } }

// ---- wheel of fortune
function wheel(p) {
    const bag = WHEEL.flatMap(w => Array(w[2]).fill(w)), result = any(bag), turns = 12, ticket = R; let at = 0; for (let i = 0; i <= turns; i++) { later(at, () => { if (R !== ticket) return; const w = i === turns ? result : any(WHEEL); R.text = w[1]; K.banner(rr, w[1], playerName(p), 2.5, i === turns ? "Gold" : "White"); K.sound("tick", p); }, "roulette"); at += (.08 + .4 * (i / turns) ** 3) * rr.opt.speed; }
    pause(at + .2, () => { if (p.alive && plays(p)) reward(p, result[0], result[1]); pause(2, after); });
}
function reward(p, kind, label) {
    say(`Roulette: ${playerName(p)} gets ${label.toLowerCase()}`); R.log.unshift(`${playerName(p)}: ${label.toLowerCase()}`); const others = inGame().filter(q => q !== p && squareOf(q)); K.sound(kind === "ouch" ? "lose" : kind === "heal" ? "heal" : kind === "none" ? "wrong" : "win", p);
    if (kind === "heal") hurt(p, -100); else if (kind === "ouch") hurt(p, Math.min(15, p.pawn.GetHealth() - 1)); else if (kind === "gold") emit("win", p, rr, 3); else if (kind === "swap") { if (!squareOf(p) || !others.length) return K.pop(p, "Nobody to change with"); const q = any(others), a = [...p.at], b = [...q.at]; movePlayer(p, b); movePlayer(q, a); K.pop([p, q], "You changed places"); }
    else if (kind !== "none") (R.prizes ??= []).push([p.slot, kind]);
}

// ---- double or nothing
function double(p) {
    if (R.pot >= 8) return cash(p); R.text = `${R.pot} G for ${playerName(p)}. Take it?`; asking = { slot: p.slot }; const pot = R.pot, answer = j => { if (R?.pot !== pot || asking?.slot !== p.slot) return; asking = undefined; if (j === 0) return cash(p); R.text = "Double ..."; K.banner(rr, "DOUBLE?", `${playerName(p)} risks ${pot} G`, 1.8, "White"); K.sound("tick", p); pause(1.8 * rr.opt.speed, () => { if (!p.alive || !plays(p)) return after(); if (Math.random() < .5) { R.pot *= 2; K.sound("coin", p); K.banner(rr, `${R.pot} G!`, playerName(p), 1.5, "Gold"); double(p); } else { R.log.unshift(`nothing: ${playerName(p)}`); lose2(p); } }); };
    K.ask(p, `You have ${pot} G`, ["Take the gold", `Double: ${pot * 2} G or nothing`], (q, j) => answer(j)); pause(12, () => { if (kitOf(p).ask) K.close(p); answer(0); });
}
function lose2(p) { light(p, "red"); K.sound("lose", p); K.banner(rr, "NOTHING!", `${playerName(p)} lost the gold`, 2.2, "Bad"); say(`Roulette: ${playerName(p)} lost all the gold`); pause(2.2, after); }        // the gold is gone, that is enough
function cash(p) { R.log.unshift(`${R.pot} G: ${playerName(p)}`); K.win(p, rr, R.pot, "took the gold"); pause(2.2, after); }

function rouletteTick() {
    if (R.phase === "wait") { const n = K.all().filter(plays), some = n.some(squareOf); if (some && n.length >= (solo ? 1 : 2) || solo && n.length) { R.phase = "count"; R.end = now + 3; K.banner(rr, "GET READY", K.modeName(rr), 2.8, "White"); } else if (now >= R.end) stopRoulette("not enough players in the squares"); return; }
    if (R.phase === "count") { if (now < R.end) return; const list = K.all().filter(plays); if (!list.length || list.length < 2 && !solo) return stopRoulette("not enough players in the squares"); R.slots = new Set(list.map(p => p.slot)); R.up = true; fence(true); return NEXT[R.mode](); }
    for (const slot of [...R.slots]) if (!plays(who(slot))) R.slots.delete(slot); if (!inGame().length && R.phase !== "hold") return stopRoulette("everybody left"); if (R.lit !== undefined) { const p = who(R.lit); if (p?.alive) { const at = add(p.at, [0, 0, 2.5]); if (R.mark && len(sub(at, R.mark.at)) > .5) { R.mark.to(at); R.beam?.to(add(p.at, [0, 0, 84])); } } }
    if (R.phase === "spin") spinTick(); else if (R.phase === "hot") hotTick(); else if (R.phase === "turn") { const p = who(R.turn); if (!p || !plays(p)) return passTurn(p ?? { slot: -1 }); if (!R.passed.has(p.slot) && inGame().length > 1 && p.pawn.WasInputJustPressed(CSInputs.RELOAD)) { R.passed.add(p.slot); K.banner(p, "GIVEN AWAY", "next time you must pull", 1.5, "White"); say(`Roulette: ${playerName(p)} gives the turn away`); return passTurn(p); } if (now >= R.end) pull(p); }
    else if (R.phase === "hold") { if (R.mode === "dare") dareTick(); if (now >= R.end) { const f = R.then; f(); } }
}
function rouletteStatus(p) {
    if (!R) return; if (R.phase === "wait") return { big: "GO INTO THE SQUARES", small: `${Math.max(0, Math.ceil(R.end - now))} seconds`, part: (R.end - now) / 20 }; if (R.phase === "count") return { big: String(Math.max(1, Math.ceil(R.end - now))), small: K.modeName(rr) };
    const lit = who(R.lit), name = lit ? playerName(lit) : "..."; if (R.phase === "turn") return { big: R.turn === p.slot ? "PULL THE TRIGGER: E" : `${name}'S TURN`.toUpperCase(), small: R.turn === p.slot && !R.passed.has(p.slot) ? "R: give the turn away (one time)" : `${R.left} chambers left`, part: (R.end - now) / 7 };
    if (R.phase === "hot") return { big: R.lit === p.slot ? "PRESS E!" : name, small: "The light must go away before the time is over" }; if (R.task) return { big: name, small: R.task.text, part: Math.max(0, (R.end - now) / 60) }; return { big: name, small: R.text };
}
function rouletteBoard() {
    if (!R?.up) return; if (R.mode === "russian") return { title: "CHAMBERS", lines: [Array.from({ length: 6 }, (_, i) => (i < (R.phase === "pull" || R.phase === "hold" && R.text.startsWith("Chamber") ? R.shot - 1 : R.shot ?? 0) ? "[ - ]" : "[ ? ]")).join(" "), `${R.left} left, 1 bullet`, ...inGame().slice(0, 5).map(p => `${p.slot === R.turn ? "> " : ""}${playerName(p)}`)] };
    const n = inGame().length; return { title: R.mode === "last" ? `${n} LEFT` : `ROUND ${R.round} OF ${rr.opt.rounds}`, lines: [...R.log.slice(0, 4), ...inGame().slice(0, 4).map(p => `${p.slot === R.lit ? "> " : ""}${playerName(p)}`)] };
}
on("tick", () => {
    if (V) volleyTick(); if (R) rouletteTick(); ringTick(); for (const [slot, e] of gifts) if (now >= e.until) { const p = who(slot); if (p) giftEnd(p, e); else gifts.delete(slot); }
});

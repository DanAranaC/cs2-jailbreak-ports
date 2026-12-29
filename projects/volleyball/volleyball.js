// Volleyball: four squares, one ball, a net like a cross. The rules come from projects/undertale/extras/arena.js (eight modes), the hall from build_volleyball.py.
// The ball is no physics object: the script plans every flight and moves it, so the ring on the floor shows exactly where it lands.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode } from "cs_script/point_script";

const GAME = "volleyball", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];
const PLAY = [["mode", "Mode", ["points", "knockout", "hot potato", "kick ups", "power smash", "crazy ball", "two against two", "original"]], ["goal", "Points to win", ["3", "5", "7", "10"], "5"], ["speed", "Ball", ["slow", "normal", "fast"], "normal"], ["ghosts", "Ghosts in empty squares", ["when alone", "always", "never"]], ["fault", "A fault costs", ["only the point", "10 health", "the life"]]];
const ADV = [["ring", "Ring on the floor", ["on", "off"]], ["skill", "Ghosts and bots play", ["easy", "normal", "hard"], "normal"], ["hearts", "Hearts (knockout)", ["1", "3", "5"], "3"], ["touches", "Touches in a row", ["1", "3", "5"], "3"], ["hurt", "Original: health per hit", ["2", "4", "8"], "4"], ["count", "Countdown", ["3", "5"]]];
const MODS = [["camera", "FROM BEHIND", "everybody sees himself"], ["wind", "WIND", "the ball can turn in the air"], ["high", "HIGH JUMPS", "you are light"]];
/*INCLUDE ../sky_islands/games/core.js*/
Object.assign(SETTINGS, { mp_t_default_secondary: "", mp_ct_default_secondary: "", sv_staminajumpcost: 0, sv_staminalandcost: 0 });

const { half: HALF, floor: FLOOR, net: NET, radius: BALL, low: LOW } = MAP, LIMIT = HALF - 30, DOWN = FLOOR + BALL, NAMES = ["", "RED", "BLUE", "GREEN", "YELLOW"], TINT = [[255, 250, 235], [255, 70, 70], [80, 140, 255], [70, 230, 100], [255, 215, 60]], WHITE = TINT[0];
const MODE = () => options.play.mode, POINTS = new Set(["points", "power smash", "crazy ball", "two against two"]), PACE = { slow: 1.95, normal: 1.6, fast: 1.25 }, SKILL = { easy: .72, normal: .88, hard: .97 };
const RULES = [["moon", "MOON BALL", "slow and high"], ["rocket", "ROCKET BALL", "very fast"], ["wind", "WIND", "it turns in the air"], ["aim", "BAD AIM", "nobody knows where it goes"], ["double", "DOUBLE POINTS", "every point counts twice"], ["high", "HIGH JUMPS", "you are light"]];
const game = { phase: "off", list: [], sides: [] }, balls = [{ at: [0, 0, 0], spin: 0 }, { at: [0, 0, 0], spin: 0 }], ball = balls[0], best = { alone: 0, team: 0 }, sent = {};
const running = () => game.phase !== "off", rnd = (a, b) => a + Math.random() * (b - a), short = p => p.name.slice(0, 12);
const squareAt = q => Math.abs(q[0]) > HALF || Math.abs(q[1]) > HALF ? 0 : (q[0] < 0 ? 1 : 2) + (q[1] < 0 ? 0 : 2), squareOf = p => Math.abs(p.at[2] - FLOOR) < 160 ? squareAt(p.at) : 0, center = n => [n % 2 ? -HALF / 2 : HALF / 2, n < 3 ? -HALF / 2 : HALF / 2];
const inSquares = () => players.filter(p => p.alive && squareOf(p));

// what the map shows: only what is new is sent
const once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, visible = (name, on) => once("v" + name, !!on, () => show(name, !!on)), paint = (name, c) => once("c" + name, c.join(), () => tint(name, c));
const glide = (name, at, jump, spin = 0) => once("p" + name, [...at, spin].map(x => x.toFixed(2)).join(), () => { const o = { position: V(...add(O, at)), angles: { pitch: 0, yaw: 0, roll: spin } }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); });
function drawBalls() {
    balls.forEach((b, i) => { visible("ball_" + i, b.on || !i && !running()); if (b.on) glide("ball_" + i, b.at, b.jump, b.spin % 360); b.jump = false; visible("spot_" + i, b.on); if (b.on) glide("spot_" + i, [b.at[0], b.at[1], FLOOR + .5]); });
    const to = ball.on && ["play", "serve"].includes(game.phase) && options.adv.ring === "on" && MODE() !== "original" ? ball.plan?.to ?? (game.phase === "serve" ? center(game.server.n) : ball.at) : undefined; visible("ring", to); if (to) { glide("ring", [to[0], to[1], FLOOR + 1], true); paint("ring", TINT[squareAt(to)]); }
    if (!running()) glide("ball_0", [0, 0, MAP.post + BALL], true);
    for (const s of game.sides) if (s.ghost) { const t = now - (s.hop ?? -9), [x, y] = center(s.n); glide("ghost_" + s.n, [x, y, FLOOR + 2 + Math.sin(now * 2 + s.n) * 2 + (t < .7 ? 300 * t - 428 * t * t : 0)]); }
}

// ---------------------------------------------------------------- start and end
const humans = () => game.sides.filter(s => !s.out && !s.ghost), active = () => game.sides.filter(s => !s.out), units = () => [...new Set(active().map(s => s.u))], team = s => [...s.who].filter(alive);
const crew = l => l.length > 2 ? `${short(l[0])} +${l.length - 1}` : l.map(short).join(", "), unitName = u => u.name ?? (u.sides[0].ghost ? `Ghost ${NAMES[u.sides[0].n].toLowerCase()}` : crew(u.sides.flatMap(team)) || NAMES[u.sides[0].n].toLowerCase());
function start(p) {
    if (running()) return p && hint(p, "Stop the game first"); forget("party"); Object.assign(game, { phase: "wait", end: now + 20, sides: [], list: [], rally: 0, touches: 0, row: undefined, last: undefined, lastBy: undefined, rule: undefined, ruleEnd: 0, flight: 0, hurtAt: 0, began: now }); sound("whistle"); big(undefined, "VOLLEYBALL", "go into the squares", 2);
    const free = [4, 2, 3, 1].filter(n => !inSquares().some(q => squareOf(q) === n)); players.filter(q => q.bot && q.alive && !squareOf(q)).forEach((q, i) => { const n = free[i % (free.length || 1)] ?? 1 + i % 4, [x, y] = center(n); move(q, [x + (Math.floor(i / 4) % 3 - 1) * 40, y, FLOOR + 1]); });
}
const enough = () => { const n = new Set(inSquares().map(squareOf)).size; return n >= (MODE() === "kick ups" || options.play.ghosts !== "never" ? 1 : 2); };
function begin() {              // who stands in the squares now is in the game
    const all = inSquares(), taken = new Set(all.map(squareOf)), oneTeam = MODE() === "two against two" && new Set([...taken].map(n => n % 2)).size === 1, ghosts = MODE() !== "kick ups" && (options.play.ghosts === "always" || options.play.ghosts === "when alone" && (taken.size === 1 || oneTeam)); game.list = all; game.sides = [];
    for (let n = 1; n < 5; n++) if (taken.has(n) || ghosts) game.sides.push({ n, who: new Set(all.filter(p => squareOf(p) === n)), ghost: !taken.has(n), out: false, hp: 100 });
    if (MODE() === "two against two") { const U = [{ name: "Red + Green", score: 0, sides: [] }, { name: "Blue + Yellow", score: 0, sides: [] }]; for (const s of game.sides) (s.u = U[s.n % 2 ? 0 : 1]).sides.push(s); } else for (const s of game.sides) s.u = { score: 0, hearts: +options.adv.hearts, sides: [s] };
    if (units().length < 2 && MODE() !== "kick ups") return stop("both teams need a player");
    for (const p of players) if (p.alive && !all.includes(p) && Math.abs(p.at[0]) < HALF + 34 && Math.abs(p.at[1]) < HALF + 34) move(p, pick(MAP.watch));          // nobody gets stuck in the fence
    for (const p of all) { const [x, y] = center(squareOf(p)), q = [clamp(p.at[0], x - 100, x + 100), clamp(p.at[1], y - 100, y + 100), p.at[2]]; if (q[0] !== p.at[0] || q[1] !== p.at[1]) move(p, q); p.hitAt = 0; if (options.mods.has("camera") && !p.bot) camera(p, 1); if (p.menu) menu(p, false); }
    show("fence", true); show("fence_wall", true); for (const s of game.sides) if (s.ghost) show("ghost_" + s.n, true); game.count = all.length; if (MODE() === "original") return beginOriginal(); serve(pick(humans()), 2.2);
}
function close() {
    forget("game"); for (const p of game.list) camera(p, 0); game.phase = "off"; game.list = []; game.sides = []; game.rule = undefined; for (const b of balls) { b.on = false; b.plan = undefined; } show("fence", false); show("fence_wall", false); for (let n = 1; n < 5; n++) show("ghost_" + n, false); for (const k of Object.keys(sent)) delete sent[k]; lights(WHITE, 1);
}
function stop(why = "stopped") { if (!running()) return; const l = game.list.filter(alive); close(); if (MODE() === "original") for (const p of l) p.pawn.SetHealth(100); sound("whistle"); big(undefined, "GAME OVER", why, 2); }
function over(u) {
    const mode = MODE(), l = u ? u.sides.flatMap(team) : [], name = u && unitName(u), touches = game.touches, all = game.list.filter(alive), key = game.count === 1 ? "alone" : "team"; Console.Log(`VOLLEYBALL ${mode}: ${game.count} players, ${mode === "kick ups" ? touches + " touches" : "winner " + (name ?? "nobody")}, ${(now - game.began).toFixed(0)} s`); close(); sound("whistle"); if (mode === "original") for (const p of all) p.pawn.SetHealth(100);
    if (mode === "kick ups") { const record = touches > best[key]; big(undefined, `${touches} TOUCHES`, record ? "NEW RECORD" : `the record is ${best[key]}`, 4); if (record) { best[key] = touches; sound("win"); if (all[0]) effect("confetti", 6, add(all[0].at, [0, 0, 90]), 4); } return; }
    if (l.length) { celebrate(l[0], "WINS"); if (l.length > 1 || u.name) big(undefined, name, "WIN", 4); } else big(undefined, "GAME OVER", name ? `${name} wins` : "nobody is left", 4);
}
const drop = u => { for (const s of u.sides) { s.out = true; if (s.ghost) show("ghost_" + s.n, false); for (const p of team(s)) { camera(p, 0); move(p, pick(MAP.watch)); } } };

// ---------------------------------------------------------------- the ball
function hold(at) { Object.assign(ball, { at: [...at], plan: undefined, on: true, jump: true }); game.low = false; }
/** a flight to a place on the floor. time in the air and height of the curve give the gravity of this flight. When the net is in the way the curve gets higher */
function fly(to, time, high) {
    const from = [...ball.at], side = v => Math.sign(v || 1) * clamp(Math.abs(v), 42, LIMIT), end = [side(to[0]), side(to[1]), DOWN], cross = [0, 1].filter(i => from[i] * end[i] < 0).map(i => time * from[i] / (from[i] - end[i])); let g, up; const z = t => from[2] + up * t - g * t * t / 2, curve = () => { g = 8 * high / time ** 2; up = (end[2] - from[2]) / time + g * time / 2; }, free = () => cross.every(t => z(t) > NET + BALL + 2);
    for (curve(); !free() && high < 300; curve()) high += 10; if (!free()) { from[2] = Math.max(from[2], NET + BALL + 3); high = 60; for (curve(); !free() && high < 300; curve()) high += 10; }          // low and right at the net: lifted over it
    ball.plan = { from, to: end, t: now, time, g, v: [(end[0] - from[0]) / time, (end[1] - from[1]) / time, up] }; game.low = false; game.flight++;
}
/** true = it touches the floor now */
function lead(dt) {
    const f = ball.plan; if (!f) return false; const t = now - f.t; ball.spin += 260 * dt / f.time; if (t >= f.time) { ball.at = [...f.to]; ball.plan = undefined; game.low = true; sound("land", ball.at); return true; }
    ball.at = [f.from[0] + f.v[0] * t, f.from[1] + f.v[1] * t, f.from[2] + f.v[2] * t - f.g * t * t / 2]; return false;
}
const pace = () => PACE[options.play.speed] * Math.max(.5, (MODE() === "power smash" ? .92 : .97) ** game.rally) * (game.rule === "moon" ? 1.5 : game.rule === "rocket" ? .7 : 1);
function serve(s, wait = 1.8) {
    Object.assign(game, { phase: "serve", end: now + wait, server: s, last: undefined, lastBy: undefined, row: undefined, rally: 0, text: `BALL FOR ${s.ghost ? "A GHOST" : crew(team(s))}` }); if (MODE() === "hot potato") { game.boom = now + wait + rnd(12, 25); game.beep = 0; }
    const [x, y] = center(s.n); hold([x, y, 230]); big(undefined, NAMES[s.n], s.ghost ? "a ghost gets the ball" : crew(team(s)), 1.2);
}
/** the square a player looks to */
function aimed(p, s, others) { const yaw = p.pawn.GetEyeAngles().yaw * Math.PI / 180, at = center(s.n), score = q => { const c = center(q.n), v = [c[0] - at[0], c[1] - at[1]]; return (v[0] * Math.cos(yaw) + v[1] * Math.sin(yaw)) / Math.hypot(...v); }; return others.reduce((a, b) => score(b) > score(a) ? b : a); }
function hit(s, p, kind) {
    const others = active().filter(q => q !== s), foes = others.filter(q => q.u !== s.u), self = !p || p.bot, mode = MODE(); let to = s; if (kind !== "up" && others.length) to = game.rule === "aim" ? pick(others) : self ? pick(foes.length ? foes : others) : aimed(p, s, others);
    const same = p && game.lastBy === p; game.last = s; game.lastBy = p; game.rally++; game.row = game.row?.u === s.u ? { u: s.u, n: game.row.n + 1 } : { u: s.u, n: 1 }; if (!p) s.hop = now;
    if ((POINTS.has(mode) || mode === "knockout") && game.row.n > +options.adv.touches) return fault(s.u, `more than ${options.adv.touches} touches in a row`);
    if (mode === "kick ups") { if (!same || game.count === 1) game.touches++; else hint(p, "Two times in a row does not count", 1.5); if (game.touches && game.touches % 10 === 0) { big(undefined, String(game.touches), "touches", 1); sound("go"); } }
    const [x, y] = center(to.n), smash = kind === "smash" && mode !== "kick ups", wide = smash ? 80 : mode === "kick ups" ? Math.min(90, 25 + game.touches * 2) : 60, air = p && !grounded(p); fly([x + rnd(-wide, wide), y + rnd(-wide, wide)], pace() * (smash ? air ? .5 : .72 : 1), smash ? 45 : 130);
    game.bend = (game.rule === "wind" || options.mods.has("wind") && Math.random() < .4) && others.length > 1 && !(mode === "crazy ball" && game.rule !== "wind"); game.target = to; sound(smash ? "smash" : "pass", ball.at);
}
/** his side, when a ball is close enough for a hit: only over his own square */
function reach(p, b = ball) { const s = game.sides.find(q => !q.out && q.who.has(p)); if (!s || !b.on) return; const d = b.at.map((v, i) => v - p.at[i]), [x, y] = center(s.n); return Math.hypot(d[0], d[1]) <= 95 && d[2] > -10 && d[2] < 200 && Math.abs(b.at[0] - x) < 150 && Math.abs(b.at[1] - y) < 150 ? s : undefined; }
function tryHit(p, kind) { if (game.phase !== "play" || now < (p.hitAt ?? 0)) return false; const s = reach(p); if (!s) return false; p.hitAt = now + .45; for (const q of s.who) if (q !== p) q.hitAt = Math.max(q.hitAt ?? 0, now + .25); hit(s, p, kind); return true; }

// ---------------------------------------------------------------- points
function punish(u, out) { const d = options.play.fault === "10 health" ? 10 : options.play.fault === "the life" && out ? 1000 : 0; for (const s of u.sides) for (const p of team(s)) hurt(p, d); }
function fault(u, why) {
    const mode = MODE(), other = game.last && game.last.u !== u ? game.last.u : undefined, name = unitName(u); ball.plan = undefined; sound("whistle"); if (mode === "kick ups") return over();
    if (mode === "knockout" || mode === "hot potato") { u.hearts = mode === "hot potato" ? 0 : u.hearts - 1; big(undefined, u.hearts ? `${u.hearts} ${u.hearts === 1 ? "HEART" : "HEARTS"} LEFT` : "OUT", `${name}: ${why}`, 1.4); punish(u, !u.hearts); if (!u.hearts) drop(u); }
    else { const n = game.rule === "double" ? 2 : 1; for (const q of other ? [other] : units().filter(q => q !== u)) q.score += n; big(undefined, other ? `POINT: ${unitName(other)}` : "FAULT", `${name}: ${why}`, 1.4); punish(u, true); }
    game.phase = "pause"; game.end = now + 1.6; game.next = u;
}
function next() {               // after a point: a winner? If not, the side that lost it gets the ball
    const left = units(), top = Math.max(...left.map(u => u.score)), first = left.filter(u => u.score === top); if (left.length < 2) return over(left[0]); if (POINTS.has(MODE()) && top >= +options.play.goal && first.length === 1) return over(first[0]); if (!humans().length) return over(first[0]); const l = active().filter(s => s.u === game.next); serve(pick(l.length ? l : active()));
}
function leave() {              // who died or is gone does not play any more
    for (const s of active()) if (!s.ghost) { for (const p of [...s.who]) if (!alive(p) || squareOf(p) !== s.n) { s.who.delete(p); camera(p, 0); if (alive(p) && squareOf(p)) move(p, pick(MAP.watch)); } if (!s.who.size) { s.out = true; big(undefined, "", `${NAMES[s.n].toLowerCase()} is empty now`, 1.2); } }
    if (!humans().length) { ["original", "knockout", "hot potato"].includes(MODE()) ? over(units()[0]) : stop("everybody left"); return true; } if (MODE() !== "kick ups" && units().length < 2) { over(units()[0]); return true; }
}

function runGame(dt) {
    if (!running()) return;
    if (game.phase === "wait") { if (enough()) { game.phase = "count"; const n = +options.adv.count; game.end = now + n; for (let i = 0; i < n; i++) later(i + .01, () => { sound("beep"); big(undefined, String(n - i), MODE(), .8); }); } else if (now >= game.end) stop("not enough players in the squares"); return; }
    if (game.phase === "count") { if (!enough()) { forget("game"); game.phase = "wait"; game.end = now + 20; } else if (now >= game.end) { sound("go"); begin(); } return; }
    if (leave()) return; if (MODE() === "original") return runOriginal(dt); if (game.phase === "pause") { lead(dt); if (now >= game.end) next(); return; }
    if (game.phase === "serve") { if (game.server.out) return serve(pick(active())); if (now >= game.end) { game.phase = "play"; const [x, y] = center(game.server.n); fly([x + rnd(-30, 30), y + rnd(-30, 30)], Math.max(1.1, pace() * .9), 45); } return; }
    if (MODE() === "crazy ball" && now >= game.ruleEnd) { const r = pick(RULES.filter(q => q[0] !== game.rule)); [game.rule, game.ruleName] = r; game.ruleEnd = now + 8; big(undefined, r[1], r[2], 1.4); sound("beep"); }
    const down = lead(dt), at = ball.at, f = ball.plan;
    if (game.bend && f && now - f.t > f.time * .45) { game.bend = false; const s = pick(active().filter(q => q !== game.target)); if (s) { fly([...center(s.n)], Math.max(.7, f.time * .7), 60); sound("wind", at); } }
    if (MODE() === "hot potato") {
        const left = game.boom - now; if (now >= game.beep) { game.beep = now + clamp(left / 14, .12, 1); sound("tick", at); lights(left < 4 ? [255, 90, 60] : WHITE, 1); }
        if (left <= 0) { lights(WHITE, 1); sound("boom", at); effect("confetti", 6, at, 3); return fault((active().find(q => q.n === squareAt(at)) ?? game.last ?? pick(active())).u, "the bomb exploded there"); }
    } else if (down) return fault((active().find(q => q.n === squareAt(at)) ?? game.last ?? game.server).u, "the ball landed there");
    for (const s of active()) if (helped(s) && s.n === squareAt(at) && at[2] < 125 && (game.low || ball.plan && now - ball.plan.t > ball.plan.time * .5)) {        // ghosts and bots try once per flight. A bomb on the floor: again and again
        if (s.tried === game.flight && !(game.low && now >= s.again)) continue; s.tried = game.flight; s.again = now + rnd(.5, 1.2); if (Math.random() < Math.max(.4, SKILL[options.adv.skill] - game.rally * .012)) { hit(s, team(s)[0], Math.random() < .25 ? "smash" : "pass"); if (game.phase !== "play") return; }
    }
    for (const s of humans()) for (const p of s.who) if (!p.bot && !grounded(p)) { const d = at.map((v, i) => v - p.at[i]); if (Math.hypot(d[0], d[1]) < 34 && d[2] > 50 && d[2] < 90 && tryHit(p, "pass")) return; }        // a header
}
const helped = s => s.ghost || [...s.who].every(p => p.bot);
const kindOf = p => p.pawn.IsInputPressed(CSInputs.DUCK) || p.pawn.GetEyeAngles().pitch < -65 ? "up" : "pass";
function runHits() {
    for (const p of players) if (p.alive && !p.bot && !p.menu) {
        const use = p.pawn.WasInputJustPressed(CSInputs.USE), knife = p.pawn.WasInputJustPressed(CSInputs.ATTACK); if (use && !game.list.includes(p)) for (const [what, at] of Object.entries(MAP.buttons)) if (aimOff(p, at, 110) < 18) { if (!allowed(p)) hint(p, "Only guards start and stop the game"); else { sound("click", at); what === "start" ? start(p) : stop(); } return; }
        if ((use || knife) && running()) MODE() === "original" ? pushBy(p, knife) : tryHit(p, knife ? "smash" : kindOf(p));
    }
}
function runLight(dt) { if (game.phase !== "off" && (options.mods.has("high") || game.rule === "high")) for (const s of humans()) for (const p of s.who) if (!p.bot && alive(p) && !grounded(p)) { const v = p.pawn.GetAbsVelocity(); p.pawn.Teleport({ velocity: V(v.x, v.y, v.z + 240 * dt) }); } }

// ---------------------------------------------------------------- the original of Undertale: the ball rolls and flies just over the heads and hurts the side under it. Jump under it to push it away
function beginOriginal() { const [x, y] = center(pick(humans()).n); Object.assign(game, { phase: "play", hurtAt: now + 2 }); balls.forEach((b, i) => Object.assign(b, { at: [x, y, 240], v: [rnd(-60, 60), rnd(-60, 60), 0], on: !i, jump: true, dead: 0 })); }
function push(b, dir, flat, up) { const l = Math.hypot(dir[0], dir[1]) || 1; b.v = [dir[0] / l * flat, dir[1] / l * flat, up]; b.pushed = now; sound("pass", b.at); }
function pushBy(p, knife) {
    if (now < (p.hitAt ?? 0)) return; const b = balls.find(q => q.on && reach(p, q)); if (!b) return; p.hitAt = now + .45; const yaw = p.pawn.GetEyeAngles().yaw * Math.PI / 180; push(b, [Math.cos(yaw), Math.sin(yaw)], knife ? 380 : 260, knife ? 170 : 280);
    if (knife && !balls[1].on && active().length > 2) { Object.assign(balls[1], { at: [0, 0, 240], v: [rnd(-150, 150), rnd(-150, 150), 0], on: true, jump: true }); big(undefined, "SECOND BALL", "", 1.2); }
}
function runOriginal(dt) {
    for (const b of balls) if (b.on) {
        b.v[2] -= 520 * dt; for (let i = 0; i < 3; i++) b.at[i] += b.v[i] * dt; const flat = Math.hypot(b.v[0], b.v[1]); b.spin += flat * dt * 3;
        if (b.at[2] < LOW) { b.at[2] = LOW; b.v[2] = b.v[2] < -70 ? -b.v[2] * .7 : 0; const k = 1 - .25 * dt; b.v[0] *= k; b.v[1] *= k; } for (const i of [0, 1]) if (Math.abs(b.at[i]) > LIMIT) { b.at[i] = Math.sign(b.at[i]) * LIMIT; b.v[i] *= -.85; }
        for (const s of humans()) for (const p of s.who) if (!p.bot && !grounded(p) && now > (b.pushed ?? 0) + .3) { const d = [b.at[0] - p.at[0], b.at[1] - p.at[1]], v = p.pawn.GetAbsVelocity(); if (Math.hypot(...d) < 16 + BALL && p.at[2] + 72 > b.at[2] - BALL && p.at[2] < b.at[2]) { const yaw = p.pawn.GetEyeAngles().yaw * Math.PI / 180; push(b, Math.hypot(...d) > 7 ? d : [Math.cos(yaw), Math.sin(yaw)], 230 + Math.min(120, Math.hypot(v.x, v.y) * .5), 270); } }
        const s = active().find(q => q.n === squareAt(b.at)); if (!s) { b.dead += dt; if (b.dead > .8) { b.dead = 0; const c = center(pick(active()).n); push(b, [c[0] - b.at[0], c[1] - b.at[1]], 260, 250); } continue; } b.dead = 0;          // nobody lives there: it goes on by itself
        if (helped(s)) { if (s.under !== b) { s.under = b; s.again = now + rnd(.4, 1.5) / SKILL[options.adv.skill]; } else if (now > s.again) { s.under = undefined; s.hop = now; const l = active().filter(q => q !== s); if (l.length) { const c = center(pick(l).n); push(b, [c[0] - b.at[0], c[1] - b.at[1]], 270, 270); } } }
    }
    for (const s of active()) if (s.under && s.n !== squareAt(s.under.at)) s.under = undefined; if (now < game.hurtAt) return; game.hurtAt = now + .5;
    for (const s of active()) if (balls.some(b => b.on && squareAt(b.at) === s.n)) { const d = +options.adv.hurt; if (s.ghost) { s.hp -= d; if (s.hp <= 0) { drop({ sides: [s] }); sound("out"); big(undefined, "", `the ghost of ${NAMES[s.n].toLowerCase()} is gone`, 1.2); } } else for (const p of team(s)) { css(p, "edge", "Off", false); later(.2, () => css(p, "edge", "Off"), "screen"); sound("hit", p.at); hurt(p, d); } }
}

// ---------------------------------------------------------------- screens
function row(u) { const m = MODE(), gone = u.sides.every(s => s.out), c = u.name ? "" : NAMES[u.sides[0].n] + "  ", s = u.sides[0], n = gone ? "out" : m === "knockout" ? "I".repeat(u.hearts) : m === "hot potato" ? "in" : m === "original" ? s.ghost ? s.hp : Math.max(0, ...team(s).map(p => p.pawn.GetHealth())) : m === "kick ups" ? "" : u.score; return `${n}   ${c}${unitName(u)}`; }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const m = MODE(), on = running(), U = [...new Set(game.sides.map(s => s.u))].sort((a, b) => b.score - a.score || (b.hearts ?? 0) - (a.hearts ?? 0));
    const title = m === "kick ups" ? `RECORD ${best[game.count === 1 ? "alone" : "team"]}` : POINTS.has(m) ? `FIRST TO ${options.play.goal}` : "LAST SIDE WINS", keys = m === "original" ? "jump under the ball: push   E: push   knife: hard" : "E: pass   knife: smash   duck + E: straight up";
    const head = game.phase === "wait" ? `GO INTO THE SQUARES  ${Math.ceil(game.end - now)}` : game.phase === "count" ? "GET READY" : m === "kick ups" ? `${game.touches} TOUCHES` : m === "hot potato" && game.phase === "play" ? "TICK TICK TICK" : game.rule ? game.ruleName : m === "original" ? "KEEP IT AWAY" : game.text ?? "";
    const lines = !on ? ["VOLLEYBALL", `mode: ${m}`, "press E at START", "then go into a square", "", ""] : [title, ...U.map(row)]; if (on && game.sides.length && !["kick ups", "original", "hot potato"].includes(m)) lines.push(`rally ${game.rally}`);
    for (const p of players) if (near(p)) { css(p, "run", "Off", !on); css(p, "score", "Off", !on || !game.sides.length); if (on) { say(p, "head", head); say(p, "keys", keys); for (let i = 0; i < 6; i++) say(p, "line" + i, lines[i] ?? ""); } }
    for (let i = 0; i < MAP.lines; i++) once("b" + i, lines[i] ?? "", () => tell("board_" + i, "SetMessage", lines[i] ?? ""));
}

const only = mode => p => { if (running()) return hint(p, "Stop the game first"); options.play.mode = mode; start(p); };
const game_ = {
    near: p => Math.abs(p.at[0]) < 1000 && Math.abs(p.at[1]) < 1000, start, stop: () => stop(), locked: key => running() && ["mode", "ghosts", "goal"].includes(key),
    about: () => ({ points: "It lands on a side: a point for the last one who hit it.", knockout: "Every side has hearts. The last side wins.", "hot potato": "The ball is a bomb. Do not keep it.", "kick ups": "All together: keep it in the air.", "power smash": "Every touch makes the ball faster.", "crazy ball": "A new rule every 8 seconds.", "two against two": "Red and green against blue and yellow.", original: "Like in Undertale: the ball hurts the side under it." })[MODE()],
    help: ["Four squares, one ball. Keep it off your floor.", "E: pass it to the square you look at. Duck + E: straight up.", "Knife: a smash. Jump + knife: very fast.", "Jump into the ball: a header, no button needed.", "The ring on the floor shows where it lands.", "Press E at START, then go into a square. Desk: modes."],
    changed: key => { if (key === "camera" && running()) for (const p of game.list) if (!p.bot && alive(p)) camera(p, options.mods.has("camera") ? 1 : 0); },
    abort: close, reset: () => { for (const k of Object.keys(sent)) delete sent[k]; if (!running()) { show("fence", false); show("fence_wall", false); for (let n = 1; n < 5; n++) show("ghost_" + n, false); } drawBalls(); }, left: p => { for (const s of game.sides) s.who.delete(p); },
    tick: { hits: runHits, game: runGame, light: runLight, balls: drawBalls, screens: runScreens, low: () => { for (const p of players) if (p.alive && p.at[2] < -200) move(p, pick(MAP.watch)); } },
    tests: { original: only("original"), kick: only("kick ups"), crazy: only("crazy ball") },
};
// in the squares the knife is for the ball
Instance.OnModifyPlayerDamage(e => { const slot = e.player?.GetPlayerController()?.GetPlayerSlot(); if (running() && e.attacker && e.attacker !== e.player && game.list.some(p => p.slot === slot)) return { abort: true }; });
run();

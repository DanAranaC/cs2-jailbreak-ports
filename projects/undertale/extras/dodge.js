// Dodge course and jumprope: tutorials, new modes, options, records. The original games run in undertale.js, this file only looks at them and adds things.

// ================================================================ DODGE COURSE
// Places on the platform are [u, v, h]: from its middle along x and y (-256 to 256), and above its floor. So every attack rides with it.
const g = K.game({
    id: "dodge", title: "DODGE COURSE", goal: "Ride the platform to the end and back. Stay alive.",
    area: [[-96, 2786, 200, 512, 3640, 730], [-60, 2660, 230, 300, 2786, 430], [-96, 3128, -360, 4608, 3640, 200]],
    help: [
        ["How to play", "Stand on the platform. It goes down into the tunnel.", "Lava falls: go through the hole in each one.", "Lava steps: jump from step to step over the lava.", "Way back: pistons, lasers, then the lava falls again.", "Who is alive when the platform is up again wins."],
        ["Lava falls and lava steps", "A lava fall hurts very fast. Look for the next hole early.", "The platform is long: run back on it to win time.", "Before the lava floor, jump on the first small step.", "The platform dives under the lava and drives ahead.", "Be quick: jump back on it after the last step,", "before its end has moved away. The floor kills."],
        ["Pistons and lasers", "Pistons fall in 3 groups, one group every 1.5 seconds.", "They kill on the way down and stay down 1.5 seconds.", "Go to the place where a piston just went up, or stay", "in the free space between two rows.", "Lasers: the eye on the wall fills up in 1 second,", "then it burns for 1 second. Jump over low ones.", "Walk against the ride to stay between two lasers."],
        ["The color rule", "BLUE wall: stand still. Do not jump, do not walk.", "ORANGE wall: keep moving while it goes through you.", "WHITE wall: do not touch it. Jump, duck or use the hole.", "RED floor: leave it, something falls or shoots there.", "Each wall waits at the edge for a second before it starts.", "The text on top always tells what to do."],
        ["Modes", "Blue and orange: only the color rule.", "Jump and duck: low walls, high walls, walls with a hole.", "Bullet hell: balls fly in patterns. You can jump over them.", "Gold rush: the original course, with gold. Most gold wins.", "Skeleton show: all attacks, wave by wave."],
        ["For guards", "Left button on the wall: start. Right button: stop.", "Press stop before you start a new ride.", "Stop brings everybody in the tunnel back up.", "Old traps: auto = off when a mode has its own attacks.", "Practice shows every attack without damage. Good for", "new players. The platform must stand still for it."],
    ],
    modes: [{ id: "normal", name: "Original", about: "Lava falls, lava steps, pistons, lasers" }, { id: "colors", name: "Blue and orange", about: "Blue: stand still. Orange: keep moving" }, { id: "bones", name: "Jump and duck", about: "White walls: jump, duck or find the hole" },
        { id: "bullets", name: "Bullet hell", about: "Balls everywhere. Jump over them or run between them" }, { id: "gold", name: "Gold rush", about: "The original course with gold. Most gold wins" }, { id: "show", name: "Skeleton show", about: "Waves with all attacks and bad jokes" }],
    options: [{ id: "lives", name: "Lives", values: [[0, "health, like the original"], [3, "3 lives"], [5, "5 lives"], [1, "1 life"]] }, { id: "speed", name: "Train", values: [[1, "normal"], [1.25, "fast"], [1.5, "very fast"]] }, { id: "level", name: "Attacks", values: [[1, "normal"], [1.25, "hard"], [.8, "easy"]] },
        { id: "damage", name: "Damage of attacks", values: [[34, "34"], [15, "15"], [100, "deadly"]] }, { id: "pull", name: "Gravity", values: [[1, "normal"], [.5, "low"], [.3, "moon"]] }, { id: "traps", name: "Old traps", values: [["auto", "auto"], ["on", "on"], ["off", "off"]] }],
    actions: [{ id: "start", name: "Start the ride", run: p => button_(p, "dodge_start", "Press stop first") }, { id: "stop", name: "Stop and bring all back", run: p => button_(p, "dodge_stop", "It is not running") }, { id: "practice", name: "Practice, no damage", run: p => practice(p) }],
    tour: [{ at: [160, 2900, 470], look: [160, 3400, 230], text: "This is the platform. Everybody stands on it.", time: 4 }, { at: [240, 3384, -90], look: [1100, 3384, -260], text: "It goes down and drives into this tunnel.", time: 4 }, { at: [560, 3384, -150], look: [1000, 3384, -300], text: "Lava falls. Each one has a hole, left, right or in the middle.", time: 5 },
        { at: [1900, 3384, -130], look: [2500, 3384, -310], text: "Lava floor. Jump on the small steps, the platform dives under it.", time: 5 }, { at: [3000, 3384, -130], look: [3700, 3384, -310], text: "After the last step, jump back on the platform. Be quick!", time: 5 }, { at: [4300, 3384, -120], look: [3500, 3384, -250], text: "The platform waits here, then it goes back. Now the pistons fall.", time: 5 },
        { at: [2640, 3300, -140], look: [2200, 3600, -300], text: "Then six lasers. The eye on the wall fills up before a laser burns.", time: 5 }, { at: [1750, 3384, -150], look: [1300, 3384, -300], text: "The lava falls again, and up. Who is still alive wins.", time: 4 }],
    status: p => (R.on ? status(p) : undefined), board: () => (R.on && g.mode === "gold" && R.men.size ? { title: "GOLD", lines: rank().slice(0, 8).map(([s, m]) => `${m.gold}  ${m.name}`) } : undefined),
    recordLines: () => [K.topLine(g, "row", "Rides survived in a row", String), K.topLine(g, "crew", "Most survivors", String), K.topLine(g, "dodged", "Attacks dodged in one ride", String), K.topLine(g, "gold", "Most gold", String)],
    onMode: () => { if (R.on && !R.demo) { sweep(); R.count = 0; R.rest = now + 2.5; } }, onOption: id => { if (!R.on) return; if (id === "lives") for (const m of R.men.values()) m.lives = g.opt.lives; if (id === "pull") for (const p of riders()) gravity(p); },
    onReset: () => { R = { on: false }; },
});
const button_ = (p, name, no) => { if (!press(named(name)[0], p)) K.pop(p, no); };
const C = K.color, HALF = 256, TOP = 8, FLOOR = -343, END = 4352, HOME = [160, 3384, 228], ours = p => p.team === 2 || solo, rows = new Map();     // rows: rides survived in a row. Attacks and lives are for prisoners, guards may ride along
let R = { on: false }, P = [...HOME];
const readPlatform = () => { const at = engine("e" + DATA.platform)?.GetAbsOrigin(); if (at) P = arr(at); return !!at; };
const at3 = (u, v, h) => [P[0] + u, P[1] + v, P[2] + TOP + h], rel = p => [p.at[0] - P[0], p.at[1] - P[1], p.at[2] - P[2] - TOP];
const aboard = ([u, v, h]) => Math.abs(u) < HALF + 16 && Math.abs(v) < HALF + 16 && h > -12 && h < 160;
const riders = () => [...R.men.keys()].map(s => people.get(s)).filter(p => p?.alive && K.inside(p, g) && p.at[1] > 3100);
const rank = () => [...R.men].filter(([s]) => people.get(s)?.alive).sort((a, b) => b[1].gold - a[1].gold);
const gravity = p => K.pull(p, g.opt.pull === 1 ? undefined : g.opt.pull);

// ---------------------------------------------------------------- one ride
const trapsOff = () => (g.opt.traps === "auto" ? !["normal", "gold"].includes(g.mode) : g.opt.traps === "off");
function begin(demo = false) {
    if (R.on) finish(); readPlatform(); R = { on: true, demo, men: new Map(), atts: [], queue: [], coins: [], count: 0, rest: now + 2.5, start: now, back: false, clear: !demo && trapsOff(), trail: [], total: 0, sent: 0 };
    if (demo) return; if (g.mode !== "normal") K.banner(g, K.modeName(g), g.modes.find(m => m.id === g.mode).about, 4);
    if (R.clear) { const ride = R; later(.05, () => { if (R === ride) for (const n of ["by_climb", "by_lavafall", "by_lavafall_hurt"]) for (const e of named(n)) tell(e, "disable"); }, "traps off"); }      // after the outputs of the start button
}
function sweep() { for (const a of R.atts) a.gone = true; R.atts = []; R.queue = []; for (const c of R.coins) if (!c.c.gone) c.c.remove(); R.coins = []; R.steps = false; K.clean(g); }       // attacks and gold away
function finish() {
    if (!R.on) return; sweep(); const old = R; R = { on: false }; for (const s of old.men.keys()) { const p = people.get(s); if (p) K.pull(p, undefined); }
    if (old.clear) { for (const n of ["by_lavafall", "by_lavafall_hurt"]) for (const e of named(n)) tell(e, "enable"); if (!old.back) for (const e of named("by_climb")) tell(e, "enable"); }
}
function arrive() {              // up again: everybody on the platform has won
    const alive = riders().filter(p => aboard(rel(p))), men = R.men, total = men.size, mode = g.mode; finish(); if (!total) return;
    for (const s of men.keys()) if (!alive.some(p => p.slot === s)) rows.delete(s);
    if (!alive.length) return say("Dodge course: nobody came back"); say(`Dodge course: ${alive.length} of ${total} came back`);
    K.record(g, "crew", { pawn: { GetPlayerController: () => ({ GetPlayerName: () => `of ${total} (${playerName(alive[0])} and friends)` }) } }, alive.length, false);
    const most = Math.max(...alive.map(p => men.get(p.slot).gold)), best = mode === "gold" && most > 0 ? alive.filter(p => men.get(p.slot).gold === most) : alive;
    for (const p of alive) { const m = men.get(p.slot), n = (rows.get(p.slot) ?? 0) + 1; rows.set(p.slot, n); K.record(g, "row", p, n, false); if (m.dodged >= 1) K.record(g, "dodged", p, Math.floor(m.dodged + .01), false); if (m.gold) K.record(g, "gold", p, m.gold, false); }
    const points = mode === "normal" ? 2 : 3, words = mode === "gold" ? `wins the gold rush with ${most} gold` : "survived the dodge course";
    if (best.length <= 3) best.forEach(p => K.win(p, g, points, words)); else { say(`+${points} G for each of them`); K.confetti(add(best[0].at, [0, 0, 80])); K.sound("win", best[0]); for (const p of best) { K.banner(p, "YOU WIN", words, 3, "Good"); emit("win", p, g, points); } }     // many winners: one line in the chat, not twenty
}
before("by_platform", "startforward", () => { begin(); });
before("by_platform", "stop", () => { if (R.on && !R.demo) finish(); });
before("by_laser*", "enable", () => R.on && R.clear); before("by_piston_trigger", "enable", () => R.on && R.clear);

// ---------------------------------------------------------------- lives: a hit of a trap costs one life, shots of players work as always
let own = false;
function loseLife(p, m) { m.safe = now + 1.5; m.hits++; m.lives--; K.sound("lose", p); if (m.lives > 0) K.banner(p, "HIT!", `${m.lives} ${m.lives === 1 ? "life" : "lives"} left`, 1.4, "Bad"); return m.lives > 0; }
const ROWS = [2790, 3072, 3360, 3640];        // free places between the rows of pistons
function rescue(p) {             // out of the thing that hit the player, or it would hit again at once
    if (!R.on || !p.alive) return; const [u, , h] = rel(p), lava = named("by_climb").some(e => e.c === "trigger_hurt" && e.on && p.at[0] > 2030 && p.at[0] < 3786);
    if (PISTONS.some(e => { const b = e.d.b[0]; return !e.open && meets(p.box, [b[0], b[1], -400, b[3], b[4], b[5]]); })) { const x = ROWS.filter(q => Math.abs(q - P[0]) < 236).sort((a, b) => Math.abs(a - p.at[0]) - Math.abs(b - p.at[0]))[0]; if (x) return movePlayer(p, [x, p.at[1], P[2] + TOP + 2]); }
    if (lava) { const v = arr(p.pawn.GetAbsVelocity()); return K.boost(p, [v[0], v[1], 420]); }     // a lava jump, high enough for the next step
    if (h < -4 || Math.abs(u) > HALF) movePlayer(p, at3(0, 0, 2));
}
on("hurt", (p, { by, fall }) => {
    if (!R.on || R.demo || own || !g.opt.lives || by && by !== p || fall || !K.inside(p, g)) return; const m = R.men.get(p.slot); if (!m) return; if (now < m.safe) return { abort: true };
    if (!loseLife(p, m)) return { damage: 9999 }; later(0, () => rescue(p), "rescue"); return { abort: true };
});
function hit(p, m, a) {          // an attack of a mode
    if (now < m.safe) return; if (R.demo) { m.safe = now + 1; K.banner(p, "HIT", `${a.tip}. Only practice, no damage`, 1.6, "Bad"); return K.sound("wrong", p); }
    K.sound("zap", p); if (g.opt.lives) { if (loseLife(p, m)) return; } else { m.safe = now + .8; m.hits++; K.banner(p, "HIT!", a.tip, 1.2, "Bad"); }
    own = true; try { hurt(p, g.opt.lives ? 9999 : g.opt.damage); } finally { own = false; }
}

// ---------------------------------------------------------------- attacks. All of them wait with a warning first
const warn = () => (g.opt.level > 1 ? 1.05 : g.opt.level < 1 ? 1.5 : 1.25), pick = list => list[Math.floor(Math.random() * list.length)], spread = n => (Math.random() * 2 - 1) * n;
const LOOK = { blue: ["BLUE", "stand still", C.blue], orange: ["ORANGE", "keep moving", C.orange], low: ["LOW WALL", "jump over it", C.white], high: ["HIGH WALL", "duck", C.white], gap: ["WALL", "go through the green hole", C.white] };
function mark(a, m, u, v, h) { if (m) a.marks.push([m, u, v, h]); }
function attack(a) { if (kitCount_() > 62) return; a = { marks: [], seen: new Map(), start: now + warn(), ...a }; R.atts.push(a); a.make(a); return a; }
const kitCount_ = () => { let n = 0; for (const m of K.marks) if (m.g === g) n += m.parts.length; return n; };
const place3 = (a, q, s, h) => (a.axis ? [s, q, h] : [q, s, h]);         // q: the way the wall goes, s: along the wall
function wall(kind, axis, dir, speed, gap = 0) {
    const [, tip, color] = LOOK[kind], bars = { low: [4, 13], high: [64, 84] }[kind] ?? [6, 40, 74], parts = kind === "gap" ? [[-HALF, gap - 70], [gap + 70, HALF]] : [[-HALF, HALF]];
    attack({ kind, axis, dir, speed, gap, tip, name: LOOK[kind][0], q: -dir * HALF, tell: `${LOOK[kind][0]}: ${tip}`, make: a => {
        K.sound(kind === "blue" ? "power" : kind === "orange" ? "whoosh" : "tick", at3(0, 0, 40)); const line = (s, t, h, f) => { const A = place3(a, a.q, s, h), B = place3(a, a.q, t, h); if (t - s > 20) mark(a, f(at3(...A), at3(...B)), ...A); };
        for (const [s, t] of parts) { for (const h of bars) line(s, t, h, (A, B) => K.beam(g, A, B, 4, color)); if (kind !== "gap") line(s + 10, t - 10, .7, (A, B) => K.line(g, A, B, 9, color)); }
        if (kind === "gap") line(gap - 58, gap + 58, .7, (A, B) => K.line(g, A, B, 9, C.green));
    }, run: a => {
        const go = now >= a.start; if (go) { a.q += dir * speed * tickTime; for (const m of a.marks) m[1 + axis] = a.q; } else { const on = Math.floor((a.start - now) * 6) % 2; if (on !== a.blink) { a.blink = on; for (const [m] of a.marks) if (kind !== "gap") m.paint(on ? C.gray : color); } }
        if (go && a.blink) { a.blink = 0; for (const [m] of a.marks) if (kind !== "gap") m.paint(color); }
        if (go) for (const [p, m] of targets_()) {
            const r = m.rel, far = Math.abs(r[axis] - a.q), side = r[1 - axis], s = a.seen.get(p.slot) ?? { n: 0, bad: 0 }; if (s.done || far > 60 && !s.n) continue;
            if (far < 18 && r[2] < 100) { s.n++; const tall = p.box[5] - p.box[2]; if (kind === "blue" ? m.moving : kind === "orange" ? !m.moving : kind === "low" ? far < 14 && r[2] < 14 : kind === "high" ? r[2] + tall > 62 : Math.abs(side - gap) > 62) s.bad++; a.seen.set(p.slot, s); }
            const color = kind === "blue" || kind === "orange", over = s.n && (far >= 18 || s.n * tickTime > .35);      // the color rule looks at the whole contact, so one step too much or a short stop is forgiven
            if (color ? over && s.bad >= s.n * .55 : s.bad >= 3) { s.done = true; hit(p, m, a); } else if (over) { s.done = true; m.dodged++; }
        }
        return a.q * dir > HALF;
    } });
}
const ballMarks = (a, u, v, h, r, color) => { for (const face of [[1, 0, 0], [0, 1, 0]]) mark(a, K.disc(g, at3(u, v, h), r, color, face), u, v, h); };       // two discs, so it looks round from every side
function ball(u, v, vu, vv, wait = warn(), color = C.yellow) {
    attack({ kind: "ball", tip: "Do not touch the balls", tell: "BALLS: run between them or jump", start: now + wait, make: a => ballMarks(a, u, v, 24, 14, color), run: a => {
        if (now < a.start) return; for (const m of a.marks) { m[1] += vu * tickTime; m[2] += vv * tickTime; } const [, x, y] = a.marks[0] ?? []; if (x === undefined) return true;
        for (const [p, m] of targets_()) { const r = m.rel; if (!a.seen.has(p.slot) && Math.hypot(r[0] - x, r[1] - y) < 25 && r[2] < 34) { a.seen.set(p.slot, 1); hit(p, m, a); } }
        return Math.abs(x) > HALF || Math.abs(y) > HALF;
    } });
}
function rock(u, v) {
    attack({ kind: "rock", tip: "Leave the red circles", tell: "ROCKS: leave the red circles", make: a => { mark(a, K.disc(g, at3(u, v, .8), 46, C.red), u, v, .8); ballMarks(a, u, v, 300, 18, C.brown); a.hs = a.marks.map(m => m[3]); }, run: a => {
        const left = (a.start - now) / warn(); a.marks.forEach((m, j) => { if (j) m[3] = 12 + 288 * Math.max(0, left); }); if (left > 0) return;
        for (const [p, m] of targets_()) if (Math.hypot(m.rel[0] - u, m.rel[1] - v) < 52 && m.rel[2] < 50) hit(p, m, a); else if (!a.rest) m.dodged += .125; if (now >= (R.rocks ?? 0)) { R.rocks = now + .2; K.sound("rock", at3(u, v, 0)); } return true;
    } });
}
function blast(axis, s) {        // a red strip on the floor, then a white beam over it
    attack({ kind: "blast", axis, s, tip: "Leave the red strips", tell: "RED FLOOR: leave it", make: a => { const A = place3(a, -HALF + 46, s, .8), B = place3(a, HALF - 46, s, .8); mark(a, K.line(g, at3(...A), at3(...B), 45, C.red), ...A); }, run: a => {
        if (now < a.start) return; if (!a.fired) { a.fired = true; for (const [m] of a.marks) m.paint(C.white); const A = place3(a, -HALF + 20, s, 34), B = place3(a, HALF - 20, s, 34); mark(a, K.beam(g, at3(...A), at3(...B), 18, C.white), ...A); K.sound("zap", at3(...place3(a, 0, s, 30))); }
        for (const [p, m] of targets_()) { const n = a.seen.get(p.slot) ?? 0; if (Math.abs(m.rel[1 - axis] - s) < 50 && m.rel[2] < 90 && n < 3) { a.seen.set(p.slot, n + 1); if (n === 2) hit(p, m, a); } }
        if (now < a.start + .4) return; for (const [p, m] of targets_()) if (!(a.seen.get(p.slot) >= 3)) m.dodged++; return true;
    } });
}
const targets_ = () => R.near;   // players on the platform in this tick: [p, m]

// ---------------------------------------------------------------- patterns: each one puts its attacks into the queue and tells how long it takes
const at_ = (delay, run) => R.queue.push([now + delay, run]);
const NEED = { blue: 1.15, orange: 1.15, low: 1.2, high: 1.3, gap: 1.9 };
function chain(kinds) {          // all walls of a chain go the same way with the same speed, so there is always time between two of them
    const k = g.opt.level, axis = pick([0, 1]), dir = pick([-1, 1]), speed = (kinds.includes("gap") ? 130 : 170) * k; let t = 0, last;
    for (const kind of kinds) { if (last) t += Math.max(NEED[last], NEED[kind]) / Math.min(k, 1.1); last = kind; at_(t, () => wall(kind, axis, dir, speed, kind === "gap" ? spread(170) : 0)); }
    return t + warn() + 512 / speed;
}
function wave(lines) { const axis = pick([0, 1]), dir = pick([-1, 1]), speed = 150 * g.opt.level; for (let r = 0; r < lines; r++) at_(r * 1.5, () => { K.sound("whoosh", at3(0, 0, 40)); for (let j = 0; j < 5 - r % 2; j++) { const q = [-dir * (HALF - 2), -208 + (r % 2) * 52 + j * 104]; ball(...(axis ? [q[1], q[0], 0, dir * speed] : [q[0], q[1], dir * speed, 0])); } }); return (lines - 1) * 1.5 + warn() + 512 / speed; }
function rain(times) { for (let r = 0; r < times; r++) at_(r * 1.9, () => { K.sound("tick", at3(0, 0, 40)); const men = [...R.near]; for (let j = 0; j < 8; j++) { const m = j < 4 && men.length ? pick(men)[1].rel : undefined; rock(Math.max(-215, Math.min(215, m ? m[0] + spread(30) : spread(215))), Math.max(-215, Math.min(215, m ? m[1] + spread(30) : spread(215)))); } }); return times * 1.9; }
function spin() {
    const turn = pick([-1, 1]), first = Math.random() * 360, speed = 120 * g.opt.level, wait = warn() + .3; K.sound("power", at3(0, 0, 40)); attack({ kind: "spin", tip: "Do not touch the balls", tell: "SPIN: leave the middle, walk around it", start: now + wait + 4, make: a => mark(a, K.disc(g, at3(0, 0, .8), 80, C.red), 0, 0, .8), run: a => now >= a.start });
    for (let j = 0; j < 16; j++) at_(wait + j * .25, () => { for (const side of [0, 180]) { const a = (first + side + turn * j * 24) * RAD, c = Math.cos(a), s = Math.sin(a); ball(c * 40, s * 40, c * speed, s * speed, 0, C.pink); } }); return wait + 4 + 300 / speed;
}
function photos(times) { for (let r = 0; r < times; r++) at_(r * 1.7, () => { const axis = r % 2, free = Math.floor(Math.random() * 4), all = [-192, -64, 64, 192]; K.sound("tick", at3(0, 0, 40)); all.forEach((s, j) => { if (j !== free && j !== (free + 2) % 4) blast(axis, s); }); }); return times * 1.7 + .5; }
const SHOW = [["COLD BONES", "Blue is a calm color. Be calm.", () => chain(["blue", "blue"])], ["MORNING RUN", "Orange means sport. I only watch.", () => chain(["orange", "orange"])], ["TRAFFIC LIGHT", "I never got my driving license.", () => chain(["blue", "orange", "blue"])], ["MY FENCE", "I built it myself. That is why it has a hole.", () => chain(["gap", "gap"])], ["LEG DAY", "I skipped it. You can not.", () => chain(["low", "low", "high"])],
    ["FAMILY PHOTO", "Smile! And leave the red floor.", () => photos(3)], ["BALL GAMES", "I forgot which sport this is.", () => wave(3)], ["WEATHER REPORT", "A little rain. The rain is rocks.", () => rain(3)], ["WASHING MACHINE", "Your socks are in there too.", () => spin()], ["SPRING CLEANING", "I found all this under my bed.", () => chain(["blue", "low", "orange"])]];
const PRACTICE = [() => chain(["blue"]), () => chain(["orange"]), () => chain(["low"]), () => chain(["high"]), () => chain(["gap"]), () => wave(1), () => rain(1), () => photos(1)];
function nextAttack() {
    const n = R.count++, hard = n > 7 || g.opt.level > 1 && n > 4, two = ["blue", "orange"], three = ["low", "high", "gap"]; if (R.demo) { if (n >= PRACTICE.length) { K.banner(g, "END OF PRACTICE", "", 2); finish(); return 0; } return PRACTICE[n](); }
    if (g.mode === "colors") return chain(n < 2 ? [two[n]] : Array.from({ length: n < 5 ? 2 : hard ? 4 : 3 }, () => pick(two)));
    if (g.mode === "bones") return chain(n < 3 ? [three[n]] : Array.from({ length: hard ? 3 : 2 }, () => pick(three)));
    if (g.mode === "bullets") return [() => wave(hard ? 4 : 3), () => rain(hard ? 3 : 2), () => spin()][n % 3]();
    const [name, joke, run] = SHOW[n % SHOW.length]; K.banner(riders(), name, joke, 2.2, "White"); at_(1.6, () => { R.rest = Math.max(R.rest, now + run() + .8); }); return 9;
}
const need = () => { const n = R.count, k = g.opt.level < 1 ? 1.25 : 1; return k * (g.mode === "colors" ? (n < 2 ? 4.6 : n < 5 ? 5.8 : 8) : g.mode === "bones" ? (n < 3 ? 5.5 : 8.5) : 9); };        // seconds that the next pattern may take
function free(seconds) {         // no old trap will meet the platform in this time. They stay fair because two things never come together
    const v = 75 * g.opt.speed, wide = HALF + 30, meet = (a, b, list) => !R.clear && list.some(([x, y]) => a - wide < y && b + wide > x), there = [[637, 1628], [2048, 3768]], home = [[1952, 3584], [637, 1628]];
    if (R.back) return P[0] - seconds * v > HOME[0] && P[2] < FLOOR + 2 && !meet(P[0] - seconds * v, P[0], home);
    const way = Math.max(0, seconds - Math.max(0, P[2] - FLOOR) / v) * v, more = P[0] + way - END; return !meet(P[0], Math.min(END, P[0] + way), there) && !(more > 0 && meet(END - more, END, home));
}
function practice(p) { if (R.on) return K.pop(p, "Stop the ride first"); readPlatform(); if (Math.abs(P[0] - HOME[0]) > 2 || Math.abs(P[2] - HOME[2]) > 2) return K.pop(p, "Press stop first, the platform must be up"); if (!K.all().some(q => aboard(rel(q)))) return K.pop(p, "Somebody must stand on the platform"); begin(true); K.banner(g, "PRACTICE", "No damage. Read the text on top", 3); }

// ---------------------------------------------------------------- gold
const STEP_GOLD = [[2104, 3290], [2296, 3224], [2520, 3384], [2680, 3384], [2872, 3384], [3064, 3304], [3256, 3528], [3448, 3176], [3576, 3384]];        // on the steps over the lava
function gold() {
    const lava = !R.clear && !R.back && P[0] > 1762 && P[0] < 4054; if (!!R.steps !== lava) { for (const c of R.coins) if (!c.c.gone) c.c.remove(); R.coins = []; R.steps = lava; if (lava) for (const [x, y] of STEP_GOLD) coin([x, y, -264], 2); }
    R.coins = R.coins.filter(c => !c.c.gone); for (const c of R.coins) if (c.u !== undefined) c.c.at = at3(c.u, c.v, c.h); if (lava || now < R.start + 2) return;
    if (R.coins.length < 6 && now >= (R.nextCoin ?? 0)) { R.nextCoin = now + .5; const big = Math.random() < .2, u = spread(225), v = spread(225), h = big ? 92 : 34; if (!R.near.some(([, m]) => Math.hypot(m.rel[0] - u, m.rel[1] - v) < 90)) coin(at3(u, v, h), big ? 3 : 1, u, v, h); }       // big ones need a jump
}
function coin(at, value, u, v, h) { const c = K.coin(g, at, value > 1 ? 13 : 10, value === 3 ? C.pink : C.yellow, p => { const m = R.on && R.men.get(p.slot); if (m) { m.gold += value; K.pop(p, `+${value} gold, you have ${m.gold}`); } }, { can: p => R.on && R.men.has(p.slot) }); R.coins.push({ c, u, v, h }); }

// ---------------------------------------------------------------- every tick
function section() {
    if (R.demo) return "PRACTICE"; if (R.back) return P[0] < HOME[0] + 1 ? "GOING UP" : R.clear ? "WAY BACK" : P[0] > 3840 ? "PISTONS AHEAD" : P[0] > 2600 ? "PISTONS" : P[0] > 1900 ? "LASERS" : P[0] > 381 ? "LAVA FALLS" : "GOING HOME";
    return P[2] > FLOOR + 2 ? "GOING DOWN" : P[0] > END - 2 ? "TURNING BACK" : R.clear ? "THE TUNNEL" : P[0] < 1650 ? "LAVA FALLS" : P[0] < 3900 ? "LAVA STEPS" : "WAIT HERE";
}
function next(m) {               // what this player has to do now: the wall that reaches this player first, or the other attack that runs
    let best, near = Infinity; for (const a of R.atts) { if (!a.tell) continue; const far = a.dir ? (m?.rel ? m.rel[a.axis] * a.dir : 0) + 20 - a.q * a.dir : 9999; if (far > 0 && far < near) { near = far; best = a.tell; } } return best;
}
function status(p) {
    const m = R.men.get(p.slot), one = HOME[2] - FLOOR + END - HOME[0], way = HOME[2] - P[2] + P[0] - HOME[0], small = R.demo ? `Attack ${Math.min(R.count, PRACTICE.length)} of ${PRACTICE.length}` : `${R.left ?? 0} of ${R.men.size} left${m && g.opt.lives ? `     Lives: ${Math.max(0, m.lives)}` : ""}${g.mode === "gold" && m ? `     Gold: ${m.gold}` : ""}`;
    return { big: next(m) || section(), small, part: R.demo ? R.count / PRACTICE.length : (R.back ? 2 * one - way : way) / (2 * one) };
}
on("tick", () => {
    if (!R.on) return; const from = P; if (!readPlatform()) return finish(); if (P[0] >= END - 1) R.back = true;
    const joining = R.demo || !R.back && P[0] < 700; R.near = [];
    for (const p of people.values()) {
        if (!p.alive || !ours(p)) continue; const r = rel(p), here = aboard(r); let m = R.men.get(p.slot); if (!m) { if (!joining || !here) continue; m = { name: playerName(p), lives: g.opt.lives, safe: 0, hits: 0, dodged: 0, gold: 0, past: [] }; R.men.set(p.slot, m); if (!R.demo) gravity(p); }
        m.rel = r; m.past.push(r); if (m.past.length > 9) m.past.shift(); const [a] = m.past; m.moving = r[2] > 5 || Math.hypot(r[0] - a[0], r[1] - a[1]) > 50 * tickTime * (m.past.length - 1) && m.past.length > 3; if (here && !p.kit?.tour) R.near.push([p, m]);     // measured on the platform, the speed of the platform does not count
    }
    const left = riders(); R.left = left.length; for (const [s] of R.men) if (!left.some(p => p.slot === s)) { const p = people.get(s); if (p?.kit?.pull !== undefined) K.pull(p, undefined); }
    if (left.length || !R.men.size && joining && now < R.start + 40) R.alone = undefined; else { R.alone ??= now; if (now > R.alone + 2) { for (const s of R.men.keys()) rows.delete(s); if (R.men.size && !R.demo) say("Dodge course: nobody is left"); return finish(); } }
    if (R.back && P[2] > HOME[2] - 3 && Math.abs(P[0] - HOME[0]) < 3) return arrive();
    if (!R.demo && (R.clear || g.opt.speed !== 1)) drive_(from);
    if (g.mode === "gold" && !R.demo) gold();
    if (R.queue.length) { const due = R.queue.filter(q => q[0] <= now), ride = R; R.queue = R.queue.filter(q => q[0] > now); for (const [, run] of due) if (R === ride) run(); }
    for (const a of [...R.atts]) { if (a.gone) continue; if (a.run(a) || !a.marks.length) { a.gone = true; R.atts.splice(R.atts.indexOf(a), 1); for (const [m] of a.marks) m.remove(); continue; } for (const [m, u, v, h] of a.marks) m.to(at3(u, v, h)); if (!R.on) return; }
    if ((R.demo || !["normal", "gold"].includes(g.mode)) && now >= R.rest && !R.atts.length && !R.queue.length && (R.demo || R.near.length && free(need()))) { const ride = R, long = nextAttack(); if (R === ride && R.on) R.rest = now + long + (R.demo ? 1.5 : g.opt.level > 1 ? .4 : .9); }
});
function drive_(from) {          // each corner of the track sets the old speed again, so look at the real speed and correct it
    R.trail.push(P); if (R.trail.length > 5) R.trail.shift(); if (R.trail.length < 5 || now < R.sent + .15 || !R.back && P[0] > END - 60 || len(sub(P, from)) < .1) return;
    const real = len(sub(P, R.trail[0])) / (4 * tickTime), want = !R.clear && !R.back && P[0] > 2366 && P[0] < 3457 ? 250 : 75 * g.opt.speed; if (Math.abs(real - want) > want * .15) { R.sent = now; send("e" + DATA.platform, "SetSpeedReal", want); }
}

// ================================================================ JUMPROPE
const ROPE = ENTS[DATA.rope], CELL = [-240, 1990, -5, -64, 2578, 132], STRIPES = ["GREEN", "RED", "BLUE", "YELLOW"], PICTURE = [0, 1, 3, 2], EDGE = [2138, 2283, 2428];      // the stripes on the floor in order of y, and the picture of each color
const j = K.game({
    id: "rope", title: "JUMPROPE", goal: "Jump over the rope. Do not get hit.", area: [CELL, [-64, 2380, -5, 60, 2650, 130]],
    help: [
        ["How to play", "Stand on the line in the middle of the room.", "Jump when the rope comes down, just before your feet.", "Do not stand near the long walls: the rope is higher there.", "Each hit takes 60 health. Two hits kill.", "Fast rope: hold jump, you jump again when you land."],
        ["Colors", "The floor has 4 colors: green, red, blue, yellow.", "The wall shows one color. Go there and stay there.", "You have 4 seconds. All other colors hurt.", "Keep jumping while you walk, the rope does not wait."],
        ["Modes", "Faster and faster: a little faster every 3 turns.", "Crazy rope: it stops on top. The arrow shows the next way.", "Gold in the air: jump for the gold. First to 10 wins.", "Color orders: RED, NOT RED, RED OR BLUE. Read well.", "Duel: two jump, the others are safe. The winner stays."],
        ["For guards", "The six small buttons: speeds from slow to very fast.", "One button is for the colors, one stops the rope.", "The rope starts at the feet: warn the players first.", "The last prisoner in the room wins and the rope stops.", "Jump signal: a sound or a light says when to jump.", "Good for new players."],
    ],
    modes: [{ id: "normal", name: "Original", about: "Rope and colors like always" }, { id: "faster", name: "Faster and faster", about: "Every 3 turns a little faster" }, { id: "crazy", name: "Crazy rope", about: "Stops on top and may turn around" }, { id: "gold", name: "Gold in the air", about: "Jump for gold. First to 10 wins" }, { id: "colors", name: "Color orders", about: "RED, NOT RED, RED OR BLUE. Read well" }, { id: "duel", name: "Duel", about: "Two players jump, the winner stays" }],
    options: [{ id: "damage", name: "A hit takes", values: [[60, "60 health"], [25, "25 health"], [9999, "everything"]] }, { id: "lives", name: "Lives", values: [[0, "health, like the original"], [3, "3 lives"], [5, "5 lives"], [1, "1 life"]] }, { id: "pull", name: "Gravity", values: [[1, "normal"], [.5, "low"]] }, { id: "signal", name: "Jump signal", values: [[0, "off"], [1, "sound"], [2, "sound and light"]] }],
    actions: [{ id: "slow", name: "Start slow", run: p => button_(p, "jr_difficulty2", "Wait a moment") }, { id: "middle", name: "Start normal", run: p => button_(p, "jr_difficulty3", "Wait a moment") }, { id: "stop", name: "Stop the rope", run: p => button_(p, "jr_stop", "Wait a moment") }],
    tour: [{ at: [-152, 2030, 108], look: [-152, 2500, 20], text: "The rope turns around this room. Stand in the middle.", time: 4 }, { at: [-95, 2540, 100], look: [-190, 2060, 0], text: "In the color game the floor gets 4 colors: green, red, blue, yellow.", time: 4 }, { at: [30, 2590, 90], look: [-60, 2500, 30], text: "These buttons are for the guards: speeds, colors, stop.", time: 4 }],
    status: p => ropeStatus(p), board: () => (S.on && ["gold", "duel"].includes(j.mode) && S.men.size ? { title: j.mode === "gold" ? "GOLD" : "DUELS WON", lines: [...S.men.values()].sort((a, b) => b.gold - a.gold).slice(0, 8).map(m => `${m.gold}  ${m.name}`) } : undefined),
    recordLines: () => [K.topLine(j, "jumps", "Most jumps without a hit", String), K.topLine(j, "gold", "Most gold in the air", String), K.topLine(j, "duel", "Most duels won", String)],
    onMode: () => { if (!S.on) return; tidy(); S.away = undefined; turn(S.base); setup(); }, onOption: (id, v) => { if (!S.on) return; if (id === "lives") for (const m of S.men.values()) m.lives = v; if (id === "pull") for (const p of mates()) K.pull(p, v === 1 ? undefined : v); if (id === "signal") light(); },
    onReset: () => { S = { on: false, v: 0, men: new Map() }; original.check = 0; },
});
let S = { on: false, v: 0, men: new Map() }, mine = false; const original = { check: 0, color: "" };     // original: the color game of the guards' button
const mates = () => K.all().filter(p => ours(p) && within(p, CELL)), turn = v => { mine = true; try { tell(ROPE, "setspeed", v); } finally { mine = false; } };
const manOf = p => { let m = S.men.get(p.slot); if (!m) { m = { name: playerName(p), jumps: 0, run: 0, lives: j.opt.lives, safe: 0, hit: false, gold: 0 }; S.men.set(p.slot, m); if (j.opt.pull !== 1) K.pull(p, j.opt.pull); } return m; };
before("rope", "setspeed", (e, param) => { const v = num(param); S.v = v; if (mine) return; S.base = v; if (S.on) { S.away = undefined; S.arrow?.remove(); return; } rope.last = undefined;     // the angle of the last game would count as a way of the rope, and hit everybody at once
    S = { on: true, v, base: v, men: new Map(), turns: 0, near: true, came: false, start: now }; for (const p of mates()) manOf(p); S.first = S.men.size; setup(); });
before("rope", "stopatstartpos", () => { if (S.on && !S.v) turn(S.base); S.v = 0;      // a rope that waits on top would never come to its start
    if (S.on) stopped(); });
before("jr_autooff_relay", "trigger", e => {       // the original stops the rope when one prisoner is left. The new modes end by themselves
    if (!S.on || !e.on) return; if (j.mode !== "normal") return true; const [p, more] = mates(); if (p && !more && S.first > 1 && now > S.start + 1) later(0, () => K.win(p, j, 2, "is the last one at the rope"), "rope winner");
});
const count = (p, m) => { if (m.run > 0) K.record(j, "jumps", p, m.run, false); m.run = 0; };
function tidy() {                // everything that a mode has added
    for (const c of [...K.coins]) if (c.g === j) c.remove(); K.clean(j); S.light = S.order = S.arrow = undefined; for (const s of S.pair ?? []) { const p = people.get(s); if (p) K.glow(p); } S.pair = undefined;
    if (S.floor) { S.floor = false; for (const n of ["jr_floor", "jr_wall"]) for (const e of named(n)) tell(e, "disable"); }
}
function stopped() { tidy(); for (const [s, m] of S.men) { const p = people.get(s); if (p) { count(p, m); K.pull(p, undefined); } } S = { on: false, v: 0, men: new Map() }; }
function halt() { if (S.on && !S.v) turn(S.base); tell(named("jr_stop_relay")[0], "trigger", ""); if (S.on) stopped(); }     // like the stop button
function winner(p, points, words) { halt(); if (p) K.win(p, j, points, words); }
function setup() {
    light(); if (j.mode !== "normal" && S.turns === 0) K.banner(j, K.modeName(j), j.modes.find(m => m.id === j.mode).about, 3); S.next = 4 + Math.floor(Math.random() * 3);
    if (j.mode === "gold") for (let i = 0; i < 4; i++) airGold(); if (j.mode === "duel") { S.wait = []; S.pair = []; S.solo = undefined; for (const m of S.men.values()) m.asked = m.lost = false; S.calm = now + 3; }
    if (j.mode === "colors") { if (named("jr_toggle")[0].value) tell(named("jr_toggle")[0], "setvaluetest", "0"); S.floor = true; S.orders = 0; S.orderAt = now + 3; later(0, () => { if (S.floor) { for (const n of ["jr_floor", "jr_wall"]) for (const e of named(n)) tell(e, "enable"); wallPicture(4); } }, "colors"); }     // after the outputs of the old color game
}
const wallPicture = n => tell(named("jr_wall_texturetoggle")[0], "settextureindex", n);
pressed("jr_togglecolors", (e, p) => { if (S.on && j.mode === "colors") { if (p) K.pop(p, "This mode has its own colors"); return true; } });
output("jr_colortimer", "ontimer", () => { original.check = now + 4.5; original.color = ""; }); ["GREEN", "RED", "YELLOW", "BLUE"].forEach((name, i) => output("jr_colorlogic", "oncase0" + (i + 1), () => { original.color = name; }));
function light() { S.light?.remove(); S.light = j.opt.signal === 2 ? K.line(j, [-152, 2012, 1.8], [-152, 2554, 1.8], 5, C.gray) : undefined; S.lit = false; }
function airGold() { K.coin(j, [-152 + spread(24), 2030 + Math.random() * 500, 98], 9, C.yellow, p => { const m = S.on && manOf(p); if (!m) return; m.gold++; K.pop(p, `${m.gold} of 10`); K.record(j, "gold", p, m.gold, false); if (m.gold >= 10) return winner(p, 3, "jumped for 10 gold"); const game = S; later(1.2, () => { if (S === game && j.mode === "gold") airGold(); }, "gold"); }, { can: p => S.on && ours(p) }); }

// who is hit: ropeHurt and the color zones of undertale.js do the damage, here it becomes a life, a smaller hit or nothing
on("hurt", (p, { by, fall, damage }) => {
    if (own || !S.on && !named("jr_toggle")[0].value || by && by !== p || fall || !within(p, CELL) || !ours(p)) return; const color = named("jr_colorhurt_*").some(e => e.c === "trigger_hurt" && e.on && e.hits.get(p) === now + .5); if (!S.on && !color) return;
    const m = S.on ? manOf(p) : undefined; if (!m) return j.opt.damage === 60 ? undefined : { damage: j.opt.damage }; if (now < m.safe) return { abort: true };
    if (!color) { m.hit = true; count(p, m); } if (j.mode === "duel") { if (S.pair.includes(p.slot) && now >= S.calm) { m.lost = true; K.sound("lose", p); } return { abort: true }; }
    return blow(p, m);
});
function blow(p, m) {            // answer for "hurt": what a hit does with these options
    if (j.opt.lives) { m.lives--; m.safe = now + .8; K.sound("lose", p); if (m.lives <= 0) return { damage: 9999 }; K.banner(p, "HIT!", `${m.lives} ${m.lives === 1 ? "life" : "lives"} left`, 1.4, "Bad"); return { abort: true }; }
    return j.opt.damage === 60 ? undefined : { damage: j.opt.damage };
}
function passedBy() {            // the rope has gone under everybody
    S.turns++; for (const p of mates()) { const m = manOf(p); if (!m.hit) { m.jumps++; m.run++; } m.hit = false; }
    if (j.mode === "faster" && S.turns % 3 === 0 && Math.abs(S.v) < .8) { turn(Math.min(.8, S.v * 1.07)); K.sound("power", [-152, 2283, 60]); }
    if (j.mode === "crazy" && S.turns >= S.next) S.away = "soon"; if (j.mode === "duel") duelTurn();
}
function crazy(a) {              // stops on top, where it hurts nobody, shows the way with an arrow, and goes on
    if (S.away === "soon" && Math.abs(a) > 140) { const back = Math.random() < .6; S.way = (Math.sign(S.v) || 1) * (back ? -1 : 1); S.away = now + 1.3 + Math.random() * 1.2; turn(0); K.sound("beep", [-152, 2283, 60]); K.banner(mates(), "STOP", back ? "It turns around. Look at the arrow" : "Same way again", 1.4, "White"); const side = low(S.way); S.arrow = K.arrow(j, [-152 - side * 45, 2283, 2], [-152 + side * 45, 2283, 2], 5, C.yellow); }
    else if (typeof S.away === "number" && now >= S.away) { S.away = undefined; S.arrow?.remove(); S.next = S.turns + 3 + Math.floor(Math.random() * 4); K.sound("go", [-152, 2283, 60]); turn(S.way * Math.abs(S.base)); }
}
const low = way => -way;         // which way (x) the rope moves at the floor: with a growing angle to the left
function duelTurn() {
    if (now < S.calm || !S.pair.length) return; S.round++; const lost = S.pair.filter(s => S.men.get(s).lost); for (const s of S.pair) S.men.get(s).lost = false; if (S.pair.length === 1) { if (lost.length) return winner(undefined); if (S.round >= 10) champion(S.pair[0]); return; }
    if (lost.length === 2) { K.banner(mates(), "DRAW", "Go on", 1.2, "White"); return; } if (lost.length === 1) return duelOver(lost[0]); if (S.round % 3 === 0 && Math.abs(S.v) < .8) turn(Math.min(.8, S.v * 1.07));
}
function duelOver(slot) { const p = people.get(slot), won = S.pair.find(s => s !== slot); if (p) K.glow(p); if (p?.alive) K.banner(p, "OUT", "Now you are safe, watch the others", 2, "Bad"); S.pair = S.pair.filter(s => s !== slot); if (won !== undefined) { const m = S.men.get(won); m.gold++; const q = people.get(won); if (q) { K.record(j, "duel", q, m.gold, false); K.sound("coin", q); } } S.calm = now + 3; turn(S.base); }
function champion(slot) { const p = people.get(slot), n = S.men.get(slot).gold; winner(p, 3, n ? `is the king of the rope with ${n} duels won` : "jumped 10 times alone"); }
function duel(list_) {
    for (const p of list_) { const m = S.men.get(p.slot); if (!m.asked) { m.asked = true; S.wait.splice(Math.floor(Math.random() * (S.wait.length + 1)), 0, p.slot); } }      // everybody gets one try, also who comes in later
    const here = s => { const p = people.get(s); return p?.alive && within(p, CELL); }; for (const s of [...S.pair]) if (!here(s)) duelOver(s); if (S.pair.length === 2 || S.pair.length && S.solo === S.pair[0] && !S.wait.length) return; S.wait = S.wait.filter(here);
    while (S.pair.length < 2 && S.wait.length) { S.pair.push(S.wait.shift()); S.fresh = true; }
    if (S.pair.length === 1 && !S.wait.length) { const [s] = S.pair; if (S.men.get(s).gold) return champion(s); S.solo = s; } if (!S.pair.length) return halt();
    if (S.fresh) { S.fresh = false; S.round = 0; S.calm = now + 3; for (const s of S.pair) S.men.get(s).lost = false; const list = S.pair.map(s => people.get(s)); list.forEach((p, i) => K.glow(p, i ? [80, 140, 255] : [255, 80, 80])); K.banner(mates(), list.map(playerName).join(" vs "), list.length > 1 ? "Starts in 3 seconds. The others are safe" : "Jump 10 times", 3, "White"); }
}
const stripe = p => EDGE.filter(y => p.at[1] >= y).length;
function orders() {
    if (S.order) { const o = S.order, k = Math.floor((now - o.start) * 2.5) % 2, pic = o.kind === "not" ? (k ? 4 : PICTURE[o.a]) : o.kind === "or" ? PICTURE[k ? o.b : o.a] : PICTURE[o.a]; if (o.pic !== pic) { o.pic = pic; wallPicture(pic); } if (now < o.end) return;
        S.order = undefined; S.orderAt = now + 1.2; wallPicture(4); K.sound("zap", [-152, 2283, 60]); for (const p of mates()) { const m = manOf(p); if (o.safe.includes(stripe(p)) || now < m.safe) continue; K.pop(p, `The order was: ${o.text}`); const answer = blow(p, m); if (!answer?.abort) { own = true; try { hurt(p, answer?.damage ?? 60); } finally { own = false; } } if (!S.on) return; } return; }
    if (now < S.orderAt) return; const n = S.orders++, kind = n < 2 ? "only" : (S.bag = S.bag?.length ? S.bag : ["only", "not", "not", "or"].sort(() => Math.random() - .5)).pop(), a = Math.floor(Math.random() * 4), b = (a + 1 + Math.floor(Math.random() * 3)) % 4, time = Math.max(2.8, 4.2 - n * .1);
    S.order = { kind, a, b, start: now, end: now + time, time, safe: kind === "only" ? [a] : kind === "or" ? [a, b] : [0, 1, 2, 3].filter(q => q !== a), text: kind === "only" ? STRIPES[a] : kind === "or" ? `${STRIPES[a]} OR ${STRIPES[b]}` : `NOT ${STRIPES[a]}` }; K.banner(mates(), S.order.text, "", time, kind === "not" ? "Bad" : "White"); K.sound("beep", [-152, 2283, 60]);
}
function ropeStatus(p) {
    const old = named("jr_toggle")[0].value && now < original.check; if (!S.on && !old) return; const m = S.men.get(p.slot), o = S.order, left = o ? o.end - now : old ? original.check - now : undefined;
    return { big: o ? o.text : old && original.color ? original.color : m && within(p, CELL) ? `${m.run} JUMPS` : `${S.turns ?? 0} TURNS`, small: `${mates().length} players     Speed ${Math.round(Math.abs(S.v) * 100)}${m && j.opt.lives ? `     Lives: ${Math.max(0, m.lives)}` : ""}${left !== undefined ? `     Check in ${Math.ceil(left)}` : ""}`, part: left !== undefined ? left / (o?.time ?? 4.5) : undefined };
}
on("death", p => { const m = S.on && S.men.get(p.slot); if (m) count(p, m); });
on("tick", () => {
    if (!S.on) return; const e = engine("e" + DATA.rope); if (!e) return; const a = ropeAngle(e), near = Math.abs(a) < 40;
    if (near && !S.near && S.v) S.came = true; if (!near && S.near && S.came) { S.came = false; passedBy(); if (!S.on) return; } S.near = near;
    const here = mates(); for (const p of here) manOf(p); S.first = Math.max(S.first ?? 0, S.men.size);
    for (const [s, m] of S.men) if (!here.some(p => p.slot === s)) { const p = people.get(s); if (p?.kit?.pull !== undefined && !m.left) K.pull(p, undefined); m.left = true; } else if (m.left) { m.left = false; if (j.opt.pull !== 1) K.pull(people.get(s), j.opt.pull); }
    if (S.v && j.opt.signal) { const far = ((S.v > 0 ? -a : a) + 360) % 360 / (Math.abs(S.v) * 600), soon = far < .3; if (soon && !S.soon) K.sound("tick", [-152, here[0]?.at[1] ?? 2283, 50]); S.soon = soon; if (S.light && S.lit !== soon) { S.lit = soon; S.light.paint(soon ? C.green : C.gray); } }
    if (j.mode === "normal") return;
    if (!here.length) { S.empty ??= now; if (now > S.empty + (S.men.size ? 2 : 20)) { if (S.men.size) say("Jumprope: nobody is left"); halt(); } return; } S.empty = undefined;
    if (j.mode === "duel") return duel(here); if (S.first > 1 && here.length === 1) return winner(here[0], 2, `is the last one at the rope, ${S.men.get(here[0].slot).jumps} jumps`);
    if (j.mode === "crazy") crazy(a); if (j.mode === "colors") orders();
});

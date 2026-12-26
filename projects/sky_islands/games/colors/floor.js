// ---------------------------------------------------------------- the floor as a screen (part of colors.js)
const COLOR = MAP.colors.map(c => c.slice(1)), NAME = MAP.colors.map(c => c[0]), WHITE = [255, 255, 255], RED = [150, 0, 18], NIGHT = [16, 18, 30], CYAN = [60, 220, 255], GOLD = [255, 205, 60], LIME = [70, 255, 120];
const col = i => i % N, row = i => Math.floor(i / N), middle = i => [-H + (col(i) + .5) * S, -H + (row(i) + .5) * S], ALL = Array.from({ length: CELLS }, (_, i) => i), XY = ALL.map(middle), inGrid = (c, r) => c >= 0 && c < N && r >= 0 && r < N, cellAt = (x, y) => { const c = Math.floor((x + H) / S), r = Math.floor((y + H) / S); return inGrid(c, r) ? r * N + c : -1; };
const dim = (c, k) => [c[0] * k, c[1] * k, c[2] * k], blend = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], frac = x => x - Math.floor(x);
const rainbow = h => { const f = n => { const k = (n + frac(h) * 6) % 6; return 255 * (1 - Math.max(0, Math.min(k, 4 - k, 1))); }; return [f(5), f(3), f(1)]; };
const noise = i => frac(Math.sin(i * 127.1 + 311.7) * 43758.5453), wobble = (x, y, t) => (Math.sin(x / 140 + t) + Math.sin(y / 110 - t * 1.3) + Math.sin((x + y) / 190 + t * .7)) / 6 + .5;
// every level has smaller squares, all colors mixed (João, 2026-12-26)
const SQUARE = [5, 3, 2, 1];
function mixFloor(size) { const n = Math.ceil(N / size), bag = []; while (bag.length < n * n) bag.push(...mixed([0, 1, 2, 3, 4, 5, 6, 7, 8])); const squares = mixed(bag.slice(0, n * n)); return ALL.map(i => squares[Math.floor(row(i) / size) * n + Math.floor(col(i) / size)]); }
const PLAIN = ALL.map(i => Math.floor(col(i) / 5) + 3 * Math.floor(row(i) / 5));
const floor = { map: PLAIN, old: PLAIN, wipe: undefined, shown: new Array(CELLS).fill(""), solid: new Array(CELLS).fill(true), rim: new Array(MAP.rim).fill(""), heat: new Float32Array(CELLS), next: 0, from: 0, fx: [], idle: undefined };
const colorOf = i => floor.map[i];
// ways to change from one floor to the next: 0 = first cell that changes, 1 = last
const WIPES = [(x, y) => Math.hypot(x, y) / 1.42, (x, y) => 1 - Math.hypot(x, y) / 1.42, x => (x + 1) / 2, (x, y) => (1 - y) / 2, (x, y) => (x + y + 2) / 4, (x, y, i) => noise(i), (x, y) => Math.atan2(y, x) / 6.2832 + .5, (x, y) => Math.max(Math.abs(x), Math.abs(y)), (x, y, i) => (row(i) % 2 ? col(i) : N - 1 - col(i)) / N, (x, y) => frac(Math.atan2(y, x) / 6.2832 + .5 + Math.hypot(x, y) * .7)];
function wipeTo(map, time = .6) { const f = pick(WIPES); floor.old = floor.map; floor.map = map; floor.wipe = { at: now, time, key: XY.map(([x, y], i) => f(x / H, y / H, i)) }; }
function base(i) { const w = floor.wipe; if (!w) return COLOR[floor.map[i]]; const t = (now - w.at) / w.time - w.key[i]; return t < 0 ? COLOR[floor.old[i]] : t < .16 ? WHITE : COLOR[floor.map[i]]; }
const ring = (at, color, speed = 700, life = .8, wide = 70) => { floor.fx.push({ at: [at[0], at[1]], color, speed, life, wide, t: now }); if (floor.fx.length > 14) floor.fx.shift(); };
function light(name, shown, i, c, step = 8) { const v = [0, 1, 2].map(k => clamp(Math.round(c[k] / step) * step, 0, 255)), key = v.join(); if (shown[i] === key) return false; const e = named(name + i)[0]; if (!e) return false; e.SetColor({ r: v[0], g: v[1], b: v[2] }); shown[i] = key; return true; }
function solid(i, on) { if (floor.solid[i] === on) return; floor.solid[i] = on; show("cell_" + i, on); }

const drawing = (lines, x0, y0, k = 1) => { const out = new Set(); lines.forEach((l, r) => [...l].forEach((q, c) => { if (q !== "." && q !== " ") for (let a = 0; a < k; a++) for (let b = 0; b < k; b++) { const x = x0 + c * k + a, y = y0 - r * k - b; if (inGrid(x, y)) out.add(y * N + x); } })); return out; };       // x0, y0 = upper left cell, upright for who looks north
const DIGITS = { 3: drawing(["####", "...#", ".###", "...#", "####"], 3, 12, 2), 2: drawing(["####", "...#", "####", "#...", "####"], 3, 12, 2), 1: drawing(["..#.", ".##.", "..#.", "..#.", ".###"], 3, 12, 2) };
const LETTER = { A: [".#.", "#.#", "###", "#.#", "#.#"], B: ["##.", "#.#", "##.", "#.#", "##."], C: ["###", "#..", "#..", "#..", "###"], D: ["##.", "#.#", "#.#", "#.#", "##."] };
const BANNER = ["#####.#####.#.....#####.####..#####...", "#.....#...#.#.....#...#.#...#.#.......", "#.....#...#.#.....#...#.#...#.#.......", "#.....#...#.#.....#...#.####..#####...", "#.....#...#.#.....#...#.#.#.......#...", "#.....#...#.#.....#...#.#..#......#...", "#####.#####.#####.#####.#...#.#####..."];

// ---- nobody plays: each picture runs some seconds, then the next one. make() gives a function (cell, x, y, seconds) => color, called 8 times per second
const every = (time, action) => { let next = 0; return t => { while (t >= next) { next += time; action(t); } }; };
const IDLE = {
    plasma: () => (i, x, y, t) => rainbow(wobble(x, y, t) * 1.3 + t * .03),
    breathe: () => (i, x, y, t) => dim(COLOR[floor.map[i]], .65 + .35 * Math.sin(t * 1.6 + (x + y) / 170)),
    rings: () => (i, x, y, t) => rainbow(Math.hypot(x, y) / 700 - t * .25),
    spiral: () => (i, x, y, t) => { const k = frac(Math.atan2(y, x) / 6.2832 * 3 + Math.hypot(x, y) / 420 - t * .5); return k < .5 ? rainbow(t * .05 + Math.hypot(x, y) / 1500) : NIGHT; },
    pinwheel: () => (i, x, y, t) => COLOR[Math.floor(frac(Math.atan2(y, x) / 6.2832 + t * .08) * 9)],
    rain: () => { const drops = []; const add = every(.45, t => { drops.push([pick(XY), t, rainbow(Math.random())]); if (drops.length > 6) drops.shift(); }); let last; return (i, x, y, t) => { if (last !== t) { last = t; add(t); } let c = [8, 14, 44]; for (const [q, at, k] of drops) { const d = Math.abs(Math.hypot(x - q[0], y - q[1]) - (t - at) * 260), f = 1 - (t - at) / 2.6; if (d < 45 && f > 0) c = blend(c, k, f); } return c; }; },
    snake: () => { let body = [112, 111, 110], way = 1, food = 40, tint = 0; const step = every(.13, () => { const h = body[0], c = col(h), r = row(h), options = [1, -1, N, -N].filter(d => inGrid(c + (d === 1) - (d === -1), r + (d === N) - (d === -N)) && !body.slice(0, -1).includes(h + d)); if (!options.length || body.length > 40) { body = [112, 111, 110]; food = random(0, CELLS - 1); return; } const far = d => Math.abs(col(h + d) - col(food)) + Math.abs(row(h + d) - row(food)); way = options.sort((a, b) => far(a) - far(b) || (a === way ? -1 : 1))[0]; body.unshift(h + way); if (body[0] === food) { tint += .13; do food = random(0, CELLS - 1); while (body.includes(food)); } else body.pop(); }); let last, place = new Map(); return (i, x, y, t) => { if (last !== t) { last = t; step(t); place = new Map(body.map((q, k) => [q, k])); } const k = place.get(i); return k === 0 ? WHITE : k !== undefined ? rainbow(tint + k * .02) : i === food ? (t % .5 < .25 ? RED : [255, 60, 60]) : (col(i) + row(i)) % 2 ? [10, 26, 24] : [14, 36, 32]; }; },
    life: () => { let a = ALL.map(() => Math.random() < .35), age = ALL.map(() => 0), old = ""; const step = every(.35, () => { const b = a.map((on, i) => { let n = 0; for (let dx = -1; dx < 2; dx++) for (let dy = -1; dy < 2; dy++) if ((dx || dy) && a[(row(i) + dy + N) % N * N + (col(i) + dx + N) % N]) n++; return n === 3 || on && n === 2; }); const same = b.every((q, i) => q === a[i]); age = age.map((q, i) => b[i] ? q + 1 : 0); a = same || b.filter(Boolean).length < 6 ? ALL.map(() => Math.random() < .35) : b; }); let last; return (i, x, y, t) => { if (last !== t) { last = t; step(t); } return a[i] ? rainbow(.35 + Math.min(age[i], 12) * .05) : [6, 10, 26]; }; },
    banner: () => (i, x, y, t) => { const c = Math.floor(col(i) + t * 6) % BANNER[0].length, r = 10 - row(i); return BANNER[r]?.[c] === "#" ? rainbow(c / BANNER[0].length + t * .05) : dim(rainbow(.65 + row(i) * .01), .16); },
    heart: () => { const shape = drawing([".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."], 4, 10); const big = drawing(["..###...###..", ".#####.#####.", "#############", "#############", "#############", ".###########.", "..#########..", "...#######...", "....#####....", ".....###.....", "......#......"], 1, 12); return (i, x, y, t) => { const b = frac(t * 1.1); return (b < .18 || b > .3 && b < .45 ? big : shape).has(i) ? blend([255, 20, 60], [255, 120, 160], b < .45 ? 1 - b : 0) : dim([120, 0, 40], .15 + .15 * Math.max(0, 1 - b * 3)); }; },
    bars: () => { const h = new Array(N).fill(4); const step = every(.125, t => { for (let c = 0; c < N; c++) { const to = 2 + 11 * Math.abs(Math.sin(t * (1.1 + noise(c) * 2) + c) * Math.cos(t * .9 + noise(c + 40) * 6)); h[c] = Math.max(to, h[c] - 1); } }); let last; return (i, x, y, t) => { if (last !== t) { last = t; step(t); } const r = row(i), k = h[col(i)]; return r < k ? blend(LIME, [255, 40, 60], r / 13) : r < k + 1 ? WHITE : NIGHT; }; },
    radar: () => (i, x, y, t) => { const k = frac(-Math.atan2(y, x) / 6.2832 - t * .3), dot = noise(i + 9) > .965; return dot && k < .55 ? blend([255, 60, 60], NIGHT, k * 1.8) : blend([20, 255, 90], [0, 26, 10], Math.min(1, k * 3)); },
    flip: () => (i, x, y, t) => { const w = Math.floor(frac(t * .12) * 40) - 6 - (col(i) + row(i)), side = (col(i) + row(i) + Math.floor(t * .12)) % 2; return w > 0 && w < 2 ? WHITE : (w > 0 ? side : !side) ? [230, 60, 160] : [40, 60, 200]; },
    fireworks: () => { const S2 = []; const add = every(.8, t => { S2.push([pick(XY), t, rainbow(Math.random())]); if (S2.length > 4) S2.shift(); }); let last; return (i, x, y, t) => { if (last !== t) { last = t; add(t); } let c = [4, 5, 18]; for (const [q, at, k] of S2) { const a = t - at, d = Math.hypot(x - q[0], y - q[1]), f = Math.max(0, 1 - a / 1.5); if (d < 40 + a * 330 && d > a * 330 - 130 && (Math.floor(Math.atan2(y - q[1], x - q[0]) / 6.2832 * 12 + 50) % 2 || d < 60)) c = blend(c, k, f); } return c; }; },
    matrix: () => (i, x, y, t) => { const c = col(i), k = frac((row(i) / 22) + t * (.25 + noise(c) * .3) + noise(c + 77)); return k < .06 ? [200, 255, 210] : blend([0, 200, 60], [0, 12, 6], Math.min(1, k * 2)); },
    blobs: () => { const b = [0, 1, 2, 3].map(k => [noise(k) * 6, noise(k + 9) * 6, .4 + noise(k + 20) * .5]); return (i, x, y, t) => { let m = 0; for (const [p, q, v] of b) m += 21000 / (900 + (x - 330 * Math.sin(t * v + p)) ** 2 + (y - 330 * Math.cos(t * v * .8 + q)) ** 2); return m > .55 ? blend([255, 60, 20], [255, 230, 80], Math.min(1, m - .55)) : m > .3 ? [150, 10, 90] : [36, 4, 70]; }; },
    tunnel: () => (i, x, y, t) => { const d = Math.max(Math.abs(col(i) - 7), Math.abs(row(i) - 7)); return dim(rainbow(d * .06 - t * .12), frac(d / 4 - t * .9) < .5 ? 1 : .22); },
    mix: () => { const step = every(1.6, () => wipeTo(mixFloor(pick(SQUARE)), .9)); let last; return (i, x, y, t) => { if (last !== t) { last = t; step(t); } return base(i); }; },
};
const IDLE_TIME = 9; let idleBag = [];
function idleColor(i) {
    const d = floor.idle, t = now - d.at, c = d.draw(i, ...XY[i], d.t), k = d.before && t < 1.2 && noise(i) > t / 1.2 ? d.before(i, ...XY[i], d.t) : c, h = floor.heat[i]; return h > .02 ? blend(k, WHITE, Math.min(.9, h)) : k;
}
function nextIdle(name) { if (!idleBag.length) idleBag = mixed(Object.keys(IDLE)); const n = name ?? idleBag.pop(); if (!name && n === floor.idle?.name && idleBag.length) { idleBag.unshift(n); return nextIdle(); } floor.idle = { name: n, draw: IDLE[n](), before: floor.idle?.draw, at: now, t: 0, start: now, keep: !!name }; }

function wanted(i) {
    const [x, y] = XY[i], o = game.order; let c;
    if (game.party) { const p = game.party, d = Math.hypot(x - p.at[0], y - p.at[1]); c = p.kind === 0 ? rainbow(d / 900 - (now - p.time) * .6) : p.kind === 1 ? (frac(d / 260 - (now - p.time) * 1.4) < .5 ? GOLD : [120, 60, 0]) : (noise(i + Math.floor(now * 6)) > .55 ? rainbow(noise(i)) : [30, 20, 60]); }
    else if (game.count) c = DIGITS[game.count]?.has(i) ? WHITE : dim(base(i), .22 + .1 * Math.sin(now * 9 - Math.hypot(x, y) / 60));
    else if (!game.on) return idleColor(i);
    else if (o) c = paintOrder(o, i, x, y); else c = base(i);
    for (const f of floor.fx) { const a = now - f.t, d = Math.abs(Math.hypot(x - f.at[0], y - f.at[1]) - a * f.speed); if (a < f.life && d < f.wide) c = blend(c, f.color, .85 * (1 - a / f.life)); }
    if (o && !o.judged && options.mods.has("dark")) {      // first the whole floor for 1.5 s, then 1.3 s dim and 0.9 s bright. Dim, never black
        const L = game.level, t = (now - o.at - 1.5) % 2.2, k = now < o.at + 1.5 ? 0 : clamp(Math.min(t, 1.3 - t) / .2, 0, 1); if (k > 0) { const R = [230, 200, 170, 135][L]; let seen = false; for (const p of game.inside.values()) if (Math.hypot(p.at[0] - x, p.at[1] - y) < R) { seen = true; break; } if (!seen) c = dim(c, 1 - k * [.65, .7, .76, .86][L]); }
    }
    return c;
}
function paintOrder(o, i, x, y) {
    if (o.judged) return o.safe && !o.keep ? o.safe.has(i) ? o.shape ? WHITE : base(i) : RED : o.paint ? o.paint(i, x, y) : dim(base(i), .6);
    if (o.hidden) return base(i); if (o.paint) return o.paint(i, x, y);
    if (o.shape) { const lit = (o.lines ?? o.safe).has(i), in_ = (now - o.at) > floor.draw[i] * .35; return lit && in_ ? dim(WHITE, .93 + .07 * Math.sin(now * 5 + (x - y) / 90)) : dim(base(i), .26); }
    return base(i);
}
floor.draw = XY.map(([x, y]) => Math.hypot(x, y) / (H * 1.42));
function runFloor() {       // 16 pictures per second in a game, 8 while waiting. Only cells that change go over the network
    if (now < floor.next) return; const busy = game.on || game.count || game.party; floor.next = now + (busy ? 1 / 16 : 1 / 8); if (!players.some(near)) return;
    if (floor.wipe && now > floor.wipe.at + floor.wipe.time * 1.2) floor.wipe = undefined; floor.fx = floor.fx.filter(f => now < f.t + f.life);
    if (!busy) {
        if (!floor.idle || !floor.idle.keep && now > floor.idle.start + IDLE_TIME) nextIdle(); floor.idle.t = now - floor.idle.at;
        for (let i = 0; i < CELLS; i++) floor.heat[i] *= .8; for (const p of players) if (p.alive && p.at[2] > -10 && p.at[2] < 60) for (const i of cellsUnder(p)) floor.heat[i] = 1;      // the floor answers to feet
    }
    let budget = busy ? 230 : 130, i = floor.from; for (let k = 0; k < CELLS && budget > 0; k++) { i = (i + 1) % CELLS; if (light("cell_", floor.shown, i, wanted(i), busy ? 8 : 16)) budget--; } floor.from = i;
    const o = game.order, part = o && !o.judged ? clamp((o.end - now) / o.time, 0, 1) : 0, run = Math.floor(now * 12);
    for (let r = 0; r < MAP.rim; r++) light("rim_", floor.rim, r, o && !o.judged ? r / MAP.rim >= 1 - part ? blend([255, 40, 50], LIME, part) : NIGHT : game.on ? [90, 110, 190] : (r + run) % 15 < 4 ? rainbow(r / MAP.rim + now * .05) : [40, 48, 84], 16);
}
function lights(c, bright = 1) { for (let k = 0; k < 4; k++) { tell("live_" + k, "SetColor", c.map(x => Math.round(clamp(x, 0, 255))).join(" ")); tell("live_" + k, "SetBrightnessScale", bright); } }

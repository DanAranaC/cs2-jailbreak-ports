// Advanced colors: the floor is a screen of 15 x 15 cells. Places come from build_colors.py, measured from the middle of the island.
// Orders and times: Arcade (Thorgot, with João's changes). New: floor as a screen, moving colors, the mode "Floor drops", reasons for a mistake.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode } from "cs_script/point_script";

const MAP = /*MAPDATA*/{};
const DEBUG = true;             // test commands in the chat, bots that play, dead players come back
const O = [0, 0, 0];            // middle of the island. The final map moves it
const N = MAP.n, S = MAP.size, H = N * S / 2, CELLS = N * N;
const SETTINGS = { sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, sv_jump_precision_enable: false, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false };

// ---------------------------------------------------------------- helpers
const V = (x, y, z) => ({ x, y, z }), add = (a, b) => a.map((x, i) => x + b[i]), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const random = (a, b) => a + Math.floor(Math.random() * (b - a + 1)), pick = list => list[random(0, list.length - 1)], mixed = list => { const l = [...list]; for (let i = l.length - 1; i > 0; i--) { const j = random(0, i); [l[i], l[j]] = [l[j], l[i]]; } return l; };
const reported = new Set(), people = new Map(); let now = 0, players = [], waiting = [], found = new Map();
function safely(what, action) { try { return action(); } catch (error) { if (!reported.has(what)) Console.Log(`colors: ${what} problem: ${error}`); reported.add(what); } }
function named(name) { let l = found.get(name); if (!l?.length || l.some(e => !e?.IsValid())) found.set(name, l = Entities.FindByName(name).filter(e => e?.IsValid())); return l; }
function tell(name, input, value) { const o = { input }; if (value !== undefined) o.value = value; for (const e of named(name)) e.FireInput(o); }
const show = (name, on = true) => tell(name, on ? "Enable" : "Disable"), put = (name, at) => { for (const e of named(name)) e.Teleport({ position: V(...add(O, at)) }); };
function sound(name, at = [0, 0, 80]) { put("snd_" + name, at); tell("snd_" + name, "StartSound"); }
function later(seconds, action, group = "game") { waiting.push({ time: now + seconds, action, group }); }
const forget = group => { waiting = waiting.filter(w => w.group !== group); };
function runWaiting() { for (;;) { let first; for (const w of waiting) if (w.time <= now + 1e-4 && (!first || w.time < first.time)) first = w; if (!first) return; waiting.splice(waiting.indexOf(first), 1); safely("later " + first.group, first.action); } }
let turn = {}; function effect(kind, count, at, stop) { const n = `${kind}_${turn[kind] = ((turn[kind] ?? -1) + 1) % count}`; tell(n, "Stop"); put(n, at); later(.03, () => tell(n, "Start"), "effect"); later(stop, () => tell(n, "Stop"), "effect"); }
function personOf(pawn) {
    const c = pawn.GetPlayerController(), slot = c?.GetPlayerSlot() ?? -1; let p = people.get(slot); if (!p) people.set(slot, p = { slot });
    const q = pawn.GetAbsOrigin(); p.pawn = pawn; p.name = c?.GetPlayerName() ?? "?"; p.bot = !!c?.IsBot(); p.team = pawn.GetTeamNumber(); p.alive = pawn.IsAlive(); p.at = [q.x - O[0], q.y - O[1], q.z - O[2]]; return p;
}
const alive = p => p.pawn.IsValid() && p.pawn.IsAlive() && people.get(p.slot) === p;
function move(p, at, yaw) { const o = { position: V(...add(O, at)), velocity: V(0, 0, 0) }; if (yaw !== undefined) o.angles = { pitch: 0, yaw, roll: 0 }; p.pawn.Teleport(o); p.at = [...at]; }
const near = p => Math.abs(p.at[0]) < 1000 && Math.abs(p.at[1]) < 1000 && Math.abs(p.at[2]) < 900;

// ---------------------------------------------------------------- screens
const hud = () => named("colors_hud")[0], who = list => list === undefined ? players.filter(near) : Array.isArray(list) ? list : [list];
const changed = (p, key, value) => { const c = p.sent ??= {}; if (c[key] === value) return false; c[key] = value; return true; };      // only what is new goes over the network
function word(list, panel, name, text) { const h = hud(); if (h) for (const p of who(list)) if (changed(p, `${panel} ${name}=`, text)) h.SetDialogVariableStringForPlayer(p.slot, panel, name, text); }
function css(list, panel, name, on = true) { const h = hud(); if (h) for (const p of who(list)) if (changed(p, `${panel}.${name}`, !!on)) h.SetHasClassForPlayer(p.slot, panel, name, !!on); }
function message(p, panel, seconds) { const id = p[panel] = (p[panel] ?? 0) + 1; css(p, panel, "Off", false); later(seconds, () => { if (p[panel] === id) css(p, panel, "Off"); }, "screen"); }        // a newer message keeps its full time
function big(list, text, small = "", seconds = 1) { for (const p of who(list)) { word(p, "bigtext", "bigtext", text); word(p, "bigsmall", "bigsmall", small); message(p, "big", seconds); } }
function result(p, good, why = "") { word(p, "resulttext", "resulttext", good ? "SAFE" : "WRONG"); word(p, "why", "why", why); css(p, "result", "Bad", !good); message(p, "result", good ? 1 : 2.2); if (!good) message(p, "edge", .5); }
function hint(p, text, seconds = 3) { word(p, "hinttext", "hinttext", text); message(p, "hint", seconds); }
function chips(list, parts) {
    for (const p of parts.length ? who(list) : [...people.values()]) {
        for (const i of [0, 1]) { css(p, `chip${i}`, "Off", !parts[i]); if (!parts[i]) continue; word(p, `word${i}`, `word${i}`, parts[i].text); for (let c = 0; c < 9; c++) css(p, `chip${i}`, "c" + c, parts[i].color === c); }
        css(p, "order", "Off", !parts.length);
    }
}
let barClass = ""; function bar(seconds) { const old = barClass; if (old) css([...people.values()], "bar", old, false); barClass = "t" + clamp(Math.round(seconds * 10), 20, 60); const c = barClass; later(.05, () => { if (barClass === c) css(undefined, "bar", c); }, "screen"); }
const HELP = ["Do what the screen says before the time is over.", "The floor shows lines, circles and crosses: stand on WHITE.", "Two orders at once? Do both.", "STAR, HEART, MOON, BOLT are the signs on the towers.", "Mode Floor drops: every wrong cell falls down.", "Guards: press E at the green desk."];
function card(p, on) { p.card = on; if (on) HELP.forEach((t, i) => word(p, `help${i}`, `help${i}`, t)); css(p, "card", "Off", !on); }
function screens(order, info) { tell("screen_order", "SetMessage", order); if (info !== undefined) tell("screen_info", "SetMessage", info); }

// ---------------------------------------------------------------- the floor as a screen
const COLOR = MAP.colors.map(c => c.slice(1)), NAME = MAP.colors.map(c => c[0]), WHITE = [255, 255, 255], RED = [150, 0, 18], NIGHT = [16, 18, 30];
const col = i => i % N, row = i => Math.floor(i / N), third = i => Math.floor(col(i) / 5) + 3 * Math.floor(row(i) / 5), middle = i => [-H + (col(i) + .5) * S, -H + (row(i) + .5) * S];
const ALL = Array.from({ length: CELLS }, (_, i) => i); let place = [0, 1, 2, 3, 4, 5, 6, 7, 8];      // place[third] = color that is there now
const floor = { shown: new Array(CELLS).fill(""), solid: new Array(CELLS).fill(true), rim: new Array(MAP.rim).fill(""), next: 0, from: 0, ripple: undefined };
const colorOf = i => place[third(i)], dim = (c, k) => c.map(x => x * k), blend = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
const rainbow = h => { const f = n => { const k = (n + h * 6) % 6; return 255 * (1 - Math.max(0, Math.min(k, 4 - k, 1))); }; return [f(5), f(3), f(1)]; };
function light(name, shown, i, c) { const v = c.map(x => clamp(Math.round(x / 8) * 8, 0, 255)), key = v.join(); if (shown[i] === key) return false; const e = named(name + i)[0]; if (!e) return false; e.SetColor({ r: v[0], g: v[1], b: v[2] }); shown[i] = key; return true; }
function solid(i, on) { if (floor.solid[i] === on) return; floor.solid[i] = on; show("cell_" + i, on); }
const DIGIT = { 3: ["####", "...#", ".###", "...#", "####"], 2: ["####", "...#", "####", "#...", "####"], 1: ["..#.", ".##.", "..#.", "..#.", ".###"] };
const drawing = lines => new Set(ALL.filter(i => { const y = Math.floor((12 - row(i)) / 2), x = Math.floor((col(i) - 3) / 2); return lines[y]?.[x] === "#"; }));       // 4 x 5 points, two cells each, upright for who looks north
const DIGITS = Object.fromEntries(Object.entries(DIGIT).map(([k, l]) => [k, drawing(l)]));
function wanted(i) {
    const [x, y] = middle(i), o = game.order, base = COLOR[colorOf(i)];
    if (game.party) return rainbow(((Math.hypot(x - game.party[0], y - game.party[1]) / 900 - (now - game.party[2]) * .6) % 1 + 1) % 1);
    if (game.count) return DIGITS[game.count]?.has(i) ? WHITE : dim(base, .22);
    if (!game.on) return blend(dim(base, .55), base, .5 + .5 * Math.sin(now * 1.3 + (x + y) / 170));
    if (game.swap) return Math.abs(Math.hypot(x, y) - (now - game.swap) * 900) < 110 ? WHITE : base;
    let c = base;
    if (o?.shape && !o.hidden) c = (o.judged ? o.safe : o.lines ?? o.safe).has(i) ? WHITE : dim(base, .28);
    if (o?.judged && o.safe) c = o.safe.has(i) ? c : RED;
    if (floor.ripple) { const d = Math.abs(Math.hypot(x, y) - (now - floor.ripple) * 1500); if (d < 80) c = blend(c, WHITE, .75); }
    return c;
}
function runFloor() {       // 16 pictures per second. While nobody plays at most 60 cells change per picture, the rest comes with the next one
    if (now < floor.next) return; floor.next = now + (game.on || game.count || game.party ? 1 / 16 : 1 / 5); if (!players.some(near)) return;
    if (floor.ripple && now > floor.ripple + .6) floor.ripple = undefined; if (game.swap && now > game.swap + .8) game.swap = 0;
    let budget = game.on || game.count || game.party ? 230 : 60, i = floor.from; for (let k = 0; k < CELLS && budget > 0; k++) { i = (i + 1) % CELLS; if (light("cell_", floor.shown, i, wanted(i))) budget--; } floor.from = i;
    const o = game.order, part = o && !o.judged ? clamp((o.end - now) / o.time, 0, 1) : 0;
    for (let r = 0; r < MAP.rim; r++) light("rim_", floor.rim, r, o && !o.judged ? r / MAP.rim >= 1 - part ? blend([255, 40, 50], [70, 255, 120], part) : NIGHT : game.on ? [90, 110, 190] : [60, 70, 110]);
}
function lights(c, bright = 1) { for (let k = 0; k < 4; k++) { tell("live_" + k, "SetColor", c.map(x => Math.round(clamp(x, 0, 255))).join(" ")); tell("live_" + k, "SetBrightnessScale", bright); } }

// ---------------------------------------------------------------- the orders
const LEVELS = ["easy", "medium", "hard", "extreme"], MODES = ["classic", "drops"], DAMAGES = [0, 25, 50, 100], TIME = [4.5, 4, 3.5, 5], SHORTEST = [4.5, 4, 2, 3.5], PER_LEVEL = 6, HIDE_FROM = 10, HIDE_AFTER = 2;
const WIDTH = [3, 2, 1, 2], RADIUS = [165, 115, 80, 115], BLOCKS = [8, 6, 4, 6], BLOCK_TOP = 40;      // cells of a line, circle, number of blocks
const WHERE = ["color", "side", "corners", "line", "cross", "circle", "blocks"], WHAT = ["look", "jump", "crouch", "walk", "run"], WITH = { color: WHAT.slice(0, 4), side: WHAT, corners: WHAT.slice(0, 4), line: WHAT, cross: WHAT.slice(0, 3), circle: WHAT.slice(0, 3), blocks: ["look", "crouch"] };
const SHORT = Object.fromEntries(MAP.signs.map((n, i) => [n, i])), SIDE = [i => row(i) > 9, i => col(i) > 9, i => row(i) < 5, i => col(i) < 5];
const options = { level: 0, mode: 0, damage: 2, stop: 1, auto: true };
const game = {}; const fresh = () => ({ on: false, count: 0, party: undefined, swap: 0, order: undefined, level: 0, round: 0, total: 0, last: "", swapped: -1, startLevel: options?.level ?? 0, packs: {}, inside: new Map(), started: 0 }); Object.assign(game, fresh());
const cellsUnder = (p, r = 15) => { const out = []; for (const dx of [-r, r]) for (const dy of [-r, r]) { const c = Math.floor((p.at[0] + dx + H) / S), w = Math.floor((p.at[1] + dy + H) / S); if (c >= 0 && c < N && w >= 0 && w < N) out.push(w * N + c); } return out; };
const speed = p => { const v = p.pawn.GetAbsVelocity(); return Math.hypot(v.x, v.y); }, SIGN_AT = [[0, 700], [700, 0], [0, -700], [-700, 0]];
const turned = (p, x, y) => Math.abs(((p.pawn.GetEyeAngles().yaw - Math.atan2(y, x) * 180 / Math.PI) % 360 + 540) % 360 - 180);
const looksAt = (p, d) => { const [x, y] = SIGN_AT[d]; return turned(p, x - p.at[0], y - p.at[1]) < 28 || turned(p, x, y) < 45; };
const PLACES = {
    color(o) { const c = random(0, 8); o.safe = new Set(ALL.filter(i => colorOf(i) === c)); o.tint = COLOR[c]; return { text: NAME[c], color: c, why: `you were not on ${NAME[c]}` }; },
    side(o) { const d = random(0, 3); o.safe = new Set(ALL.filter(SIDE[d])); return { text: `GO TO THE ${MAP.signs[d]}`, why: `you were not on the ${MAP.signs[d]} side` }; },
    corners(o) { o.safe = new Set(ALL.filter(i => [0, 2, 6, 8].includes(third(i)))); return { text: "CORNERS", why: "you were not in a corner" }; },
    line(o, w) { const a = random(0, N - w), flat = random(0, 1); o.shape = true; o.safe = new Set(ALL.filter(i => { const k = flat ? row(i) : col(i); return k >= a && k < a + w; })); return { text: "LINE", why: "you were not on the white line" }; },
    cross(o, w) { const a = random(0, N - w), b = random(0, N - w), x = i => col(i) >= a && col(i) < a + w, y = i => row(i) >= b && row(i) < b + w; o.shape = true; o.safe = new Set(ALL.filter(i => x(i) && y(i))); o.lines = new Set(ALL.filter(i => x(i) || y(i))); return { text: "CROSS", why: "you were not where the lines cross" }; },
    circle(o) { const r = RADIUS[game.level], e = Math.ceil(r / S), c = middle(random(e, N - 1 - e) + N * random(e, N - 1 - e)); o.shape = true; o.safe = new Set(ALL.filter(i => { const [x, y] = middle(i); return Math.hypot(x - c[0], y - c[1]) <= r; })); return { text: "CIRCLE", why: "you were not in the white circle" }; },
    blocks(o) {     // blocks come up where nobody stands
        const full = new Set([...players.filter(alive).flatMap(p => p.at[2] > -80 && p.at[2] < 90 ? cellsUnder(p, 34) : [])]), free = mixed(ALL.filter(i => !full.has(i) && col(i) % 2 && row(i) % 2)).slice(0, BLOCKS[game.level]);
        o.safe = new Set(free); o.blocks = free; free.forEach((c, i) => { put("block_" + i, [...middle(c), BLOCK_TOP / 2]); show("block_" + i); }); o.tests.push([p => p.at[2] > BLOCK_TOP - 6 && !!p.pawn.GetGroundEntity(), "you were not on a block"]); return { text: "ON A BLOCK" };
    },
};
const THINGS = {
    look(o) { const d = random(0, 3); o.tests.push([p => looksAt(p, d), `you did not look at the ${MAP.signs[d]}`]); return { text: `LOOK AT ${MAP.signs[d]}` }; },
    jump(o) { o.jumped = new Set(); o.tests.push([p => o.jumped.has(p.slot), "you did not jump"]); return { text: "JUMP" }; },
    crouch(o) { o.tests.push([p => p.pawn.IsDucked(), "you did not crouch"]); return { text: "CROUCH" }; },
    walk(o) { o.tests.push([p => speed(p) <= 131, "you were too fast"]); return { text: "SLOW, DO NOT RUN" }; },
    run(o) { o.tests.push([p => speed(p) >= 193, "you were too slow"]); return { text: "KEEP RUNNING" }; },
};
function nextKind() {       // a pack of cards per level: nothing comes twice before all were there
    const pack = game.packs[game.level] ??= []; if (!pack.length) { pack.push(...mixed(game.level === 3 || MODES[options.mode] === "drops" ? WHERE : [...WHERE, ...WHAT])); if (pack.at(-1) === game.last) pack.unshift(pack.pop()); } return game.last = pack.pop();
}
const orderTime = () => { const t = TIME[game.level]; return game.level < 2 ? t : Math.max(SHORTEST[game.level], t - game.round * .1); };
function giveOrder(kind = nextKind()) {
    const o = { kind, tests: [], time: orderTime() }, parts = [], w = WIDTH[game.level], place = k => { const part = PLACES[k](o, w); if (part.why) o.tests.push([p => cellsUnder(p).some(i => o.safe.has(i)), part.why]); parts.push(part); }, thing = k => parts.push(THINGS[k](o));
    if (WHERE.includes(kind)) { place(kind); if (game.level === 3 || game.level === 2 && ["corners", "side", "color"].includes(kind)) thing(pick(WITH[kind])); }
    else { if (game.level > 0) place(game.level === 1 || kind === "run" ? "side" : "color"); thing(kind); }
    o.parts = parts; o.end = now + o.time; game.order = o; game.round++; game.total++; floor.ripple = now;
    const text = parts.map(p => p.text).join(" + "); chips(undefined, parts); bar(o.time); screens(text, `${game.inside.size} left   round ${game.total}`); sound("order"); lights(o.tint ?? [200, 215, 255], 1.6); if (DEBUG) botsPlay(o);
    for (const s of [2, 1, 0]) later(o.time - s - .5, () => sound("beep"));
    if (game.level === 3 && game.round > HIDE_FROM) later(HIDE_AFTER, () => { o.hidden = true; chips(undefined, []); screens("REMEMBER"); });
    later(o.time, () => judge(o));
}
function judge(o) {
    if (game.order !== o) return; o.judged = true; const drops = MODES[options.mode] === "drops" && o.safe; let wrong = 0;
    for (const p of [...game.inside.values()]) {
        if (!alive(p)) continue; const bad = o.tests.find(([test]) => !safely("order " + o.kind, () => test(p)));
        if (!bad) result(p, true); else { wrong++; mistake(p, bad[1], drops && !cellsUnder(p).some(i => o.safe.has(i))); }
    }
    sound(wrong ? "bad" : "good"); lights(wrong ? [255, 30, 40] : [70, 255, 120], 2);
    if (drops) { sound("drop"); for (const i of ALL) if (!o.safe.has(i)) later(.1 + Math.random() * .2, () => { if (game.on) solid(i, false); }); }
    later(drops ? 1.7 : .6, () => { finishOrder(); later(drops ? .5 : .1, next); });
}
function mistake(p, why, falls) {       // falls = the pit does the rest
    result(p, false, why); safely("glow", () => { p.pawn.Glow({ r: 255, g: 30, b: 40 }); later(1, () => { if (p.pawn.IsValid()) p.pawn.Unglow(); }, "effect"); });
    if (falls) return; effect("spark", 8, add(p.at, [0, 0, 40]), .6); hurt(p);
}
function hurt(p) { const d = DAMAGES[options.damage]; if (d && alive(p)) p.pawn.TakeDamage({ damage: d === 100 ? 1000 : d, damageTypes: CSDamageTypes.SHOCK, damageFlags: CSDamageFlags.IGNORE_ARMOR }); }
function finishOrder() { const o = game.order; game.order = undefined; if (o?.blocks) o.blocks.forEach((_, i) => { show("block_" + i, false); put("block_" + i, [0, 0, MAP.pit - 200]); }); closeFloor(); chips(undefined, []); lights([150, 170, 255], 1); }
function closeFloor() { for (const p of players) if (alive(p) && p.at[2] < -4 && p.at[2] > -76 && inside(p, 20)) bringOut(p); for (const i of ALL) solid(i, true); }      // nobody may be in a cell when it comes back
function next() {
    if (!game.on || enough()) return;
    if (options.level !== game.level) { game.level = options.level; game.round = 0; return announce(); }
    if (game.round >= PER_LEVEL && options.auto && game.level < 3) { game.round = 0; game.level = ++options.level; sound("level"); return announce(); }
    if (game.level >= 2 && game.round && game.round % 3 === 0 && game.swapped !== game.total) { game.swapped = game.total; game.swap = now; place = mixed(place); sound("shuffle"); big(undefined, "COLORS MOVE", "", 1); later(1.2, next); return; }
    giveOrder(game.wish); 
}
function announce() { big(undefined, LEVELS[game.level].toUpperCase(), ["", "less time, smaller shapes", "the colors change places", "always two orders"][game.level], 1.6); refreshMenus(); later(2, next); }

// ---------------------------------------------------------------- start, players, end
const inside = (p, more = 0) => Math.abs(p.at[0]) < H + more && Math.abs(p.at[1]) < H + more;
const candidates = () => { const on = players.filter(p => p.alive && inside(p) && p.at[2] > -20 && p.at[2] < 200), t = on.filter(p => p.team === 2); return t.length ? t : DEBUG ? on : []; };       // guards do not play. Only when João tests alone
function start(by) {
    if (game.on || game.count) return; endParty(); Object.assign(game, fresh()); game.level = options.level; place = [0, 1, 2, 3, 4, 5, 6, 7, 8]; if (DEBUG) botsCome();
    if (!candidates().length) { if (by) hint(by, "Nobody is on the floor"); return; }
    for (const [i, n] of [3, 2, 1].entries()) later(i, () => { game.count = n; big(undefined, String(n), "", .7); sound("beep"); screens(String(n)); });
    game.count = 3; later(3, () => {
        game.count = 0; for (const p of candidates()) game.inside.set(p.slot, p); game.started = game.inside.size; if (!game.started) { screens("ADVANCED COLORS"); return; }
        game.on = true; show("field"); sound("go"); big(undefined, "GO", LEVELS[game.level], .8); later(1, next); refreshMenus();
    });
}
function stop(text = "ADVANCED COLORS") { forget("game"); const was = game.on || game.count; finishOrder(); game.on = false; game.count = 0; game.swap = 0; game.inside.clear(); show("field", false); if (was) { options.level = game.startLevel; screens(text, "press E at the desk"); css([...people.values()], "state", "Off"); } refreshMenus(); }
function enough() {
    const left = [...game.inside.values()].filter(alive); if (left.length && !(game.started > options.stop && left.length <= options.stop)) return false;
    stop(left.length ? left.length === 1 ? `${left[0].name} WINS` : `${left.length} WINNERS` : "NOBODY WINS"); if (left.length) party(left); else big(undefined, "NOBODY WINS", "", 2.5); return true;
}
function party(winners) {
    const p = winners[0]; game.party = [p.at[0], p.at[1], now]; sound("win"); sound("party"); big(undefined, winners.length === 1 ? p.name : `${winners.length} WINNERS`, winners.length === 1 ? "wins Advanced colors" : winners.map(w => w.name).slice(0, 6).join(", "), 4); lights([255, 215, 90], 2.2);
    for (const w of winners.slice(0, 6)) { effect("confetti", 6, add(w.at, [0, 0, 90]), 4); if (!w.bot) camera(w, true); } later(4.5, endParty, "party");
}
function endParty() { if (!game.party) return; game.party = undefined; forget("party"); for (const p of people.values()) camera(p, false); lights([150, 170, 255], 1); }
function camera(p, on) {        // the winner sees himself from outside
    if (!on && !p.camera) return; safely("camera", () => { p.camera = on; if (!p.pawn?.IsValid()) return; const c = p.pawn.GetCustomCamera(); if (on) { c.SetFollowConfig({ followEntity: p.pawn, followEyes: true, followOffset: V(0, 0, 6), cameraOffset: V(-150, 0, 30), clipCameraOffset: true, cameraOffsetReturnStrength: .2 }); c.SetMode(CustomCameraMode.FOLLOW_POSITION); } else c.SetMode(CustomCameraMode.DISABLED); });
}
function bringOut(p) { move(p, pick(MAP.out), 90); if (game.inside.delete(p.slot)) hurt(p); }
function runPlayers() {
    for (const p of players) {
        if (!p.alive) { if (p.camera) camera(p, false); continue; }
        if (inside(p, 40) && p.at[2] < -150 && p.at[2] > MAP.pit - 100) { const played = game.inside.has(p.slot); if (played) result(p, false, "you fell, you are out"); bringOut(p); continue; }       // the hole is never a trap for anybody
        if (!game.on || !game.inside.has(p.slot)) continue;
        if (game.order?.jumped && !game.order.judged && p.at[2] > 25 && p.at[2] < 120 && !p.pawn.GetGroundEntity()) game.order.jumped.add(p.slot);
        const m = H - 18; if (p.at[2] > -10 && (Math.abs(p.at[0]) > m + 4 || Math.abs(p.at[1]) > m + 4)) { const v = p.pawn.GetAbsVelocity(), at = [clamp(p.at[0], -m, m), clamp(p.at[1], -m, m), p.at[2]]; p.pawn.Teleport({ position: V(...add(O, at)), velocity: V(at[0] === p.at[0] ? v.x : -.3 * v.x, at[1] === p.at[1] ? v.y : -.3 * v.y, v.z) }); p.at = at; }       // the wall of light
    }
    for (const [slot, p] of game.inside) if (!alive(p) || !players.includes(p)) game.inside.delete(slot);
    if (game.on && !game.order && game.inside.size === 0) enough();
}
function runState() {       // small box on the right, 4 times per second
    if (now < (game.stateAt ?? 0)) return; game.stateAt = now + .25; if (!game.on) return;
    const a = `${game.inside.size} STILL IN`, b = `${LEVELS[game.level]}   order ${game.total}`; for (const p of players) if (near(p)) { if (p.stateText !== a + b) { p.stateText = a + b; word(p, "alive", "alive", a); word(p, "info", "info", b); } css(p, "state", "Off", false); } else css(p, "state", "Off");
}

// ---------------------------------------------------------------- the desk of the guards
const ABOUT = ["Classic: a mistake costs health.", "Floor drops: wrong cells fall. Who falls is out."];
const allowed = p => p.team === 3 || !players.some(q => q.team === 3 && !q.bot);
function menuText(p) { const t = { level: LEVELS[options.level], mode: ["classic", "floor drops"][options.mode], damage: ["none", "25", "50", "deadly"][options.damage], stop: options.stop ? String(options.stop) : "never", auto: options.auto ? "yes" : "no", about: ABOUT[options.mode] }; for (const [k, v] of Object.entries(t)) word(p, k, k, v); }
function menu(p, on) { if (!on && !p.menu) return; p.menu = on; if (on) { card(p, false); menuText(p); } css(p, "menu", "Off", !on); hud()?.SetInputCaptureEnabled(p.slot, on); }
function refreshMenus() { for (const p of people.values()) if (p.menu) menuText(p); }
const STEP = { level: d => game.startLevel = options.level = clamp(options.level + d, 0, 3), mode: d => { if (!game.on) { options.mode = (options.mode + d + MODES.length) % MODES.length; } }, damage: d => options.damage = clamp(options.damage + d, 0, 3), stop: d => options.stop = clamp(options.stop + d, 0, 10), auto: () => options.auto = !options.auto };
function click(p, id) {
    if (!p.menu || !allowed(p)) return menu(p, false); const [what, way] = id.split("_"); sound("click", p.at);
    if (id === "close") return menu(p, false); if (id === "start") { menu(p, false); return start(p); } if (id === "end") { menu(p, false); return stop(); }
    if (what === "mode" && game.on) return hint(p, "Stop the game first"); STEP[what]?.(way === "more" ? 1 : -1); refreshMenus();
}
function aimsAt(p, at, radius, far) { const a = p.pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, e = p.pawn.GetEyePosition(), d = [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)], v = [at[0] + O[0] - e.x, at[1] + O[1] - e.y, at[2] + O[2] - e.z], l = v.reduce((s, q, i) => s + q * d[i], 0); return l > 0 && l < far && Math.hypot(...v.map((q, i) => q - d[i] * l)) < radius; }
function runKeys() {
    for (const p of players) if (p.alive && !p.bot && near(p)) {
        if (!p.told) { p.told = true; hint(p, "F (inspect): how to play", 4); }
        if (p.pawn.WasInputJustPressed(CSInputs.USE)) { if (p.card) card(p, false); if (MAP.desks.some(d => aimsAt(p, d, 34, 110))) allowed(p) ? menu(p, !p.menu) : hint(p, "Only guards can use the desk"); }
        if (p.pawn.WasInputJustPressed(CSInputs.LOOK_AT_WEAPON) && !p.menu) card(p, !p.card);
    }
    for (const p of people.values()) if (p.menu && (!p.alive || !allowed(p))) menu(p, false);
}

// ---------------------------------------------------------------- bots for a test alone: they stand on the floor and follow most orders
const bots = () => players.filter(p => p.bot && p.alive && p.team === 2);
function botsCome() { for (const p of bots()) move(p, [random(-300, 300), random(-300, 300), 4], random(0, 359)); }
function botsPlay(o) {
    if (!o.safe) return; const cells = [...o.safe];
    for (const p of bots()) if (game.inside.has(p.slot) && Math.random() < .88) later(o.time * (.3 + .5 * Math.random()), () => { if (game.order === o && alive(p)) { const c = middle(pick(cells)); move(p, [c[0] + random(-18, 18), c[1] + random(-18, 18), o.blocks ? BLOCK_TOP + 2 : 4]); if (o.jumped && Math.random() < .9) o.jumped.add(p.slot); } });
}
const COMMANDS = {
    help: () => Console.Log("colors: !start !stop !bots 8 !kick !level hard !mode drops !damage 0 !order circle (no name = random again) !win !floor !go desk|floor|pit !where"),
    start: p => start(p), stop: () => { stop(); endParty(); }, bots: (p, n) => { Console.SetConvar("bot_stop", 1); for (let i = 0; i < clamp(Number(n) || 5, 1, 20); i++) Console.ServerCommand("bot_add_t"); }, kick: () => Console.ServerCommand("bot_kick"),
    level: (p, n) => { const i = LEVELS.indexOf(n); if (i >= 0) game.startLevel = options.level = i; refreshMenus(); }, mode: (p, n) => { const i = MODES.indexOf(n); if (i >= 0 && !game.on) options.mode = i; refreshMenus(); }, damage: (p, n) => { const i = DAMAGES.indexOf(Number(n)); if (i >= 0) options.damage = i; refreshMenus(); },
    order: (p, n) => { game.keepWish = [...WHERE, ...WHAT].includes(n) ? n : undefined; game.wish = game.keepWish; }, win: p => { stop(); party([p]); }, floor: () => { for (const i of ALL) solid(i, false); later(3, closeFloor, "test"); },
    go: (p, n) => { const at = { desk: [-600, 620, 100], floor: [0, 0, 4], pit: [0, 0, -100] }[n]; if (at) move(p, at); }, where: p => Console.Log("colors: " + p.at.map(Math.round).join(" ")),
};

// ---------------------------------------------------------------- events
function settings() { for (const [k, v] of Object.entries(SETTINGS)) safely("setting " + k, () => Console.SetConvar(k, v)); }
function clean() {      // everything to the beginning: new round, script saved again
    waiting = []; found.clear(); const wish = game.keepWish; for (const p of people.values()) { menu(p, false); camera(p, false); card(p, false); p.stateText = ""; } Object.assign(game, fresh(), { party: undefined, wish, keepWish: wish }); place = [0, 1, 2, 3, 4, 5, 6, 7, 8]; barClass = "";
    floor.shown.fill(""); floor.rim.fill(""); floor.solid.fill(true); hud()?.Reset(); for (const p of people.values()) { p.told = false; p.sent = {}; }
    const send = () => { if (game.on) return; for (const i of ALL) show("cell_" + i); for (let i = 0; i < 8; i++) show("block_" + i, false); show("field", false); screens("ADVANCED COLORS", "press E at the desk"); lights([150, 170, 255], 1); }; send(); later(1, send, "refresh"); later(3, send, "refresh");      // an input at the moment of the round start can get lost
}
function tick() {
    Instance.SetNextThink(Instance.GetGameTime()); now = Instance.GetGameTime(); players = [];
    for (const c of Instance.GetAllPlayerControllers()) { const pawn = c?.GetPlayerPawn(); if (pawn?.IsValid() && c.IsConnected()) players.push(personOf(pawn)); }
    safely("waiting", runWaiting); safely("players", runPlayers); safely("keys", runKeys); safely("state", runState); safely("floor", runFloor);
}
const wake = () => Instance.SetNextThink(Instance.GetGameTime());
Instance.SetThink(tick); wake(); Instance.OnActivate(() => { wake(); safely("start", () => { settings(); clean(); }); });
Instance.OnRoundStart(() => { wake(); now = Instance.GetGameTime(); safely("round", () => { settings(); clean(); }); });
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => { if (!player.IsValid()) return; const p = personOf(player); game.inside.delete(p.slot); camera(p, false); player.Unglow(); })); });
Instance.OnPlayerDisconnect(({ playerSlot }) => { people.delete(playerSlot); game.inside.delete(playerSlot); });
Instance.OnPlayerKill(({ player }) => { wake(); if (DEBUG) later(3, () => { if (player.IsValid() && !player.IsAlive()) player.Reset(); }, "respawn"); });
Instance.OnCustomHudClicked(({ player, layout, buttonId }) => { if (layout !== hud()) return; const p = people.get(player.GetPlayerSlot()); if (p) safely("click", () => click(p, buttonId)); });
if (DEBUG) Instance.OnPlayerChat(({ player, text }) => { const pawn = player?.GetPlayerPawn(); if (!pawn || text[0] !== "!") return; const [name, ...rest] = text.slice(1).trim().toLowerCase().split(/\s+/); safely("command " + name, () => COMMANDS[name]?.(personOf(pawn), ...rest)); });
Instance.OnScriptReload({ before: () => { for (const p of people.values()) { p.camera = true; camera(p, false); hud()?.SetInputCaptureEnabled(p.slot, false); } }, after: () => { now = Instance.GetGameTime(); settings(); clean(); } });

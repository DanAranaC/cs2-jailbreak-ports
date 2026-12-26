// Timer deathrace: 5 lanes over a pit. Every lane has two pieces, every race mixes a new course: colors that take turns, glass, blocks that break, machines, launch pads. Places come from build_deathrace.py, measured from the middle of the island.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode } from "cs_script/point_script";

const GAME = "deathrace", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots that play, dead players come back
const O = [0, 0, 0];            // middle of the island. The final map moves it. (The trains and their tracks are entities of the map)
const LEVELS = ["easy", "medium", "hard", "extreme"], BEAT = [3, 2.4, 1.9, 1.5], BOTH = [.65, .55, .48, .42], FASTER = [1, 1, .78, .6, .9], SLIDE = [90, 110, 130, 150], ARM = [75, 95, 120, 145], FIST = [3, 2.6, 2.2, 1.9], CRUMBLE = [1.15, 1, .85, .75], SHINE = [4, 8, 14, 0], COLOR = MAP.colors.map(c => c.slice(1)), NAME = MAP.colors.map(c => c[0]), GOLD = [255, 196, 60];      // BEAT = seconds of one color, BOTH = so long both are solid at a switch, FASTER = the three parts of the sprint, then three colors. ARM = degrees per second, FIST = seconds there and back, CRUMBLE = so long a block holds, SHINE = every so many seconds the good glass shines
const PLAY = [["level", "Level", LEVELS], ["safe", "Who is safe", ["first half", "all but one", "first 5", "first 3", "only the first"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"], "50"], ["limit", "Time limit", ["2 min", "3 min", "4 min", "6 min"], "4 min"], ["course", "Course", ["new every race", "keep this one", "all A", "all B"]]];
const ADV = [["beat", "Time per color", ["60%", "80%", "100%", "125%", "150%"], "100%"], ["both", "Both solid", ["auto", "short", "long"]], ["size", "Blocks", ["auto", "big", "small"]], ["slide", "Machines", ["auto", "slow", "fast"]], ["crumble", "Orange blocks", ["auto", "slow", "fast"]], ["boxes", "Power-ups", ["on", "off"]], ["fall", "Damage of a fall", ["0", "5", "10", "25"]], ["bhop", "Bhop (hold jump)", ["on", "off"]], ["ticks", "Sound of the beat", ["on", "off"]], ["winner", "Winner camera", ["on", "off"]]];
const MODS = [["hidden", "NO GHOSTS", "You only see the blocks that are solid now. Remember the way."], ["moon", "LOW GRAVITY", "Everybody jumps high and lands late."], ["third", "THIRD PERSON", "Players see themselves from behind."], ["dark", "NO CLOCK", "The white fields on the blocks are gone. Listen and count."]];
/*INCLUDE ../core.js*/

// ---------------------------------------------------------------- the beat
const level = () => LEVELS.indexOf(options.play.level), size = () => options.adv.size === "auto" ? (level() < 2 ? 0 : 1) : options.adv.size === "big" ? 0 : 1;
const beatTime = b => BEAT[level()] * FASTER[b] * parseInt(options.adv.beat) / 100, bothTime = b => Math.min(beatTime(b) * .45, BOTH[level()] * { auto: 1, short: .6, long: 1.6 }[options.adv.both] * Math.max(.85, FASTER[b])), colorsOf = b => b === 4 ? 3 : 2;
function beatNow(b) { const long = beatTime(b), t = now / long, n = Math.floor(t), part = t - n, k = colorsOf(b); return { color: n % k, next: (n + 1) % k, part, left: (1 - part) * long, both: (1 - part) * long < bothTime(b) }; }      // color = whose turn, left = seconds until it goes. "both" = the next one is solid already
const isSolid = (b, color) => { const q = beatNow(b); return q.color === color || q.both && q.next === color; };

// the course: one of two pieces in every lane
const PIECE = Object.fromEntries(MAP.pieces.map(q => [q.id, q])), course = [0, 0, 0, 0, 0], piece = lane => PIECE[lane + "ab"[course[lane]]], active = id => piece(Number(id[0])).id === id, codeOf = () => course.map(k => "AB"[k]).join("");
function newCourse(list) { list.forEach((k, i) => course[i] = k); state.size = -1; state.color = undefined; newGlass(); game.boardAt = undefined; for (const q of MAP.pieces) if (active(q.id)) tell("name_" + q.lane, "SetMessage", q.name); }
function mixCourse() { const o = options.play.course; if (o === "keep this one") return; let list; do list = course.map(() => o === "all A" ? 0 : o === "all B" ? 1 : random(0, 1)); while (o === "new every race" && list.join() === course.join()); newCourse(list); }       // never the same twice
const state = { solid: {}, plates: {}, tone: {}, size: -1 };
function lifted(p, r, z) {       // nobody gets stuck in a block that appears: a little too low = lifted, else he falls on
    const d = p.at[2] - z; if (!p.alive || d >= 0 || d < -88 || p.at[0] < r[0] - 16 || p.at[0] > r[2] + 16 || p.at[1] < r[1] - 16 || p.at[1] > r[3] + 16) return; const v = p.pawn.GetAbsVelocity(), to = z + (d > -24 ? 1 : -90); p.pawn.Teleport({ position: V(O[0] + p.at[0], O[1] + p.at[1], O[2] + to), velocity: V(v.x, v.y, Math.min(0, v.z)) }); p.at[2] = to;
}
function setSolid(key, blocks, on) { if (state.solid[key] === on) return; const was = state.solid[key]; state.solid[key] = on; show("b_" + key, on); if (on && was !== undefined) for (const p of players) for (const q of blocks) lifted(p, q.r, q.z); }
const SETS = MAP.sets.map(([id, size, beat, color]) => ({ id, size, beat, color, key: `${id}${size}_${beat}_${color}`, blocks: PIECE[id].blocks[size].filter(q => q.beat === beat && q.color === color) }));
function runBeat() {
    const s = size(), ghosts = !options.mods.has("hidden"), clock = !options.mods.has("dark");
    if (state.size !== s) {
        state.size = s; state.solid = {}; state.plates = {}; state.tone = {}; state.ghosts = ghosts; state.sets = SETS.filter(q => q.size === s && active(q.id)); const on = new Set(state.sets);
        for (const q of SETS) { if (!on.has(q)) { show("b_" + q.key, false); for (let k = 0; k < 4; k++) show(`q_${q.key}_${k}`, false); } show("g_" + q.key, on.has(q) && ghosts); }
        for (const q of MAP.pieces) { const yes = active(q.id); if (q.solid.length) show("solid_" + q.id, yes); for (const [kind, list] of [["pad", q.pads], ["arm", q.arms], ["fist", q.fists]]) list.forEach((_, i) => show(`${kind}_${q.id}_${i}`, yes)); q.tiles.forEach((_, i) => { show(`tile_${q.id}_${i}`, yes); tint(`tile_${q.id}_${i}`, tileColor(q)); }); if (q.box.length) show("box_" + q.id, yes && options.adv.boxes === "on"); }
        tiles.clear(); boxes.clear();
    }
    if (state.ghosts !== ghosts) { state.ghosts = ghosts; for (const q of state.sets) show("g_" + q.key, ghosts); }
    for (const { key, beat, color, blocks } of state.sets) {
        const q = beatNow(beat), mine = q.color === color, on = mine || q.both && q.next === color; setSolid(key, blocks, on);
        const plates = !on || !clock ? 0 : mine ? 4 - Math.floor(q.part * 4) : 4; if (state.plates[key] !== plates) { const was = state.plates[key]; state.plates[key] = plates; for (let k = 0; k < 4; k++) if (was === undefined || (k >= 4 - was) !== (k >= 4 - plates)) show(`q_${key}_${k}`, k >= 4 - plates); }
        const blink = mine && q.both && Math.floor(q.left * 8) % 2 === 0; if (state.tone[key] !== blink) { state.tone[key] = blink; tint("b_" + key, blink ? [255, 255, 255] : COLOR[color]); }        // it blinks white before it goes
    }
    const q = beatNow(0); if (state.color !== q.color) { state.color = q.color; if (!game.party) lights(COLOR[q.color], 1.5); state.ticked = false; }
    if (options.adv.ticks !== "on") return; for (const b of [0, 4]) { const t = beatNow(b), list = players.filter(p => p.alive && !p.bot && near(p) && p.beat === b), key = b + "" + t.color + t.both; if ((state.heard ??= {})[b] === key) continue; const first = state.heard[b] === undefined; state.heard[b] = key; if (first) continue; for (const p of list.slice(0, 1)) sound(t.both ? "tick" : ["green", "blue", "red"][t.color], p.at); }      // you hear the beat of the lane you are in
}

// glass and orange blocks. tiles = what is broken or about to break
const GLASS = "2a", CRUMB = "2b", tiles = new Map(), boxes = new Map(), glass = { good: [], shine: false }; const tileColor = q => q.id === GLASS ? [150, 225, 255] : [255, 140, 40];
function newGlass() { glass.good = Array.from({ length: 1 + Math.max(...PIECE[GLASS].tiles.map(t => t.row)) }, () => random(0, 1)); }
const inRect = (p, r, z, d = 14) => p.at[0] > r[0] - d && p.at[0] < r[2] + d && p.at[1] > r[1] - d && p.at[1] < r[3] + d && Math.abs(p.at[2] - z) < 6;
function runTiles() {
    const q = piece(2), isGlass = q.id === GLASS; if (!q.tiles.length) return;
    for (const p of players) if (p.alive && near(p) && Math.abs(p.at[1] - MAP.y[2]) < 130 && grounded(p)) q.tiles.forEach((t, i) => {
        if (tiles.has(i) || !inRect(p, t.r, t.z)) return; if (isGlass && glass.good[t.row] === t.col) return; const hold = isGlass ? .08 : CRUMBLE[level()] * { auto: 1, slow: 1.5, fast: .7 }[options.adv.crumble];
        tiles.set(i, { fall: now + hold, back: now + hold + (isGlass ? game.on ? 1e9 : 6 : 2.6) }); if (!isGlass) sound("crumble", p.at);       // in a race broken glass stays broken: who is behind sees the way
    });
    for (const [i, t] of tiles) {
        const name = `tile_${q.id}_${i}`, me = q.tiles[i]; if (!t.gone && now >= t.fall) { t.gone = true; show(name, false); if (isGlass) sound("glass", [(me.r[0] + me.r[2]) / 2, (me.r[1] + me.r[3]) / 2, 0]); }
        else if (!t.gone && !isGlass) { const w = Math.floor(now * 10) % 2; if (t.w !== w) { t.w = w; tint(name, w ? [255, 255, 255] : [255, 60, 30]); } }
        if (now >= t.back || isGlass && t.back > 1e8 && !game.on) { tiles.delete(i); tint(name, tileColor(q)); show(name); for (const p of players) lifted(p, me.r, me.z); }
    }
    if (isGlass) { const every = SHINE[level()], on = every > 0 && now % every < .7; if (on !== glass.shine) { glass.shine = on; q.tiles.forEach((t, i) => { if (glass.good[t.row] === t.col) tint(`tile_${q.id}_${i}`, on ? [255, 255, 255] : tileColor(q)); }); } }
}

// machines: only pictures that the script moves, who touches one is thrown. Nothing can get stuck in them
const pace = () => ({ auto: 1, slow: .7, fast: 1.4 }[options.adv.slide]), glide = (name, at, yaw = 0) => { for (const e of named(name)) e.Move({ position: V(...add(O, at)), angles: { pitch: 0, yaw, roll: 0 } }); };
const armAngle = () => now * ARM[level()] * pace() % 360, fistAt = m => m.swing * Math.sin((now * pace() / FIST[level()] + m.turn) * 2 * Math.PI);
function thrown(p, x, y) { if (now < (p.thrownAt ?? 0)) return; p.thrownAt = now + .6; p.fly = undefined; p.pawn.Teleport({ velocity: V(x, y, 230) }); sound("hit", p.at); message(p, "edge", .2); }
function runMachines() {
    const q = piece(3); if (!q.arms.length) return; const list = players.filter(p => p.alive && near(p) && Math.abs(p.at[1] - MAP.y[3]) < 130 && p.at[2] > -20);
    q.arms.forEach((m, i) => {
        const a = armAngle(), rad = a * Math.PI / 180, dx = Math.cos(rad), dy = Math.sin(rad); glide(`arm_${q.id}_${i}`, m.at, a);
        for (const p of list) { const x = p.at[0] - m.at[0], y = p.at[1] - m.at[1], along = x * dx + y * dy, side = -x * dy + y * dx, k = Math.sign(along) || 1; if (Math.abs(along) < m.long + 12 && Math.abs(side) < 20 && p.at[2] < 24) thrown(p, -dy * k * 420, dx * k * 420); }
    });
    q.fists.forEach((m, i) => {
        const y = m.at[1] + fistAt(m), go = Math.cos((now * pace() / FIST[level()] + m.turn) * 2 * Math.PI) > 0 ? 1 : -1; glide(`fist_${q.id}_${i}`, [m.at[0], y, 0]);
        for (const p of list) if (Math.abs(p.at[0] - m.at[0]) < m.half[0] + 15 && Math.abs(p.at[1] - y) < m.half[1] + 15 && p.at[2] < 74) { const side = Math.sign(p.at[1] - y) || go; thrown(p, 0, side * 430); }
    });
}

// pink pads: always the same arc, so you know where you land. You only choose when, and left or right
const RISE = 480; function runPads() {
    const q = piece(4); if (!q.pads.length) return;
    for (const p of players) if (p.alive && near(p) && now > (p.padAt ?? 0) && grounded(p)) { const i = q.pads.findIndex(t => inRect(p, t.r, t.z, 10)); if (i < 0) continue; const t = q.pads[i], z = q.pads[i + 1]?.z ?? 0, g = options.mods.has("moon") && racing(p) ? 320 : 800, up = RISE * Math.sqrt(g / 800), long = (up + Math.sqrt(up * up - 2 * g * (z - t.z))) / g; p.padAt = now + .4; p.fly = undefined; p.pawn.Teleport({ velocity: V(MAP.way[4] * (t.to - (MAP.way[4] * p.at[0] + MAP.x)) / long, 0, up) }); sound("launch", p.at); }
}

// power-ups
const POWERS = { jump: ["DOUBLE JUMP: jump again in the air", 3], save: ["SAVE: the pit throws you up one time", 1] };
function power(p, kind) { p.power = kind; p.uses = kind ? POWERS[kind][1] : 0; if (kind) say(p, "power", POWERS[kind][0] + (p.uses > 1 ? `, ${p.uses} left` : "")); css(p, "powerbox", "Off", !kind); }
function usePower(p) { if (--p.uses > 0) say(p, "power", `${POWERS[p.power][0]}, ${p.uses} left`); else power(p); }
function runPowers() {
    if (options.adv.boxes === "on") for (const q of MAP.pieces) if (active(q.id) && q.box.length) {
        const at = q.box[0], gone = boxes.get(q.id); if (gone) { if (now < gone) continue; boxes.delete(q.id); show("box_" + q.id); } glide("box_" + q.id, add(at, [0, 0, 5 * Math.sin(now * 3)]), now * 90 % 360);
        for (const p of players) if (p.alive && !p.power && Math.hypot(p.at[0] - at[0], p.at[1] - at[1]) < 40 && Math.abs(p.at[2] + 36 - at[2]) < 56) { boxes.set(q.id, now + 7); show("box_" + q.id, false); power(p, pick(Object.keys(POWERS))); sound("box", p.at); break; }
    }
    for (const p of players) { if (!p.power || !p.alive || !near(p)) continue; const v = p.pawn.GetAbsVelocity(); if (p.power === "jump" && !grounded(p) && p.at[2] > -60 && v.z < 150 && p.pawn.WasInputJustPressed(CSInputs.JUMP)) { p.pawn.Teleport({ velocity: V(v.x, v.y, 302) }); usePower(p); sound("launch", p.at); } if (p.power === "save" && p.at[2] < -90) { p.pawn.Teleport({ velocity: V(v.x * .5, v.y * .5, 640) }); usePower(p); sound("launch", p.at); } }
}
// two trains in lane 4. The engine moves them and carries people, the script turns them around
const sliders = MAP.sliders.map((q, i) => ({ ...q, name: "slider_" + i, to: 1, wait: 0, still: 0, x: q.ends[0] })), WAIT = .9;
const slideSpeed = () => SLIDE[level()] * pace();
function runSliders(dt) {
    for (const s of sliders) {
        const e = named(s.name)[0]; if (!e) continue; const x = e.GetAbsOrigin().x - O[0]; s.still = Math.abs(x - s.x) < .01 ? s.still + dt : 0; s.x = x;
        if (s.wait) { if (now < s.wait) continue; s.wait = 0; s.still = 0; tell(s.name, s.to ? "StartForward" : "StartBackward"); tell(s.name, "SetSpeedReal", slideSpeed()); continue; }
        if (Math.abs(x - s.ends[s.to]) < 3 || s.still > .5) { tell(s.name, "Stop"); s.wait = now + WAIT; s.to = Math.abs(x - s.ends[0]) < Math.abs(x - s.ends[1]) ? 1 : 0; }
    }
}

// ---------------------------------------------------------------- the race
const game = { on: false, count: false, party: false, runners: new Map(), done: [], began: 0, end: 0, need: 1, record: {} };
const LANES = 5, laneOf = p => MAP.y.reduce((best, y, i) => Math.abs(p.at[1] - y) < Math.abs(p.at[1] - MAP.y[best]) ? i : best, 0), wayIn = (p, lane) => clamp(MAP.way[lane] * p.at[0] + MAP.x, 0, MAP.long);
const recordKey = (l = options.play.level) => l + codeOf(), clockText = t => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`, seconds = () => parseInt(options.play.limit) * 60;
const racing = p => game.on && game.runners.has(p.slot) && p.cp < 5, on = (p, [x0, y0, x1, y1]) => p.at[2] > -6 && p.at[2] < 80 && p.at[0] > x0 - 14 && p.at[0] < x1 + 14 && p.at[1] > y0 && p.at[1] < y1;
function backTo(p) { const k = Math.min(p.cp ?? 0, 4), x = -MAP.way[k] * 710; move(p, k ? [x + random(-45, 45), MAP.y[k] + random(-85, 85), 4] : [...pick(MAP.start)], MAP.way[k] > 0 ? 0 : 180); }
const far = p => { const k = p.cp ?? 0; if (k >= 5) return 5 * MAP.long; const lane = laneOf(p); return k * MAP.long + (lane === k ? wayIn(p, k) : 0); };        // how far he is on the whole track
const safeCount = n => n < 2 ? 1 : clamp({ "first half": Math.ceil(n / 2), "all but one": n - 1, "first 5": 5, "first 3": 3, "only the first": 1 }[options.play.safe], 1, n - 1);
const candidates = () => { const list = players.filter(p => p.alive && near(p)), t = list.filter(p => p.team === 2); return t.length ? t : DEBUG ? list : []; };       // guards do not race. Only when João tests alone
function start(by) {
    if (game.on || game.count) return; const list = candidates(); if (!list.length) { if (by) hint(by, "Nobody is here"); return; } if (game.party) endParty(); mixCourse(); game.count = true; game.runners.clear(); game.done = []; show("gate");
    mixed(list).forEach((p, i) => { p.cp = 0; p.falls = 0; p.place = 0; power(p); game.runners.set(p.slot, p); move(p, MAP.start[i % MAP.start.length], 0); css(p, "race", "Off", false); });
    for (const [i, n] of [3, 2, 1].entries()) later(i + .5, () => { big(undefined, String(n), i ? course.map((_, i) => piece(i).name.toLowerCase()).join(", ") : `${game.runners.size} players, ${options.play.safe} ${options.play.safe === "all but one" ? "are" : "is"} safe`, .8); sound("beep"); });
    later(3.5, () => { game.count = false; newGlass(); state.size = -1; game.on = true; game.began = now; game.end = now + seconds(); game.need = safeCount(game.runners.size); show("gate", false); sound("go"); big(undefined, "GO", options.play.level, .8); board(); }); refreshMenus();
}
function checkpoint(p, k) {
    if (k <= (p.cp ?? 0)) return; if (k !== (p.cp ?? 0) + 1) return; p.cp = k; const t = now - game.began;
    if (k < 5) { sound("check", p.at); result(p, true, piece(k).name, piece(k).tip, 1.8); return; }
    if (!game.on || !game.runners.has(p.slot)) { result(p, true, "FINISHED", "that was practice"); p.cp = 0; later(1.2, () => { if (alive(p) && !game.on && !game.count) backTo(p); }, "practice"); return; }
    if (game.done.length >= game.need) { p.cp = 4; return; }      // several in the same moment: the safe places are gone
    p.time = t; p.place = game.done.push(p); sound("finish", p.at); result(p, true, p.place <= game.need ? "SAFE" : "DONE", `place ${p.place}   ${clockText(t)}`, 2.5); const best = game.record[recordKey()]; if (!p.bot && options.adv.beat === "100%" && !options.mods.size && (!best || t < best.time)) { game.record[recordKey()] = { name: p.name, time: t }; if (best) hint(p, "NEW RECORD", 4); save(); }
    if (p.place === 1) big([...game.runners.values()].filter(q => q !== p), p.name, "is first", 1.5); later(1, () => { if (alive(p) && p.cp === 5) move(p, MAP.ready[(p.place - 1) % MAP.ready.length], 270); }, "screen"); board();
}
function finish(why) {
    const losers = [...game.runners.values()].filter(p => p.cp < 5 && alive(p)), first = game.done[0]; game.on = false; board(); forget("game");
    for (const p of losers) { result(p, false, "TOO LATE", why, 3); hurt(p, DAMAGES[options.play.damage]); } game.party = true; later(5, () => { endParty(); for (const p of game.runners.values()) { p.cp = 0; if (alive(p) && !p.bot && losers.includes(p) && p.team === 2) backTo(p); css(p, "race", "Off"); } game.runners.clear(); }, "party");
    if (first) { celebrate(first, `wins in ${clockText(first.time)}`); if (options.adv.winner === "off") camera(first, 0); } else big(undefined, "NOBODY", "reached the end", 3); refreshMenus();
}
function endParty() { game.party = false; forget("party"); for (const p of people.values()) camera(p, 0); state.color = undefined; }
function stop() { const was = game.on || game.count; forget("game"); game.on = game.count = false; if (game.party) endParty(); for (const p of game.runners.values()) { css(p, "race", "Off"); if (p.cp >= 5) p.cp = 0; } game.runners.clear(); show("gate", false); if (was) big(undefined, "STOPPED", "", 1.2); board(); refreshMenus(); }
const running = () => [...game.runners.values()].filter(p => p.cp < 5 && alive(p));
function runRace() {
    for (const [slot, p] of game.runners) if (!alive(p) && p.cp < 5) { game.runners.delete(slot); css(p, "race", "Off"); }
    if (!game.on) return; const left = running();
    if (game.done.length >= game.need || !left.length) return finish("the safe places are taken"); if (now > game.end) return finish("the time is over");
}
function fell(p) { p.falls = (p.falls ?? 0) + 1; sound("fall", p.at); if (racing(p)) { hurt(p, Number(options.adv.fall)); power(p); if (!alive(p)) return; message(p, "edge", .25); } else if ((p.cp ?? 0) >= 5) p.cp = 0; backTo(p); }
function runPlayers(dt) {
    for (const p of players) {
        if (!p.alive) { camera(p, 0); continue; } if (!near(p)) continue; if (p.at[2] < -150 && p.at[2] > MAP.pit - 100) { fell(p); continue; }      // the pit is never a trap, for nobody
        if (game.count && game.runners.has(p.slot) && !on(p, MAP.platforms[0])) backTo(p);
        if (!game.count && grounded(p)) for (let k = 1; k <= 5; k++) if (on(p, MAP.platforms[k])) checkpoint(p, k);
        if (!game.on && !game.count && !game.party && on(p, MAP.platforms[0])) p.cp = 0;
        const gallery = p.at[2] > 60 && Math.abs(p.at[1]) > 650; hop(p, options.adv.bhop === "on" && !gallery); const race = racing(p); if (race && options.mods.has("moon")) moon(p, dt); if (p.camera !== 2) camera(p, race && !p.bot && options.mods.has("third") ? 1 : 0);
    }
}
function ranking() { const list = [...game.runners.values()].filter(alive); return [...game.done, ...list.filter(p => p.cp < 5).sort((a, b) => far(b) - far(a))]; }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + 1 / 16; const order = now >= (game.rankAt ?? 0) && ranking(); if (order) { game.rankAt = now + .25; order.forEach((p, i) => p.rank = i + 1); }
    const all = order ? order.length : game.lastAll; game.lastAll = all; const secs = Math.floor(game.on ? now - game.began : 0), clock = `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, "0")}`;
    for (const p of players) {
        const runs = game.runners.has(p.slot) && p.alive, free = !runs && !game.on && !game.count && near(p) && p.alive && p.at[2] < 60; css(p, "race", "Off", !(runs || free)); if (!runs && !free) { p.beat = undefined; continue; }
        const lane = laneOf(p), at = MAP.way[lane] * p.at[0] + MAP.x, list = piece(lane).blocks[size()]; let best; for (const q of list) { const d = Math.max(q.s[0] - at, at - q.s[1] + (at > q.s[1] ? 40 : 0), 0); if (!best || d < best.d) best = { d, b: q.beat }; }      // the beat of the blocks around him
        const b = p.beat = best?.b, q = b === undefined ? undefined : beatNow(b), left = q ? Math.ceil(q.left / beatTime(b) * MAP.seg) : 0; say(p, "nowtext", !q ? piece(lane).name : b === 4 ? `${NAME[q.color]}, then ${NAME[q.next]}` : NAME[q.color]); css(p, "now", "Blue", q?.color === 1); css(p, "now", "Red", q?.color === 2); css(p, "now", "None", !q); for (let i = 0; i < MAP.seg; i++) css(p, "seg" + i, "On", i < left);
        say(p, "place", runs ? `${p.rank ?? 1}.` : "-"); say(p, "of", runs ? `of ${all}, ${game.need} safe` : "practice"); say(p, "time", runs ? clock : "-"); say(p, "lane", (p.cp ?? 0) >= 5 ? "finished" : `lane ${(p.cp ?? 0) + 1} of 5`);
    }
    if (order && (game.on || game.boardAt === undefined || now > game.boardAt)) { game.boardAt = now + 1; board(); }
}
function board() {       // first line and four names over the platforms
    const lines = game.on || game.party || game.count ? ranking().slice(0, 4).map((p, i) => `${i + 1}. ${p.name.slice(0, 16)}${p.cp >= 5 ? "  " + clockText(p.time) : ""}`) : LEVELS.filter(l => game.record[recordKey(l)]).map(l => { const q = game.record[recordKey(l)]; return `${l}: ${q.name.slice(0, 14)} ${clockText(q.time)}`; }), first = game.on || game.count ? `RACE, ${options.play.level}` : game.party ? "RESULT" : lines.length ? `BEST TIMES, ${codeOf()}` : "TIMER DEATHRACE"; if (!lines.length) lines.push("press E at the desk");
    [first, ...lines, "", "", "", ""].slice(0, 5).forEach((t, i) => { if ((state.board ??= [])[i] !== t) tell("board_" + i, "SetMessage", state.board[i] = t); });
}
const RECORDS = "sky deathrace 2"; function saved() { try { return JSON.parse(Instance.GetSaveData() || "{}"); } catch { return {}; } }
function save() { if (!DEBUG) safely("save", () => Instance.SetSaveData(JSON.stringify({ ...saved(), [RECORDS]: game.record }))); }       // tests never save

// ---------------------------------------------------------------- bots for a test alone: from block to block with the beat, some are slow, some fall
function runBots() {
    if (!game.on) return; for (const p of game.runners.values()) if (p.bot && alive(p) && p.cp < 5 && p.at[2] > -20 && now > (p.next ?? 0)) {
        const lane = p.cp, me = piece(lane), s = laneOf(p) === lane ? wayIn(p, lane) : 0, all = [...me.blocks[size()].filter(q => !q.way), ...me.solid, ...me.pads, ...me.tiles.filter((_, i) => !tiles.has(i))].filter(q => (q.s[0] + q.s[1]) / 2 > s + 20), first = Math.min(...all.map(q => q.s[0])), here = all.filter(q => q.s[0] < first + 5), ready = here.filter(q => q.beat === undefined || isSolid(q.beat, q.color));
        if (here.length && !ready.length) continue; p.next = now + (Math.random() < .07 ? BEAT[level()] : .35 + .3 * Math.random()); if (ready.length) { const q = pick(ready); move(p, [(q.r[0] + q.r[2]) / 2 + random(-15, 15), (q.r[1] + q.r[3]) / 2 + random(-15, 15), q.z + 3]); } else { const c = MAP.platforms[lane + 1]; move(p, [(c[0] + c[2]) / 2, MAP.y[lane], 4]); }
    }
}
const game_ = {
    help: ["Reach the end. Every race has a new course.", "GREEN, BLUE and RED take turns. The white fields go out, then the block goes.", "GOLD is safe. ORANGE breaks under you. PINK shoots you forward.", "GLASS: one of two breaks. PURPLE machines throw you.", "Purple box: a power-up. Hold jump to hop. A fall: back to the start of the lane.", "Guards: press E at the green desk."],
    about: () => `One color lasts ${beatTime(0).toFixed(1)} seconds. Without a game everybody can practice.`, locked: key => (game.on || game.count) && ["safe", "course", "level"].includes(key), changed: key => { state.color = undefined; state.size = -1; if (key === "course" && !game.on && !game.count && /all/.test(options.play.course)) mixCourse(); }, start, stop, abort: () => { game.on = game.count = game.party = false; game.runners.clear(); game.done = []; for (const p of people.values()) { p.cp = 0; power(p); } },
    tick: { beat: runBeat, sliders: runSliders, tiles: runTiles, machines: runMachines, pads: runPads, powers: runPowers, players: runPlayers, bots: runBots, race: runRace, screens: runScreens },
    reset: () => { if (!glass.good.length) newCourse(course.map(() => random(0, 1))); for (const q of MAP.pieces) if (active(q.id)) tell("name_" + q.lane, "SetMessage", q.name); if (!game.on && !game.count) { game.runners.clear(); show("gate", false); } state.size = -1; state.color = undefined; state.board = []; game.boardAt = undefined; if (!game.party) lights([150, 170, 255], 1); for (const s of sliders) { s.wait = now + .1; tell(s.name, "Stop"); s.to = Math.abs(s.x - s.ends[0]) < Math.abs(s.x - s.ends[1]) ? 1 : 0; } },
    spawned: p => { p.cp = 0; power(p); game.runners.delete(p.slot); }, left: p => { game.runners.delete(p.slot); game.done = game.done.filter(q => q !== p); },
    tests: { next: p => { p.cp = Math.min(4, (p.cp ?? 0) + 1); backTo(p); }, begin: p => { p.cp = 0; backTo(p); }, win: p => { if (!game.on) return hint(p, "Start a race first"); if (game.runners.has(p.slot)) { p.cp = 4; checkpoint(p, 5); } }, course: p => { if (game.on || game.count) return hint(p, "Stop the race first"); const o = options.play.course; options.play.course = "new every race"; mixCourse(); options.play.course = o; hint(p, course.map((_, i) => piece(i).name.toLowerCase()).join(", "), 5); }, power: p => power(p, p.power === "jump" ? "save" : "jump") },
};
safely("records", () => { const r = saved()[RECORDS]; if (r) game.record = r; });
run();

// Timer deathrace: 5 lanes over a pit. Green and blue blocks take turns, sliding blocks in lane 4, a sprint that gets faster in lane 5. Places come from build_deathrace.py, measured from the middle of the island.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode } from "cs_script/point_script";

const GAME = "deathrace", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots that play, dead players come back
const O = [0, 0, 0];            // middle of the island. The final map moves it. (The trains and their tracks are entities of the map)
const LEVELS = ["easy", "medium", "hard", "extreme"], BEAT = [3, 2.4, 1.9, 1.5], BOTH = [.65, .55, .48, .42], FASTER = [1, 1, .78, .6], SLIDE = [90, 110, 130, 150], COLOR = MAP.colors.map(c => c.slice(1)), NAME = MAP.colors.map(c => c[0]), GOLD = [255, 196, 60];      // BEAT = seconds of one color, BOTH = so long both are solid at a switch, FASTER = the three parts of the sprint
const PLAY = [["level", "Level", LEVELS], ["safe", "Who is safe", ["first half", "all but one", "first 5", "first 3", "only the first"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"], "50"], ["limit", "Time limit", ["2 min", "3 min", "4 min", "6 min"], "3 min"]];
const ADV = [["beat", "Time per color", ["60%", "80%", "100%", "125%", "150%"], "100%"], ["both", "Both solid", ["auto", "short", "long"]], ["size", "Blocks", ["auto", "big", "small"]], ["slide", "Sliding blocks", ["auto", "slow", "fast"]], ["fall", "Damage of a fall", ["0", "5", "10", "25"]], ["bhop", "Bhop (hold jump)", ["on", "off"]], ["ticks", "Sound of the beat", ["on", "off"]], ["winner", "Winner camera", ["on", "off"]]];
const MODS = [["hidden", "NO GHOSTS", "You only see the blocks that are solid now. Remember the way."], ["moon", "LOW GRAVITY", "Everybody jumps high and lands late."], ["third", "THIRD PERSON", "Players see themselves from behind."], ["dark", "NO CLOCK", "The white fields on the blocks are gone. Listen and count."]];
/*INCLUDE ../core.js*/

// ---------------------------------------------------------------- the beat
const level = () => LEVELS.indexOf(options.play.level), size = () => options.adv.size === "auto" ? (level() < 2 ? 0 : 1) : options.adv.size === "big" ? 0 : 1;
const beatTime = b => BEAT[level()] * FASTER[b] * parseInt(options.adv.beat) / 100, bothTime = b => Math.min(beatTime(b) * .45, BOTH[level()] * { auto: 1, short: .6, long: 1.6 }[options.adv.both] * Math.max(.7, FASTER[b]));
function beatNow(b) { const long = beatTime(b), t = now / long, n = Math.floor(t), part = t - n; return { color: n % 2, part, left: (1 - part) * long, both: (1 - part) * long < bothTime(b) }; }      // color = whose turn, left = seconds until it goes
const isSolid = (b, color) => { const q = beatNow(b); return q.color === color || q.both; };
const state = { solid: {}, plates: {}, tone: {}, size: -1 };
function setSolid(key, b, color, on) {
    if (state.solid[key] === on) return; const was = state.solid[key]; state.solid[key] = on; show("b_" + key, on); if (!on || was === undefined) return;
    for (const p of players) if (p.alive && p.at[2] < 0 && p.at[2] > -88) for (const q of MAP.tracks[size()]) if (q.beat === b && q.color === color && p.at[0] > q.r[0] - 16 && p.at[0] < q.r[2] + 16 && p.at[1] > q.r[1] - 16 && p.at[1] < q.r[3] + 16) { const v = p.pawn.GetAbsVelocity(), z = p.at[2] > -24 ? 1 : -90; p.pawn.Teleport({ position: V(O[0] + p.at[0], O[1] + p.at[1], O[2] + z), velocity: V(v.x, v.y, Math.min(0, v.z)) }); p.at[2] = z; break; }      // nobody gets stuck in a block that appears: a little too low = lifted, else he falls on
}
function runBeat() {
    const s = size(), ghosts = !options.mods.has("hidden"), clock = !options.mods.has("dark");
    if (state.size !== s) { state.size = s; state.solid = {}; state.plates = {}; state.tone = {}; for (let b = 0; b < 4; b++) for (let c = 0; c < 2; c++) for (const z of [0, 1]) { const key = `${z}_${b}_${c}`; if (z !== s) { show("b_" + key, false); for (let k = 0; k < 4; k++) show(`q_${key}_${k}`, false); } show("g_" + key, z === s && ghosts); } state.ghosts = ghosts; }
    if (state.ghosts !== ghosts) { state.ghosts = ghosts; for (let b = 0; b < 4; b++) for (let c = 0; c < 2; c++) show(`g_${s}_${b}_${c}`, ghosts); }
    for (let b = 0; b < 4; b++) {
        const q = beatNow(b);
        for (let c = 0; c < 2; c++) {
            const key = `${s}_${b}_${c}`, mine = q.color === c, on = mine || q.both; setSolid(key, b, c, on);
            const plates = !on || !clock ? 0 : mine ? 4 - Math.floor(q.part * 4) : 4; if (state.plates[key] !== plates) { const was = state.plates[key]; state.plates[key] = plates; for (let k = 0; k < 4; k++) if (was === undefined || (k >= 4 - was) !== (k >= 4 - plates)) show(`q_${key}_${k}`, k >= 4 - plates); }
            const blink = mine && q.both && Math.floor(q.left * 8) % 2 === 0; if (state.tone[key] !== blink) { state.tone[key] = blink; tint("b_" + key, blink ? [255, 255, 255] : COLOR[c]); }        // it blinks white before it goes
        }
        if (b) continue; if (state.color !== q.color) { state.color = q.color; if (!game.party) lights(COLOR[q.color], 1.5); if (options.adv.ticks === "on" && players.some(near)) sound(q.color ? "blue" : "green"); state.ticked = false; }
        if (q.both && !state.ticked) { state.ticked = true; if (options.adv.ticks === "on" && players.some(near)) sound("tick"); }
    }
}
// two trains in lane 4. The engine moves them and carries people, the script turns them around
const sliders = MAP.sliders.map((q, i) => ({ ...q, name: "slider_" + i, to: 1, wait: 0, still: 0, x: q.ends[0] })), WAIT = .9;
const slideSpeed = () => SLIDE[level()] * { auto: 1, slow: .7, fast: 1.4 }[options.adv.slide];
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
const clockText = t => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`, seconds = () => parseInt(options.play.limit) * 60;
const on = (p, [x0, y0, x1, y1]) => p.at[2] > -6 && p.at[2] < 80 && p.at[0] > x0 - 14 && p.at[0] < x1 + 14 && p.at[1] > y0 && p.at[1] < y1;
function backTo(p) { const k = Math.min(p.cp ?? 0, 4), x = -MAP.way[k] * 710; move(p, k ? [x + random(-45, 45), MAP.y[k] + random(-85, 85), 4] : [...pick(MAP.start)], MAP.way[k] > 0 ? 0 : 180); }
const far = p => { const k = p.cp ?? 0; if (k >= 5) return 5 * MAP.long; const lane = laneOf(p); return k * MAP.long + (lane === k ? wayIn(p, k) : 0); };        // how far he is on the whole track
const safeCount = n => n < 2 ? 1 : clamp({ "first half": Math.ceil(n / 2), "all but one": n - 1, "first 5": 5, "first 3": 3, "only the first": 1 }[options.play.safe], 1, n - 1);
const candidates = () => { const list = players.filter(p => p.alive && near(p)), t = list.filter(p => p.team === 2); return t.length ? t : DEBUG ? list : []; };       // guards do not race. Only when João tests alone
function start(by) {
    if (game.on || game.count) return; const list = candidates(); if (!list.length) { if (by) hint(by, "Nobody is here"); return; } if (game.party) endParty(); game.count = true; game.runners.clear(); game.done = []; show("gate");
    mixed(list).forEach((p, i) => { p.cp = 0; p.falls = 0; p.place = 0; game.runners.set(p.slot, p); move(p, MAP.start[i % MAP.start.length], 0); css(p, "race", "Off", false); });
    for (const [i, n] of [3, 2, 1].entries()) later(i + .5, () => { big(undefined, String(n), i ? "" : `${game.runners.size} players, ${options.play.safe} ${options.play.safe === "all but one" ? "are" : "is"} safe`, .8); sound("beep"); });
    later(3.5, () => { game.count = false; game.on = true; game.began = now; game.end = now + seconds(); game.need = safeCount(game.runners.size); show("gate", false); sound("go"); big(undefined, "GO", options.play.level, .8); board(); }); refreshMenus();
}
function checkpoint(p, k) {
    if (k <= (p.cp ?? 0)) return; if (k !== (p.cp ?? 0) + 1) return; p.cp = k; const t = now - game.began;
    if (k < 5) { sound("check", p.at); result(p, true, `LANE ${k + 1}`, ["", "gaps: jump", "left: 5 long jumps, right: longer but safe", "gold blocks slide and carry you", "faster and faster, rest on gold"][k], 1.4); return; }
    if (!game.on || !game.runners.has(p.slot)) { result(p, true, "FINISHED", "that was practice"); p.cp = 0; later(1.2, () => { if (alive(p) && !game.on && !game.count) backTo(p); }, "practice"); return; }
    if (game.done.length >= game.need) { p.cp = 4; return; }      // several in the same moment: the safe places are gone
    p.time = t; p.place = game.done.push(p); sound("finish", p.at); result(p, true, p.place <= game.need ? "SAFE" : "DONE", `place ${p.place}   ${clockText(t)}`, 2.5); const best = game.record[options.play.level]; if (!p.bot && options.adv.beat === "100%" && !options.mods.size && (!best || t < best.time)) { game.record[options.play.level] = { name: p.name, time: t }; if (best) hint(p, "NEW RECORD", 4); save(); }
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
function fell(p) { p.falls = (p.falls ?? 0) + 1; sound("fall", p.at); const racing = game.on && game.runners.has(p.slot) && p.cp < 5; if (racing) { hurt(p, Number(options.adv.fall)); if (!alive(p)) return; message(p, "edge", .25); } else if ((p.cp ?? 0) >= 5) p.cp = 0; backTo(p); }
function runPlayers(dt) {
    for (const p of players) {
        if (!p.alive) { camera(p, 0); continue; } if (!near(p)) continue; if (p.at[2] < -150 && p.at[2] > MAP.pit - 100) { fell(p); continue; }      // the pit is never a trap, for nobody
        if (game.count && game.runners.has(p.slot) && !on(p, MAP.platforms[0])) backTo(p);
        if (!game.count && grounded(p)) for (let k = 1; k <= 5; k++) if (on(p, MAP.platforms[k])) checkpoint(p, k);
        if (!game.on && !game.count && !game.party && on(p, MAP.platforms[0])) p.cp = 0;
        const gallery = p.at[2] > 60 && Math.abs(p.at[1]) > 650; hop(p, options.adv.bhop === "on" && !gallery); const racing = game.on && game.runners.has(p.slot) && p.cp < 5; if (racing && options.mods.has("moon")) moon(p, dt); if (p.camera !== 2) camera(p, racing && !p.bot && options.mods.has("third") ? 1 : 0);
    }
}
function ranking() { const list = [...game.runners.values()].filter(alive); return [...game.done, ...list.filter(p => p.cp < 5).sort((a, b) => far(b) - far(a))]; }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + 1 / 16; const order = now >= (game.rankAt ?? 0) && ranking(); if (order) { game.rankAt = now + .25; order.forEach((p, i) => p.rank = i + 1); }
    const all = order ? order.length : game.lastAll; game.lastAll = all; const secs = Math.floor(game.on ? now - game.began : 0), clock = `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, "0")}`;
    for (const p of players) {
        const racing = game.runners.has(p.slot) && p.alive, free = !racing && !game.on && !game.count && near(p) && p.alive && p.at[2] < 60; css(p, "race", "Off", !(racing || free)); if (!racing && !free) continue;
        const lane = laneOf(p), b = lane === 4 && p.cp >= 4 ? 1 + clamp(Math.floor(wayIn(p, 4) / MAP.long * 3), 0, 2) : 0, q = beatNow(b), left = Math.ceil(q.left / beatTime(b) * MAP.seg); say(p, "nowtext", NAME[q.color]); css(p, "now", "Blue", q.color === 1); for (let i = 0; i < MAP.seg; i++) css(p, "seg" + i, "On", i < left);
        say(p, "place", racing ? `${p.rank ?? 1}.` : "-"); say(p, "of", racing ? `of ${all}, ${game.need} safe` : "practice"); say(p, "time", racing ? clock : "-"); say(p, "lane", (p.cp ?? 0) >= 5 ? "finished" : `lane ${(p.cp ?? 0) + 1} of 5`);
    }
    if (order && (game.on || game.boardAt === undefined || now > game.boardAt)) { game.boardAt = now + 1; board(); }
}
function board() {       // first line and four names over the platforms
    const lines = game.on || game.party || game.count ? ranking().slice(0, 4).map((p, i) => `${i + 1}. ${p.name.slice(0, 16)}${p.cp >= 5 ? "  " + clockText(p.time) : ""}`) : LEVELS.filter(l => game.record[l]).map(l => `${l}: ${game.record[l].name.slice(0, 14)} ${clockText(game.record[l].time)}`), first = game.on || game.count ? `RACE, ${options.play.level}` : game.party ? "RESULT" : lines.length ? "BEST TIMES" : "TIMER DEATHRACE"; if (!lines.length) lines.push("press E at the desk");
    [first, ...lines, "", "", "", ""].slice(0, 5).forEach((t, i) => { if ((state.board ??= [])[i] !== t) tell("board_" + i, "SetMessage", state.board[i] = t); });
}
const RECORDS = "sky deathrace 1"; function saved() { try { return JSON.parse(Instance.GetSaveData() || "{}"); } catch { return {}; } }
function save() { if (!DEBUG) safely("save", () => Instance.SetSaveData(JSON.stringify({ ...saved(), [RECORDS]: game.record }))); }       // tests never save

// ---------------------------------------------------------------- bots for a test alone: from block to block with the beat, some are slow, some fall
function runBots() {
    if (!game.on) return; for (const p of game.runners.values()) if (p.bot && alive(p) && p.cp < 5 && now > (p.next ?? 0)) {
        const lane = p.cp, s = laneOf(p) === lane ? wayIn(p, lane) : 0, list = MAP.tracks[size()].filter(q => q.lane === lane && !q.way), q = list.find(q => (q.s[0] + q.s[1]) / 2 > s + 20), T = BEAT[level()];
        if (q && !isSolid(q.beat, q.color)) continue; p.next = now + (Math.random() < .07 ? T : .1 + .2 * Math.random() * beatTime(lane === 4 ? 3 : 0)); if (q) move(p, [(q.r[0] + q.r[2]) / 2 + random(-20, 20), (q.r[1] + q.r[3]) / 2 + random(-20, 20), 3]); else { const c = MAP.platforms[lane + 1]; move(p, [(c[0] + c[2]) / 2, MAP.y[lane], 4]); }
    }
}
const game_ = {
    help: ["Reach the end. Green and blue blocks take turns.", "The white fields on a block go out one by one: then it goes.", "A block that blinks is about to go. Step on the other color.", "If you fall you start this lane again.", "Hold jump to hop. Gold blocks are always solid.", "Guards: press E at the green desk."],
    about: () => `One color lasts ${beatTime(0).toFixed(1)} seconds. Without a game everybody can practice.`, locked: key => (game.on || game.count) && key === "safe", changed: () => { state.color = undefined; }, start, stop, abort: () => { game.on = game.count = game.party = false; game.runners.clear(); game.done = []; for (const p of people.values()) p.cp = 0; },
    tick: { beat: runBeat, sliders: runSliders, players: runPlayers, bots: runBots, race: runRace, screens: runScreens },
    reset: () => { if (!game.on && !game.count) { game.runners.clear(); show("gate", false); } state.size = -1; state.color = undefined; state.board = []; game.boardAt = undefined; if (!game.party) lights([150, 170, 255], 1); for (const s of sliders) { s.wait = now + .1; tell(s.name, "Stop"); s.to = Math.abs(s.x - s.ends[0]) < Math.abs(s.x - s.ends[1]) ? 1 : 0; } },
    spawned: p => { p.cp = 0; game.runners.delete(p.slot); }, left: p => { game.runners.delete(p.slot); game.done = game.done.filter(q => q !== p); },
    tests: { next: p => { p.cp = Math.min(4, (p.cp ?? 0) + 1); backTo(p); }, begin: p => { p.cp = 0; backTo(p); }, win: p => { if (!game.on) return hint(p, "Start a race first"); if (game.runners.has(p.slot)) { p.cp = 4; checkpoint(p, 5); } } },
};
safely("records", () => { const r = saved()[RECORDS]; if (r) game.record = r; });
run();

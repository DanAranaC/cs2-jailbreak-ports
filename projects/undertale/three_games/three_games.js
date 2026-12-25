// Simon, 9 Colors and Dodge course of jb_undertale for CS2. Times, speeds and places are the ones of the original map.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags } from "cs_script/point_script";

const MAP = /*MAPDATA*/{};      // hurt boxes, pistons, lava falls: filled in by build_three_games.py
const SETTINGS = {
    sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, sv_jump_precision_enable: false,
    mp_freezetime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0,
    mp_respawn_on_death_t: true, mp_respawn_on_death_ct: true, mp_solid_teammates: 0, bot_quota: 0,
};
const HOME = {      // where !simon, !colors, !dodge and a respawn bring the player
    simon: { position: { x: -2166, y: 3330, z: 4 }, angles: { pitch: 0, yaw: 90, roll: 0 } },
    colors: { position: { x: -640, y: 1900, z: 4 }, angles: { pitch: 0, yaw: 90, roll: 0 } },
    dodge: { position: { x: 160, y: 3384, z: 240 }, angles: { pitch: 0, yaw: 0, roll: 0 } },
};
const ZONE = { simon: [[-2816, 2336, -40], [-1760, 4384, 520]], colors: [[-992, 1536, -200], [96, 3064, 233]], dodge: [[-224, 2496, -400], [4640, 3776, 740]] };

// ---------------------------------------------------------------- helpers
const reported = new Set(), rooms = new Map(), nextHit = new Map(), slotOf = pawn => pawn.GetPlayerController()?.GetPlayerSlot() ?? -1;
let now = 0, players = [], waiting = [], immune = -1;
function safely(what, action) {
    try { return action(); } catch (error) { if (!reported.has(what)) Console.Log(`games: ${what} problem: ${error}`); reported.add(what); }
}
function say(text) { Console.Log(`games: ${text}`); Console.ServerCommand(`say ${text}`); }
function tell(name, input, value) { const order = { input }; if (value !== undefined) order.value = value; for (const e of Entities.FindByName(name)) if (e?.IsValid()) e.FireInput(order); }
const show = (name, on = true) => tell(name, on ? "Enable" : "Disable");
const sound = name => tell("snd_" + name, "StartSound");
function soundAt(name, event, position) { for (const e of Entities.FindByName("snd_" + name)) if (e?.IsValid()) e.Teleport({ position }); tell("snd_" + name, "SetSoundEventName", event); sound(name); }
const placeOf = name => { const e = Entities.FindByName(name)[0]; return e?.IsValid() ? e.GetAbsOrigin() : undefined; };
// Runs `action` at an exact game time. Everything of one game can be dropped with cancel(game).
function at(time, game, action) { waiting.push({ time, game, action }); }
function cancel(game) { waiting = waiting.filter(w => w.game !== game); }
function runWaiting() {
    for (;;) {
        let first; for (const w of waiting) if (w.time <= now + 1e-4 && (!first || w.time < first.time)) first = w;
        if (!first) return;
        waiting.splice(waiting.indexOf(first), 1); safely(first.game, first.action);
    }
}
const shuffle = list => { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const pick = list => list[Math.floor(Math.random() * list.length)];
const height = pawn => (pawn.IsDucked() ? 54 : 72);
function touches(pawn, [lo, hi], half = 15.75) {        // does any part of the body touch the box?
    const p = pawn.GetAbsOrigin();
    return p.x > lo[0] - half && p.x < hi[0] + half && p.y > lo[1] - half && p.y < hi[1] + half && p.z < hi[2] - .25 && p.z + height(pawn) > lo[2] + .25;
}
function hurt(pawn, damage) {
    if (slotOf(pawn) === immune) return;
    pawn.TakeDamage({ damage, damageTypes: CSDamageTypes.GENERIC, damageFlags: CSDamageFlags.IGNORE_ARMOR });
}
const kill = pawn => hurt(pawn, 999);
function zap(pawn, key, damage) {                       // like trigger_hurt: at once, then every half second
    const id = slotOf(pawn) + key; if (now < (nextHit.get(id) ?? 0)) return;
    nextHit.set(id, now + .5); hurt(pawn, damage);
}
function send(pawn, room) { rooms.set(slotOf(pawn), room); pawn.Teleport({ ...HOME[room], velocity: { x: 0, y: 0, z: 0 } }); }
function look(pawn) {
    const e = pawn.GetEyePosition(), a = pawn.GetEyeAngles(), p = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180;
    return { e, d: { x: Math.cos(p) * Math.cos(y), y: Math.cos(p) * Math.sin(y), z: -Math.sin(p) } };
}

// ---------------------------------------------------------------- Simon
const COLORS = ["green", "red", "blue", "yellow"], BOOTH_X = [-2454, -2262, -2070, -1878], LAST_ROUND = 16;
const LOSER_PLACES = [[-2752, 2368, 2], [-2688, 2368, 81], [-2624, 2368, 161], [-2560, 2368, 282]], PLACE_NAMES = ["loser", "3rd place", "2nd place", "1st place"];
const simon = { on: false, order: [], losers: 0, booths: [], bars: 0, barsEnd: 0, stopped: 0 };
const boothBox = b => [[BOOTH_X[b] - 63, 3525, 0], [BOOTH_X[b] + 63, 3651, 75]];
const inBooth = b => players.filter(p => touches(p, boothBox(b), 0));
const lampId = [];
function lamp(b, color, time) {
    for (const c of COLORS) show(`lit_${c}_${b + 1}`, c === color);
    const id = lampId[b] = (lampId[b] ?? 0) + 1;
    sound(`${color}_${b + 1}`); at(time + .4, "simon", () => { if (lampId[b] === id) show(`lit_${color}_${b + 1}`, false); }); // a newer light in this booth stays on
}
function lampsOff() { for (let b = 1; b <= 4; b++) for (const c of COLORS) show(`lit_${c}_${b}`, false); }
function bars(count) { if (count === simon.bars) return; simon.bars = count; for (let i = 1; i <= 11; i++) show(`bar_${i}`, i <= count); }
function board(list, time) { for (const [delay, color] of list) at(time + delay, "simon", () => sound(color + "_0")); }
function startSimon(firstRound = 1) {
    if (simon.on || now < simon.stopped + 2.1) return;
    cancel("simon"); Object.assign(simon, { on: true, losers: 0, barsEnd: 0, booths: [0, 1, 2, 3].map(() => ({ in: false, open: false, done: false, step: 0 })) });
    simon.order = Array.from({ length: firstRound - 1 }, () => pick(COLORS)); lampsOff(); tell("simon_door", "Close");
    board([[0, "yellow"], [.1, "green"], [.2, "red"], [.3, "blue"]], now);
    const t = now; at(t + .95, "simon", () => { [0, 1, 2, 3].forEach(b => simon.booths[b].in = inBooth(b).length > 0); }); at(t + 1, "simon", () => simonRound(t + 1));
}
function stopSimon(message) {
    if (!simon.on) return;
    cancel("simon"); simon.on = false; simon.stopped = now; simon.barsEnd = 0; bars(0); lampsOff(); tell("simon_door", "Open"); if (message) say(message);
}
function simonRound(t) {
    simon.order.push(pick(COLORS)); const n = simon.order.length;
    simon.booths.forEach(b => Object.assign(b, { open: false, done: false, step: 0 }));
    simon.order.forEach((color, i) => at(t + i * .5, "simon", () => { for (let b = 0; b < 4; b++) if (simon.booths[b].in) lamp(b, color, t + i * .5); }));
    const ask = t + n * .5, limit = n / 2 + 2.5; // the clock starts 0.5 s after the last color, as in the original
    at(ask, "simon", () => { simon.barsEnd = ask + limit; });
    at(ask - .5, "simon", () => simon.booths.forEach(b => b.open = b.in)); // João: answer as soon as the last color shows (original: 1.1 s later)
    at(ask + limit, "simon", () => {
        simon.barsEnd = 0; bars(0); const slow = [0, 1, 2, 3].filter(b => simon.booths[b].in && !simon.booths[b].done), place = simon.losers;
        for (const b of slow) lose(b, place, "too slow");
        for (const b of simon.booths) b.open = false;
        at(ask + limit + 1.5, "simon", () => {
            const left = simon.booths.filter(b => b.in).length;
            if (!left) return stopSimon(`SIMON over in round ${n}`);
            if (n + 1 < LAST_ROUND) return;
            const time = now; stopSimon(`SIMON finished: ${left} player(s) got all ${n} rounds right`);
            board([[0, "yellow"], [.3, "green"], [.6, "red"], [.9, "blue"], [1.2, "red"], [1.5, "green"], [1.8, "yellow"], [2.1, "green"], [2.4, "red"], [2.7, "blue"]], time);
        });
        if (n + 1 < LAST_ROUND) at(ask + limit + 2.1, "simon", () => simonRound(ask + limit + 2.1));
    });
}
function lose(b, place, why) {
    const booth = simon.booths[b]; if (!booth.in) return;
    booth.in = booth.open = false; simon.losers++; const spot = LOSER_PLACES[Math.min(place, 3)];
    for (const pawn of inBooth(b)) pawn.Teleport({ position: { x: spot[0], y: spot[1], z: spot[2] + 1 }, angles: { pitch: 0, yaw: 90, roll: 0 }, velocity: { x: 0, y: 0, z: 0 } });
    say(`SIMON booth ${b + 1}: ${why} in round ${simon.order.length}, ${PLACE_NAMES[Math.min(place, 3)]}`);
}
function pressSimon(b, color) {
    const booth = simon.booths[b]; if (!simon.on || !booth?.open) return;
    lamp(b, color, now);
    if (color !== simon.order[booth.step]) { booth.open = false; at(now + .25, "simon", () => lose(b, simon.losers, "wrong color")); }
    else if (++booth.step === simon.order.length) { booth.done = true; booth.open = false; }
}
function simonColor(pawn, b) {                          // which of the four buttons is the player looking at?
    const { e, d } = look(pawn); if (d.y < .05) return;
    const k = (3635 - e.y) / d.y, x = e.x + d.x * k - BOOTH_X[b], z = e.z + d.z * k - 56;
    if (Math.abs(x) > 26 || Math.abs(z) > 26) return;
    return z > 0 ? (x < 0 ? "green" : "red") : (x < 0 ? "blue" : "yellow");
}
function updateSimon() {
    if (!simon.on) return;
    if (simon.barsEnd) bars(Math.min(11, Math.ceil((simon.barsEnd - now) - 1e-3)));
    simon.booths.forEach((booth, b) => { if (booth.in && !inBooth(b).length) booth.in = booth.open = false; }); // left the server or died
}

// ---------------------------------------------------------------- 9 Colors
const SIMPLE = ["Back", "Black", "Blue", "Brown", "Crouch", "Front", "Green", "Left", "Middle", "Orange", "Purple", "Red", "Right", "White", "Yellow"], SPECIAL = ["Corner", "Ladder", "TripleJump", "Lasers"];
const LEVELS = [{ every: 3.5, orders: 10, react: 3 }, { every: 2.5, orders: 18, react: 2 }, { every: 2, orders: Infinity, react: 1.5 }];
const LASERS = [{ train: "color_laser_y", axis: "y", first: "laser_track1", hidden: "laser_track3", end: 2547, z: 66 }, { train: "color_laser_x", axis: "x", first: "laser_track6", hidden: "laser_track5", end: -383.5, z: 18 }];
const PIT = [[-960, 1980, -160], [-320, 2620, -150]], TILES = [[-832, 2108, 0], [-448, 2492, 48]];
const colors = { on: false, level: 0, count: 0, order: undefined, jumps: new Map(), laser: undefined };
function hideColors() {
    colors.order = undefined; colors.jumps.clear();
    for (const n of [...SIMPLE, ...SPECIAL]) { show("say_" + n, false); if (MAP.hurt[n] && n !== "TripleJump") show("wall_" + n, false); }
    show("color_ladder", false); show("color_ladder_post", false); hideLaser();
}
function hideLaser() { for (const l of LASERS) { tell(l.train, "SetSpeedReal", 0); tell(l.train, "TeleportToPathNode", l.hidden); } colors.laser = undefined; }
function giveOrder(name, level, t) {
    hideColors(); const react = LEVELS[level].react, order = { name, from: t + react, to: t + react + .5, shown: t + react }; colors.order = order; show("say_" + name);
    if (name === "Ladder") { show("color_ladder"); show("color_ladder_post"); }
    if (name === "TripleJump") { order.from += .3; order.to = order.from + .1; order.shown = order.from; }
    if (name === "Lasers") {
        order.from = Infinity; const l = pick(LASERS), wait = level === 2 ? 1 : 1.5; sound("laser_colors");
        tell(l.train, "TeleportToPathNode", l.first); colors.laser = l;
        at(t + wait, "order", () => { tell(l.train, "SetSpeedReal", level ? 512 : 256); sound("laser_colors"); });
    } else if (name !== "TripleJump") at(order.from, "order", () => { punish(); show("wall_" + name); });
    at(t + react + .5, "order", hideColors);
}
function punish() {
    const o = colors.order; if (!o || now < o.from - 1e-3 || now >= o.to) return;
    if (o.name === "TripleJump") { for (const p of players) if (touches(p, TILES) && (colors.jumps.get(slotOf(p))?.count ?? 0) < 2) kill(p); return; }
    for (const p of players) if ((MAP.hurt[o.name] ?? []).some(box => touches(p, box))) kill(p);
}
function startColors(level = 0) {
    if (colors.on) return;
    cancel("order"); cancel("colors"); hideColors(); Object.assign(colors, { on: true, level, count: 0 }); nextOrder(now + LEVELS[level].every);
}
function nextOrder(t) {
    at(t, "colors", () => {
        const l = LEVELS[colors.level]; giveOrder(pick(pick([SIMPLE, SPECIAL])), colors.level, t);
        if (++colors.count < l.orders) return nextOrder(t + l.every);
        colors.level++; colors.count = 0; nextOrder(t + 4 + LEVELS[colors.level].every);      // short break, then faster
    });
}
function stopColors() { if (!colors.on && !colors.order) return; colors.on = false; cancel("colors"); cancel("order"); hideColors(); }
function updateColors() {
    for (const p of players) if (touches(p, PIT)) kill(p);
    const o = colors.order; if (!o) return;
    if (o.name === "TripleJump") for (const p of players) { // the original counted how often the head went above 98
        const slot = slotOf(p), up = p.GetAbsOrigin().z + height(p) > 97 && touches(p, [[-832, 2108, 0], [-448, 2492, 99]]), j = colors.jumps.get(slot) ?? { up: false, count: 0 };
        if (up && !j.up) j.count++; j.up = up; colors.jumps.set(slot, j);
    }
    punish();
    const l = colors.laser, spot = l && placeOf(l.train); if (!spot || spot.z < 0) return;
    const box = l.axis === "y" ? [[-831, spot.y - 2, 64], [-449, spot.y + 2, 68]] : [[spot.x - 2, 2100, 16], [spot.x + 2, 2482, 20]];
    for (const p of players) if (touches(p, box, 16)) kill(p);
    if (spot[l.axis] >= l.end) { tell(l.train, "SetSpeedReal", 0); tell(l.train, "TeleportToPathNode", l.hidden); colors.laser = undefined; }
}

// ---------------------------------------------------------------- Dodge course
const TUNNEL = [[-96, 3128, -352], [4608, 3640, -8]], SHAFT = [[-96, 3128, -8], [416, 3640, 298]], CLIMB_LAVA = [[2047, 3128, -352], [3769, 3640, -311]], FLOOR_LAVA = [[-96, 3128, -360], [4608, 3640, -351]];
const LASER_ZONE = [[1526, 3128, -351], [2773, 3640, -8]], PISTON_ZONE = [[2548, 3128, -351], [4151, 3640, -8]], SECRET = [[4572, 3128, -352], [4608, 3164, -288]];
const dodge = { on: false, way: "", climb: false, traps: false, laserAt: 0, pistonAt: 0, bag: [], busy: {}, beam: {}, last: [], count: -1, secret: false };
const dodgers = () => players.filter(p => touches(p, TUNNEL, 0) || touches(p, SHAFT, 0) && p.GetAbsOrigin().z < 220);
function setClimb(on) { dodge.climb = on; show("dodge_climb", on); }
function setTraps(on) { dodge.traps = on; show("dodge_shooters", on); if (!on) for (let i = 1; i <= 6; i++) { show("beam_" + i, false); show("warn_" + i, false); dodge.beam[i] = false; dodge.busy[i] = 0; } }
function startDodge(climb = true) {
    if (dodge.on) return;
    cancel("dodge"); dodge.on = true; dodge.way = "out"; dodge.began = now; setClimb(climb); setTraps(false);
    tell("dodge_platform", "StartForward"); at(now + .02, "dodge", () => tell("dodge_platform", "SetSpeedReal", 75));
}
function resetPlatform() { tell("dodge_platform", "Stop"); tell("dodge_platform", "TeleportToPathNode", "dodge_track1"); at(now + .05, "dodge", () => tell("dodge_platform", "Stop")); for (let g = 1; g <= 3; g++) piston(g, "Open"); }
function stopDodge(recall = true) {
    if (!dodge.on) return;
    if (recall) for (const p of players) if (touches(p, TUNNEL, 0) || touches(p, SHAFT, 0)) send(p, "dodge");
    cancel("dodge"); dodge.on = false; dodge.way = ""; setTraps(false); setClimb(true); resetPlatform();
}
function piston(group, input) { for (const p of MAP.pistons) if (p.group === group) tell(p.name, input); if (input === "Close") at(now + .28, "dodge", () => smash(group)); } // 296 units at 1000 per second: heard when it hits the floor
const SMASH = ["metal door", "flood gate", "barrel", "chain gate", "metal box (the first one)", "metal door + barrel"];
let smashSound = 1; // chosen by João, 2026-12-25
function smashAt(position) {                             // number 6 uses the button speaker as second speaker
    soundAt("piston", "Games.piston" + (smashSound === 6 ? 1 : smashSound), position); if (smashSound === 6) soundAt("button", "Games.piston3", position);
}
function smash(group) {                                 // comes from the piston of this group that is nearest to a player
    let best, near = Infinity;
    for (const m of MAP.pistons) if (m.group === group) for (const p of players) { const o = p.GetAbsOrigin(), d = Math.hypot(o.x - (m.lo[0] + m.hi[0]) / 2, o.y - (m.lo[1] + m.hi[1]) / 2); if (d < near) { near = d; best = m; } }
    if (best) smashAt({ x: (best.lo[0] + best.hi[0]) / 2, y: (best.lo[1] + best.hi[1]) / 2, z: best.lo[2] + 20 });
}
function fireLaser(i, t) {
    dodge.busy[i] = t + 2.01; show("warn_" + i);
    at(t + 1, "dodge", () => { dodge.beam[i] = true; show("warn_" + i, false); show("beam_" + i); sound("laser_" + i); });
    at(t + 2, "dodge", () => { dodge.beam[i] = false; show("beam_" + i, false); });
}
function updateDodge() {
    const inside = dodgers(); if (inside.length !== dodge.count) { dodge.count = inside.length; tell("dodge_count", "SetMessage", `PLAYERS IN THE COURSE: ${dodge.count}`); }
    for (const p of players) {
        if (touches(p, FLOOR_LAVA) || dodge.on && dodge.climb && touches(p, CLIMB_LAVA)) { kill(p); continue; }
        if (MAP.falls.some(box => touches(p, box))) zap(p, "fall", 50);
        for (let i = 1; i <= 6; i++) if (dodge.beam[i] && touches(p, MAP.beams[i - 1])) zap(p, "beam" + i, 50);
        if (!dodge.secret && touches(p, SECRET, 0) && p.WasInputJustPressed(CSInputs.LOOK_AT_WEAPON)) { dodge.secret = true; p.GiveNamedItem("weapon_healthshot"); say("DODGE secret found"); }
    }
    for (const m of MAP.pistons) {                      // kills on the way down, before the engine has to push anybody
        const spot = placeOf(m.name); if (!spot) continue;
        const up = spot.z - m.z, down = m.last !== undefined && up < m.last - .5; m.last = up;
        if (down) for (const p of players) if (touches(p, [[m.lo[0], m.lo[1], m.lo[2] + up - 16], [m.hi[0], m.hi[1], m.hi[2] + up + 16]])) kill(p);
    }
    if (!dodge.on) return;
    const spot = placeOf("dodge_platform"); if (!spot) return;
    if (dodge.way === "out" && spot.x >= 4351) {
        const t = now; dodge.way = "turn"; if (immune < 0) say(`DODGE platform at the end, ${inside.length} player(s) left`);
        at(t + .5, "dodge", () => { setClimb(false); if (!check) setTraps(true); }); // !check rides without traps
        at(t + 2, "dodge", () => { dodge.way = "back"; tell("dodge_platform", "StartBackward"); });
        at(t + 2.02, "dodge", () => tell("dodge_platform", "SetSpeedReal", 75));
    }
    if (dodge.way === "back" && spot.x < 161 && spot.z > 227) { if (immune < 0) say(`DODGE finished in ${(now - dodge.began).toFixed(0)} s, ${players.filter(p => touches(p, SHAFT, 0)).length} survivor(s)`); stopDodge(false); return; }
    if (!dodge.traps) return;
    if (now >= dodge.laserAt && players.some(p => touches(p, LASER_ZONE))) {
        dodge.laserAt = now + .75; if (!dodge.bag.length) dodge.bag = shuffle([1, 2, 3, 4, 5, 6]);
        const i = dodge.bag.pop(); if (now >= (dodge.busy[i] ?? 0)) fireLaser(i, now);
    }
    if (now >= dodge.pistonAt && players.some(p => touches(p, PISTON_ZONE))) {
        const t = now; dodge.pistonAt = t + 4.5;
        for (let g = 1; g <= 3; g++) { at(t + (g - 1) * 1.5, "dodge", () => piston(g, "Close")); at(t + g * 1.5, "dodge", () => piston(g, "Open")); }
    }
}

// ---------------------------------------------------------------- buttons on the walls: E while looking at them
const BUTTONS = [
    { at: [-1952, 4351, 156], press: () => startSimon() }, { at: [-1916, 4351, 156], press: () => stopSimon("SIMON stopped") },
    { at: [-532, 1569, 64], press: () => startColors() }, { at: [-580, 1569, 64], press: () => { stopColors(); say("9 COLORS stopped"); } },
    { at: [140, 2782, 300], press: () => startDodge() }, { at: [180, 2782, 300], press: () => { stopDodge(); say("DODGE stopped"); } },
];
function use(pawn) {
    for (let b = 0; b < 4; b++) if (touches(pawn, boothBox(b), 0)) { const c = simonColor(pawn, b); if (c) pressSimon(b, c); return; }
    const { e, d } = look(pawn); let best, miss = 15;
    for (const b of BUTTONS) {
        const v = [b.at[0] - e.x, b.at[1] - e.y, b.at[2] - e.z], along = v[0] * d.x + v[1] * d.y + v[2] * d.z; if (along < 0 || along > 110) continue;
        const off = Math.hypot(v[0] - d.x * along, v[1] - d.y * along, v[2] - d.z * along); if (off < miss) { miss = off; best = b; }
    }
    if (best) { soundAt("button", "Games.button", e); best.press(); }
}

// ---------------------------------------------------------------- !check: measures every moving part of the map
let check;
function startCheck(pawn) {
    for (const stop of [() => stopSimon(), stopColors, () => stopDodge()]) stop();
    if (pawn.IsDucked()) return; const slot = slotOf(pawn), t = now + 2; immune = slot; send(pawn, "dodge");
    check = { slot, bad: 0, legs: [], legStart: t, last: undefined, drift: 0, lost: 0, begin: undefined, leg: 0 };
    say("CHECK started: stand still for 2 minutes. !stop ends it");
    const result = (name, ok, text) => { if (!ok) check.bad++; say(`CHECK ${ok ? "ok" : "PROBLEM"} ${name}: ${text}`); }; check.result = result;
    const measure = (time, name, input, back, entity, want, wait) => {
        let from; at(time, "check", () => { from = placeOf(entity); tell(name, input); });
        at(time + wait, "check", () => { const to = placeOf(entity); result(name, !!from && !!to && Math.abs(from.z - to.z - want) < 2, from && to ? `moved ${(from.z - to.z).toFixed(1)}, should be ${want}` : "not found"); tell(name, back); });
    };
    measure(t, "simon_door", "Close", "Open", "simon_door", -81, 2);
    MAP.pistons.forEach((p, i) => measure(t + 3 + i, p.name, "Close", "Open", p.name, 296, .8));
    LASERS.forEach((l, i) => {
        const s = t + 14 + i * 5; let a;
        at(s, "check", () => tell(l.train, "TeleportToPathNode", l.first)); at(s + .3, "check", () => { a = placeOf(l.train); tell(l.train, "SetSpeedReal", 256); });
        at(s + 1.3, "check", () => { const b = placeOf(l.train), moved = a && b ? b[l.axis] - a[l.axis] : NaN; result(l.train, Math.abs(moved - 256) < 20 && Math.abs(b.z - l.z) < 2, `${moved.toFixed(0)} units in 1 s, should be 256`); });
        at(s + 3, "check", () => { tell(l.train, "SetSpeedReal", 0); tell(l.train, "TeleportToPathNode", l.hidden); });
    });
    at(t, "check", () => { check.legStart = now; measureHeight("at the start", 228); startDodge(false); });
}
function measureHeight(where, want, room = 1) {                   // map height of the platform, and where the feet of the player are on it
    const spot = placeOf("dodge_platform"), p = players.find(q => slotOf(q) === check.slot); if (!spot || !p) return;
    check.result("platform height " + where, Math.abs(spot.z - want) < room, `${spot.z.toFixed(2)}, should be ${want}. Feet ${(p.GetAbsOrigin().z - spot.z).toFixed(2)} above it, should be 8`);
}
const LEGS = [["down", p => p.x > 235, 8.6], ["to the climb", p => p.x > 2366, 28.4], ["fast part", p => p.x > 3456, 4.4], ["to the end", p => p.x > 4351, 11.9], ["way back", p => p.x < 162, 55.9], ["up", p => p.z > 227, 1.9]];
function updateCheck(pawn) {
    const spot = placeOf("dodge_platform"), p = pawn.GetAbsOrigin(); if (!spot || !dodge.on && check.leg < LEGS.length && now < check.legStart) return;
    if (dodge.on) {
        const x = p.x - spot.x, y = p.y - spot.y, z = p.z - spot.z; check.begin ??= { x, y };
        check.drift = Math.max(check.drift, Math.hypot(x - check.begin.x, y - check.begin.y)); if (Math.abs(z - 8) > 6) check.lost++;
    }
    const leg = LEGS[check.leg]; if (!leg) return endCheck(true);
    if (leg[1](spot)) {
        const extra = check.leg === 4 ? 2 : 0, time = now - check.legStart - extra; check.result("platform " + leg[0], Math.abs(time - leg[2]) < 1 + leg[2] * .05, `${time.toFixed(1)} s, should be ${leg[2]} s`);
        if (check.leg < 5) measureHeight(["in the tunnel", "before the fast part", "after the fast part", "at the end", "before going up"][check.leg], -343, check.leg ? 1 : 8); // the train rounds the first corner 7 units early and comes down slowly
        check.leg++; check.legStart = now; if (check.leg === LEGS.length) check.result("player stays on the platform", check.drift < 24 && check.lost < 32, `slid ${check.drift.toFixed(1)} units, ${check.lost} ticks off the platform`);
    } else if (now - check.legStart > leg[2] * 1.5 + 5) { check.result("platform " + leg[0], false, `not there after ${(now - check.legStart).toFixed(0)} s, it is at ${spot.x.toFixed(0)} ${spot.z.toFixed(0)}`); endCheck(false); }
}
function endCheck(done) { if (!check) return; say(`CHECK ${done ? "finished" : "ended early"}: ${check.bad} problem(s)`); check = undefined; immune = -1; cancel("check"); hideLaser(); tell("simon_door", "Open"); stopDodge(); }

// ---------------------------------------------------------------- loop and events
function status() {
    if (check) return "CHECK running, stand still";
    const lines = [];
    if (simon.on) lines.push(`SIMON round ${simon.order.length}${simon.barsEnd ? `   time ${(simon.barsEnd - now).toFixed(1)}` : "   watch the colors"}`);
    if (colors.order) lines.push(`9 COLORS: ${colors.order.name}   ${Math.max(0, colors.order.shown - now).toFixed(1)}`); else if (colors.on) lines.push(`9 COLORS speed ${colors.level + 1}`);
    if (dodge.on) lines.push(`DODGE ${dodge.way}   ${(now - dodge.began).toFixed(0)} s`);
    return lines.join("\n") || "!simon   !colors   !dodge   then !start";
}
function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    now = Instance.GetGameTime(); Instance.SetNextThink(now);
    safely("players", () => { players = Instance.GetAllPlayerControllers().map(c => c?.GetPlayerPawn()).filter(p => p?.IsValid() && p.IsAlive() && !p.IsNoclipping()); });
    for (const p of players) safely("room", () => { for (const r in ZONE) if (touches(p, ZONE[r], 0)) rooms.set(slotOf(p), r); });
    runWaiting();
    safely("simon", updateSimon); safely("colors", updateColors); safely("dodge", updateDodge);
    for (const p of players) safely("use", () => { if (p.WasInputJustPressed(CSInputs.USE)) use(p); });
    if (check) safely("check", () => { const p = players.find(q => slotOf(q) === check.slot); if (p) updateCheck(p); else endCheck(false); });
    safely("text", () => Instance.DebugScreenText({ text: status(), x: 760, y: 130, duration: .05 }));
});
function reset() {
    now = Instance.GetGameTime(); wake(); waiting = []; check = undefined; immune = -1; nextHit.clear(); simon.on = colors.on = dodge.on = false; simon.stopped = -9; simon.bars = -1; dodge.secret = false; dodge.count = -1; dodge.way = "";
    for (const [name, value] of Object.entries(SETTINGS)) safely(name, () => Console.SetConvar(name, value));
    for (const m of MAP.pistons) m.last = undefined;
    safely("reset", () => { bars(0); lampsOff(); hideColors(); setTraps(false); setClimb(true); });
}
Instance.OnActivate(reset);
Instance.OnRoundStart(reset);
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("respawn", () => { const room = rooms.get(slotOf(player)); if (room && player.IsValid()) send(player, room); })); });
Instance.OnPlayerChat(({ player, text }) => safely("chat", () => {
    const [word, value] = text.trim().toLowerCase().split(/\s+/), pawn = player?.GetPlayerPawn(), room = pawn && rooms.get(slotOf(pawn)); if (!pawn?.IsValid() || !word.startsWith("!")) return;
    now = Instance.GetGameTime(); wake();
    if (word === "!stop") { if (check) return endCheck(false); stopSimon("SIMON stopped"); stopColors(); stopDodge(); return; }
    if (word === "!smash") { const n = Number(value); if (!SMASH[n - 1]) return say(`!smash 1 to ${SMASH.length}: ${SMASH.map((s, i) => `${i + 1} ${s}`).join(", ")}`); smashSound = n; smashAt(pawn.GetEyePosition()); return say(`smash sound ${n}: ${SMASH[n - 1]}`); }
    if (check || !pawn.IsAlive()) return;
    if (HOME[word.slice(1)]) return send(pawn, word.slice(1));
    if (word === "!check") return startCheck(pawn);
    const number = Math.floor(Number(value)) || 1;
    if (word === "!start" && room === "simon" || word === "!round") {     // alone: the script puts the player in booth 1 first
        if (![0, 1, 2, 3].some(b => touches(pawn, boothBox(b), 0))) pawn.Teleport({ position: { x: BOOTH_X[0], y: 3580, z: 2 }, angles: { pitch: 0, yaw: 90, roll: 0 }, velocity: { x: 0, y: 0, z: 0 } });
        return startSimon(Math.max(1, Math.min(15, number)));
    }
    if (word === "!start" && room === "dodge") { if (!touches(pawn, SHAFT, 0)) send(pawn, "dodge"); return startDodge(); }
    const tiles = () => { const p = pawn.GetAbsOrigin(); if (!touches(pawn, [[-832, 2108, -8], [-448, 2492, 234]], 0) || p.z < -4) pawn.Teleport({ position: { x: -640, y: 2300, z: 2 }, angles: { pitch: 0, yaw: 180, roll: 0 }, velocity: { x: 0, y: 0, z: 0 } }); };
    if (word === "!start" || word === "!speed") { stopColors(); tiles(); return startColors(word === "!speed" ? Math.max(1, Math.min(3, number)) - 1 : 0); }
    if (word === "!order") {
        const name = [...SIMPLE, ...SPECIAL].find(n => n.toLowerCase() === value || n.toLowerCase().startsWith(value ?? "?")); if (!name) return say(`orders: ${[...SIMPLE, ...SPECIAL].join(" ")}`);
        stopColors(); tiles(); giveOrder(name, 0, now);
    }
}));
Instance.OnScriptReload({ after: reset });

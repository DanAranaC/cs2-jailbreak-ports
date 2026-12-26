// jb_undertale (original map and all of its logic by thorgot) for CS2.
// The map file only holds things that can be seen or touched, named e<number>. The original entities are in DATA, and this script runs them
// the way the old engine did: every tick it does the events whose time has come, then buttons, triggers, trains and moving pieces.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSMoveType, CSGrenadeType, CSWeaponType, CSGearSlot, CustomCameraMode } from "cs_script/point_script";

const DATA = /*MAPDATA*/{};      // filled in by build_full.py
const SETTINGS = {
    sv_airaccelerate: 300, mp_startmoney: 10000, mp_roundtime: 10, mp_roundtime_defuse: 10, mp_freezetime: 3, mp_weapons_allow_map_placed: 1, mp_solid_teammates: 0, // values of the original cfg
    sv_enablebunnyhopping: true, sv_jump_precision_enable: false, mp_ct_default_secondary: "", mp_t_default_secondary: "", mp_give_player_c4: false, bot_quota: 0, mp_warmuptime: 0,
};
const DEBUG = false;             // true: test commands in the chat (!go, !open, !press, !fire, !where, !check) for a player alone. Off for the published map
const PLACES = {                 // !go <name>: for testing alone
    cells: [-2057, 563, 4, 90], armory: [-3700, 1024, 4, 180], simon: [-2166, 3330, 4, 90], colors: [-640, 1900, 4, 90], dodge: [160, 2850, 240, 270], dodgetrain: [160, 3384, 240, 0], surf: [64, 2560, 240, 0], surfstart: [-608, 2840, 240, 90],
    strafe: [-3716, 2990, 240, 180], backwards: [-3073, 4329, 4, 92], spleef: [1440, 4400, 240, 0], arena: [864, 5528, 240, 90], square: [660, 2740, 240, 90], volley: [712, 2740, 240, 90], paint: [884, 4255, 240, 270], rope: [-20, 2500, 4, 180], piano: [2740, -1036, 4, 0],
    climb: [820, -140, 240, 180], decathlon: [840, 1480, 4, 180], basket: [472, -144, 240, 0], disco: [-2560, -1536, 4, 180], credits: [2700, 500, 4, 0], secretdodge: [4550, 3226, -348, 270],
};
const SECRETS = {                // !go <name> too, with a hint. The name of the player stays, some secrets need it
    rocket: [-2000, 4328, 108, 26, "press the hidden button 5 times as T, then !go phrase or !go rocket2"],
    phrase: [-1842, 4306, 109, 40, "after 5 presses at !go rocket, write: notice me senpai thorgot"],
    rocket2: [505, 864, 2, 180, "after !go rocket: look up, jump and press E. Then !go rocket3"],
    rocket3: [-872, 1656, 105, 76, "after !go rocket2: jump against the wall on the left. The gun is at !go phrase"],
    vampire: [-3998, 570, 1, 270, "after !open, write: the blood is the life"],
    longjump: [2721, 560, 1, 0, "take the pistols, then jump"],
    confetti: [2778, -650, 4, 80, "walk over the 6 stones in order, quickly. A door opens"],
    halo: [2862, 4410, -1750, 0, "you fall through the item, it throws grenades"],
    pianogun: [2352, -1420, 513, 270, "hold crouch, press E on the button. The gun is at !go piano"],
    fiveseven: [-2560, 2380, 1, 90, "press E on the button in front, then !go fiveseven2 in 18 seconds"],
    fiveseven2: [-2476, 3651, 81, 180, "jump forward"],
    cz: [-664, -1568, 2, 0, "look up, jump and press E on the wall. Then !go cz2"],
    cz2: [-3047, -1584, 258, 117, "after !go cz: press E on the button on the wall"],
    temmie: [1487.5, 4360, 400, 0, "you fall past Temmie"],
    ventgun: [2250, 873, 321, 26, "press E on the button, wait 30 seconds, then !go ventgun2"],
    ventgun2: [544, 1392, 515, 309, "walk forward, only from 30 to 45 seconds after the button"],
    deagle: [-57, 2960, 153, 270, "walk forward"],
    fire: [960, 4040, 507, 10, "press E on the wall, then walk forward in 5 seconds"],
    scout: [805, 582, 1362, 72, "the scout hangs here"], pistol: [463, -2542, 355, 27, "the pistol hangs here"], glock: [-972, 1538, 513, 63, "the glock hangs here"], taser: [-1278, 297, 215, 90, "you fall through the taser"], taser2: [2799, 304, 295, 0, "the taser is close"],
    health1: [-3743, 2887, 237, 135, "press E on the button above"], health2: [960, 4040, 507, 10, "press E on the wall"], health3: [1889, 1744, 32, 332, "press E on the button"], health4: [2784, 384, 481, 314, "press E on the button, the climb vent opens too"],
    corner: [4580, 3150, -350, 320, "press F to inspect your weapon"],
    cheese: [-1772, 1152, 113, 90, "press F, then !go mouse"], mouse: [-454, 1510, 1, 90, "after !go cheese: press E on the mouse hole"],
    dog: [22, 2176, 1, 0, "stand until it barks, wait 9 seconds, press F 3 times"], flower: [2340, -531, 1, 0, "walk into the flower"], trash: [-1528, 1504, 237, 38, "press E on the button above"],
    sans: [-1857, 2644, 1, 53, "nice: stand here 5 seconds. Bad: hit 30 times"], flowey: [411, 1264, 1, 22, "nice: stand here 5 seconds. Bad: hit 20 times"], dummy: [-288, 1590, 237, 24, "nice: stand close 5 seconds. Bad: hit 20 times"],
    mettaton: [-2106, -1584, 2, 22, "after Mettaton talked: disco button 4 drops the item here"], route: [-2184, 1032, 4, 11, "the item of the route appears here"],
    ventclimb: [-3897, 574, 1, 270, "press E on the vent"], ventroulette: [-4042, 1473, 79, 108, "press E on the vent"], ventdisco: [-3848, 529, 1, 297, "after !open: press E on the vent door. Lasers inside"], ventstrafe: [-3848, 1519, 1, 63, "after !open: press E on the vent door"],
    paneldisco: [-3109, -1088, 177, 0, "break the panel, then press E on the door"], panelstrafe: [-3752, 2299, 236, 76, "break the panel, then press E on the door"], hole1: [752, 2630, 240, 270, "break the floor in front"], hole2: [-3744, 3560, 4, 90, "break the floor in front"], hole3: [2256, 1150, 4, 90, "break the floor in front"],
};

// ---------------------------------------------------------------- small helpers
const reported = new Set(), RAD = Math.PI / 180;
let now = 0, tickTime = 1 / 64;
function safely(what, action) { try { return action(); } catch (error) { if (!reported.has(what)) Console.Log(`undertale: ${what} problem: ${error}${error?.stack ? " " + error.stack : ""}`); reported.add(what); } }
function say(text) { const line = String(text).replace(/[;"\\\x00-\x1f]/g, " "); Console.Log(`undertale: ${line}`); Console.ServerCommand(`say ${line}`); }     // names of players are in it: a ; would start a new server command
const num = (v, other = 0) => { const n = parseFloat(v); return Number.isFinite(n) ? n : other; };
const text = v => (typeof v === "number" ? String(Number(v.toPrecision(6))) : v ?? "");
const xyz = p => ({ x: p[0], y: p[1], z: p[2] }), arr = v => [v.x, v.y, v.z], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(a[0], a[1], a[2]);
const wild = (pattern, name) => pattern === name || pattern.endsWith("*") && name.startsWith(pattern.slice(0, -1));
// Rotations: rows of 3 numbers, angles are pitch yaw roll like everywhere in the engine
const ONE = [1, 0, 0, 0, 1, 0, 0, 0, 1];
function matrix([p = 0, y = 0, r = 0]) {
    const sp = Math.sin(p * RAD), cp = Math.cos(p * RAD), sy = Math.sin(y * RAD), cy = Math.cos(y * RAD), sr = Math.sin(r * RAD), cr = Math.cos(r * RAD);
    return [cp * cy, sr * sp * cy - cr * sy, cr * sp * cy + sr * sy, cp * sy, sr * sp * sy + cr * cy, cr * sp * sy - sr * cy, -sp, sr * cp, cr * cp];
}
const mul = (a, b) => [0, 1, 2].flatMap(i => [0, 1, 2].map(j => a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]));
const turned = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[3] * v[0] + m[4] * v[1] + m[5] * v[2], m[6] * v[0] + m[7] * v[1] + m[8] * v[2]];
const flipped = m => [m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8]];
function anglesOf(m) { const flat = Math.hypot(m[0], m[3]); return { pitch: Math.atan2(-m[6], flat) / RAD, yaw: (flat > .001 ? Math.atan2(m[3], m[0]) : Math.atan2(-m[1], m[4])) / RAD, roll: flat > .001 ? Math.atan2(m[7], m[8]) / RAD : 0 }; }

// ---------------------------------------------------------------- doors for the files in extras/: they can listen to everything and change the original logic
const hooks = {};
function on(event, action) { (hooks[event] ??= []).push(action); }                                  // tick reset round hurt damage death jump land bullet shot knife grenade pickup use chat ping win
function emit(event, ...a) { for (const f of hooks[event] ?? []) { const answer = safely(`extra ${event}`, () => f(...a)); if (answer !== undefined) return answer; } }     // the first answer counts
const listen = (kind, pattern, what, action) => { const list = named(pattern); if (!list.length) throw Error(`nothing in the map is called ${pattern}`); for (const e of list) (e[kind] ??= []).push([what, action]); };
const before = (pattern, input, action) => listen("inHooks", pattern, input, action);               // before an input arrives: action(e, param, activator, caller), true = swallow it
const output = (pattern, event, action) => listen("outHooks", pattern, event, action);              // when an output fires (names in small letters): action(e, activator, value), true = its connections do not run
const pressed = (pattern, action) => listen("pressHooks", pattern, "*", action);                    // somebody presses a button that is free: action(e, person), true = the original does nothing
const asked = (list, what, ...a) => { let stop = false; for (const [w, f] of list) if ((w === "*" || w === what) && safely(`extra ${what} ${a[0].name}`, () => f(...a)) === true) stop = true; return stop; };

// ---------------------------------------------------------------- the original entities
const ENTS = [], BY_NAME = new Map(), BY_CLASS = new Map(), wildcards = new Map();
for (const [id, d] of Object.entries(DATA.ents ?? {})) {
    const e = { id: Number(id), c: d.c, name: d.n, k: d.k ?? {}, o: d.o ?? (d.b ? [0, 0, 0] : [0, 0, 0]), a: d.a ?? [0, 0, 0], d, flags: num(d.k?.spawnflags), outs: new Map() };
    for (const o of d.out ?? []) { if (!e.outs.has(o[0])) e.outs.set(o[0], []); e.outs.get(o[0]).push({ target: o[1], input: o[2], param: o[3], delay: o[4], times: o[5], left: o[5] }); }
    ENTS[e.id] = e; for (const [map, key] of [[BY_NAME, e.name], [BY_CLASS, e.c]]) { if (!key) continue; if (!map.has(key)) map.set(key, []); map.get(key).push(e); }
}
const classes = (...names) => names.flatMap(n => BY_CLASS.get(n) ?? []);
const TRIGGERS = ENTS.filter(e => e?.c.startsWith("trigger_")), BUTTONS = classes("func_button"), TIMERS = classes("logic_timer"), BREAKABLE = classes("func_breakable"), DOORS = classes("func_door", "func_movelinear");
const SPINNERS = classes("func_rotating").filter(e => e.id !== DATA.rope), VENT_DOORS = classes("func_door_rotating"), TRAINS = classes("func_tracktrain", "func_tanktrain").filter(e => e.id !== DATA.platform && e.id !== DATA.stone), BALLS = classes("func_physbox"), BEAMS = classes("env_beam");
const PROPS = classes("prop_dynamic", "prop_dynamic_override"), WEAPONS = ENTS.filter(e => e?.c.startsWith("weapon_")), PISTONS = classes("func_door").filter(e => e.name.startsWith("by_piston"));
const SPECIAL = { rocket: "rocket_jump_gun", bhop: "credit_room_gun", vampire: "vampire_gun" };
function named(pattern) {
    if (!pattern.includes("*")) return BY_NAME.get(pattern) ?? [];
    if (!wildcards.has(pattern)) wildcards.set(pattern, ENTS.filter(e => e?.name && wild(pattern, e.name)));
    return wildcards.get(pattern);
}
for (const e of ENTS) if (e) {
    e.parent = e.k.parentname ? named(e.k.parentname.toLowerCase())[0] : undefined;
    e.brush = !!e.d.b; e.frames = e.d.f ?? 1; e.rest = e.brush ? ONE : matrix(e.a);
}
for (const e of ENTS) if (e?.parent) { const back = flipped(e.parent.rest); e.local = turned(back, sub(e.o, e.parent.o)); e.turn = mul(back, e.rest); }
for (const e of DOORS) {
    const [p, y] = (e.k.movedir ?? "0 0 0").split(" ").map(Number), b = e.d.b[0], v = [Math.cos(p * RAD) * Math.cos(y * RAD), Math.cos(p * RAD) * Math.sin(y * RAD), -Math.sin(p * RAD)];
    e.way = v; e.far = e.c === "func_movelinear" ? 12 : Math.abs(v[0]) * (b[3] - b[0]) + Math.abs(v[1]) * (b[4] - b[1]) + Math.abs(v[2]) * (b[5] - b[2]) - num(e.k.lip); e.time = e.far / num(e.k.speed, 100);
}

// ---------------------------------------------------------------- things in the engine
let handles = new Map(), sent = new Map();
function engine(name) { let e = handles.get(name); if (e === null) return; if (!e?.IsValid()) { e = Entities.FindByName(name)[0]; handles.set(name, e?.IsValid() ? e : null); } return e?.IsValid() ? e : undefined; }
function send(name, input, value) { const e = engine(name); if (!e) return; const order = { input }; if (value !== undefined) order.value = value; e.FireInput(order); }
function visible(name, on) { if (sent.get(name) === on) return; sent.set(name, on); send(name, on ? "Enable" : "Disable"); }
const SHOWN = new Set(["func_brush", "func_wall_toggle", "func_breakable", "func_button", "func_rotating", "func_door_rotating", "prop_dynamic", "prop_dynamic_override", "env_beam", "point_spotlight"]);
function show(e) {
    if (!SHOWN.has(e.c) || e.id === DATA.rope) return;
    const on = e.exists && e.on && e.alpha > 0;
    if (e.frames > 1) for (let f = 0; f < e.frames; f++) visible(`e${e.id}_f${f}`, on && e.frame === f);
    else { visible(`e${e.id}`, on && !e.body); if (e.k.model !== undefined || e.name === "model_flowey") visible(`e${e.id}_b1`, on && !!e.body); }
}
const SPARE = {}; // small sounds of the script: three speakers of each kind take turns
function noise(kind, at) { const n = SPARE[kind] = ((SPARE[kind] ?? -1) + 1) % 3, name = engine(`fx_${kind}${n}`) ? `fx_${kind}${n}` : `fx_click${n}`; engine(name)?.Teleport({ position: xyz(at) }); send(name, "StartSound"); }
const middle = e => { const b = boxOf(e); return [(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2]; };

// ---------------------------------------------------------------- events: what the outputs of the map ask for, in order of time
let events = [], order = 0;
function post(time, target, input, param, activator, caller) {
    const ev = { time, target, input, param, activator, caller, n: order++ }; let i = events.length;
    while (i > 0 && events[i - 1].time > time) i--;
    events.splice(i, 0, ev);
}
function later(delay, action, name = "later") { post(now + delay, undefined, name, action); }
function fire(e, event, activator, value) {
    if (e.outHooks && asked(e.outHooks, event, e, activator, value)) return;
    for (const o of e.outs.get(event) ?? []) {
        if (o.left === 0) continue;
        if (o.left > 0) o.left--;
        post(now + o.delay, o.target, o.input, o.param !== "" ? o.param : value, activator, e);
    }
}
function targets(name, activator, caller) {
    if (typeof name !== "string") return name ? [name] : [];
    if (name === "!activator") return activator ? [activator] : [];
    if (name === "!self" || name === "!caller") return caller ? [caller] : [];
    if (name === "player") return [...people.values()];
    const list = [...named(name)]; for (const p of people.values()) if (p.name && wild(name, p.name)) list.push(p);
    return list;
}
function runEvents() {
    for (let guard = 0; events.length && events[0].time <= now + 1e-6; guard++) {
        if (guard > 20000) { events = []; Console.Log("undertale: too many events in one tick"); return; }
        const ev = events.shift();
        if (!ev.target) { safely(ev.input, ev.param); continue; }
        for (const t of targets(ev.target, ev.activator, ev.caller)) safely(`${ev.target} ${ev.input}`, () => (t.person ? tellPlayer(t, ev.input, ev.param) : tell(t, ev.input, ev.param, ev.activator, ev.caller)));
    }
}

// ---------------------------------------------------------------- players
const people = new Map();       // slot -> what the map knows about this player
function person(slot) { if (!people.has(slot)) people.set(slot, { person: true, slot, name: "", team: 0, noFall: false, speed: 1, pawn: undefined, alive: false, at: [0, 0, 0], box: [0, 0, 0, 0, 0, 0], meter: 50, charge: 0, item: undefined, hop: undefined }); return people.get(slot); }
const slotOf = pawn => pawn?.GetPlayerController?.()?.GetPlayerSlot() ?? -1;
const personOf = pawn => { const s = pawn?.IsValid?.() && pawn.GetPlayerController ? slotOf(pawn) : -1; return s < 0 ? undefined : person(s); };
function readPlayers() {
    const seen = new Set();
    for (const c of Instance.GetAllPlayerControllers()) {
        const pawn = c?.IsValid?.() === false ? undefined : c?.GetPlayerPawn(); if (!pawn?.IsValid()) continue;
        const p = person(c.GetPlayerSlot()); seen.add(p.slot); p.pawn = pawn; p.team = pawn.GetTeamNumber(); p.alive = pawn.IsAlive() && !(pawn.IsNoclipping?.() ?? false); if (!pawn.IsAlive()) continue;
        placePlayer(p, arr(pawn.GetAbsOrigin()));
    }
    for (const slot of [...people.keys()]) if (!seen.has(slot)) { dropItem(people.get(slot)); people.delete(slot); }
}
function placePlayer(p, o) { p.at = o; const tall = p.pawn.IsDucked() ? 54 : 72; p.box = [o[0] - 16, o[1] - 16, o[2], o[0] + 16, o[1] + 16, o[2] + tall]; }
function movePlayer(p, o, angles) { const go = { position: xyz(o), velocity: { x: 0, y: 0, z: 0 } }; if (angles) go.angles = { pitch: angles[0], yaw: angles[1], roll: 0 }; p.pawn.Teleport(go); placePlayer(p, o); p.hop = undefined; }
function hurt(p, damage) {
    if (!p.pawn?.IsValid() || !p.pawn.IsAlive()) return;
    if (damage < 0) { const hp = p.pawn.GetHealth(); if (hp < 100) p.pawn.SetHealth(Math.min(100, hp - damage)); return; }
    if (damage > 0) p.pawn.TakeDamage({ damage, damageTypes: CSDamageTypes.GENERIC, damageFlags: CSDamageFlags.IGNORE_ARMOR });
}
// 254 instead of 255: the player does not see the own legs, everybody else sees the player as always
function tintPlayer(p) { const [r, g, b, a] = p.tint ?? [255, 255, 255, 255]; if (p.pawn?.IsValid()) p.pawn.SetColor({ r, g, b, a: a === 255 && p.noLegs ? 254 : a }); }
function tellPlayer(p, input, param) {
    const value = text(param);
    if (input === "addoutput") { const [key, ...rest] = value.split(" "); if (key === "targetname") p.name = rest.join(" ").toLowerCase(); return; } // gravity and rendermode: done where they are used
    if (input === "setdamagefilter") { p.noFall = value !== ""; return; }
    if (!p.pawn?.IsValid()) return;
    if (input === "alpha") { p.tint = [255, 255, 255, num(value, 255)]; return tintPlayer(p); }
    if (input === "color") { const [r, g, b] = value.split(" ").map(Number); p.tint = [r, g, b, 255]; return tintPlayer(p); }
    if (input === "sethealth") { if (num(value) <= 0) hurt(p, 9999); else p.pawn.SetHealth(num(value)); return; }
    if (input === "kill") return;
    unknown("player", input);
}
const strange = new Set();
function unknown(who, input) { const key = `${who} ${input}`; if (!strange.has(key)) { strange.add(key); Console.Log(`undertale: not ported: ${key}`); } }

// ---------------------------------------------------------------- filters
function passes(name, actor, damage) {
    const f = name && named(name.toLowerCase())[0]; if (!f) return true;
    return passFilter(f, actor, damage);
}
function passFilter(f, actor, damage) {
    let ok = true; const key = (f.k.filtername ?? "").toLowerCase();
    if (f.c === "filter_activator_name") ok = !!key && wild(key, actor?.name ?? "");
    else if (f.c === "filter_activator_team") ok = !!actor?.person && actor.team === num(f.k.filterteam);
    else if (f.c === "filter_activator_class") ok = f.k.filterclass === "player" ? !!actor?.person : false;
    else if (f.c === "filter_damage_type") ok = !!((damage ?? 0) & num(f.k.damagetype));
    else if (f.c === "filter_multi") { const all = [1, 2, 3, 4, 5].map(i => f.k["filter0" + i]).filter(Boolean).map(n => passes(n, actor, damage)); ok = f.k.filtertype === "1" ? all.some(Boolean) : all.every(Boolean); }
    return f.k.negated === "1" ? !ok : ok;
}

// ---------------------------------------------------------------- inputs of the original entities
const SILENT = new Set(["turnon", "turnoff", "lighton", "lightoff"]);
function tell(e, input, param, activator, caller) {
    if (!e.exists && !(input === "forcespawn")) return;
    if (e.inHooks && asked(e.inHooks, input, e, param, activator, caller)) return;
    if (input === "kill") return remove(e);
    if (input === "addoutput") { const [key, ...rest] = text(param).split(" "); if (key === "targetname") Console.Log(`undertale: rename of ${e.name} to ${rest.join(" ")} not done`); return; }
    const run = CLASSES[e.c] ?? (e.c.startsWith("trigger_") ? trigger : e.c.startsWith("filter_") ? filter : e.c.startsWith("weapon_") ? () => { } : undefined);
    if (!run || run(e, input, param, activator, caller) === false) unknown(e.c, input);
}
function remove(e) {
    if (e.c.startsWith("trigger_")) endTouches(e);
    if (e.c === "ambient_generic") send("e" + e.id, "StopSound");
    if (e.c === "func_physbox") parkBall(e);
    if (e.weapon?.IsValid?.()) safely("weapon removal", () => e.weapon.Remove());
    if (e.owner) dropItem(e.owner);
    e.exists = false; show(e);
}
const setOn = (e, on) => { if (e.on === on) return; e.on = on; show(e); };
const onOff = (e, input) => { if (input === "enable") setOn(e, true); else if (input === "disable") setOn(e, false); else if (input === "toggle") setOn(e, !e.on); else return false; };
function filter(e, input, param, activator) { if (input !== "testactivator") return false; fire(e, passFilter(e, activator) ? "onpass" : "onfail", activator); }

function relay(e, input, param, activator) {
    if (input === "enable" || input === "disable") { e.on = input === "enable"; return; }
    if (input === "setremotedestination") return;    // "cellvent_tp*" also matches a relay
    if (input !== "trigger") return false;
    if (!e.on || now < e.busy) return; // a relay waits until its slowest output is done, unless "allow fast retrigger" is set
    let slowest = 0; for (const o of e.outs.get("ontrigger") ?? []) if (o.left !== 0) slowest = Math.max(slowest, o.delay);
    fire(e, "ontrigger", activator); if (e.flags & 1) e.exists = false; else if (!(e.flags & 2)) e.busy = now + slowest + .001;
}
function setCounter(e, value, activator, quiet) {
    const { min, max } = e;
    if (min !== 0 || max !== 0) {
        if (!quiet) {
            if (value >= max) { if (!e.hitMax) { e.hitMax = true; fire(e, "onhitmax", activator); } } else e.hitMax = false;
            if (value <= min) { if (!e.hitMin) { e.hitMin = true; fire(e, "onhitmin", activator); } } else e.hitMin = false;
        }
        value = Math.min(max, Math.max(min, value));
    }
    e.value = value; if (!quiet) fire(e, "outvalue", activator, value);
}
function counter(e, input, param, activator, caller) {
    const v = num(param);
    if (input === "enable" || input === "disable") { e.on = input === "enable"; return; }
    if (input === "getvalue") return fire(e, "ongetvalue", activator, e.value);
    if (!["add", "subtract", "setvalue", "setvaluenofire", "divide", "multiply", "setmaxvaluenofire", "setminvaluenofire"].includes(input)) return false;
    if (!e.on) return;
    if (input === "add") setCounter(e, e.value + v, activator); else if (input === "subtract") setCounter(e, e.value - v, activator); else if (input === "setvalue") setCounter(e, v, activator);
    else if (input === "setvaluenofire") setCounter(e, v, activator, true); else if (input === "divide") { if (v) setCounter(e, e.value / v, activator); } else if (input === "multiply") setCounter(e, e.value * v, activator);
    else { if (input === "setmaxvaluenofire") e.max = v; else e.min = v; setCounter(e, e.value, activator, true); }
    if (e.name === "genocide_counter" && input === "add" && e.value < e.max) notice(activator ?? {}, `GENOCIDE: ${e.value} of ${e.max}. ${alive()}`, 8);
    if (e.name === "simon_player_round_1" && (caller?.name === "simon_timer_display" || caller?.name === "simon_display_all") && e.value === e.max - 1) simonLastColor();
}
// who is missing for genocide. Without this nobody understands why the ghost (neutral) comes: Mettaton only takes hits while he is on a screen
const ROUTE = { dog: "the dog", flowey: "Flowey", dummy: "the dummy", sans: "Sans", mettaton: "Mettaton (only while he is on a screen)" };
function alive() { return "Still alive: " + Object.keys(ROUTE).map(n => [n, named(`genocide_${n}_counter`)[0]]).filter(([, c]) => c && c.value < c.max).map(([n, c]) => `${ROUTE[n]} ${c.value}/${c.max} hits`).join(", "); }
// João: the Simon buttons open as soon as the last color shows (the original waits 1.1 seconds more). The clock still starts half a second after that color.
function simonLastColor() {
    later(.09, () => {           // the color itself shows after .05, and its last event must be over
        if (!named("simon_timer_display")[0].on) return; // stopped in between
        named("simon_timer_display")[0].on = false;
        for (let b = 1; b <= 4; b++) { const c = named("simon_player_round_" + b)[0]; c.value = 0; c.hitMax = false; named("simon_choice_" + b)[0].against = named(`simon_round_value_1_${b}`)[0].value;     // the first answer is compared with the first color
            for (const color of ["red", "green", "blue", "yellow"]) { named(`simon_display_relay_${color}_${b}`)[0].on = false; tell(named(`simon_${color}_button_${b}`)[0], "unlock"); }
        }
        post(now + .5, "simon_mode_*", "toggletest", "", undefined, undefined);
    }, "simon");
}
const CASES = Array.from({ length: 16 }, (_, i) => String(i + 1).padStart(2, "0"));
function choice(e, input, param, activator) {
    if (input === "invalue") { const v = text(param).toLowerCase(), hit = CASES.find(c => e.k["case" + c] !== undefined && e.k["case" + c].toLowerCase() === v); return fire(e, hit ? "oncase" + hit : "ondefault", activator, param); }
    const connected = CASES.filter(c => e.outs.has("oncase" + c)); if (!connected.length) return;
    if (input === "pickrandom") return fire(e, "oncase" + connected[Math.floor(Math.random() * connected.length)], activator);
    if (input !== "pickrandomshuffle") return false;
    if (!e.bag.length) e.bag = connected;
    const at = Math.floor(Math.random() * e.bag.length), c = e.bag.splice(at, 1)[0]; fire(e, "oncase" + c, activator);
}
function timer(e, input, param) {
    if (input === "disable") { e.on = false; return; }
    if (input === "enable") e.on = true; else if (input === "toggle") e.on = !e.on; else if (input === "refiretime") e.every = Math.max(.1, num(param)); else if (input !== "resettimer") return false;
    e.next = now + wait(e);
}
const wait = e => (e.k.userandomtime === "1" ? num(e.k.lowerrandombound) + Math.random() * (num(e.k.upperrandombound) - num(e.k.lowerrandombound)) : e.every);
function branch(e, input, param, activator) {
    if (input === "setvalue" || input === "setvaluetest") e.value = num(param) !== 0; else if (input === "toggle" || input === "toggletest") e.value = !e.value; else if (input !== "test") return false;
    if (input.endsWith("test")) fire(e, e.value ? "ontrue" : "onfalse", activator);
}
function compare(e, input, param, activator) {
    if (input === "setvalue") { e.value = num(param); return; }
    if (input === "setcomparevalue") { e.against = num(param); return; }
    if (input === "setvaluecompare") e.value = num(param); else if (input !== "compare") return false;
    fire(e, e.value === e.against ? "onequalto" : "onnotequalto", activator, e.value); if (e.value < e.against) fire(e, "onlessthan", activator, e.value); if (e.value > e.against) fire(e, "ongreaterthan", activator, e.value);
}
function picture(e, input, param) {
    const step = input === "incrementtextureindex"; if (!step && input !== "settextureindex") return false;
    for (const t of named((e.k.target ?? "").toLowerCase())) if (t.frames > 1) { t.frame = step ? (t.frame + 1) % t.frames : Math.min(t.frames - 1, num(param)); show(t); }
}
function speaker(e, input, param) {
    const play = input === "playsound" || input === "togglesound" && !e.playing || input === "volume" && num(param) > 0;
    if (!play && !["stopsound", "togglesound", "volume"].includes(input)) return false;
    e.playing = play; if (play && e.parent) { const at = place(e); engine("e" + e.id)?.Teleport({ position: xyz(at.p) }); }
    send("e" + e.id, play ? "StartSound" : "StopSound");
}
const START = { start: 1, startspark: 1, turnon: 1, lighton: 1, dospark: 1, stop: 0, stopspark: 0, turnoff: 0, lightoff: 0 };
function effect(e, input) { if (!(input in START)) return false; e.on = !!START[input]; send("e" + e.id, e.on ? "Start" : "Stop"); }
function spotlight(e, input) { if (!(input in START)) return false; setOn(e, !!START[input]); }
function prop(e, input, param) {
    if (input === "enable" || input === "disable" || input === "enabledraw" || input === "disabledraw") return setOn(e, input.startsWith("enable"));
    if (input === "alpha") { e.alpha = num(param); return show(e); }
    if (input === "skin") return send("e" + e.id, "Skin", num(param));
    if (input === "setbodygroup") { e.body = num(param); return show(e); }
    if (input === "enablecollision" || input === "disablecollision") return send("e" + e.id, input === "enablecollision" ? "EnableCollision" : "DisableCollision");
    if (input === "sethealth" || input === "color") return;
    return false;
}
function button(e, input, param, activator) {
    if (input === "lock") e.locked = true; else if (input === "unlock") e.locked = false; else if (input === "press") press(e, activator); else if (input === "pressout" || input === "pressin") { if (input === "pressout") e.ready = Math.min(e.ready, now); else press(e, activator); } else return false;
}
const CELL_DOORS = named("celldoor"), sliding = new Set();       // buttons that move when somebody presses them, like the cord of the lamps in the armory: up, wait, down again
function runButtons() { for (const e of sliding) { const s = e.slide, t = now - s.from, k = t < s.travel ? t / s.travel : s.rest < 0 || t < s.travel + s.rest ? 1 : Math.max(0, 1 - (t - s.travel - s.rest) / s.travel); slideTo(e, k); if (!k && t > s.travel) sliding.delete(e); } }
function slideTo(e, k) { if (e.slid === k) return; e.slid = k; engine("e" + e.id)?.Teleport({ position: xyz(add(e.o, e.slide.way.map(v => v * e.slide.far * k))) }); }
// Which sound does a button make? Buttons with a sound of their own in the original (piano, Simon, mouse hole) and the canvases get none.
function soundOf(e) {
    if (e.click !== undefined) return e.click; const n = e.name, own = ["onin", "onpressed"].some(w => (e.outs.get(w) ?? []).some(o => o.input === "playsound" && o.delay < .3));
    return e.click = own || /^(piano_button|simon_(red|green|blue|yellow)|mousehole|draw_start)/.test(n) ? "" : /^(gun_button|armor_button)/.test(n) ? "gun" : /^(bhop_button|armory_vent_climb|drawer)$/.test(n) ? "cord" : /stop|reset|recall|off$/.test(n) ? "off" : /start|celldoors|armorydoor|gate|ninecolorson|_course\d_button/.test(n) ? "start"
        : /^draw_|damage|difficulty|weapon|color|supereasy|easy$|medium|hard$|heal|disco_button|music/.test(n) ? "pick" : "click";
}
function pressBy(p, e) {         // a player uses or hits a button
    const done = press(e, p), b = middle(e), eye = arr(p.pawn.GetEyePosition()), v = sub(eye, b), far = len(v) || 1, at = add(b, v.map(q => q * Math.min(8, far) / far)), kind = soundOf(e); if (!kind) return done;     // a bit in front of the wall, not inside it
    if (done) { p.heard = now; noise(kind, at); } else if (e.exists && now > (p.heard ?? -1) + .5) { p.heard = now; noise("refuse", at); } return done;
}
function press(e, activator) {
    if (!e.exists || e.locked || now < e.ready) return false;
    if (e.pressHooks && asked(e.pressHooks, "*", e, activator)) { e.ready = now + .3; return true; }
    const b = e.d.b[0], d = (e.k.movedir ?? "0 0 0").split(" ").map(Number), v = matrix([d[0], d[1], 0]), size = Math.abs(v[0]) * (b[3] - b[0]) + Math.abs(v[3]) * (b[4] - b[1]) + Math.abs(v[6]) * (b[5] - b[2]);
    const travel = e.flags & 1 ? 0 : Math.max(0, (size - num(e.k.lip)) / Math.max(1, num(e.k.speed, 5))), rest = num(e.k.wait);
    fire(e, "onpressed", activator); e.ready = rest < 0 ? Infinity : now + travel * 2 + rest;
    if (travel) { e.slide = { from: now, travel, rest, way: [v[0], v[3], v[6]], far: size - num(e.k.lip) }; sliding.add(e); }
    if (travel) later(travel, () => fire(e, "onin", activator), "button"); else fire(e, "onin", activator);
    return true;
}
function breakable(e, input, param, activator) { if (input === "break") smash(e, activator); else if (input === "sethealth") { e.hp = num(param); if (e.hp <= 0) smash(e, activator); } else if (input === "enable" || input === "disable") onOff(e, input); else return false; }
function smash(e, activator, loud = true) { if (!e.exists) return; const at = middle(e); fire(e, "onbreak", activator); fire(e, "onkilled", activator); if (loud && !quietBreak) { noise(/glass|ice/.test(e.name) || e.name.startsWith("spleef") ? "glass" : "breaks", at); quietBreak = true; } e.exists = false; show(e); }
let quietBreak = false; // many pieces that break in the same tick make one sound

function door(e, input) {
    if (input === "unlock" || input === "lock") { e.locked = input === "lock"; return; }
    if (input === "setspeed") return send("e" + e.id, "SetSpeed", num(arguments[2]));
    const open = input === "open" || input === "toggle" && !e.open; if (!open && input !== "close" && input !== "toggle") return false;
    if (open && e.locked || e.open === open) return;
    e.open = open; e.moved = now; send("e" + e.id, open ? "Open" : "Close");
    if (e.name.startsWith("by_piston")) { if (!open) later(Math.max(0, e.time - .016), () => pistonHit(e), "piston"); return; }
    if (e.c === "func_door" && lastDoorSound !== now) { lastDoorSound = now; noise(e.name === "armorydoor" ? "door" : "gate", middle(e)); }
    if (open && e.c === "func_door" && num(e.k.wait, -1) >= 0) { const at = e.moved; later(e.time + num(e.k.wait), () => { if (e.open && e.moved === at) door(e, "close"); }, "door"); }
}
let lastDoorSound = -1, smashed = { at: -1 };
function pistonHit(e) {          // three pistons come down together: the one nearest to a player makes the sound
    if (e.open || smashed.at === now && smashed.name === e.name) return; smashed = { at: now, name: e.name }; let best = e, near = Infinity;
    for (const m of named(e.name)) for (const p of people.values()) if (p.alive) { const c = middle(m), d = Math.hypot(p.at[0] - c[0], p.at[1] - c[1]); if (d < near) { near = d; best = m; } }
    const b = best.d.b[0]; noise("smash", [(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, b[2] + 20]);
}
function ventDoor(e, input) {
    if (input === "unlock" || input === "lock") { e.locked = input === "lock"; return; }
    if (input === "open") { if (e.locked || e.open) return; e.open = true; e.moved = now; noise("door", middle(e)); later(num(e.k.distance) / num(e.k.speed, 100), () => fire(e, "onfullyopen"), "vent door"); return; }
    if (input === "close") { e.open = false; e.moved = now; return; }
    return false;
}
function spinner(e, input, param) {
    if (e.id === DATA.rope) { const names = { start: "Start", stop: "Stop", setspeed: "SetSpeed", reverse: "Reverse", stopatstartpos: "StopAtStartPos" }; if (!names[input]) return false; send("e" + e.id, names[input], input === "setspeed" ? num(param) : undefined); return; }
    const top = num(e.k.maxspeed, 100);
    if (input === "start") e.spin = top; else if (input === "stop") e.spin = 0; else if (input === "setspeed") e.spin = top * Math.max(-1, Math.min(1, num(param))); else if (input === "reverse") e.spin = -e.spin; else if (input === "stopatstartpos") { e.spin = 0; e.angle = 0; } else return onOff(e, input);
}
function train(e, input, param) {
    if (e.id === DATA.platform) {
        const names = { startforward: "StartForward", startbackward: "StartBackward", stop: "Stop", setspeedreal: "SetSpeedReal", teleporttopathnode: "TeleportToPathNode", toggle: "Toggle", resume: "Resume" }; if (!names[input]) return false;
        if (input === "startforward") platform.passed = false; return send("e" + e.id, names[input], input === "setspeedreal" ? num(param) : input === "teleporttopathnode" ? text(param).toLowerCase() : undefined);
    }
    if (e.id === DATA.stone) {
        if (input === "startforward" && !e.open) { e.open = true; send("e" + e.id, "Open"); noise("rock", e.o); later(1453 / 250, () => { if (e.open) fire(e, "onarrivedatdestinationnode"); }, "stone"); }
        else if (input === "startbackward" && e.open) { e.open = false; send("e" + e.id, "Close"); noise("rock", e.o); }
        return;
    }
    if (input === "setspeedreal") { const v = num(param); if (v > 0 && !e.speed && e.fresh && e.node) { e.fresh = false; fire(e.node, "onpass", e); } e.speed = v; e.dir = 1; }
    else if (input === "startforward") { e.dir = 1; e.speed ||= num(e.k.speed, 100); } else if (input === "startbackward") { e.dir = -1; e.speed ||= num(e.k.speed, 100); } else if (input === "stop") e.speed = 0;
    else if (input === "teleporttopathnode") { const t = named(text(param).toLowerCase())[0]; if (t) { e.node = t; e.at = [...t.o]; e.fresh = true; } }
    else return false;
}
function track(e, input) { if (input === "enablealternatepath") e.alt = true; else if (input === "disablealternatepath") e.alt = false; else if (input === "togglealternatepath") e.alt = !e.alt; else return false; }
function trigger(e, input, param) {
    if (input === "enable" || input === "disable" || input === "toggle") { const on = input === "toggle" ? !e.on : input === "enable"; if (e.on && !on) endTouches(e); e.on = on; }
    else if (input === "setdamage") e.damage = num(param); else if (input === "setremotedestination") e.target = text(param).toLowerCase(); else return false;
}
function teleportPoint(e, input, param, activator, caller) { if (input !== "teleportentity") return false; for (const p of targets(text(param).toLowerCase(), activator, caller)) if (p.person && p.alive) movePlayer(p, e.o, e.a); }
function equip(e, input, param, activator) {
    if (input !== "use" && input !== "triggerforactivatedplayer") return false; const p = activator, pawn = p?.pawn; if (!p?.person || !pawn?.IsValid() || !pawn.IsAlive()) return;
    if (e.flags & 2) { pawn.DestroyWeapons(); }
    for (const [item, amount] of Object.entries(e.k)) {
        if (item === "item_assaultsuit") { pawn.SetArmor(100); pawn.SetHasHelmet?.(true); } if (item === "item_kevlar") pawn.SetArmor(100);
        if (item.startsWith("weapon_")) { const gun = pawn.GiveNamedItem(item) ?? pawn.FindWeapon?.(item); if (num(amount) > 1) gun?.SetReserveAmmo?.(num(amount)); }
    }
}
function template(e, input, param, activator) {
    if (input !== "forcespawn") return false; if (!e.exists || e.name === "mapcreator_template") return; // that one needs the Steam account of the author
    for (const c of CASES) { const name = e.k["template" + c]; if (name) for (const t of named(name.toLowerCase())) create(t); }
}
function create(e) {
    if (e.exists && e.owner) dropItem(e.owner);
    resetEntity(e, true); show(e);
    if (e.name === "genocide_c4" || e.name === "pacifist_c4") for (const g of [...named("neutral_c4"), ...named("neutral_c4_model")]) if (g.exists) remove(g);     // a slow genocide (knife) also makes everybody talk = neutral: the ghost lay on the same carpet and hid the real item
    if (e.c.startsWith("weapon_")) makeWeapon(e); if (e.c === "func_physbox") releaseBall(e);
}
function speedmod(e, input, param, activator) { if (input !== "modifyspeed") return false; if (activator?.person) activator.speed = num(param, 1); }
function clip(e, input) { if (input !== "enable" && input !== "disable") return false; send("e" + e.id, input === "enable" ? "Enable" : "Disable"); }
const CLASSES = {
    logic_relay: relay, math_counter: counter, logic_case: choice, logic_timer: timer, logic_branch: branch, logic_compare: compare, env_texturetoggle: picture, ambient_generic: speaker, info_particle_system: effect, env_spark: effect, point_tesla: effect,
    point_spotlight: spotlight, prop_dynamic: prop, prop_dynamic_override: prop, func_brush: onOff, func_wall_toggle: onOff, func_button: button, func_breakable: breakable, func_door: door, func_movelinear: door, func_door_rotating: ventDoor, func_rotating: spinner,
    func_tracktrain: train, func_tanktrain: train, path_track: track, point_teleport: teleportPoint, game_player_equip: equip, point_template: template, player_speedmod: speedmod, func_clip_vphysics: clip, func_physbox: ball, logic_script: code, logic_eventlistener: code,
    env_beam: (e, input) => { if (input === "turnon" || input === "turnoff") setOn(e, input === "turnon"); else return false; }, env_sprite_oriented: () => { }, env_entity_maker: () => { }, logic_auto: () => { },
};

// ---------------------------------------------------------------- the small scripts of the original map
const digits = { value: 0 };
function showDigits() { const v = Math.min(99, digits.value); tell(named("digit1_case")[0], "invalue", String(v % 10)); tell(named("digit2_case")[0], "invalue", String(Math.floor(v / 10))); }
function code(e, input, param, activator) {
    if (input === "enable" || input === "disable") return; if (input !== "runscriptcode") return false;
    const [, name, inside] = text(param).match(/^(\w+)(?:\((.*)\))?/) ?? [], a = (inside ?? "").split(",").map(s => s.trim()), n = a.map(Number);
    if (name === "AdjustCounter") { digits.value = Math.max(0, digits.value + n[0]); showDigits(); } else if (name === "ResetCounter") { digits.value = 0; showDigits(); }
    else if (name === "SetTargetName") { for (const p of people.values()) if (p.alive && p.name === "inbackwardsjumparea") { const yaw = p.pawn.GetEyeAngles().yaw * RAD; if (Math.abs(Math.cos(yaw)) > .5 || Math.sin(yaw) > -.5) p.name = "lookedforward"; } }
    else if (name === "SetDrawColor") { const c = canvas[n[0]], j = DATA.paint.findIndex(q => q[0] === n[1] && q[1] === n[2] && q[2] === n[3]); c.rubber = n[1] < 0; if (j >= 0) c.color = j; } else if (name === "SetDrawSize") canvas[n[0]].size = (n[1] - 1) % 3 + 1; else if (name === "ResetDrawCanvas") { if (!quiz.on || n[0]) wipe(canvas[n[0]]); }
    else if (name === "RegisterCanvasDrawerFromName") { const p = [...people.values()].find(q => q.name === "draw_player_" + n[0]); claim(canvas[n[0]], p); if (p) p.name = "default"; }
    // SetPlayerVariable, ClearScriptVariable, CheckScriptVariable and Disable_Bhop_Meter_Activator: here the script looks at who holds the special gun
}

// ---------------------------------------------------------------- paint: two sheets of paper, and "draw and guess" on the left one
// A drawing is made of line pieces of fixed lengths (DATA.steps, in units of the brush). Two pieces of the same length, one from each end, cover any line exactly.
const BRUSH = [1.25, 2.5, 5, 10], WHITE = 6, BLACK = 9, MOST_PIECES = 1500, SHEET = [248, 504], PAPER = 4090.6, STEPS = DATA.steps ?? [0], PAINT_ROOM = [480, 4080, 230, 1290, 4460, 480];
const canvas = [[936, 1192], [576, 832]].map(x => ({ x, color: BLACK, size: 1, rubber: false, paper: WHITE, strokes: [], pieces: 0, order: 1 }));
function piece(kind, x, y, z, roll, scale, skin) {
    const e = engine("make_ink" + kind)?.ForceSpawn({ x, y, z }, { pitch: 0, yaw: 90, roll })?.[0]; if (!e) return;
    if (scale !== 1) e.SetModelScale(scale); if (skin > 0) e.FireInput({ input: "Skin", value: skin }); return e;
}
const erase = e => { if (e?.IsValid()) e.Remove(); };
function paper(c) { if (!c.sheet?.IsValid()) c.sheet = piece(STEPS.length, (c.x[0] + c.x[1]) / 2, PAPER, (SHEET[0] + SHEET[1]) / 2, 0, 1, c.paper); }
function removeStroke(c, stroke) { for (const l of stroke) for (const q of l.parts) { erase(q.e); c.pieces--; } }
function wipe(c) { for (const s of c.strokes) safely("clean paper", () => removeStroke(c, s)); Object.assign(c, { strokes: [], pieces: 0, order: 1, pen: undefined }); }
function fresh(c) { wipe(c); erase(c.sheet); Object.assign(c, { sheet: undefined, paper: WHITE, color: BLACK, size: 1, rubber: false }); onWall(c); }
function fill(c) { c.paper = c.color; c.rubber = false; c.color = c.paper === BLACK ? WHITE : BLACK;  c.sheet?.FireInput({ input: "Skin", value: c.paper }); for (const s of c.strokes) for (const l of s) if (l.rubber) for (const q of l.parts) q.e.FireInput({ input: "Skin", value: c.paper }); }
const ON_WALL = ["red", "green", "blue", "cyan", "magenta", "yellow", "white", "gray", "darkgray", "erase"], WALL_SIZE = ["", "small", "medium", "large"];
function onWall(c) {      // the frames around the buttons on the wall follow the menu
    const n = canvas.indexOf(c) + 1, light = (what, on) => { for (const e of named(`draw_tt_${what}_${n}`)) picture(e, "settextureindex", on ? "0" : "1"); };
    ON_WALL.forEach((w, j) => light(w, j === (c.rubber ? 9 : c.color))); WALL_SIZE.forEach((w, j) => w && light(w, j === c.size));
}
function undo(c) { c.pen = undefined; const s = c.strokes.pop(); if (s) removeStroke(c, s); }
function drawLine(c, l) {
    const [ax, az] = l.a, [bx, bz] = l.b, long = Math.hypot(bx - ax, bz - az); let kind = 0; while (kind + 1 < STEPS.length && STEPS[kind + 1] * l.r <= long) kind++;
    const roll = Math.atan2(bz - az, ax - bx) / RAD, want = long < l.r * .4 ? [[bx, bz, 0]] : [[ax, az, roll], [bx, bz, roll > 0 ? roll - 180 : roll + 180]], y = PAPER + .1 + l.order * .005;
    want.forEach(([x, z, turn], j) => {
        const old = l.parts[j]; if (old?.kind === kind && old.e.IsValid()) return old.e.Teleport({ position: { x, y, z }, angles: { pitch: 0, yaw: 90, roll: turn } });
        const e = piece(kind, x, y, z, turn, l.r, l.rubber ? c.paper : l.color); if (!e) return; if (old) erase(old.e); else c.pieces++; l.parts[j] = { kind, e };
    });
}
const offLine = (p, a, b) => { const v = [b[0] - a[0], b[1] - a[1]], n = v[0] * v[0] + v[1] * v[1], t = n ? Math.max(0, Math.min(1, ((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / n)) : 0; return Math.hypot(p[0] - a[0] - v[0] * t, p[1] - a[1] - v[1] * t); };
function penTo(c, at) {
    const line = a => ({ a, b: a, via: [], parts: [], order: c.order++, color: c.color, rubber: c.rubber, r: BRUSH[c.size] * (c.rubber ? 2 : 1) });
    if (!c.pen) { c.pen = line(at); c.strokes.push([c.pen]); return drawLine(c, c.pen); }
    let l = c.pen; if (Math.hypot(at[0] - l.b[0], at[1] - l.b[1]) < .4) return;
    if (l.via.length > 60 || STEPS.at(-1) * l.r * 2 < Math.hypot(at[0] - l.a[0], at[1] - l.a[1]) || l.via.some(q => offLine(q, l.a, at) > .15 + l.r * .1)) { l = c.pen = line(l.b); c.strokes.at(-1).push(l); }     // it bends: a new line starts where the last one ended
    l.via.push(at); l.b = at; drawLine(c, l);
}
function release(c) { const p = c.artist; c.artist = c.pen = undefined; if (p?.menu === "menu") openMenu(p); }
function claim(c, p) {
    if (!p || quiz.on && c === canvas[0]) return; if (c.artist && c.artist !== p && people.has(c.artist.slot)) return pop(p, `${playerName(c.artist)} is painting here`);
    for (const o of canvas) if (o !== c && o.artist === p && !quiz.on) release(o); if (c.artist !== p) p.claimedAt = now; c.artist = p; paper(c);
}
// A short click on E: the camera stands still in the middle in front of the paper, the player aims with the mouse as always. Another short click ends it.
const CAMERA = 190, TAP = .25;
function cameraOn(p, c) {
    const mid = (c.x[0] + c.x[1]) / 2, at = [mid, PAPER + CAMERA, (SHEET[0] + SHEET[1]) / 2], others = [...people.values()].filter(q => q !== p && q.alive);
    // the player stands behind the camera, or the own body would hide the picture
    const spot = [0, 40, -40, 80, -80, 120, -120].flatMap(x => [255, 300].map(y => [mid + x, PAPER + y, p.at[2]])).find(([x, y, z]) => !others.some(q => meets(q.box, [x - 17, y - 17, z, x + 17, y + 17, z + 72]))); if (!spot) return pop(p, "No room behind the camera");
    p.cam = { c, at }; c.pen = undefined; movePlayer(p, spot, [0, 270]); const cam = p.pawn.GetCustomCamera(); cam.Teleport({ position: xyz(at), angles: { pitch: 0, yaw: 270, roll: 0 } }); cam.SetMode(CustomCameraMode.CONTROLLED_POSITION); p.pawn.SetMoveType(CSMoveType.NONE);
}
function cameraOff(p) { if (!p.cam) return; p.cam = undefined; p.freeUntil = now + 3; freePawn(p.pawn); }
// Ends the camera whatever the script remembers. A restarted script knows nothing of a camera that is still on, and one order right at a death may get lost: João was stuck in the paint room.
function freePawn(pawn) {
    if (!pawn?.IsValid()) return; safely("camera off", () => { const c = pawn.GetCustomCamera(); if (c.GetMode() !== CustomCameraMode.DISABLED) c.SetMode(CustomCameraMode.DISABLED); });
    if (pawn.IsAlive() && pawn.GetMoveType() === CSMoveType.NONE) pawn.SetMoveType(CSMoveType.WALK);
}
function freeAll() { for (const c of Instance.GetAllPlayerControllers()) if (c?.IsValid()) freePawn(c.GetPlayerPawn()); }
function shortClick(c, p) {      // true: this click on E was for the camera
    if (p.pawn.WasInputJustPressed(CSInputs.USE)) c.tap = now > (p.claimedAt ?? -1) + .1 ? { at: now, strokes: c.strokes.length } : undefined;
    const t = c.tap; if (!t || p.pawn.IsInputPressed(CSInputs.USE)) return; c.tap = undefined; if (now - t.at > TAP || (p.pressedAt ?? -1) >= t.at) return;     // held: a line. Or it was a button on the wall
    const s = c.strokes.length === t.strokes + 1 ? c.strokes.at(-1) : undefined; if (s) { if (s.length > 1 || Math.hypot(s[0].b[0] - s[0].a[0], s[0].b[1] - s[0].a[1]) > 5) return; undo(c); }     // a quick line stays, the dot of the click goes away
    if (p.cam) cameraOff(p); else cameraOn(p, c); return true;
}
function paint() {
    for (const p of people.values()) if (p.cam && (!p.alive || p.cam.c.artist !== p)) cameraOff(p);
    for (const p of people.values()) if (!p.cam && !p.kit && now < (p.freeUntil ?? 0)) freePawn(p.pawn);
    if (now >= (quiz.look ?? 0)) { quiz.look = now + .1; safely("quiz", runQuiz); safely("screens", screens); }
    for (const c of canvas) {
        const p = c.artist; if (!p) continue; const game = quiz.on && c === canvas[0], mid = (c.x[0] + c.x[1]) / 2;
        if (!people.has(p.slot) || !p.alive || !game && (Math.abs(p.at[0] - mid) > 330 || p.at[1] > PAPER + 330 || p.at[1] < PAPER - 5)) { release(c); continue; }
        if (p.pawn.WasInputJustPressed(CSInputs.RELOAD)) { if (!p.menu) openMenu(p, "menu"); else if (p.menu === "menu") openMenu(p); }
        if (p.pawn.WasInputJustPressed(CSInputs.LOOK_AT_WEAPON) && !p.menu) { c.rubber = !c.rubber; c.pen = undefined; onWall(c); pop(p, c.rubber ? "Eraser" : "Brush"); }
        if (p.menu) c.tap = undefined; else if (shortClick(c, p)) continue;
        if (p.menu || game && quiz.state !== "draw" || !p.pawn.IsInputPressed(CSInputs.USE) && !p.pawn.IsInputPressed(CSInputs.ATTACK)) { c.pen = undefined; continue; }
        const { e, d } = look(p); if (d[1] > -.02) { c.pen = undefined; continue; } const k = (4090 - e[1]) / d[1], x = e[0] + d[0] * k, z = e[2] + d[2] * k, r = BRUSH[c.size] * (c.rubber ? 2 : 1);
        if (k < 0 || x < c.x[0] || x > c.x[1] || z < SHEET[0] || z > SHEET[1]) { c.pen = undefined; continue; }
        if (now < (c.next ?? 0)) continue; c.next = now + .014; if (c.pieces >= MOST_PIECES) { c.pen = undefined; pop(p, "The paper is full: undo or clear"); continue; }
        penTo(c, [Math.max(c.x[0] + r, Math.min(c.x[1] - r, x)), Math.max(SHEET[0] + r, Math.min(SHEET[1] - r, z))]);
    }
}

// the screens: panorama/layout/custom_game/draw.xml, written by paint_ui.py
let shownBefore = new Map();
const hud = () => engine("draw_hud"), once = (key, value) => shownBefore.get(key) !== value && !!shownBefore.set(key, value);
function panel(p, id, on, style = "Off") { if (once(`${p.slot} ${id} ${style}`, on)) hud()?.SetHasClassForPlayer(p.slot, id, style, style === "Off" ? !on : on); }
function write(p, id, name, value) { if (once(`${p.slot} ${id}`, value)) hud()?.SetDialogVariableStringForPlayer(p.slot, id, name, value); }
function pop(p, message, time = 3) { p.pop = message; p.popEnd = now + time; }
function notice(who, text, time = 5) { Console.Log(`undertale: ${text}`); for (const p of who?.person ? [who] : who ? [] : people.values()) pop(p, text, time); }     // on the screen of one player, or of everybody (undefined). João wants nothing in the chat
function openMenu(p, which) { p.menu = which; panel(p, "menu", which === "menu"); panel(p, "words", which === "words"); safely("cursor", () => hud()?.SetInputCaptureEnabled(p.slot, !!which)); }
function screens() {
    for (const p of people.values()) {
        const c = canvas.find(q => q.artist === p), inside = quiz.on && p.alive && within(p, PAINT_ROOM); if (p.menu && (!p.alive || !c)) openMenu(p);
        panel(p, "bar", inside); panel(p, "scores", inside); panel(p, "help", !!c && !p.menu); panel(p, "pop", now < (p.popEnd ?? 0)); if (now < (p.popEnd ?? 0)) write(p, "poptext", "pop", p.pop);
        if (c) { DATA.paint.forEach((_, j) => panel(p, "now", j === (c.rubber ? c.paper : c.color), "c" + j)); write(p, "helptext", "help", `Hold E: ${c.rubber ? "erase" : "draw"}     Click E: ${p.cam ? "leave the camera" : "camera"}     Inspect: ${c.rubber ? "brush" : "eraser"}     R: menu`); }
        if (c && p.menu === "menu") { DATA.paint.forEach((_, j) => panel(p, "col" + j, !c.rubber && j === c.color, "Chosen")); for (let j = 0; j < 4; j++) panel(p, "size" + j, j === c.size, "Chosen"); panel(p, "eraser", c.rubber, "Chosen"); }
        if (!inside) continue; const mine = quiz.artist === p;
        write(p, "time", "time", quiz.state === "show" ? " " : String(Math.max(0, Math.ceil(quiz.end - now)))); write(p, "clue", "clue", quiz.state === "choose" ? "..." : mine || quiz.state === "show" ? answers().join(" / ") : clue());
        write(p, "info", "info", quiz.state === "choose" ? `${playerName(quiz.artist)} picks a word` : quiz.state === "show" ? quiz.result : mine ? "Draw it! Do not write it." : `${playerName(quiz.artist)} draws. Write your guess in the chat!`);
        const best = [...quiz.points].filter(([s]) => people.has(s)).sort((a, b) => b[1] - a[1]); for (let j = 0; j < 6; j++) write(p, "line" + j, "line" + j, best[j] ? `${best[j][1]}   ${playerName(people.get(best[j][0]))}` : " ");
    }
}
Instance.OnCustomHudClicked?.(({ player, buttonId }) => safely("menu", () => {
    if (buttonId.startsWith("kit_")) { const q = people.get(player.GetPlayerSlot()); now = Instance.GetGameTime(); wake(); if (q) kitClick(q, buttonId); return; }
    const p = people.get(player.GetPlayerSlot()), c = canvas.find(q => q.artist === p); if (!p?.menu || !c) return; now = Instance.GetGameTime(); wake(); const [, what, n] = buttonId.match(/^([a-z]+)(\d*)$/) ?? [];
    if (what === "word") return p.menu === "words" && pickWord(Number(n)); if (p.menu !== "menu") return;
    if (what === "col") { c.color = Number(n); c.rubber = false; onWall(c); openMenu(p); } else if (what === "size") { c.size = Number(n); onWall(c); openMenu(p); } else if (what === "eraser") { c.rubber = true; onWall(c); openMenu(p); }
    else if (what === "fill") { fill(c); onWall(c); openMenu(p); } else if (what === "undo") undo(c); else if (what === "clear") wipe(c); else if (what === "close") openMenu(p); else if (what === "play") { openMenu(p); startQuiz(p); } else if (what === "stop") { openMenu(p); if (quiz.on) stopQuiz(`${playerName(p)} stopped the game`); }
}));

// draw and guess, like Gartic: everybody in the paint room plays, words count in English and in Portuguese
const WORDS = `cat|gato,dog|cachorro,house|casa,tree|árvore,sun|sol,moon|lua,star|estrela,fish|peixe,bird|pássaro,car|carro,airplane|avião,boat|barco,train|trem,bicycle|bicicleta,flower|flor,apple|maçã,banana|banana,pizza|pizza,cake|bolo,egg|ovo,cheese|queijo,bread|pão,ice cream|sorvete,hamburger|hambúrguer,pineapple|abacaxi,watermelon|melancia,carrot|cenoura,strawberry|morango,
grape|uva,coffee|café,bottle|garrafa,glass|copo,knife|faca,fork|garfo,spoon|colher,chair|cadeira,table|mesa,bed|cama,door|porta,window|janela,key|chave,clock|relógio,book|livro,pencil|lápis,scissors|tesoura,phone|telefone,computer|computador,television|televisão,camera|câmera,guitar|violão,drum|tambor,piano|piano,microphone|microfone,ball|bola,hat|chapéu,shirt|camisa,shoe|sapato,sock|meia,
glasses|óculos,crown|coroa,ring|anel,umbrella|guarda-chuva,backpack|mochila,heart|coração,eye|olho,nose|nariz,mouth|boca,ear|orelha,hand|mão,foot|pé,tooth|dente,bone|osso,skull|caveira,ghost|fantasma,robot|robô,monster|monstro,dragon|dragão,witch|bruxa,king|rei,queen|rainha,pirate|pirata,ninja|ninja,clown|palhaço,snowman|boneco de neve,angel|anjo,devil|diabo,alien|alienígena,
snake|cobra,spider|aranha,bee|abelha,butterfly|borboleta,ant|formiga,snail|caracol,frog|sapo,turtle|tartaruga,rabbit|coelho,mouse|rato,horse|cavalo,cow|vaca,pig|porco,sheep|ovelha,chicken|galinha,duck|pato,penguin|pinguim,owl|coruja,elephant|elefante,giraffe|girafa,lion|leão,monkey|macaco,bear|urso,shark|tubarão,whale|baleia,octopus|polvo,crocodile|jacaré,
fire|fogo,rain|chuva,cloud|nuvem,rainbow|arco-íris,mountain|montanha,volcano|vulcão,island|ilha,beach|praia,river|rio,bridge|ponte,castle|castelo,church|igreja,prison|prisão,police|polícia,bomb|bomba,gun|arma,sword|espada,shield|escudo,arrow|flecha,target|alvo,rocket|foguete,helicopter|helicóptero,truck|caminhão,bus|ônibus,tractor|trator,traffic light|semáforo,wheel|roda,
ladder|escada,hammer|martelo,saw|serra,candle|vela,lamp|lâmpada,balloon|balão,gift|presente,treasure|tesouro,map|mapa,flag|bandeira,trophy|troféu,money|dinheiro,diamond|diamante,mirror|espelho,toilet|privada,shower|chuveiro,toothbrush|escova de dente,soap|sabão,football|futebol,basketball|basquete,chess|xadrez,dice|dado,kite|pipa,swing|balanço,magnet|ímã,anchor|âncora,mushroom|cogumelo,cactus|cacto`.split(",").map(w => w.trim().split("|"));
const TURN = 80, GOAL = 50, quiz = { on: false, points: new Map(), used: new Set() };
const plain = t => t.toLowerCase().replace(/[áàâã]/g, "a").replace(/[éê]/g, "e").replace(/[íî]/g, "i").replace(/[óôõ]/g, "o").replace(/[úü]/g, "u").replace(/ç/g, "c").replace(/[^a-z0-9]/g, "");
const answers = () => [...new Set(quiz.word ?? [])];
const clue = () => answers().map((w, j) => [...w].map((ch, i) => (ch === " " ? "  " : ch === "-" || quiz.open.has(`${j} ${i}`) ? ch : "_")).join(" ")).join("   /   ");
const players = () => [...people.values()].filter(p => p.alive && within(p, PAINT_ROOM)).sort((a, b) => a.slot - b.slot);
function sign(message) { if (once("sign", message)) send("draw_clue", "SetMessage", message); }
function startQuiz(p) {
    if (quiz.on) return pop(p, "The game is already running"); const list = players(); if (list.length < 2 && !solo) return pop(p, "The game needs 2 players in this room");
    Object.assign(quiz, { on: true, points: new Map(list.map(q => [q.slot, 0])), last: p.slot - 1, artist: undefined }); notice(undefined, `${playerName(p)} started DRAW AND GUESS in the paint room. First to ${GOAL} points wins!`); nextTurn();
}
function stopQuiz(why) { const p = quiz.artist; Object.assign(quiz, { on: false, state: undefined, artist: undefined, word: undefined }); if (p?.menu) openMenu(p); canvas[0].artist = canvas[0].pen = undefined; sign(" "); if (why) notice(undefined, `Draw and guess: ${why}`); }
function nextTurn() {
    const list = players(); if (!list.length || list.length < 2 && !solo) return stopQuiz("not enough players in the room"); const p = list.find(q => q.slot > quiz.last) ?? list[0], c = canvas[0]; if (c.artist?.menu) openMenu(c.artist); if (canvas[1].artist === p) release(canvas[1]);
    if (quiz.used.size > WORDS.length - 10) quiz.used.clear(); quiz.choice = []; while (quiz.choice.length < 3) { const j = Math.floor(Math.random() * WORDS.length); if (!quiz.used.has(j)) { quiz.used.add(j); quiz.choice.push(WORDS[j]); } }
    Object.assign(quiz, { last: p.slot, artist: p, state: "choose", end: now + 15, word: undefined, open: new Set() }); fresh(c); c.artist = p; paper(c); quiz.choice.forEach((w, j) => write(p, "wordtext" + j, "word" + j, [...new Set(w)].join(" / "))); openMenu(p, "words"); sign(`${playerName(p)} picks a word`);
}
function pickWord(j) { if (quiz.state !== "choose" || !quiz.choice[j]) return; openMenu(quiz.artist); Object.assign(quiz, { word: quiz.choice[j], state: "draw", start: now, end: now + TURN, helps: 0 }); sign(clue()); pop(quiz.artist, `Draw: ${answers().join(" / ")}`); }
function endTurn(result) { if (quiz.artist?.menu) openMenu(quiz.artist); Object.assign(quiz, { state: "show", result, end: now + 5 }); canvas[0].pen = undefined; sign(answers().join(" / ")); Console.Log(`undertale: ${result} The word was: ${answers().join(" / ")}`); }
function runQuiz() {
    if (!quiz.on) return; const p = quiz.artist;
    if (quiz.state !== "show" && (!people.has(p.slot) || !p.alive || !within(p, PAINT_ROOM))) { if (quiz.state === "draw") return endTurn("The painter left."); return nextTurn(); }
    if (quiz.state === "choose" && now >= quiz.end) return pickWord(Math.floor(Math.random() * 3)); if (quiz.state === "show") { if (now >= quiz.end) { const top = [...quiz.points].find(([, n]) => n >= GOAL); if (top) return stopQuiz(`${people.has(top[0]) ? playerName(people.get(top[0])) : "Somebody"} wins with ${top[1]} points!`); nextTurn(); } return; }
    if (quiz.state !== "draw") return; if (now >= quiz.end) return endTurn("Nobody guessed it.");
    if (quiz.helps < 2 && now > quiz.start + TURN * (.5 + .25 * quiz.helps)) {   // a free letter after half of the time and after three quarters
        quiz.helps++; answers().forEach((w, j) => { const free = [...w].map((ch, i) => i).filter(i => /[^ -]/.test(w[i]) && !quiz.open.has(`${j} ${i}`)); if (free.length > 2) quiz.open.add(`${j} ${free[Math.floor(Math.random() * free.length)]}`); }); sign(clue());
    }
}
const almost = (a, b) => { if (a === b || Math.abs(a.length - b.length) > 1 || b.length < 4) return false; let i = 0, j = 0; while (i < a.length && a[i] === b[i]) i++; while (j < Math.min(a.length, b.length) - i && a[a.length - 1 - j] === b[b.length - 1 - j]) j++; return Math.max(a.length, b.length) - i - j <= 1; };
function guess(p, line) {
    if (!quiz.on || quiz.state !== "draw" || !p.alive || !within(p, PAINT_ROOM)) return; const t = plain(line), list = answers().map(plain);
    if (p === quiz.artist && !(solo && players().length === 1)) { if (list.some(w => t.includes(w))) endTurn(`${playerName(p)} wrote the answer, no points.`); return; }
    if (list.includes(t)) { const n = 5 + Math.ceil(5 * (quiz.end - now) / TURN); for (const [q, more] of [[p, n], [quiz.artist, 5]]) if (q !== p || more === n) quiz.points.set(q.slot, (quiz.points.get(q.slot) ?? 0) + more); return endTurn(`${playerName(p)} guessed it, +${n}!`); }
    if (list.some(w => almost(t, w))) pop(p, "Almost!");
}
function resetPaint() {
    if (quiz.on) stopQuiz(); quiz.used.clear(); shownBefore = new Map(); for (const c of canvas) { fresh(c); c.artist = undefined; }
    for (const p of people.values()) { cameraOff(p); p.menu = undefined; p.popEnd = 0; safely("cursor", () => hud()?.SetInputCaptureEnabled(p.slot, false)); } safely("screens", () => hud()?.Reset());
}

// ---------------------------------------------------------------- where moving pieces are: parents, spinning things, weapons with a model on top
let placed = new Map(), placedAt = -1;
function place(e) {
    if (placedAt !== now) { placed = new Map(); placedAt = now; } const known = placed.get(e); if (known) return known; let at;
    if (e.parent) { const q = place(e.parent); at = { p: add(q.p, turned(q.m, e.local)), m: mul(q.m, e.turn) }; }
    else if (e.c.startsWith("weapon_")) at = weaponPlace(e);
    else if (e.at) at = { p: e.at, m: e.face === undefined ? e.rest : matrix([0, e.face, 0]) };
    else at = { p: e.o, m: e.rest };
    if (e.angle) at = { p: at.p, m: mul(at.m, matrix(e.flags & 4 ? [0, 0, e.angle] : e.flags & 8 ? [e.angle, 0, 0] : [0, e.angle, 0])) };
    placed.set(e, at); return at;
}
function boxOf(e) {              // the box of a brush at its place of this moment (moved, not turned)
    const b = e.d.b[0]; if (e.parent && e.c !== "func_button") { const q = place(e), s = sub(q.p, e.o); return [b[0] + s[0], b[1] + s[1], b[2] + s[2], b[3] + s[0], b[4] + s[1], b[5] + s[2]]; }
    if (e.c === "func_button" && e.parent?.open) return b.map((v, i) => v + e.parent.way[i % 3] * e.parent.far);
    return b;
}
const FOLLOW = ENTS.filter(e => e && (e.brush || e.d.c.startsWith("prop_") || e.c === "info_particle_system") && !e.c.startsWith("trigger_") && e.c !== "func_button" && (e.parent || e.c === "func_rotating" && e.id !== DATA.rope || e.c === "func_door_rotating"));
function rootOf(e) { while (e.parent) e = e.parent; return e; }
for (const e of FOLLOW) e.root = rootOf(e);
function moveThings() {
    for (const e of SPINNERS) if (e.spin && e.exists) e.angle = (e.angle + e.spin * tickTime) % 360;
    for (const e of VENT_DOORS) if (e.moved >= 0) { const goal = e.open ? num(e.k.distance) * (e.flags & 2 ? -1 : 1) : 0, step = num(e.k.speed, 100) * tickTime; e.angle += Math.max(-step, Math.min(step, goal - e.angle)); }
    for (const e of TRAINS) drive(e);
    for (const e of FOLLOW) {
        if (!e.exists || !e.root.exists || e.c !== "info_particle_system" && !(e.on && e.alpha > 0)) continue;
        const { p, m } = place(e), key = `${p.map(v => v.toFixed(2))} ${m.map(v => v.toFixed(4))}`; if (key === e.moveKey) continue; e.moveKey = key;
        const go = { position: xyz(p), angles: anglesOf(m) }; engine("e" + e.id)?.Move(go); if (e.name === "model_flowey") engine(`e${e.id}_b1`)?.Move(go);
    }
}
const nextNode = n => { const to = n.alt && n.k.altpath ? n.k.altpath : n.k.target; return to ? named(to.toLowerCase())[0] : undefined; };
function drive(e) {              // the lasers of 9 Colors and Napstablook
    if (!e.node || !e.speed) return; let left = e.speed * tickTime;
    for (let guard = 0; guard < 8 && left > 0; guard++) {
        const to = nextNode(e.node); if (!to) { e.speed = 0; return; }
        const way = sub(to.o, e.at), far = len(way); if (e.name === "model_napstablook_train" && Math.hypot(way[0], way[1]) > 1) { const goal = Math.atan2(way[1], way[0]) / RAD, turn = ((goal - (e.face ?? goal) + 540) % 360 + 360) % 360 - 180; e.face = (e.face ?? goal) + Math.max(-3, Math.min(3, turn)); }
        if (far > left) { e.at = add(e.at, way.map(v => v / far * left)); return; }
        left -= far; e.at = [...to.o]; e.node = to; if (num(to.k.speed)) e.speed = num(to.k.speed); fire(to, "onpass", e);
    }
}
const platform = { passed: false };
function watchPlatform() {       // the lift of the dodge course runs in the engine, its last node starts the traps
    const e = ENTS[DATA.platform], spot = e && engine("e" + e.id)?.GetAbsOrigin(); if (!spot) return;
    if (spot.x >= 4351 && !platform.passed) { platform.passed = true; fire(named("by_track3")[0], "onpass", e); } else if (spot.x < 4000) platform.passed = false;
}
function watchPistons() {        // they kill on the way down, before the engine has to push anybody
    for (const e of PISTONS) {
        if (e.moved < 0 || now > e.moved + e.time + .1) { e.low = undefined; continue; } const spot = engine("e" + e.id)?.GetAbsOrigin(); if (!spot) continue;
        const down = e.low !== undefined && spot.z < e.low - .5, b = e.d.b[0], shift = spot.z - e.o[2]; e.low = spot.z; if (!down) continue;
        for (const p of people.values()) if (p.alive && meets(p.box, [b[0], b[1], b[2] + shift - 16, b[3], b[4], b[5] + shift + 16])) hurt(p, 2000);
    }
}

// ---------------------------------------------------------------- triggers
const meets = (a, b) => a[0] < b[3] && a[3] > b[0] && a[1] < b[4] && a[4] > b[1] && a[2] < b[5] && a[5] > b[2];
function touches(box, e) {
    const whole = boxOf(e); if (!meets(box, whole)) return false; const move = e.parent ? sub(place(e).p, e.o) : undefined;
    const own = move ? [box[0] - move[0], box[1] - move[1], box[2] - move[2], box[3] - move[0], box[4] - move[1], box[5] - move[2]] : box;
    return e.d.h.some(([b, planes]) => meets(own, b) && (planes ?? []).every(([x, y, z, d]) => x * (x > 0 ? own[0] : own[3]) + y * (y > 0 ? own[1] : own[4]) + z * (z > 0 ? own[2] : own[5]) <= d));
}
function leave(e, a) {
    e.near.delete(a); if (!e.inside.has(a)) return; e.inside.delete(a); fire(e, "onendtouch", a); if (!e.inside.size) fire(e, "onendtouchall", a);
}
function endTouches(e) { for (const a of [...e.near]) leave(e, a); }
function runTriggers() {
    const actors = []; for (const p of people.values()) if (p.alive) actors.push(p); for (const b of BALLS) if (b.exists && b.box) actors.push(b); for (const g of nades) actors.push(g);
    for (const e of TRIGGERS) {
        if (!e.exists || !e.on || e.parent && !e.parent.exists) continue;
        if (e.id === DATA.ropehurt) { ropeHurt(e); continue; }
        for (const a of [...e.near]) if (!actors.includes(a) || !touches(a.box, e)) leave(e, a);
        for (const a of actors) {
            if (!(a.person ? e.flags & 65 : e.flags & 72) || !touches(a.box, e)) continue;
            if (!e.near.has(a)) { e.near.add(a); if (passes(e.k.filtername, a)) { e.inside.add(a); fire(e, "onstarttouch", a); } }
            touch(e, a); if (!e.exists) break;
        }
    }
}
// CS:GO adds the push to the player's own speed: running into the jump pad gives 250 + 650. In the air it is added once, on the ground friction eats it every tick.
function push(e, a, d, speed) {
    const v = arr(a.pawn.GetAbsVelocity()), before = a.pushed?.e === e && now - a.pushed.at < 2.5 * tickTime; a.pushed = { e, at: now }; let more = before ? 0 : speed;
    if (a.pawn.GetGroundEntity()) {
        const yaw = a.pawn.GetEyeAngles().yaw * RAD, held = k => (a.pawn.IsInputPressed(k) ? 1 : 0), f = held(CSInputs.FORWARD) - held(CSInputs.BACK), s = held(CSInputs.LEFT) - held(CSInputs.RIGHT), size = Math.hypot(f, s) || 1;
        const own = ((Math.cos(yaw) * f - Math.sin(yaw) * s) * d[0] + (Math.sin(yaw) * f + Math.cos(yaw) * s) * d[1]) / size * 250; more = own + speed / (1 - 5.2 * tickTime) - dot(v, d);
    }
    if (more) a.pawn.Teleport({ velocity: xyz(add(v, d.map(q => q * more))) });
}
// A cell game is won. The original draws the prizes of a round (vent to the armory, place on the map, gun: 0 to 2 of each), later winners only got the crown. Now they get a health shot.
const FINISH = ENTS.filter(e => e && e.c === "trigger_multiple" && /^cellvent\d+b?$/.test(e.name));
function wonCell(zone, p) {       // zone: the finish or the crown. Cells 2 and 6: the crown sticks out, who touched it first counted as finished and lost the prize. Cell 6: a wide finish without a crown in most of it
    if (p.won) return; const e = FINISH.includes(zone) ? zone : FINISH.find(q => meets(boxOf(q), boxOf(zone))); if (!e) return; p.won = true; const gun = named(e.name + "_gun_relay")[0]?.on, from = [...p.at], pawn = p.pawn;
    if (e !== zone && e.exists && e.on) touch(e, p);
    later(.7, () => { if (gun || p.pawn !== pawn || !p.alive || Math.hypot(...sub(p.at, from)) > 300) return; pawn.GiveNamedItem("weapon_healthshot"); notice(p, "You won: a health shot"); }, "prize");
}
function touch(e, a) {
    if (e.c === "trigger_hurt") { if (!a.person || !passes(e.k.filtername, a)) return; const next = e.hits.get(a) ?? 0; if (now < next) return; if (e.damage && COLORS.damage !== 999 && COLOR_HURTS.has(e)) return colorHurt(a); e.hits.set(a, now + .5); hurt(a, e.damage / 2 > 5000 ? 5000 : e.damage / 2); return; }
    if (e.c === "trigger_teleport") {
        if (!passes(e.k.filtername, a)) return; const to = named(e.target)[0]; if (!to) return;
        if (a.person) { if (a.pawn.IsAlive()) movePlayer(a, to.o, to.a); } else if (a.move) a.move(to.o); return;
    }
    if (e.c === "trigger_push") { if (!passes(e.k.filtername, a) || !a.person) return; const w = matrix(e.k.pushdir.split(" ").map(Number)), d = [w[0], w[3], w[6]]; push(e, a, d, num(e.k.speed)); return; }
    if (e.c === "trigger_gravity") { if (passes(e.k.filtername, a)) a.pull = num(e.k.gravity, 1); return; }
    if (now < e.next || !passes(e.k.filtername, a)) return;
    if (a.person && (e.name === "crown_trigger" || FINISH.includes(e))) wonCell(e, a);
    fire(e, "ontrigger", a); if (e.c === "trigger_once") { e.exists = false; return; } const rest = num(e.k.wait) || .2; e.next = rest < 0 ? Infinity : now + rest;
}
const rope = { last: undefined, touching: new Set() };
function ropeAngle(entity) { const m = matrix(Object.values(entity.GetAbsAngles())); return Math.atan2(m[2], m[8]) / RAD; }
function ropeHurt(e) {           // checks the whole way since the last tick: a fast rope moves 8 degrees per tick
    const spinning = engine("e" + DATA.rope); if (!spinning) return; const to = ropeAngle(spinning), from = rope.last ?? to, turn = ((to - from + 540) % 360 + 360) % 360 - 180; rope.last = to; if (!turn) return;
    const root = ENTS[DATA.rope], b = e.d.b[0], steps = Math.max(1, Math.ceil(Math.abs(turn) / 2)), low = [(b[0] + b[3]) / 2 - root.o[0], (b[2] + b[5]) / 2 - root.o[2]], wide = (b[3] - b[0]) / 2, high = (b[5] - b[2]) / 2;
    for (const p of people.values()) {
        if (!p.alive) continue; let hit = false;
        for (let i = 1; i <= steps && !hit; i++) {
            const a = (from + turn * i / steps) * RAD, s = Math.sin(a), c = Math.cos(a), x = root.o[0] + low[0] * c + low[1] * s, z = root.o[2] - low[0] * s + low[1] * c, w = wide * Math.abs(c) + high * Math.abs(s), h = wide * Math.abs(s) + high * Math.abs(c);
            hit = meets(p.box, [x - w, b[1], z - h, x + w, b[4], z + h]);
        }
        if (hit && !rope.touching.has(p.slot)) hurt(p, e.damage / 2); if (hit) rope.touching.add(p.slot); else rope.touching.delete(p.slot);
    }
}
// A round body for the lasers. The box of a player has corners 22 units away, that felt unfair. 14: the gaps of 24 and 27 units between the lines stay closed
const BODY = { r: 14, low: 4, high: 4 };
function inBody(s, t, p) {
    let a = 0, b = 1; const dz = t[2] - s[2], lo = p.box[2] + BODY.low, hi = p.box[5] - BODY.high; if (Math.abs(dz) < 1e-6) { if (s[2] < lo || s[2] > hi) return false; } else { const q = [(lo - s[2]) / dz, (hi - s[2]) / dz].sort((x, y) => x - y); a = Math.max(a, q[0]); b = Math.min(b, q[1]); if (a > b) return false; }
    const at = k => [s[0] + (t[0] - s[0]) * k, s[1] + (t[1] - s[1]) * k]; return offLine(p.at, at(a), at(b)) <= BODY.r;
}
function runBeams() {            // the red lasers of the cells: touching one brings the player back
    for (const p of people.values()) if (p.alive) for (const e of BEAMS) {
        if (!e.on || !e.exists || !e.d.s) continue; const s = e.d.s, t = e.d.e; if (Math.min(s[0], t[0]) > p.box[3] || Math.max(s[0], t[0]) < p.box[0] || Math.min(s[1], t[1]) > p.box[4] || Math.max(s[1], t[1]) < p.box[1]) continue;
        if (inBody(s, t, p)) { fire(e, "ontouchedbyentity", p); break; }
    }
}
function crosses(s, t, b, grow = 0) {        // part of the line at which it enters the box, or undefined
    let a = 0, z = 1;
    for (let i = 0; i < 3; i++) { const d = t[i] - s[i], lo = b[i] - grow, hi = b[i + 3] + grow; if (Math.abs(d) < 1e-9) { if (s[i] < lo || s[i] > hi) return; continue; } let p = (lo - s[i]) / d, q = (hi - s[i]) / d; if (p > q) [p, q] = [q, p]; a = Math.max(a, p); z = Math.min(z, q); if (a > z) return; }
    return a + 1e-9;
}

// ---------------------------------------------------------------- E, shots, knives and grenades
function look(p) { const e = p.cam ? [...p.cam.at] : arr(p.pawn.GetEyePosition()), a = p.pawn.GetEyeAngles(), m = matrix([a.pitch, a.yaw, 0]); return { e, d: [m[0], m[3], m[6]] }; }
function use(p) {
    const REACH = p.cam ? 330 : 100, { e, d } = look(p), to = add(e, d.map(v => v * REACH)); let best, first = 2;
    for (const room of [0, 1.5]) if (!best) for (const b of [...BUTTONS, ...VENT_DOORS]) {   // exactly on it first, so that neighbours of small buttons do not win
        if (!b.exists || b.c === "func_button" && !(b.flags & 1024) || b.open) continue; const box = boxOf(b); if (Math.abs(box[0] - e[0]) > 260 || Math.abs(box[1] - e[1]) > 260) continue;
        const f = crosses(e, to, box, room); if (f !== undefined && f < first) { first = f; best = b; }
    }
    if (!best) {                 // not exactly on a button: the nearest one that is almost in the middle of the screen
        let most = .96; for (const b of BUTTONS) { if (!b.exists || !(b.flags & 1024)) continue; const v = sub(middle(b), e), far = len(v); if (far > 80) continue; const c = dot(v, d) / far; if (c > most) { most = c; best = b; first = far / REACH; } }
    }
    if (!best) return; const wall = Instance.TraceLine({ start: xyz(e), end: xyz(add(e, d.map(v => v * REACH * first))), ignorePlayers: true }); if (wall.didHit && len(sub(arr(wall.end), e)) < first * REACH - 6) return;
    if (/^draw_start/.test(best.name) && canvas[best.name === "draw_start_left" ? 0 : 1].artist === p) return;     // holding E draws, no click for every line
    p.pressedAt = now; if (best.c !== "func_button") { if (best.locked && now > (p.heard ?? -1) + .5) { p.heard = now; noise("refuse", middle(best)); } return ventDoor(best, "open"); } pressBy(p, best);
}
const numberOf = entity => { const m = entity?.IsValid?.() && entity.GetEntityName().match(/^e(\d+)(?:_f\d+|_b1)?$/); return m ? ENTS[Number(m[1])] : undefined; };
function near(point, list, room = 3) { const box = [...point.map(v => v - room), ...point.map(v => v + room)]; return list.filter(e => e.exists && e.on && meets(box, boxOf(e))); }
function strike(entity, point, damage, p) {              // a bullet or a knife hits something of the map
    const hit = new Set(near(point, BREAKABLE)); const direct = numberOf(entity); if (direct) hit.add(direct);
    if (near(point, VENT_DOORS, 5).some(d => !d.open)) { const end = add(point, look(p).d.map(v => v * 16)); for (const b of BREAKABLE) if (b.exists && b.on && b.hp > 0 && crosses(point, end, boxOf(b), 1) !== undefined) hit.add(b); }     // the panel is right behind the thin vent door: the old game shot through it
    for (const b of near(point, BUTTONS)) hit.add(b);
    for (const e of hit) damageThing(e, damage, p);
}
function damageThing(e, damage, p) {
    if (e.c === "func_breakable") { if (e.flags & 1 || e.hp <= 0) return; e.hp -= damage; if (e.hp <= 0) smash(e, p); }
    else if (e.c === "func_button") { if (e.flags & 512) { if (p) pressBy(p, e); else press(e, p); } }
    else if (e.c.startsWith("prop_dynamic") && e.outs.has("ontakedamage") && e.on) { if (e.hurtAt === now) return; e.hurtAt = now; fire(e, "ontakedamage", p); }
    else if (e.c === "func_physbox") { if (e.hurtAt === now) return; e.hurtAt = now; fire(e, "ondamaged", p); }
}
let nades = [];
function runNades() {
    for (const g of [...nades]) {
        if (!g.e.IsValid()) { nades.splice(nades.indexOf(g), 1); if (g.boom) explode(g); continue; }
        g.at = arr(g.e.GetAbsOrigin()); g.box = [...g.at.map(v => v - 2), ...g.at.map(v => v + 2)];
    }
}
function explode(g) { for (const e of [...BREAKABLE, ...PROPS]) { if (!e.exists || !e.on) continue; const at = e.brush ? middle(e) : e.o, far = len(sub(at, g.at)); if (far < 350) damageThing(e, 99 * (1 - far / 350), g.by); } }

// ---------------------------------------------------------------- weapons, and things that players wear
const CAGES = ENTS.filter(e => e?.c === "func_breakable" && e.name.endsWith("_model_cage"));
const isItem = e => e.c === "weapon_c4";    // in the original a bomb with a model on it. Here: walk over it as T to wear it
const CLASS_NOW = { weapon_tagrenade: undefined };
function makeWeapon(e) {
    if (isItem(e)) { e.at3 = [...e.o]; e.fall = e.flags & 1 ? -1 : 0; return; }
    const kind = e.c in CLASS_NOW ? CLASS_NOW[e.c] : e.c; if (!kind) return;
    const maker = engine((e.flags & 1 ? "hang_" : "make_") + kind.slice(7)), gun = maker?.ForceSpawn(xyz(e.o), { pitch: e.a[0], yaw: e.a[1], roll: e.a[2] })?.[0]; if (!gun) return Console.Log(`undertale: could not make ${kind} (${e.name || e.id})`);
    e.weapon = gun; e.taken = false; gun.SetEntityName(`gun${e.id}`);
}
function weaponPlace(e) {
    if (isItem(e)) return e.owner ? { p: e.owner.at, m: matrix([0, e.owner.alive ? e.owner.pawn.GetEyeAngles().yaw : 0, 0]) } : { p: e.at3 ?? e.o, m: e.taken ? ONE : e.rest };
    const gun = e.weapon; if (!gun?.IsValid()) return { p: e.o, m: e.rest }; const owner = gun.GetOwner?.();
    if (owner?.IsValid()) { const o = owner.GetAbsOrigin(); return { p: arr(o), m: matrix([0, owner.GetEyeAngles().yaw, 0]) }; }
    const a = gun.GetAbsAngles(); return { p: arr(gun.GetAbsOrigin()), m: matrix([e.taken ? 0 : a.pitch, a.yaw, e.taken ? 0 : a.roll]) };
}
const holder = name => { const gun = named(name)[0]?.weapon; return gun?.IsValid() ? personOf(gun.GetOwner?.()) : undefined; };
const HINTS = { pacifist_c4: "PACIFIST: low gravity. Friends a few steps away from you are healed, you are not", genocide_c4: "GENOCIDE: you run faster. Knives turn around you: guards who come close get hurt and slow", neutral_c4: "NEUTRAL: you are a ghost now, almost invisible" };
function takeItem(p, e) { if (p.item) dropItem(p); e.owner = p; e.leftBy = undefined; p.item = e; e.taken = true; fire(e, "onplayerpickup", p); if (HINTS[e.name]) notice(p, HINTS[e.name] + (e.name === "neutral_c4" && named("genocide_counter")[0].value ? `. Genocide is still possible. ${alive()}` : ""), 8); }
function dropItem(p) { const e = p?.item; if (!e) return; p.item = undefined; e.owner = undefined; e.at3 = add(p.at, [0, 0, 2]); e.fall = 0; e.free = now + 2; e.leftBy = p; p.tint = undefined; tintPlayer(p); p.speed = 1; }
const playerName = p => p.pawn?.GetPlayerController?.()?.GetPlayerName?.() ?? "Somebody";
const CHEESE = named("cheese_brush")[0];      // the solid cheese on the table hides the grenade: it comes to the player who touches the cheese
const BOMBS = ["genocide_c4", "pacifist_c4", "neutral_c4"].map(n => named(n)[0]).filter(Boolean);      // the bomb itself: visible while nobody wears it
function showBombs() {
    for (const e of BOMBS) { const on = !!(e.exists && !e.owner && e.at3), n = "bomb_" + e.name; visible(n, on); if (!on) { e.bombAt = undefined; continue; } const key = e.at3.map(v => v.toFixed(1)).join(); if (key !== e.bombAt) { e.bombAt = key; engine(n)?.Teleport({ position: xyz(e.at3) }); } }
}
function runItems() {
    for (const e of WEAPONS) {
        if (!e.exists) continue; if (!isItem(e)) { if (e.name === "cheese_weapon" && !e.taken && e.weapon?.IsValid() && now >= (e.free ?? 0)) { const b = boxOf(CHEESE), room = [b[0] - 26, b[1] - 26, b[2] - 40, b[3] + 26, b[4] + 26, b[5] + 40]; for (const p of people.values()) if (p.alive && meets(p.box, room)) { e.free = now + 1; e.weapon.Teleport({ position: xyz(add(p.at, [0, 0, 8])) }); break; } } if (e.weapon && !e.weapon.IsValid()) { e.exists = false; for (const c of ENTS) if (c?.parent === e || c?.parent?.parent === e) { c.exists = false; show(c); } } continue; }
        if (e.owner) continue; if (!e.at3) continue;
        if (CAGES.some(c => c.exists && meets(boxOf(c), [...e.at3.map((v, i) => v - (i === 2 ? 16 : 0)), ...e.at3]))) { e.fall = 0; continue; }     // an invisible cage under it: nobody can have it yet
        if (e.fall >= 0) { e.fall = Math.min(1000, e.fall + 800 * tickTime); const end = add(e.at3, [0, 0, -e.fall * tickTime - 1]), hit = Instance.TraceLine({ start: xyz(add(e.at3, [0, 0, 1])), end: xyz(end), ignorePlayers: true }); if (hit.didHit) { e.at3 = add(arr(hit.end), [0, 0, 1]); e.fall = 0; } else e.at3 = add(end, [0, 0, 1]); }
        const box = [...e.at3.map(v => v - 6), ...e.at3.map(v => v + 6)]; if (e.leftBy && !(e.leftBy.alive && meets(e.leftBy.box, box))) e.leftBy = undefined;      // one item at a time: a new one is swapped with the old one, which comes back only after a step away
        if (now >= (e.free ?? 0)) for (const p of people.values()) if (p.alive && p.team === 2 && p !== e.leftBy && meets(p.box, box)) { takeItem(p, e); break; }
    }
    showBombs();
}

// Spleef: who plays sees no legs and holds no knife, so the floor is easy to see. Both come back on the way out.
// The dropper (strafe jump): the same during the fall, the knife goes without a gun too.
const DROPPER = [-3776, 2336, -12300, -3264, 2848, 230];      // below the platform at 240
const SPLEEF = { game: named("spleef_weapon_trigger")[0], room: named("spleef_strip_trigger")[0].d.b[0], out: named("spleef_stop_tp")[0].d.b[0] };
function runSpleef() {
    for (const p of people.values()) {
        const drop = p.alive && meets(p.box, DROPPER), inside = drop || p.alive && SPLEEF.game.on && (meets(p.box, SPLEEF.room) || meets(p.box, SPLEEF.out)); if (inside !== !!p.noLegs) { p.noLegs = inside; tintPlayer(p); }
        const pawn = p.pawn; if (!p.alive || !pawn?.IsValid()) { p.knifeGone = false; continue; } const knife = pawn.FindWeaponBySlot(CSGearSlot.KNIFE);
        if (inside && knife && (drop || !K.games.some(g => g.id === "spleef" && g.mode !== g.modes[0].id) && (pawn.FindWeaponBySlot(CSGearSlot.RIFLE) || pawn.FindWeaponBySlot(CSGearSlot.PISTOL)))) { pawn.DestroyWeapon(knife); p.knifeGone = true; }
        else if (!inside && p.knifeGone) { p.knifeGone = false; if (!knife) pawn.GiveNamedItem("weapon_knife"); }
    }
}

// 9 Colors, two settings on the wall that the original did not have: damage of a wrong tile, and with how many living prisoners the game stops by itself. A new round sets both back to the original.
const COLORS = { on: false, damage: 999, stop: 0, start: 0, in: new Set(), out: new Set(), room: [-960, 1568, -200, -192, 3040, 236] };
const COLOR_HURTS = new Set(classes("trigger_hurt").filter(e => /^(hurt_|simonsays_laser_hurt)/.test(e.name) && meets(boxOf(e), COLORS.room)));
function colorText() {           // the choice of now is yellow
    for (const n of ["0", "25", "50", "ik"]) send("colors_on_dmg_" + n, n === (COLORS.damage === 999 ? "ik" : String(COLORS.damage)) ? "Enable" : "Disable");
    for (let n = 0; n <= 10; n++) send("colors_on_stop_" + n, n === COLORS.stop ? "Enable" : "Disable");
}
for (const [name, damage] of [["0", 0], ["25", 25], ["50", 50], ["ik", 999]]) output("colors_damage_" + name, "onin", () => { COLORS.damage = damage; colorText(); });
for (const [name, step] of [["less", -1], ["more", 1]]) output("colors_stop_" + name, "onin", () => { COLORS.stop = Math.min(10, Math.max(0, COLORS.stop + step)); colorText(); });
output("ninecolorson", "onin", () => { COLORS.on = true; COLORS.start = 0; COLORS.in.clear(); COLORS.out.clear(); }); output("ninecolorsoff", "onin", () => { COLORS.on = false; });
function colorHurt(p) { if (!COLORS.damage || now < (p.colorHurt ?? -9) + 1) return; p.colorHurt = now; hurt(p, COLORS.damage); }      // one order hurts once
function runColors() {           // who was in the room during the game plays until death: leaving the room does not end the game for the others
    if (!COLORS.on) return; for (const p of COLORS.in) if (!p.alive || people.get(p.slot) !== p) { COLORS.in.delete(p); COLORS.out.add(p); }
    for (const p of people.values()) if (p.alive && p.team === 2 && !COLORS.out.has(p) && meets(p.box, COLORS.room)) COLORS.in.add(p);
    COLORS.start = Math.max(COLORS.start, COLORS.in.size); if (!COLORS.stop || COLORS.start <= COLORS.stop || COLORS.in.size > COLORS.stop) return;
    notice(undefined, `9 Colors: ${COLORS.in.size ? `only ${COLORS.in.size} left` : "nobody is left"}, the game stops`); fire(named("ninecolorsoff")[0], "onin");
}

// ---------------------------------------------------------------- the balls of volleyball
function parkBall(e) { e.box = undefined; const b = engine("e" + e.id); if (!b) return; b.FireInput({ input: "DisableMotion" }); b.Teleport({ position: { x: e.o[0], y: e.o[1], z: e.o[2] - 900 } }); }
function releaseBall(e) { const b = engine("e" + e.id); if (!b) return; b.Teleport({ position: xyz(e.o), velocity: { x: 0, y: 0, z: 0 } }); b.FireInput({ input: "EnableMotion" }); b.FireInput({ input: "Wake" }); e.box = [...e.o.map(v => v - 8), ...e.o.map(v => v + 8)]; }
function ball(e, input, param) { if (input === "color" || input === "enablemotion" || input === "disablemotion" || input === "wake") return; return false; }
function runBalls() { for (const e of BALLS) { if (!e.exists) continue; const spot = engine("e" + e.id)?.GetAbsOrigin(); if (!spot) continue; const o = arr(spot); e.box = [...o.map(v => v - 8), ...o.map(v => v + 8)]; e.move ??= to => { engine("e" + e.id)?.Teleport({ position: xyz(to), velocity: { x: 0, y: 0, z: 0 } }); e.box = [...to.map(v => v - 8), ...to.map(v => v + 8)]; }; } }

// ---------------------------------------------------------------- how players move: hopping, gravity, slow and fast
const JUMP = 301.99;
function movement(p) {
    const pawn = p.pawn, pull = p.pull ?? 1; p.pull = undefined; if (pawn.GetMoveType() !== CSMoveType.WALK) { p.hop = undefined; return; }
    const v = arr(pawn.GetAbsVelocity()), ground = !!pawn.GetGroundEntity(), h = p.hop;
    if (!ground) { p.hop = { v, ticks: 0, at: h?.at ?? 0 }; if (pull !== 1) pawn.Teleport({ velocity: { x: v[0], y: v[1], z: v[2] + 800 * (1 - pull) * tickTime } }); return; }
    if (h && now >= h.at + .05) { // auto bhop, like in the Arcade port: hold jump, the speed of the last moment in the air is kept
        if (++h.ticks > 4) p.hop = undefined;
        else if (pawn.IsInputPressed(CSInputs.JUMP) && pull < 5) { const keep = Math.hypot(h.v[0], h.v[1]) > Math.hypot(v[0], v[1]) ? h.v : v; h.at = now; pawn.Teleport({ velocity: { x: keep[0], y: keep[1], z: JUMP } }); jumped(p); return; }
    }
    if (p.speed !== 1) { const flat = Math.hypot(v[0], v[1]), most = 250 * p.speed; if (p.speed < 1 ? flat > most : flat > 200 && flat < most - 1) { const s = p.speed < 1 ? most / flat : Math.min(most / flat, 1.12); pawn.Teleport({ velocity: { x: v[0] * s, y: v[1] * s, z: v[2] } }); } }
}
function jumped(p) {             // the pistols of the credit room: 50 long jumps, 25 damage gives a new one
    if (holder(SPECIAL.bhop) !== p || p.meter <= 0 || now < (p.jumpAt ?? 0)) return; p.jumpAt = now + .1; p.meter--; const v = arr(p.pawn.GetAbsVelocity()), flat = Math.hypot(v[0], v[1]); if (flat > 1) p.pawn.Teleport({ velocity: { x: v[0] * 550 / flat, y: v[1] * 550 / flat, z: Math.max(v[2], 0) } });
    if (p.hop) p.hop.v = [v[0] * 550 / (flat || 1), v[1] * 550 / (flat || 1), v[2]]; if (p.meter % 10 === 0) notice(p, `${p.meter} long jumps left`, 2);
}

// ---------------------------------------------------------------- rounds
function resetEntity(e, made = false) {
    const k = e.k; e.exists = made || !e.d.made; e.on = k.startdisabled !== "1" && !(e.c === "func_wall_toggle" && e.flags & 1); e.frame = 0; e.alpha = k.renderamt === undefined ? 255 : num(k.renderamt, 255); e.body = 0; e.busy = 0; e.locked = !!(e.flags & 2048) && /button|door/.test(e.c); e.ready = 0;
    e.near = new Set(); e.inside = new Set(); e.hits = new Map(); e.next = 0; e.damage = num(k.damage); e.target = (k.target ?? "").toLowerCase(); e.moved = -1; e.angle = 0; e.moveKey = undefined; e.playing = false; e.hurtAt = -1; e.alt = false; for (const list of e.outs.values()) for (const o of list) o.left = o.times;
    if (e.c === "math_counter") { e.min = num(k.min); e.max = num(k.max); e.value = num(k.startvalue); if (e.min || e.max) e.value = Math.min(e.max, Math.max(e.min, e.value)); e.hitMin = e.hitMax = false; }
    if (e.c === "logic_timer") { e.every = num(k.refiretime, 1); e.next = now + wait(e); } if (e.c === "logic_branch") e.value = num(k.initialvalue) !== 0; if (e.c === "logic_compare") { e.value = num(k.initialvalue); e.against = num(k.comparevalue); }
    if (e.c === "logic_case") { e.bag = []; } if (e.c === "func_breakable") e.hp = num(k.health, 1) || Infinity; if (e.c === "func_rotating") e.spin = e.flags & 1 ? num(k.maxspeed, 100) : 0; if (e.c === "func_door") e.open = num(k.spawnpos) === 1; else e.open = false;
    if (TRAINS.includes(e)) { e.node = named(e.target)[0]; e.at = e.node ? [...e.node.o] : [...e.o]; e.speed = num(k.speed); e.dir = 1; e.fresh = true; e.face = undefined; }
    if (e.c.startsWith("weapon_")) { e.weapon = undefined; e.owner = undefined; e.leftBy = undefined; e.taken = false; e.at3 = undefined; e.free = 0; } if (e.c === "point_spotlight") e.on = !!(e.flags & 1); if (e.c === "env_beam") e.on = !!(e.flags & 1);
}
function refresh() { sent.clear(); for (const e of ENTS) if (e) show(e); }
function reset() {
    now = Instance.GetGameTime(); wake(); events = []; handles = new Map(); sent = new Map(); nades = []; rope.last = undefined; rope.touching.clear(); platform.passed = false; digits.value = 0;
    for (const [name, value] of Object.entries(SETTINGS)) safely(name, () => Console.SetConvar(name, value));
    safely("paint reset", resetPaint); safely("cameras", freeAll);
    for (const e of sliding) slideTo(e, 0); sliding.clear();
    for (const e of ENTS) if (e) resetEntity(e);
    for (const p of people.values()) { p.item = undefined; p.speed = 1; p.meter = 50; p.charge = 0; p.noFall = p.won = false; }
    safely("first look", refresh); for (const b of BALLS) safely("ball", () => parkBall(b));
    later(.2, () => { for (const e of WEAPONS) if (e.exists) safely("weapons of the map", () => makeWeapon(e)); }, "weapons");
    later(1, refresh, "pictures"); later(3, refresh, "pictures"); // the engine draws some changes of the first moment not at all
    COLORS.on = false; COLORS.damage = 999; COLORS.stop = 0; later(.5, colorText, "9 Colors"); later(.5, rules, "rules");
    const closed = () => CELL_DOORS.some(e => e.exists);     // nobody opened the cells: they open one minute after the freeze time
    later(SETTINGS.mp_freezetime + 50, () => { if (closed()) notice(undefined, "The cells open by themselves in 10 seconds"); }, "cells");
    later(SETTINGS.mp_freezetime + 60, () => { if (!closed()) return; notice(undefined, "One minute is over: the cells are open"); post(now, "celldoor", "break", ""); for (const e of named("celldoors")) e.locked = true; }, "cells");
    for (const e of classes("logic_auto")) fire(e, "onmultinewround");
    emit("reset");
}
let solo = false;
function rules() {               // alone in the server: no end of the round and a new life after death, so everything can be tested
    const teams = new Set([...people.values()].map(p => p.team).filter(t => t === 2 || t === 3)); solo = teams.size < 2;
    for (const [name, on] of [["mp_ignore_round_win_conditions", solo], ["mp_respawn_on_death_t", solo], ["mp_respawn_on_death_ct", solo]]) safely(name, () => Console.SetConvar(name, on));
}

// ---------------------------------------------------------------- the loop
function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
let lastTick = 0;
function think() {
    now = Instance.GetGameTime(); Instance.SetNextThink(now); tickTime = Math.min(.05, Math.max(0, now - lastTick)); lastTick = now; if (!tickTime) return; quietBreak = false;
    safely("players", readPlayers); safely("grenades", runNades); safely("balls", runBalls);
    for (const e of TIMERS) if (e.on && e.exists && now >= e.next) { e.next = now + wait(e); fire(e, "ontimer"); }
    safely("events", runEvents);
    for (const p of people.values()) if (p.alive && p.pawn.WasInputJustPressed(CSInputs.USE)) safely("use", () => { if (!p.kit?.tour && emit("use", p) !== true) use(p); });
    for (const p of people.values()) if (p.alive && p.pawn.WasInputJustPressed(CSInputs.LOOK_AT_WEAPON)) safely("inspect", () => inspect(p));
    safely("moving things", moveThings); safely("platform", watchPlatform); safely("pistons", watchPistons); safely("items", runItems); safely("buttons", runButtons); safely("spleef", runSpleef); safely("9 Colors", runColors);
    safely("triggers", runTriggers); safely("lasers", runBeams); safely("events", runEvents); safely("paint", paint); emit("tick");
    for (const p of people.values()) if (p.alive && p.pawn.IsValid() && p.pawn.IsAlive()) safely("movement", () => movement(p));
}
Instance.SetThink(think);
Instance.OnActivate(() => safely("start", reset));
Instance.OnRoundStart(() => safely("round start", reset));
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => {   // everybody starts with a knife only, like in the original
    if (!player.IsValid()) return; const p = personOf(player); p && (p.cam = undefined); freePawn(player); if (p) { p.freeUntil = now + 1; p.speed = 1; p.noFall = p.won = false; p.noLegs = p.knifeGone = false; p.tint = undefined; p.hop = undefined; if (p.item) dropItem(p); }
    player.DestroyWeapons(); player.GiveNamedItem("weapon_knife"); player.SetColor({ r: 255, g: 255, b: 255, a: 255 }); rules(); if (p) emit("spawn", p);
})); });

// ---------------------------------------------------------------- game events
Instance.OnBulletImpact(({ weapon, position, hitEntity }) => safely("bullet", () => {
    const p = personOf(weapon.GetOwner()); if (!p) return; now = Instance.GetGameTime(); if (emit("bullet", p, arr(position), hitEntity, weapon) === true) return; strike(hitEntity, arr(position), weapon.GetData().GetDamage(), p);
    if (holder(SPECIAL.rocket) === p && weapon.GetData().GetType() === CSWeaponType.SHOTGUN && now >= (p.rocketAt ?? 0)) {   // rocket jump gun: pushes away from the hit point
        p.rocketAt = now + .5; const v = sub(arr(p.pawn.GetAbsOrigin()), arr(position)), far = len(v) || 1; p.pawn.Teleport({ velocity: xyz(add(arr(p.pawn.GetAbsVelocity()), v.map(q => q * 600 / far))) });
    }
}));
Instance.OnKnifeAttack(({ weapon }) => safely("knife", () => {
    const p = personOf(weapon.GetOwner()); if (!p?.pawn?.IsValid()) return; now = Instance.GetGameTime(); const { e, d } = look(p), end = add(e, d.map(v => v * 64)); emit("knife", p, end);
    const hit = Instance.TraceLine({ start: xyz(e), end: xyz(end), ignoreEntity: p.pawn }); if (hit.didHit) strike(hit.hitEntity, arr(hit.end), 34, p);
}));
Instance.OnGrenadeThrow(({ weapon, projectile }) => safely("grenade", () => {
    const g = { e: projectile, name: "", boom: projectile.GetGrenadeType?.() === CSGrenadeType.HE, by: personOf(projectile.GetThrower?.() ?? weapon?.GetOwner?.()) }; g.at = arr(projectile.GetAbsOrigin()); g.box = [...g.at, ...g.at]; g.move = to => { projectile.Teleport({ position: xyz(to) }); g.at = to; g.box = [...to, ...to]; }; nades.push(g); if (g.by) emit("grenade", g.by, g);
}));
Instance.OnWeaponPickup(({ weapon }) => safely("pickup", () => {
    const m = weapon.GetEntityName().match(/^gun(\d+)$/), e = m && ENTS[Number(m[1])]; if (!e) return; now = Instance.GetGameTime(); wake(); const p = personOf(weapon.GetOwner()); e.taken = true; if (p) fire(e, "onplayerpickup", p); if (p && e.name === SPECIAL.bhop) p.meter = 50; if (p) emit("pickup", p, e);
}));
const CELLS = [-3552, 32, -32, -624, 612, 520];     // all cells with their games. The original had a zone per cell that is entered, but players already stand in it when they spawn
const inCells = pawn => { const o = arr(pawn.GetAbsOrigin()); return o.every((v, i) => v >= CELLS[i] && v <= CELLS[i + 3]); };
Instance.OnModifyPlayerDamage(({ player, damage, damageTypes, attacker, weapon, hitGroup }) => { const p = personOf(player), fall = !!(damageTypes & CSDamageTypes.FALL); if (fall && (p?.noFall || inCells(player))) return { abort: true }; if (p) return emit("hurt", p, { by: personOf(attacker), damage, fall, weapon, hitGroup }); });     // an extra may answer { abort: true } or { damage: 5 }
Instance.OnPlayerLand?.(({ player }) => { const p = personOf(player); if (p) { now = Instance.GetGameTime(); emit("land", p); } });
Instance.OnGunFire?.(({ weapon }) => { const p = personOf(weapon.GetOwner()); if (p) { now = Instance.GetGameTime(); emit("shot", p, weapon); } });
Instance.OnPlayerPing?.(({ player, position }) => { const p = people.get(player.GetPlayerSlot()); if (p) { now = Instance.GetGameTime(); emit("ping", p, arr(position)); } });
Instance.OnPlayerDamage(({ player, damage, attacker, weapon }) => safely("damage", () => {
    const by = personOf(attacker), hit = personOf(player); if (hit) emit("damage", hit, by, damage, weapon); if (!by || by === hit) return;
    if (holder(SPECIAL.vampire) === by && weapon?.GetClassName?.() === "weapon_deagle") hurt(by, -Math.min(25, Math.floor(damage / 6)) || 0);
    if (holder(SPECIAL.bhop) === by) { by.charge += damage; const more = Math.min(10, Math.floor(by.charge / 25)); by.charge %= 25; by.meter = Math.min(50, by.meter + more); }
}));
Instance.OnPlayerKill(({ player, attacker }) => safely("death", () => { const p = personOf(player); if (p) { p.alive = false; dropItem(p); emit("death", p, personOf(attacker)); } }));
Instance.OnPlayerJump(({ player }) => safely("jump", () => { const p = personOf(player); if (p) { now = Instance.GetGameTime(); jumped(p); emit("jump", p); } }));

// ---------------------------------------------------------------- secrets, chat and tests
const within = (p, b) => p.at.every((v, i) => v >= b[i] && v <= b[i + 3]);
function inspect(p) {
    if (within(p, [4572, 3128, -352, 4608, 3164, -288])) post(now, "dodge_secret_relay", "trigger", "", p); else if (within(p, [19, 2147, -1, 65, 2205, 161])) post(now, "model_dog_counter", "add", "1", p); else if (within(p, [-1820, 1136, 111, -1724, 1169, 127])) post(now, "cheese_relay", "enable", "", p);
}
const MAP_THINGS = ENTS.filter(e => e && (SHOWN.has(e.c) || DOORS.includes(e) || BALLS.includes(e) || e.c === "ambient_generic"));
function check() {               // does every piece that the script moves or hides exist in the map?
    const missing = MAP_THINGS.filter(e => !engine(e.frames > 1 ? `e${e.id}_f0` : "e" + e.id) && !(DATA.absent ?? []).includes(e.id)), guns = [...new Set(WEAPONS.filter(e => !isItem(e) && !(e.c in CLASS_NOW)).map(e => (e.flags & 1 ? "hang_" : "make_") + e.c.slice(7)))].filter(n => !engine(n));
    say(`CHECK: ${MAP_THINGS.length} pieces, ${missing.length} missing, ${guns.length} guns missing, ${reported.size} script problems, ${strange.size} things not ported`);
    if (missing.length) Console.Log(`undertale: missing pieces: ${missing.slice(0, 60).map(e => `e${e.id} ${e.c} ${e.name}`).join(", ")}`); if (guns.length) Console.Log(`undertale: missing guns: ${guns.join()}`);
    for (const s of reported) Console.Log(`undertale: had a problem in: ${s}`); for (const s of strange) Console.Log(`undertale: not ported: ${s}`);
}
Instance.OnPlayerChat(({ player, text: line }) => safely("chat", () => {
    const pawn = player?.GetPlayerPawn(), p = personOf(pawn); if (!p) return; now = Instance.GetGameTime(); wake(); const lower = line.trim().toLowerCase(); if (pawn.IsAlive()) placePlayer(p, arr(pawn.GetAbsOrigin()));
    if (within(p, [-1856, 4288, 107, -1792, 4352, 175]) && lower.includes("notice me senpai thorgot")) post(now, "rocketjump_relay", "trigger", "", p);
    if (within(p, [-4028, 536, -1, -3964, 600, 64]) && lower.includes("the blood is the life")) post(now, "vampire_relay", "trigger", "", p);
    guess(p, line); if (lower === "!drop") return dropItem(p); if (emit("chat", p, line) === true) return;
    if (!DEBUG || !solo || !lower.startsWith("!")) return; const [word, a, b, ...rest] = lower.split(/\s+/);   // the rest only works alone
    if (word === "!check") return check();
    if (word === "!go") { const to = PLACES[a] ?? SECRETS[a]; if (!to) { say(`!go ${Object.keys(PLACES).join(" ")}`); return say(`secrets: !go ${Object.keys(SECRETS).join(" ")}`); } if (PLACES[a]) p.name = "default"; else say(to[4]); return pawn.IsAlive() && movePlayer(p, to.slice(0, 3), [0, to[3]]); }
    if (word === "!open") return post(now, "celldoor", "break", "", p);     // many games only work after the cells are open
    if (word === "!press") { const list = BUTTONS.filter(e => e.name && e.name === a); if (!list.length) return say(`no button ${a}`); return list.forEach(e => { if (!press(e, p)) say(`${a} is locked or waiting`); }); }
    if (word === "!fire" && a && b) return post(now, a, b, rest.join(" "), p);
    if (word === "!where") return say(`${p.at.map(v => v.toFixed(0)).join(" ")} name "${p.name}" team ${p.team}`);
}));
/*EXTRAS*/

Instance.OnScriptReload({ after: () => safely("reload", reset) });

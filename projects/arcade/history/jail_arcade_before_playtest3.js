// Jailbreak Arcade for CS2. Original map and scripts by Thorgot (jb_arcade_b6). Ported logic: jail base, Extreme Jumprope, Colors,
// surf / strafe jump / decathlon panels, dodge course, Tapper, disco, sounds, the hidden text game and the flying picture.
// Numbers come from the original .vmf and .nut files. Map side: point_script "jail_script", inputs through RunScriptInput.
import { Instance, Entities, Console, GameRules, CSGearSlot, CSDamageTypes, CSDamageFlags, CSInputs, CSMoveType } from "cs_script/point_script";

const TAG = "arcade";
const DEBUG = true; // writes every button press to the console. Turn off for the final map.
const debug = (text) => { if (DEBUG) Console.Log(`${TAG}: ${text}`); };
const reported = new Set();
function safely(what, action) {
    try { action(); } catch (error) {
        if (!reported.has(what)) Console.Log(`${TAG}: ${what} problem: ${error}`);
        reported.add(what);
    }
}
function alivePawns() {
    const pawns = [];
    for (const controller of Instance.GetAllPlayerControllers()) {
        const pawn = controller?.GetPlayerPawn();
        if (pawn?.IsValid() && pawn.IsAlive()) pawns.push(pawn);
    }
    return pawns;
}
const random = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const between = (a, b) => a + Math.random() * (b - a);
const slotOf = (pawn) => pawn.GetOriginalPlayerController().GetPlayerSlot();
const height = (pawn) => (pawn.IsDucked() ? 54 : 72);
// A player touches a box when any part of the body does (half width 16).
function touches(pawn, [lo, hi], pad = 16) {
    const p = pawn.GetAbsOrigin();
    return p.x > lo[0] - pad && p.x < hi[0] + pad && p.y > lo[1] - pad && p.y < hi[1] + pad && p.z < hi[2] && p.z + height(pawn) > lo[2];
}
function tell(name, input, value, delay = 0) {
    const order = { input }; if (value !== undefined) order.value = value; if (delay) order.delay = delay;
    for (const e of Entities.FindByName(name)) if (e?.IsValid()) e.FireInput(order);
}
const isPlayer = (pawn) => !!(pawn?.IsValid() && pawn.IsAlive?.());
// Runs something a little later. Everything still waiting is dropped when a round starts.
let waiting = [];
function later(seconds, action) { waiting.push({ at: Instance.GetGameTime() + seconds, action }); }
function updateWaiting(now) { const due = waiting.filter((w) => now >= w.at); waiting = waiting.filter((w) => now < w.at); for (const w of due) safely("later", w.action); }
function hurt(pawn, damage) {
    if (damage > 0) pawn.TakeDamage({ damage, damageTypes: CSDamageTypes.GENERIC, damageFlags: CSDamageFlags.IGNORE_ARMOR });
}

function onInput(name, action) { Instance.OnScriptInput(name, (event) => { debug("map sent " + name); action(event); }); }

// ---------------------------------------------------------------- server settings (from the original jb_arcade_b6.cfg)
// A server's own config or Jailbreak plugin can still override these. The original also had bot_quota 0: left out, bots are useful for testing.
const RULES = {
    sv_airaccelerate: 300, mp_startmoney: 10000, mp_roundtime: 10, mp_roundtime_defuse: 10, mp_roundtime_hostage: 10,
    mp_freezetime: 3, mp_timelimit: 60, mp_weapons_allow_map_placed: 1, mp_solid_teammates: 0, mp_autoteambalance: 0, mp_limitteams: 0,
    sv_disable_immunity_alpha: 1,
};
function applyRules() { for (const [name, value] of Object.entries(RULES)) safely("setting " + name, () => Console.SetConvar(name, value)); }
function reportRules() { debug("settings " + Object.keys(RULES).map((name) => `${name}=${Console.GetConvarString(name)}`).join(" ")); }
applyRules();
// The game mode's own config can run after this script, so the settings are repeated shortly after the start.
// Clock and money of a round that already started do not follow the settings: those are corrected once by hand.
const settings = { repeat: [], clock: false, seen: new Map(), paid: new Set() };
function updateSettings(now) {
    if (settings.repeat.length && now >= settings.repeat[0]) { settings.repeat.shift(); applyRules(); }
    if (settings.clock && !GameRules.IsWarmupPeriod() && !GameRules.IsFreezePeriod()) {
        settings.clock = false; const want = RULES.mp_roundtime * 60;
        if (Math.abs(GameRules.GetRoundRemainingTime() - want) > 15) GameRules.SetRoundRemainingTime(want);
    }
    for (const controller of Instance.GetAllPlayerControllers()) {
        const pawn = controller?.GetPlayerPawn(), slot = controller?.GetPlayerSlot();
        if (settings.paid.has(slot) || !isPlayer(pawn)) continue;
        if (!settings.seen.has(slot)) settings.seen.set(slot, now);
        if (now < settings.seen.get(slot) + 1) continue;
        settings.paid.add(slot); const missing = RULES.mp_startmoney - controller.GetMoneySpendableNow();
        if (missing > 0) controller.AddMoneySpendableNow(missing);
    }
}

// ---------------------------------------------------------------- picture signs
// CS2 has no working env_texturetoggle. Every picture is its own thin func_brush, named SIGN__fNUMBER; only one is on.
// This list is written by work/arcade/helpers/signs.py. first = the picture that is on when the round starts (-1 = none).
const SIGNS = /*SIGNS*/{
    bee_damage_sign: { frames: 9, first: 0 },
    bee_math: { frames: 2, first: 0 },
    bee_pausetimer: { frames: 2, first: 0 },
    bee_randomword_easy: { frames: 2, first: 0 },
    bee_randomword_hard: { frames: 2, first: 0 },
    bee_randomword_medium: { frames: 2, first: 0 },
    bee_spell: { frames: 2, first: 0 },
    bee_starttimer: { frames: 3, first: 0 },
    blob_reset: { frames: 2, first: 0 },
    blob_start: { frames: 3, first: 0 },
    blob_winners_sign: { frames: 33, first: 0 },
    cells: { frames: 3, first: 0 },
    climb_heal_button_off: { frames: 2, first: 0 },
    climb_heal_button_on: { frames: 2, first: 0 },
    climb_strafe_button_off: { frames: 2, first: 0 },
    climb_strafe_button_on: { frames: 2, first: 0 },
    climb_tp_close: { frames: 2, first: 0 },
    climb_tp_open: { frames: 3, first: 0 },
    colors_auto_off: { frames: 2, first: 0 },
    colors_auto_on: { frames: 2, first: 0 },
    colors_commands_left: { frames: 26, first: 0 },
    colors_commands_middle: { frames: 26, first: 0 },
    colors_commands_right: { frames: 26, first: 0 },
    colors_damage_sign: { frames: 9, first: 0 },
    colors_easy: { frames: 2, first: 0 },
    colors_end: { frames: 2, first: 0 },
    colors_hard: { frames: 2, first: 0 },
    colors_medium: { frames: 2, first: 0 },
    colors_start: { frames: 3, first: 0 },
    cycle_start: { frames: 3, first: 0 },
    cycle_stop: { frames: 2, first: 0 },
    decathlon_damage_sign: { frames: 9, first: 0 },
    decathlon_start: { frames: 3, first: 0 },
    decathlon_stop: { frames: 2, first: 0 },
    decathlon_winners_sign: { frames: 33, first: 0 },
    disco_floor: { frames: 5, first: 0 },
    dodge_start: { frames: 3, first: 0 },
    dodge_stop: { frames: 2, first: 0 },
    jr_floor1: { frames: 5, first: -1 },
    jr_floor2: { frames: 5, first: -1 },
    jr_floor3: { frames: 5, first: -1 },
    jr_floor4: { frames: 5, first: -1 },
    jr_wall: { frames: 5, first: -1 },
    sj_damage_sign: { frames: 9, first: 0 },
    sj_difficulty_sign: { frames: 3, first: 0 },
    sj_start: { frames: 3, first: 0 },
    sj_stop: { frames: 2, first: 0 },
    sj_winners_sign: { frames: 33, first: 0 },
    strafe_easy: { frames: 2, first: 0 },
    strafe_hard: { frames: 2, first: 0 },
    strafe_medium: { frames: 2, first: 0 },
    surf_damage_sign: { frames: 9, first: 0 },
    surf_difficulty_sign: { frames: 3, first: 0 },
    surf_easybutton: { frames: 2, first: 0 },
    surf_hardbutton: { frames: 2, first: 0 },
    surf_mediumbutton: { frames: 2, first: 0 },
    surf_start: { frames: 3, first: 0 },
    surf_stop: { frames: 2, first: 0 },
    surf_tp_close: { frames: 2, first: 0 },
    surf_tp_open: { frames: 3, first: 0 },
    surf_winners_sign: { frames: 33, first: 0 },
    tapper_reset: { frames: 2, first: 0 },
    tapper_start: { frames: 3, first: 0 },
}/*END*/;
const shown = {};
function setSign(sign, picture) {
    if (!(sign in SIGNS) || shown[sign] === picture) return;
    if (shown[sign] >= 0) tell(`${sign}__f${shown[sign]}`, "Disable");
    shown[sign] = picture;
    if (picture >= 0) tell(`${sign}__f${picture}`, "Enable");
}
for (const [sign, { frames, first }] of Object.entries(SIGNS)) {
    shown[sign] = first;
    for (let i = 0; i < frames; i++) onInput(`sign_${sign}_${i}`, () => safely("sign", () => setSign(sign, i)));
    onInput(`sign_${sign}_next`, () => safely("sign", () => setSign(sign, (shown[sign] + 1) % frames)));
}

// Pictures at the start of a round, from the original "new round" outputs. Signs that are not here start with "first".
const START = {
    decathlon_start: 1, surf_start: 1, sj_start: 1, dodge_stop: 1, cycle_stop: 1, tapper_reset: 1, blob_reset: 1, colors_end: 1, strafe_easy: 1, surf_easybutton: 1,
    colors_auto_on: 1, climb_strafe_button_off: 1, climb_heal_button_on: 1, surf_tp_close: 1, climb_tp_close: 1, surf_tp_open: 2, climb_tp_open: 2,
    surf_winners_sign: 4, sj_winners_sign: 4, decathlon_winners_sign: 4, blob_winners_sign: 4,
};
// Shop pictures of the Tapper game, set by the script only: 4 booths, 5 upgrades (level * 2 + 1 when it can be bought) and 3 button upgrades (no, yes, bought).
for (let booth = 0; booth < 4; booth++) {
    for (let i = 0; i < 5; i++) SIGNS[`tapper_up${booth}_${i}`] = { frames: 20, first: 0 };
    for (let i = 0; i < 3; i++) SIGNS[`tapper_extra${booth}_${i}`] = { frames: 3, first: 0 };
}
// A new round may or may not have put the brushes back, so every sign is written again even when nothing seems to change.
function resetSigns() {
    for (const [sign, { first }] of Object.entries(SIGNS)) safely("sign reset", () => {
        const want = START[sign] ?? first;
        for (const old of new Set([shown[sign], first])) if (old >= 0 && old !== want) tell(`${sign}__f${old}`, "Disable");
        shown[sign] = want; if (want >= 0) tell(`${sign}__f${want}`, "Enable");
    });
}

// ---------------------------------------------------------------- armory
const STATIONS = ["ssg08", "ak47", "m4a1_silencer", "m4a1", "aug", "p90", "tec9", "fiveseven", "cz75a", "deagle", "revolver", "elite", "p250", "mp5sd"];
const PISTOLS = new Set(["tec9", "fiveseven", "cz75a", "deagle", "revolver", "elite", "p250"]);
const pickedUp = new Map();
function once(pawn, what, seconds) {
    const key = `${slotOf(pawn)} ${what}`, now = Instance.GetGameTime();
    if (now < (pickedUp.get(key) ?? -1)) return false;
    pickedUp.set(key, now + seconds); return true;
}
STATIONS.forEach((weapon, i) => onInput(`armory_${i + 1}`, ({ activator: pawn }) => safely("armory", () => {
    if (!pawn?.IsValid() || !pawn.IsAlive() || !once(pawn, weapon, 5)) return;
    const old = pawn.FindWeaponBySlot(PISTOLS.has(weapon) ? CSGearSlot.PISTOL : CSGearSlot.RIFLE);
    if (old) pawn.DestroyWeapon(old);
    pawn.GiveNamedItem("weapon_" + weapon, true);
})));
onInput("armory_armor", ({ activator: pawn }) => safely("armor", () => {
    if (!pawn?.IsValid() || !pawn.IsAlive() || !once(pawn, "armor", 5)) return;
    pawn.SetArmor(100); pawn.SetHasHelmet(true);
    if (!pawn.FindWeapon("weapon_hegrenade")) pawn.GiveNamedItem("weapon_hegrenade", false);
}));

// ---------------------------------------------------------------- no fall damage (the original used damage filters on triggers)
const NO_FALL = [
    [[2096, -1824, -1020], [2688, 3744, -800]], [[2176, -1824, -800], [2688, -1312, -504]], [[2176, 3232, -800], [2688, 3744, -480]],
    [[1024, -2264, -176], [1032, -1556, 80]],
    [[1824, -160, -272], [2208, -96, -200]], [[1823, -96, -272], [1888, 160, -200]], [[1824, 160, -272], [2208, 224, -200]], [[2144, -96, -272], [2208, 160, -200]],
    [[-576, 512, -704], [960, 2048, 392]], [[-576, -2112, -704], [960, -576, 392]],
    [[-794, -48, -714], [-720, -16, -631]], [[-4384, -160, -2496], [-831, 96, -725]], [[-4490, -1588, -6656], [-4150, -160, -1958]],
    [[-2912, 576, -1728], [-768, 1088, -776]], [[-960, 256, -1216], [-768, 576, -776]], [[-880, 176, -703], [-848, 208, -631]],
    [[1168, 3472, -512], [1184, 3504, -432]], [[-1280, 2816, -1376], [1088, 4576, 96]], [[-1280, 4576, -1984], [2496, 5664, -512]], [[1136, 5664, -1984], [2496, 6624, -1056]],
    [[-1280, 5664, -2672], [1136, 6624, -1056]], [[-2496, 5664, -5504], [48, 6624, -4144]], [[-1984, 5152, -4480], [48, 5632, -3392]], [[-1984, 6656, -4480], [48, 7136, -3392]],
    [[1512, 4456, -496], [1816, 4504, -148]], [[-1280, 5664, -4080], [48, 6624, -2672]], [[-1984, 5664, -4080], [-1280, 6624, -3392]], [[-2496, 5152, -4080], [-1984, 7136, -3392]],
    [[1024, -1312, -16072], [1536, -800, -512]], [[1576, -1073, -511], [1624, -1025, -437]], [[1088, -6720, -16064], [1600, -6208, -48]], [[1568, -864, -492], [1888, -800, -124]],
    [[1088, -6720, 416], [1600, -6208, 15360]],
    [[2744, 4057, -512], [3000, 4311, 96]], [[2745, 3048, -512], [2999, 4312, 96]], [[2480, 2665, -144], [3000, 2919, 96]], [[2688, 4057, -360], [2744, 4311, 96]],
    [[1825, 4057, -296], [2688, 4311, 96]], [[1570, 2665, -512], [2096, 2919, 96]], [[2745, 2920, -32], [2999, 3048, 96]], [[2096, 2665, -32], [2480, 2919, 96]],
];
Instance.OnModifyPlayerDamage(({ player, damageTypes }) => {
    if ((damageTypes & CSDamageTypes.FALL) && player?.IsValid() && (boosted.has(slotOf(player)) || NO_FALL.some((box) => touches(player, box)))) return { abort: true };
});
// The air boost throws players across the hall: no fall damage until they have landed.
const BOOST = [[1152, 0, -152], [1216, 64, -96]];
const boosted = new Map(); // slot -> time from which standing on the ground ends the protection
function updateBoost(pawns, now) {
    for (const pawn of pawns) {
        const slot = slotOf(pawn);
        if (touches(pawn, BOOST)) boosted.set(slot, Infinity);
        else if (boosted.has(slot)) {
            if (boosted.get(slot) === Infinity && pawn.GetGroundEntity()) boosted.set(slot, now + 0.25);
            else if (now >= boosted.get(slot)) boosted.delete(slot);
        }
    }
}

// ---------------------------------------------------------------- players without guns become see-through in the games
const ghosts = new Map();
function setGhost(pawn, on) {
    const slot = slotOf(pawn);
    if (on === ghosts.has(slot)) return;
    if (on) ghosts.set(slot, pawn); else ghosts.delete(slot);
    const c = pawn.GetColor(); pawn.SetColor({ r: c.r, g: c.g, b: c.b, a: on ? 25 : 255 });
}
const armed = (pawn) => !!(pawn.FindWeaponBySlot(CSGearSlot.RIFLE) || pawn.FindWeaponBySlot(CSGearSlot.PISTOL));
function updateGhosts(pawns) {
    for (const [slot, pawn] of ghosts) if (!pawn.IsValid()) ghosts.delete(slot);
    for (const pawn of pawns) setGhost(pawn, (touches(pawn, ROPE_AREA) || (colors.on && inColors(pawn))) && !armed(pawn));
}

// ---------------------------------------------------------------- Extreme Jumprope
const ROPE_AREA = [[4424, -600, -159], [4584, -18, -33]];
const ROPE_SPEEDS = [0.1, 0.25, 0.39, 0.55, 0.72, 0.9]; // part of 600 degrees per second
const ROPE = { x: 4504, z: -84, radius: 73.5, halfWide: 5, halfHigh: 1.5, y0: -585, y1: -33 };
const FLOORS = [[-600, -454], [-454, -309], [-309, -164], [-164, -18]].map(([a, b]) => [[4424, a, -159], [4584, b, -33]]);
const rope = { on: false, last: undefined, autoOff: false, colors: false, start: 0, firstRound: true, floor: [], safe: -1, drawn: false, hurtAt: 0, speed: 0, touching: new Set() };
const HIT = 60; // CS:GO "damage 120" is 60 per hit
const ROPE_COLORS = [[0, 200, 0], [0, 255, 255], [60, 110, 255], [255, 255, 0], [255, 140, 0], [255, 40, 40]]; // same colors as the buttons
function ropeText() {
    const [r, g, b] = rope.speed ? ROPE_COLORS[rope.speed - 1] : [255, 255, 255];
    tell("rope_text1", "SetMessage", rope.speed ? `ROPE: SPEED ${rope.speed} OF 6` : "ROPE: OFF"); tell("rope_text1", "SetTextColor", { r, g, b, a: 255 });
    tell("rope_text2", "SetMessage", rope.colors ? "COLORS: ON" : "COLORS: OFF");
}

// Angle of the rope around the y axis in degrees: 0 = lowest point. Built from the "up" direction, so it also survives flipped angles.
function ropeAngle(entity) {
    const a = entity.GetAbsAngles(), r = Math.PI / 180, sp = Math.sin(a.pitch * r), cp = Math.cos(a.pitch * r), sy = Math.sin(a.yaw * r), cy = Math.cos(a.yaw * r), sr = Math.sin(a.roll * r), cr = Math.cos(a.roll * r);
    return Math.atan2(cr * sp * cy + sr * sy, cr * cp) / r;
}
function ropeHits(pawn, angle) {
    const s = Math.sin(angle * Math.PI / 180), c = Math.cos(angle * Math.PI / 180), p = pawn.GetAbsOrigin();
    const x = ROPE.x - ROPE.radius * s, z = ROPE.z - ROPE.radius * c;
    const wide = ROPE.halfWide * Math.abs(c) + ROPE.halfHigh * Math.abs(s), high = ROPE.halfWide * Math.abs(s) + ROPE.halfHigh * Math.abs(c);
    return Math.abs(p.x - x) < 16 + wide && p.y > ROPE.y0 - 16 && p.y < ROPE.y1 + 16 && p.z < z + high && p.z + height(pawn) > z - high;
}
function clearRopeColors() { for (const s of ["jr_floor1", "jr_floor2", "jr_floor3", "jr_floor4", "jr_wall"]) setSign(s, -1); rope.drawn = false; }
function startRopeColors(now, first) {
    clearRopeColors();
    rope.start = now; rope.firstRound = first; rope.floor = [0, 1, 2, 3];
    for (let i = 3; i > 0; i--) { const j = random(0, i); [rope.floor[i], rope.floor[j]] = [rope.floor[j], rope.floor[i]]; }
    rope.safe = random(0, 3);
}
function stopRope() {
    rope.on = rope.colors = rope.autoOff = false; rope.last = undefined; rope.hurtAt = rope.speed = 0; rope.touching.clear();
    tell("rope", "StopAtStartPos"); clearRopeColors(); ropeText();
}
ROPE_SPEEDS.forEach((speed, i) => onInput(`jr_speed_${i + 1}`, () => safely("rope speed", () => { rope.on = true; rope.speed = i + 1; tell("rope", "SetSpeed", speed); ropeText(); })));
onInput("jr_stop", () => safely("rope stop", stopRope));
onInput("jr_colors", () => safely("rope colors", () => {
    rope.colors = !rope.colors; rope.hurtAt = 0;
    if (rope.colors) startRopeColors(Instance.GetGameTime(), true); else clearRopeColors();
    ropeText();
}));
function updateRope(pawns, now) {
    const players = pawns.filter((p) => touches(p, ROPE_AREA));
    // Two terrorists left arms the automatic stop; the last one alive ends the game.
    const terrorists = players.filter((p) => p.GetTeamNumber() === 2).length;
    if (terrorists >= 2) rope.autoOff = rope.on || rope.colors;
    else if (rope.autoOff) { stopRope(); return; }
    if (rope.on) {
        const entity = Entities.FindByName("rope")[0];
        if (entity?.IsValid()) {
            const angle = ropeAngle(entity), from = rope.last ?? angle;
            let turn = ((angle - from + 540) % 360 + 360) % 360 - 180; rope.last = angle;
            if (turn !== 0) {
                const steps = Math.max(1, Math.ceil(Math.abs(turn) / 2)); // check the whole way, a fast rope moves 8 degrees per tick
                for (const pawn of players) {
                    const slot = slotOf(pawn); let hit = false;
                    for (let i = 1; i <= steps && !hit; i++) hit = ropeHits(pawn, from + turn * i / steps);
                    if (hit && !rope.touching.has(slot) && once(pawn, "rope", 0.3)) hurt(pawn, HIT); // one hit each time the rope comes by
                    if (hit) rope.touching.add(slot); else rope.touching.delete(slot);
                }
            }
        }
    }
    if (rope.colors) {
        if (!rope.drawn && now >= rope.start + 1.05) {
            rope.drawn = true; rope.floor.forEach((color, i) => setSign(`jr_floor${i + 1}`, color)); setSign("jr_wall", rope.floor[rope.safe]);
        }
        if (now >= rope.start + 5 && rope.hurtAt !== rope.start) {
            rope.hurtAt = rope.start; const safe = rope.safe;
            for (const pawn of players) if (pawn.IsAlive() && FLOORS.some((box, i) => i !== safe && touches(pawn, box))) hurt(pawn, HIT);
        }
        if (now >= rope.start + (rope.firstRound ? 6 : 5)) startRopeColors(now, false);
    }
}

// ---------------------------------------------------------------- Colors
const AREA = { x0: 1232, x1: 1616, y0: 1440, y1: 1824, floor: -513, top: -192 };
const ROUND_TIME = [4.5, 4, 3.5], ROUND_END = 0.5, MIN_ROUND_TIME = 2, ROUNDS_PER_DIFFICULTY = 6;
const LINE_WIDTH = [64, 32, 16], RADIUS = [96, 48, 24], LEVEL = ["easy", "medium", "hard"];
const SIDE_COLORS = [[6, 7, 8], [2, 5, 8], [0, 1, 2], [0, 3, 6]]; // north, east, south, west
const PIC = { line: 1, circle: 2, ladders: 3, corners: 4, jump: 13, crouch: 14, walk: 24, run: 25, go: [12, 10, 11, 9], face: [8, 6, 7, 5], color: [21, 15, 22, 20, 23, 19, 18, 16, 17] };
const DAMAGE_PIC = { 0: 0, 5: 1, 10: 2, 15: 3, 20: 4, 25: 5, 50: 6, 75: 7, 100: 8 };
const COMMANDS = [
    ["corners", "side", "colors", "direction", "line", "circle", "jump", "crouch", "ladders", "walk", "run"],
    ["colors", "direction", "line", "circle", "jump", "crouch", "ladders"],
    ["direction", "line", "circle", "jump", "crouch", "ladders"],
];
const colors = {};
function resetColors() { Object.assign(colors, { on: false, level: 0, nextLevel: 0, auto: true, damage: 50, round: 0, next: 0, checkAt: 0, endAt: 0, order: null, frozen: new Map() }); }
resetColors();
function inColors(pawn, pad = 16) {
    const p = pawn.GetAbsOrigin();
    return p.x >= AREA.x0 - pad && p.x <= AREA.x1 + pad && p.y >= AREA.y0 - pad && p.y <= AREA.y1 + pad && p.z >= AREA.floor && p.z < AREA.top;
}
function onColors(pawn, list) {
    const p = pawn.GetAbsOrigin();
    return list.some((c) => {
        const x = AREA.x0 + (c % 3) * 128, y = AREA.y0 + Math.floor(c / 3) * 128;
        return p.x >= x - 16 && p.x <= x + 144 && p.y >= y - 16 && p.y <= y + 144;
    });
}
function facing(pawn, direction) {
    const yaw = pawn.GetEyeAngles().yaw * Math.PI / 180, x = Math.cos(yaw), y = Math.sin(yaw);
    return [y > 0.6 && Math.abs(x) < 0.85, x > 0.6 && Math.abs(y) < 0.85, y < -0.6 && Math.abs(x) < 0.85, x < -0.6 && Math.abs(y) < 0.85][direction];
}
const speed2d = (pawn) => { const v = pawn.GetAbsVelocity(); return Math.hypot(v.x, v.y); };
function panels(middle, left = 0, right = 0) { setSign("colors_commands_middle", middle); setSign("colors_commands_left", left); setSign("colors_commands_right", right); }
function pickColors(count) { const all = [0, 1, 2, 3, 4, 5, 6, 7, 8], out = []; while (count-- > 0) out.push(all.splice(random(0, all.length - 1), 1)[0]); return out; }

// Builds one order: { tests: every test must be true for a player, list: colors to stand on, off: entities to switch off again }.
function giveOrder(kind) {
    const level = colors.level, order = { kind, tests: [], list: null, off: [], jump: false };
    const show = (name, position) => { if (position) for (const e of Entities.FindByName(name)) e.Teleport({ position }); tell(name, "Enable"); order.off.push(name); };
    const stand = (list) => { order.list = list; order.tests.push((p) => onColors(p, list)); };
    // Medium adds "go to a side" and hard adds "go to a color" to these three.
    const together = (picture) => {
        if (level === 0) return panels(picture);
        if (level === 1) { const side = random(0, 3); stand(SIDE_COLORS[side]); return panels(0, PIC.go[side], picture); }
        const list = pickColors(1); stand(list); panels(0, PIC.color[list[0]], picture);
    };
    if (kind === "corners") { stand([0, 2, 6, 8]); panels(PIC.corners); }
    if (kind === "side") { const side = random(0, 3); stand(SIDE_COLORS[side]); panels(PIC.go[side]); }
    if (kind === "colors") { const list = pickColors(level === 0 ? 2 : 1); stand(list); if (level === 0) panels(0, PIC.color[list[0]], PIC.color[list[1]]); else panels(PIC.color[list[0]]); }
    if (kind === "direction") { const d = random(0, 3); order.tests.push((p) => facing(p, d)); together(PIC.face[d]); }
    if (kind === "jump") { order.jump = true; order.tests.push((p) => p.GetAbsOrigin().z >= AREA.floor + 5); together(PIC.jump); }
    if (kind === "crouch") { order.tests.push((p) => p.IsDucked()); together(PIC.crouch); }
    if (kind === "line") {
        const wide = LINE_WIDTH[level], flat = random(0, 1) === 0, x = flat ? AREA.x0 : between(AREA.x0, AREA.x1 - wide), y = flat ? between(AREA.y0, AREA.y1 - wide) : AREA.y0;
        order.tests.push((p) => { const o = p.GetAbsOrigin(); return o.x >= x - 16 && o.x <= x + (flat ? 384 : wide) + 16 && o.y >= y - 16 && o.y <= y + (flat ? wide : 384) + 16; });
        show(`colors_line_${LEVEL[level]}_${flat ? "horizontal" : "vertical"}`, { x, y, z: AREA.floor + 1.5 }); panels(PIC.line);
    }
    if (kind === "circle") {
        const r = RADIUS[level], x = between(AREA.x0 + r, AREA.x1 - r), y = between(AREA.y0 + r, AREA.y1 - r);
        order.tests.push((p) => { const o = p.GetAbsOrigin(); return Math.hypot(o.x - x, o.y - y) <= r; });
        show(`colors_circle_${LEVEL[level]}`, { x, y, z: AREA.floor + 1.5 }); panels(PIC.circle);
    }
    if (kind === "ladders") { order.tests.push((p) => p.GetAbsOrigin().z >= AREA.floor + 65); show(`colors_ladder_brush_${LEVEL[level]}`); show("colors_ladder"); panels(PIC.ladders); }
    // Original limits: walk = 0 to 130 units per second, run = 194 to 250. One unit of room for rounding.
    if (kind === "walk") { order.tests.push((p) => speed2d(p) <= 131); panels(PIC.walk); }
    if (kind === "run") { order.tests.push((p) => { const s = speed2d(p); return s >= 193 && s <= 251; }); panels(PIC.run); }
    colors.order = order;
}
function thaw() {
    for (const pawn of colors.frozen.values()) if (pawn.IsValid() && pawn.IsAlive()) pawn.SetMoveType(CSMoveType.WALK);
    colors.frozen.clear();
}
function endOrder() {
    for (const name of colors.order?.off ?? []) tell(name, "Disable");
    colors.order = null; colors.checkAt = colors.endAt = 0; thaw(); panels(0);
}
const colorsWait = () => { let t = ROUND_TIME[colors.level]; if (colors.level === 2) t = Math.max(MIN_ROUND_TIME, t - colors.round * 0.1); return t; };
function levelSigns(level) { LEVEL.forEach((n, i) => setSign("colors_" + n, i === level ? 1 : 0)); }
function setColorsLevel(level) { colors.nextLevel = level; levelSigns(level); if (!colors.on) colors.level = level; }
function endColors() {
    if (!colors.on) return;
    const ladders = colors.order?.kind === "ladders";
    colors.on = false; colors.round = 0; endOrder();
    if (ladders) for (const pawn of alivePawns()) if (inColors(pawn, 96)) pawn.Teleport({ position: { x: 1424, y: 1632, z: AREA.floor + 4 }, velocity: { x: 0, y: 0, z: 0 } });
}
onInput("colors_start", () => safely("colors start", () => { if (colors.on) return; colors.on = true; colors.next = Instance.GetGameTime() + colorsWait() + ROUND_END + 0.1; }));
onInput("colors_end", () => safely("colors end", endColors));
LEVEL.forEach((n, i) => onInput("colors_" + n, () => safely("colors level", () => setColorsLevel(i))));
for (const [name, auto] of [["on", true], ["off", false]]) onInput("colors_auto_" + name, () => { colors.auto = auto; });
for (const [name, step] of [["more", 25], ["less", -25]]) onInput("colors_damage_" + name, () => safely("colors damage", () => {
    colors.damage = Math.min(100, Math.max(0, colors.damage + step)); setSign("colors_damage_sign", DAMAGE_PIC[colors.damage]);
}));
function updateColors(pawns, now) {
    if (!colors.on) return;
    const order = colors.order;
    if (order?.jump) for (const pawn of pawns) {
        const slot = slotOf(pawn), o = pawn.GetAbsOrigin();
        // The original froze a jumping player in the air when the head reached this height.
        if (!colors.frozen.has(slot) && inColors(pawn) && o.z + height(pawn) > -400 && (!order.list || onColors(pawn, order.list))) {
            colors.frozen.set(slot, pawn); pawn.Teleport({ velocity: { x: 0, y: 0, z: 0 } }); pawn.SetMoveType(CSMoveType.NONE);
        }
    }
    if (order && colors.checkAt && now >= colors.checkAt) {
        colors.checkAt = 0;
        for (const pawn of pawns) if (inColors(pawn) && !order.tests.every((test) => test(pawn))) hurt(pawn, colors.damage);
    }
    if (order && now >= colors.endAt) endOrder();
    if (now < colors.next) return;
    if (colors.nextLevel !== colors.level) { colors.level = colors.nextLevel; colors.round = 0; }
    else if (colors.round >= ROUNDS_PER_DIFFICULTY && colors.auto && colors.level < 2) { colors.round = 0; colors.level++; setColorsLevel(colors.level); }
    else {
        const wait = colorsWait(), list = COMMANDS[colors.level]; giveOrder(list[random(0, list.length - 1)]);
        colors.checkAt = now + wait; colors.endAt = now + wait + ROUND_END; colors.next = now + wait + ROUND_END + 0.1; colors.round++; return;
    }
    colors.next = now + colorsWait() + ROUND_END + 0.1; // a new difficulty takes one empty turn, as in the original
}

// ---------------------------------------------------------------- damage and winner panels: surf, strafe jump, decathlon
const PODIUM = [[1792, 4480, -207], [1728, 4480, -279], [1664, 4480, -351], [1600, 4480, -423], [1536, 4480, -495]]; // 1st, 2nd, 3rd, other winners, losers
const SJ_PODIUM = [[1856, -832, -207], [1792, -832, -279], [1728, -832, -351], [1664, -832, -423], [1600, -832, -495]];
const PANELS = {
    surf: { hurts: ["surf_damage"], switches: true, podium: PODIUM, yaw: 270 },
    decathlon: { hurts: ["decathlon_damage"], switches: true, podium: PODIUM, yaw: 270 },
    sj: { hurts: ["sj_easy_damage", "sj_medium_damage", "sj_hard_damage", "sj_fail_damage"], switches: false, podium: SJ_PODIUM, yaw: 0 }, // the difficulty buttons switch these on and off
};
const point = ([x, y, z]) => ({ x, y, z }), STILL = { x: 0, y: 0, z: 0 };
function setPanelDamage(name, damage) {
    const panel = PANELS[name]; panel.damage = Math.min(20, Math.max(0, damage)); setSign(name + "_damage_sign", DAMAGE_PIC[panel.damage]);
    for (const brush of panel.hurts) {
        tell(brush, "SetDamage", panel.damage * 2); // a trigger_hurt takes half of its number per hit
        if (panel.switches) tell(brush, panel.damage ? "Enable" : "Disable");
    }
}
function setPanelWinners(name, count) { const panel = PANELS[name]; panel.most = Math.min(32, Math.max(3, count)); setSign(name + "_winners_sign", panel.most); }
function resetPanels() { for (const name of Object.keys(PANELS)) { setPanelDamage(name, 0); setPanelWinners(name, 4); PANELS[name].winners = 0; } }
for (const [name, panel] of Object.entries(PANELS)) {
    for (const [word, step] of [["more", 1], ["less", -1]]) {
        onInput(`${name}_damage_${word}`, () => safely(name + " damage", () => setPanelDamage(name, panel.damage + step * 5)));
        onInput(`${name}_winners_${word}`, () => safely(name + " winners", () => setPanelWinners(name, panel.most + step)));
    }
    onInput(name + "_winners_reset", () => { panel.winners = 0; });
    // The map always teleports to 1st place (CS2 can't change the target of a teleport). The script then moves the player to the right step.
    onInput(name + "_winner", ({ activator: pawn }) => safely(name + " winner", () => {
        if (!isPlayer(pawn) || !once(pawn, "win", 1)) return;
        const place = panel.winners++, step = place < 3 ? place : place < panel.most ? 3 : 4;
        later(0.05, () => { if (isPlayer(pawn)) pawn.Teleport({ position: point(panel.podium[step]), angles: { pitch: 0, yaw: panel.yaw, roll: 0 }, velocity: STILL }); });
    }));
}
onInput("stop_player", ({ activator: pawn }) => safely("stop", () => { if (isPlayer(pawn)) pawn.Teleport({ velocity: STILL }); }));
onInput("stop_player_z", ({ activator: pawn }) => safely("stop z", () => { if (isPlayer(pawn)) { const v = pawn.GetAbsVelocity(); pawn.Teleport({ velocity: { x: v.x, y: v.y, z: 0 } }); } }));
const SJ_AREAS = [[[1024, -1312, -16072], [1536, -800, -511]], [[1088, -6720, -16072], [1600, -6208, 16000]]];
onInput("sj_recall", () => safely("recall", () => {
    for (const pawn of alivePawns()) if (SJ_AREAS.some((box) => touches(pawn, box, 0))) pawn.Teleport({ position: { x: 1600.7, y: -1048, z: -510 }, velocity: STILL });
}));

// Falling off the surf: the map's own teleports are the normal way back. This catches anybody who still stands at the bottom.
const SURF_FLOORS = [
    [-1280, 4512, -512, 4576, -1376], [-320, 5600, 48, 5664, -4480], [-2496, 5664, 48, 6624, -5504], [1136, 5600, 2496, 6624, -1984], [-1280, 5664, -320, 6624, -3328],
    [-2496, 5152, -1984, 7136, -4080], [-1984, 5664, 48, 6624, -4080], [-896, 5664, 1136, 6624, -2672], [-1280, 4576, 2496, 5600, -1984], [-1280, 2816, 1088, 4512, -1376],
    [-1984, 5152, 48, 5600, -4480], [-320, 6624, 48, 6688, -4480], [-1984, 6688, 48, 7136, -4480],
].map(([x0, y0, x1, y1, z]) => [[x0, y0, z - 8], [x1, y1, z + 2]]);
const fallen = new Map();
function updateSurf(pawns, now) {
    for (const pawn of pawns) {
        const slot = slotOf(pawn);
        if (!SURF_FLOORS.some((box) => touches(pawn, box))) fallen.delete(slot);
        else if (!fallen.has(slot)) fallen.set(slot, now);
        else if (now >= fallen.get(slot) + 0.15) { fallen.delete(slot); pawn.Teleport({ position: { x: 1177, y: 3488, z: -511 }, angles: { pitch: 0, yaw: 180, roll: 0 }, velocity: STILL }); }
    }
}

// ---------------------------------------------------------------- climb: green river and donuts
const RIVER = [[4096, -2848, -208], [5760, -1280, -177]];
function updateRiver(pawns) { for (const pawn of pawns) if (touches(pawn, RIVER) && once(pawn, "river", 1)) hurt(pawn, 15); }
function setHeal(on) {
    setSign("climb_heal_button_on", on ? 1 : 0); setSign("climb_heal_button_off", on ? 0 : 1);
    for (let i = 1; i <= 6; i++) { tell("climb_heal" + i, on ? "Enable" : "Disable"); tell("climb_heal_marker" + i, on ? "TurnOn" : "TurnOff"); }
}
onInput("heal_on", () => safely("heal", () => setHeal(true)));
onInput("heal_off", () => safely("heal", () => setHeal(false)));

// ---------------------------------------------------------------- dodge course: everything that kills
function kill(pawn) { if (isPlayer(pawn)) hurt(pawn, 500); }
onInput("kill_touch", ({ activator: pawn }) => safely("kill", () => kill(pawn))); // green water, wrecking balls and toxic barrels of the map
const PIPES = [
    ...[2208, 2272, 2336, 2400, 2464, 2528].map((x) => [[x, 1504, -1024], [x + 32, 1536, -800]]), ...[2304, 2368, 2432, 2496, 2560, 2624].map((x) => [[x, 1696, -1024], [x + 32, 1728, -800]]),
    [[2176, 1344, -944], [2688, 1376, -912]], [[2656, 1344, -944], [2688, 1376, -800]], [[1824, 1696, -872], [2336, 1728, -840]],
];
const dodge = { last: undefined };
function updateDodge(pawns) {
    const platform = Entities.FindByName("by_platform")[0];
    if (!platform?.IsValid()) return;
    const at = platform.GetAbsOrigin(), moved = dodge.last ? at.y - dodge.last.y : 0; dodge.last = at;
    const balls = Entities.FindByName("by_ball_hit").filter((e) => e.IsValid()).map((e) => e.GetAbsOrigin()).map((o) => [[o.x - 30, o.y - 30, o.z - 28], [o.x + 30, o.y + 30, o.z + 34]]);
    const barrels = [];
    for (const name of ["by_fbarrel", "by_fbarrel_started"]) for (const e of Entities.FindByName(name)) {
        const o = e.GetAbsOrigin();
        if (o.z < -1090) e.Remove(); // below the floor: the original removed it at the end of its way
        else barrels.push([[o.x - 32, o.y - 40, o.z], [o.x + 32, o.y + 24, o.z + 64]]);
    }
    for (const pawn of pawns) {
        const p = pawn.GetAbsOrigin(), top = p.z + height(pawn);
        if (p.z > -400 || p.x < 1800 || p.x > 2720) continue;
        if (balls.concat(barrels).some((box) => touches(pawn, box))) { kill(pawn); continue; }
        // The platform crushed players against the pipes. Only a pipe in front of the player counts, sliding past one is fine.
        if (moved > 0.05 && moved < 50 && PIPES.some(([lo, hi]) => p.x > lo[0] - 15.5 && p.x < hi[0] + 15.5 && p.y > lo[1] - 17.5 && p.y < hi[1] + 15 && p.z < hi[2] && top > lo[2])) kill(pawn);
    }
}

// ---------------------------------------------------------------- sounds that play where the player is
function playAt(name, pawn) {
    for (const e of Entities.FindByName(name)) { if (pawn?.IsValid()) e.Teleport({ position: pawn.GetAbsOrigin() }); e.FireInput({ input: "StartSound" }); }
}
for (const name of ["climb_winning", "toxic_river", "sj_winning", "surf_winning", "vent_break"]) onInput("sound_" + name, ({ activator }) => safely("sound", () => playAt(name + "_sound", activator)));
onInput("sound_cell_bhop", ({ activator }) => safely("sound", () => playAt("cell_bhop_sound" + random(1, 5), activator)));

// ---------------------------------------------------------------- disco
const SONGS = ["", "Tron: End Title", "Build That Wall", "Morrowind", "Super Mario Bros", "Pinball Wizard", "Absolutetion", "Sandstorm"];
const DISCO_FLOOR = [[4912, -224, 192], [5424, 288, 703]];
const disco = { song: 0, step: 0, code: "" };
function playSong(song) {
    for (let i = 1; i <= 7; i++) if (i !== song) tell("disco_song" + i, "StopSound");
    if (song) tell("disco_song" + song, "StartSound");
    disco.song = song; tell("disco_text", "SetMessage", song ? "Playing: " + SONGS[song] : "Pick a song");
}
for (let i = 1; i <= 7; i++) onInput("disco_song_" + i, () => safely("disco song", () => playSong(disco.song === i ? 0 : i)));
function updateDisco(pawns, now) {
    if (now < disco.step || !pawns.some((p) => touches(p, DISCO_FLOOR))) return;
    disco.step = now + 0.75; setSign("disco_floor", (shown.disco_floor + 1) % SIGNS.disco_floor.frames);
}
for (const letter of "DARUE") onInput("darude_" + letter, () => safely("darude", () => { // the secret word gives a seventh song
    if (disco.code === "DARUDE") return;
    disco.code += letter; if (!"DARUDE".startsWith(disco.code)) disco.code = letter;
    if (disco.code === "DARUDE") tell("disco_button7_template", "ForceSpawn");
}));

// ---------------------------------------------------------------- Tapper (the clicker game)
const UPGRADE_POWER = [1, 5, 20, 100, 500], MAX_LEVEL = 9;
const UPGRADE_COST = [
    [20, 23, 26, 29, 33, 37, 42, 48, 55], [100, 115, 132, 151, 173, 198, 227, 261, 300], [500, 575, 661, 760, 874, 1005, 1155, 1328, 1527],
    [2700, 3105, 3570, 4105, 4720, 5428, 6242, 7178, 8254], [14250, 16387, 18845, 21671, 24921, 28659, 32957, 37900, 43585],
];
const EXTRA_COST = [50, 400, 1000], EXTRA_TIMES = [2, 4, 4], PER_TAP = 10, WARMUP = 4, MOST_MONEY = 999999999;
const RANKS = ["1st Place", "2nd Place", "3rd Place", "4th Place"], BOOTHS = [0, 1, 2, 3];
const WHITE = { r: 255, g: 255, b: 255, a: 255 }, RED = { r: 255, g: 1, b: 1, a: 255 }, GREEN = { r: 1, g: 255, b: 1, a: 255 };
const TAPPER_LOBBY = [[4000, 864, -161], [4256, 1168, 96]], TAPPER_SPOTS = [1296, 1520, 1744, 1968].map((y) => ({ x: 4140, y, z: -144 }));
const tapper = { time: 40, left: 44, active: false, open: false, between: true, tick: 0, auto: 0, startFrom: 0, money: [0, 0, 0, 0], levels: [], extras: [] };
const canBuy = (b, u) => tapper.levels[b][u] < MAX_LEVEL && tapper.money[b] >= UPGRADE_COST[u][tapper.levels[b][u]];
const canBuyExtra = (b, u) => !tapper.extras[b][u] && tapper.money[b] >= EXTRA_COST[u];
const dollars = (n) => "$" + String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
function tapperTimer(text, color) { for (let i = 0; i < 5; i++) { tell("tapper_timer_text" + i, "SetMessage", text); tell("tapper_timer_text" + i, "SetTextColor", color); } }
function tapperClock(seconds) { tapperTimer(`${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`, WHITE); }
function tapperShop(b) {
    UPGRADE_POWER.forEach((_, u) => setSign(`tapper_up${b}_${u}`, tapper.levels[b][u] * 2 + (canBuy(b, u) ? 1 : 0)));
    EXTRA_COST.forEach((_, u) => setSign(`tapper_extra${b}_${u}`, tapper.extras[b][u] ? 2 : canBuyExtra(b, u) ? 1 : 0));
}
function tapperMoney(b, amount) {
    tapper.money[b] = Math.min(MOST_MONEY, Math.max(0, tapper.money[b] + amount)); const text = dollars(tapper.money[b]);
    tell("tapper_score" + b, "SetMessage", text); tell("tapper_score_outer" + b, "SetMessage", text); tapperShop(b);
}
function tapperReset(now) {
    Object.assign(tapper, { active: false, open: false, between: true, left: tapper.time + WARMUP, startFrom: now + 1, money: [0, 0, 0, 0], levels: BOOTHS.map(() => [0, 0, 0, 0, 0]), extras: BOOTHS.map(() => [false, false, false]) });
    tapperClock(tapper.time);
    for (const b of BOOTHS) {
        tapperShop(b); for (const text of ["tapper_score", "tapper_score_outer", "tapper_rank_text"]) tell(text + b, "SetMessage", "");
        tell("tapper_platform" + b, "SetSpeed", 256); tell("tapper_platform" + b, "SetPosition", "0", 0.1); tell("tapper_platform" + b, "SetSpeed", 64, 0.95);
    }
}
function tapperNewRound() { tapper.time = 40; tapperReset(Instance.GetGameTime() - 1); }
function tapperRank() { // equal scores share a place
    const order = [...new Set(tapper.money)].sort((a, b) => b - a);
    for (const b of BOOTHS) { const place = order.indexOf(tapper.money[b]); tell("tapper_rank_text" + b, "SetMessage", RANKS[place]); tell("tapper_platform" + b, "SetPosition", String(1 - place / 4), 0.1); }
}
// What a player in a booth points at. The wall with the buttons is at x = 4033, the booths are 224 apart.
function tapperAim(pawn) {
    const eye = pawn.GetEyePosition(), a = pawn.GetEyeAngles(), r = Math.PI / 180, ahead = Math.cos(a.pitch * r) * Math.cos(a.yaw * r);
    if (eye.x < 4033 || eye.y < 1200 || eye.y > 2064 || eye.z > 100 || eye.z < -170 || ahead > -0.05) return;
    const far = (4033 - eye.x) / ahead; if (far > 110) return;
    const y = eye.y + Math.cos(a.pitch * r) * Math.sin(a.yaw * r) * far - 1200, z = eye.z - Math.sin(a.pitch * r) * far, booth = Math.floor(y / 224), side = y - booth * 224;
    if (booth < 0 || booth > 3) return;
    const row = Math.floor((-100 - z) / 8);
    if (side >= 20 && side <= 84 && row >= 0 && row < 5) return { booth, upgrade: row };
    if (side >= 108 && side <= 172 && row >= 0 && row < 3) return { booth, extra: row };
    if (side > 86 && side < 106 && z > -114 && z < -94) return { booth, tap: true };
}
function tapperUse(pawn) {
    if (!tapper.open) return;
    const aim = tapperAim(pawn); if (!aim) return;
    const { booth: b, upgrade: u, extra: x } = aim;
    if (aim.tap) tapperMoney(b, tapper.extras[b].reduce((n, has, i) => (has ? n * EXTRA_TIMES[i] : n), PER_TAP));
    else if (u !== undefined && canBuy(b, u)) { const price = UPGRADE_COST[u][tapper.levels[b][u]++]; tapperMoney(b, -price); }
    else if (x !== undefined && canBuyExtra(b, x)) { tapper.extras[b][x] = true; tapperMoney(b, -EXTRA_COST[x]); }
}
onInput("tapper_start", () => safely("tapper start", () => {
    const now = Instance.GetGameTime(); if (tapper.active || tapper.left <= 0 || now < tapper.startFrom) return;
    tapper.active = true; tapper.between = false; tapper.tick = now + 1;
}));
onInput("tapper_reset", () => safely("tapper reset", () => tapperReset(Instance.GetGameTime())));
for (const [word, step] of [["more", 10], ["less", -10]]) onInput("tapper_time_" + word, () => safely("tapper time", () => {
    if (!tapper.between) return;
    tapper.time = Math.min(60, Math.max(10, tapper.time + step)); tapper.left = tapper.time + WARMUP; tapperClock(tapper.time);
}));
onInput("tapper_teams", () => safely("tapper teams", () => {
    if (!tapper.between) return;
    const players = alivePawns().filter((p) => touches(p, TAPPER_LOBBY)), n = players.length, teams = n % 4 === 0 ? 4 : n % 3 === 0 ? 3 : n % 2 === 0 ? 2 : 4;
    for (let i = 0; players.length; i++) players.splice(random(0, players.length - 1), 1)[0].Teleport({ position: TAPPER_SPOTS[i % teams] });
}));
function updateTapper(pawns, now) {
    for (const pawn of pawns) if (pawn.WasInputJustPressed(CSInputs.USE)) tapperUse(pawn);
    if (!tapper.active) return;
    if (tapper.open && now >= tapper.auto) {
        tapper.auto += 1;
        for (const b of BOOTHS) { const taps = tapper.levels[b].reduce((n, level, u) => n + level * UPGRADE_POWER[u], 0); if (taps) tapperMoney(b, taps * PER_TAP); }
    }
    if (now < tapper.tick) return;
    tapper.tick += 1; tapper.left--;
    if (tapper.left <= 0) { tapper.active = tapper.open = false; tapperClock(0); tapperRank(); }
    else if (tapper.left === tapper.time) { tapper.open = true; tapper.auto = now + 1; tapperTimer("TAP!", GREEN); tell("tapper_start_sound", "StartSound"); for (const b of BOOTHS) tapperMoney(b, 0); }
    else if (tapper.left > tapper.time) { tapperTimer(`${tapper.left - tapper.time}!`, RED); tell("tapper_warmup_sound", "StartSound"); }
    else tapperClock(tapper.left);
}

// ---------------------------------------------------------------- the text game on the black screen (secret)
// E in front of the screen starts and stops, WASD walks, attack waits one turn. Lasers (v) fire on the next turn. $ is the treasure.
const TRAPS = [["^...^..", "^.^.^.^", "^.^.^.^", "^.^.^.^", "..^...^"], ["..........", ".^^^^^^^^.", ".^$.......", ".^^^^^^^^.", ".........."]];
const SCREEN = [[4140, 740, -161], [4268, 800, -60]];
const rogue = { board: [], x: 3, y: 3, won: false, user: undefined };
function rogueSetup() {
    const b = rogue.board = Array.from({ length: 64 }, () => Array(7).fill("#")); rogue.x = rogue.y = 3;
    for (const [x0, x1] of [[0, 6], [11, 20], [25, 38], [45, 56]]) for (let x = x0 + 1; x < x1; x++) for (let y = 1; y < 6; y++) b[x][y] = ".";
    for (const [x0, x1, y] of [[6, 11, 5], [20, 25, 5], [38, 45, 3]]) { for (let x = x0; x <= x1; x++) b[x][y] = "."; b[x0][y] = b[x1][y] = "+"; }
    [12, 46].forEach((x0, i) => TRAPS[i].forEach((line, y) => [...line].forEach((c, x) => { b[x0 + x][y + 1] = c === "$" && rogue.won ? "." : c; })));
    b[3][3] = "@";
}
function rogueDraw() {
    for (let y = 0; y < 7; y++) {
        let line = ""; for (let x = rogue.x - 7; x < rogue.x + 7; x++) { const c = rogue.board[x]?.[y] ?? "#"; line += c === "D" ? "@" : c; }
        tell("rogue_text" + (y + 1), "SetMessage", line);
    }
}
function rogueLasers() { // returns true when the player was hit. "v" on the top wall = fires next turn, "^" there = just fired
    const b = rogue.board, free = [];
    for (let x = 26; x <= 37; x++) if (b[x][0] === "#" && b[x - 1][0] === "#" && b[x + 1][0] === "#") free.push(x);
    for (let x = 26; x <= 37; x++) {
        if (b[x][0] === "^") { b[x][0] = "#"; for (let y = 1; y < 6; y++) b[x][y] = "."; }
        else if (b[x][0] === "v") { b[x][0] = "^"; for (let y = 1; y < 6; y++) { if (b[x][y] === "@") return true; b[x][y] = "^"; } }
    }
    if (free.length) {
        const pick = [free[random(0, free.length - 1)], free[random(0, free.length - 1)]];
        if (pick.includes(37) && pick.includes(36)) pick[1] = pick[0]; // two lasers at the end of the room could not be passed
        for (const x of pick) b[x][0] = "v";
    }
    return false;
}
function rogueMove(dx, dy) {
    const b = rogue.board, x = rogue.x + dx, y = rogue.y + dy, tile = b[x]?.[y] ?? "#", stay = !dx && !dy;
    if (tile === "$") { rogue.won = true; tell("secret_teleportation_template", "ForceSpawn"); }
    if (stay || ".'$".includes(tile)) {
        if (!stay) { b[rogue.x][rogue.y] = b[rogue.x][rogue.y] === "D" ? "'" : "."; b[x][y] = tile === "'" ? "D" : "@"; rogue.x = x; rogue.y = y; } // D = player in an open door
        if (rogueLasers()) rogueSetup();
    } else if (tile === "+") { b[x][y] = "'"; if (rogueLasers()) rogueSetup(); }
    else if (tile === "^") rogueSetup();
    rogueDraw();
}
function rogueLeave() { const pawn = rogue.user; rogue.user = undefined; if (isPlayer(pawn)) pawn.SetMoveType(CSMoveType.WALK); }
function rogueNewRound() { rogueLeave(); rogue.won = false; rogueSetup(); rogueDraw(); }
function updateRogue(pawns) {
    const user = rogue.user;
    if (user) {
        if (!isPlayer(user) || !touches(user, SCREEN) || user.WasInputJustPressed(CSInputs.USE)) return rogueLeave();
        for (const [key, dx, dy] of [[CSInputs.FORWARD, 0, -1], [CSInputs.BACK, 0, 1], [CSInputs.LEFT, -1, 0], [CSInputs.RIGHT, 1, 0], [CSInputs.ATTACK, 0, 0], [CSInputs.ATTACK2, 0, 0]]) if (user.WasInputJustPressed(key)) return rogueMove(dx, dy);
        return;
    }
    for (const pawn of pawns) if (pawn.WasInputJustPressed(CSInputs.USE) && touches(pawn, SCREEN) && facing(pawn, 0)) {
        rogue.user = pawn; pawn.Teleport({ velocity: STILL }); pawn.SetMoveType(CSMoveType.NONE); return;
    }
}

// ---------------------------------------------------------------- the flying Krusty / Sideshow Bob picture that follows a random player
const follower = { face: 1, at: point([4715.5, 48, 254]), target: undefined, moving: false, time: 0, yaw: 0 };
function resetFollower() {
    follower.face = random(1, 2); follower.at = point([4715.5, 48, 254]); follower.target = undefined; follower.moving = false;
    tell("follower_face" + follower.face, "Enable"); tell("follower_face" + (3 - follower.face), "Disable");
}
function updateFollower(pawns, now) {
    const f = follower, step = Math.min(0.1, now - f.time); f.time = now;
    if (!isPlayer(f.target)) { f.target = pawns.length ? pawns[random(0, pawns.length - 1)] : undefined; f.moving = false; if (!f.target) return; }
    const p = f.target.GetAbsOrigin(), dx = p.x - f.at.x, dy = p.y - f.at.y, dz = p.z + 59 - f.at.z, far = Math.hypot(dx, dy, dz);
    f.moving = far >= 128; const yaw = Math.round(Math.atan2(dy, dx) * 180 / Math.PI);
    if (!f.moving && yaw === f.yaw) return;
    if (f.moving) { const part = 25 * step / far; f.at.x += dx * part; f.at.y += dy * part; f.at.z += dz * part; }
    f.yaw = yaw; for (const e of Entities.FindByName("follower_face" + f.face)) e.Move({ position: { ...f.at }, angles: { pitch: 0, yaw, roll: 0 } });
}

// ---------------------------------------------------------------- button test: what does E hit?
function logUse(pawns) {
    if (!DEBUG) return;
    for (const pawn of pawns) if (pawn.WasInputJustPressed(CSInputs.USE)) {
        const start = pawn.GetEyePosition(), a = pawn.GetEyeAngles(), r = Math.PI / 180, flat = Math.cos(a.pitch * r) * 100;
        const end = { x: start.x + Math.cos(a.yaw * r) * flat, y: start.y + Math.sin(a.yaw * r) * flat, z: start.z - Math.sin(a.pitch * r) * 100 };
        const hit = Instance.TraceLine({ start, end, ignoreEntity: pawn }), entity = hit.hitEntity;
        debug(`E pressed, looking at ${entity?.IsValid() ? `${entity.GetClassName()} "${entity.GetEntityName()}"` : hit.didHit ? "a wall" : "nothing"}, ${Math.round(hit.fraction * 100)} units away`);
    }
}

// ---------------------------------------------------------------- rounds and main loop
function resetRound() {
    waiting = []; resetSigns();
    for (const pawn of alivePawns()) safely("unghost", () => setGhost(pawn, false));
    safely("colors reset", endOrder); // also hides a line, circle or ladder that was still out
    ghosts.clear(); pickedUp.clear(); boosted.clear(); resetColors();
    Object.assign(rope, { on: false, last: undefined, autoOff: false, colors: false, drawn: false, hurtAt: 0, speed: 0 }); rope.touching.clear();
    levelSigns(0); setSign("colors_damage_sign", DAMAGE_PIC[colors.damage]); safely("rope text", ropeText);
    safely("panels reset", resetPanels); safely("heal reset", () => setHeal(true)); safely("dodge reset", () => { dodge.last = undefined; });
    safely("disco reset", () => playSong(0)); safely("tapper reset", tapperNewRound); safely("rogue reset", rogueNewRound); safely("follower reset", resetFollower);
    settings.clock = true;
}
function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    const now = Instance.GetGameTime();
    Instance.SetNextThink(now); // first line, so an error below can't stop the loop
    const pawns = alivePawns();
    safely("jumprope", () => updateRope(pawns, now));
    safely("colors", () => updateColors(pawns, now));
    safely("ghosts", () => updateGhosts(pawns));
    updateWaiting(now);
    safely("settings", () => updateSettings(now));
    safely("boost", () => updateBoost(pawns, now));
    safely("river", () => updateRiver(pawns));
    safely("surf floor", () => updateSurf(pawns, now));
    safely("dodge", () => updateDodge(pawns));
    safely("disco", () => updateDisco(pawns, now));
    safely("tapper", () => updateTapper(pawns, now));
    safely("rogue", () => updateRogue(pawns));
    safely("follower", () => updateFollower(pawns, now));
    safely("button test", () => logUse(pawns));
});
const repeatSettings = () => { const now = Instance.GetGameTime(); settings.repeat = [now + 1, now + 4]; };
Instance.OnActivate(() => { wake(); repeatSettings(); safely("reset", resetRound); debug("script started"); });
Instance.OnRoundStart(() => { wake(); applyRules(); safely("reset", resetRound); safely("settings", reportRules); });
Instance.OnPlayerJump(wake);
Instance.OnPlayerReset(({ player }) => {
    wake();
    Instance.QueueAfterThinks(() => safely("spawn", () => {
        if (!player?.IsValid() || !player.IsAlive()) return;
        if (!player.FindWeaponBySlot(CSGearSlot.KNIFE)) player.GiveNamedItem("weapon_knife", true);
        setGhost(player, false);
    }));
});
Instance.OnScriptReload({ before: () => ({ ...shown }), after: (old) => { Object.assign(shown, old); wake(); repeatSettings(); applyRules(); safely("reload", resetRound); debug("script reloaded"); } });

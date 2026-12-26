// Jailbreak Arcade for CS2. Original map and scripts by Thorgot (jb_arcade_b6). Ported logic: jail base, Extreme Jumprope, Colors,
// surf / strafe jump / decathlon panels, dodge course, Tapper, disco, sounds, the hidden text game, the flying picture,
// agar.io, Tron, Spelling Bee, surf times, deathrace, teleport doors, escalators, cell games and rewards, secrets and the help cards (custom HUD).
// Numbers come from the original .vmf and .nut files. Map side: point_script "jail_script", inputs through RunScriptInput.
import { Instance, Entities, Console, GameRules, CSGearSlot, CSDamageTypes, CSDamageFlags, CSInputs, CSMoveType, CustomCameraMode } from "cs_script/point_script";

const TAG = "arcade";
const DEBUG = false; // true: test commands in the chat (!go, !press ...) and every button press in the console. Off for the published map.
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
// This list is written by projects/arcade/history/signs.py. first = the picture that is on when the round starts (-1 = none).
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
    colors_commands_left: { frames: 27, first: 0 },
    colors_commands_middle: { frames: 27, first: 0 },
    colors_commands_right: { frames: 27, first: 0 },
    colors_damage_sign: { frames: 9, first: 0 },
    colors_easy: { frames: 2, first: 0 },
    colors_end: { frames: 2, first: 0 },
    colors_hard: { frames: 2, first: 0 },
    colors_extreme: { frames: 2, first: 0 },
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
    bee_keys: { frames: 2, first: 0 },
    tapper_reset: { frames: 2, first: 0 },
    tapper_start: { frames: 3, first: 0 },
    bee_lang: { frames: 2, first: 0 },
    bee_typing: { frames: 2, first: 0 },
    climb_bhop: { frames: 2, first: 0 },
    climb_lowgrav: { frames: 2, first: 0 },
}/*END*/;
const shown = {};
// Written even when the script thinks this picture is already there: the start of a round puts the brushes back, and then a button stayed orange.
function setSign(sign, picture) {
    const s = SIGNS[sign]; if (!s) return;
    const old = shown[sign]; if (old === picture && s.shop) return; // the many Tapper shop pictures only change
    shown[sign] = picture;
    for (const i of new Set([old, s.first])) if (i >= 0 && i !== picture) tell(`${sign}__f${i}`, "Disable");
    if (picture >= 0) tell(`${sign}__f${picture}`, "Enable");
}
function refreshSigns() { for (const [sign, { first }] of Object.entries(SIGNS)) if (shown[sign] !== first) { if (first >= 0) tell(`${sign}__f${first}`, "Disable"); if (shown[sign] >= 0) tell(`${sign}__f${shown[sign]}`, "Enable"); } }
for (const [sign, { frames, first }] of Object.entries(SIGNS)) {
    shown[sign] = first;
    for (let i = 0; i < frames; i++) onInput(`sign_${sign}_${i}`, () => safely("sign", () => setSign(sign, i)));
    onInput(`sign_${sign}_next`, () => safely("sign", () => setSign(sign, (shown[sign] + 1) % frames)));
}

// Pictures at the start of a round, from the original "new round" outputs. Signs that are not here start with "first".
const START = {
    decathlon_start: 1, surf_start: 1, sj_start: 1, dodge_stop: 1, cycle_stop: 1, tapper_reset: 1, blob_reset: 1, colors_end: 1, strafe_easy: 1, surf_easybutton: 1,
    colors_auto_on: 1, climb_strafe_button_off: 1, climb_heal_button_on: 1, surf_tp_close: 1, climb_tp_close: 1, bee_spell: 1, bee_pausetimer: 0,
    surf_winners_sign: 4, sj_winners_sign: 4, decathlon_winners_sign: 4, blob_winners_sign: 4,
};
// Shop pictures of the Tapper game, set by the script only: 4 booths, 5 upgrades (level * 2 + 1 when it can be bought) and 3 button upgrades (no, yes, bought).
for (let booth = 0; booth < 4; booth++) {
    for (let i = 0; i < 5; i++) SIGNS[`tapper_up${booth}_${i}`] = { frames: 20, first: 0, shop: true };
    for (let i = 0; i < 3; i++) SIGNS[`tapper_extra${booth}_${i}`] = { frames: 3, first: 0, shop: true };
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
    [[1024, -2351, -184], [1048, -1556, 80]],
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
const ghosts = new Map(), hidden = new Map(); // slot -> pawn | slot -> how visible
function setGhost(pawn, on, alpha = 25) {
    const slot = slotOf(pawn), want = on ? alpha : 255;
    if (want === (hidden.get(slot) ?? 255)) return;
    if (on) { ghosts.set(slot, pawn); hidden.set(slot, alpha); } else { ghosts.delete(slot); hidden.delete(slot); }
    const c = pawn.GetColor(); pawn.SetColor({ r: c.r, g: c.g, b: c.b, a: want });
}
const CELL_DROPPER = [[-4490, -1588, -6656], [-4150, -1248, -2508]]; // the shaft at the end of the jail with the surf: no legs in the way (the knife stays)
const armed = (pawn) => !!(pawn.FindWeaponBySlot(CSGearSlot.RIFLE) || pawn.FindWeaponBySlot(CSGearSlot.PISTOL));
function updateGhosts(pawns) {
    for (const [slot, pawn] of ghosts) if (!pawn.IsValid()) { ghosts.delete(slot); hidden.delete(slot); }
    for (const pawn of pawns) {
        if (droppers.has(slotOf(pawn)) || touches(pawn, CELL_DROPPER, 0)) setGhost(pawn, true, 0);
        else setGhost(pawn, (touches(pawn, ROPE_AREA) || (colors.on && inColors(pawn))) && !armed(pawn));
    }
}
// Dropper (strafe jump): a terrorist who starts it loses the knife and sees no legs. Both come back when he leaves the shafts and the start point.
const SJ_START = [[1540, -1180, -520], [1690, -900, -400]], droppers = new Map(); // slot -> { pawn, knife }
function endDropper(slot) {
    const d = droppers.get(slot); droppers.delete(slot); if (!isPlayer(d?.pawn)) return;
    setGhost(d.pawn, false); if (d.knife && !d.pawn.FindWeaponBySlot(CSGearSlot.KNIFE)) d.pawn.GiveNamedItem("weapon_knife", true);
}
function updateDroppers(pawns) {
    for (const [slot, d] of droppers) if (!pawns.includes(d.pawn) || !SJ_AREAS.some((box) => touches(d.pawn, box, 0)) && !touches(d.pawn, SJ_START, 0)) endDropper(slot);
    for (const pawn of pawns) {
        if (pawn.GetTeamNumber() !== 2 || droppers.has(slotOf(pawn)) || !SJ_AREAS.some((box) => touches(pawn, box, 0))) continue;
        const knife = pawn.FindWeaponBySlot(CSGearSlot.KNIFE); droppers.set(slotOf(pawn), { pawn, knife: !!knife }); if (knife) pawn.DestroyWeapon(knife);
    }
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
const ROUND_TIME = [4.5, 4, 3.5, 5], ROUND_END = 0.5, MIN_ROUND_TIME = [4.5, 4, 2, 3.5], ROUNDS_PER_DIFFICULTY = 6, MEMORY_FROM = 10, MEMORY_TIME = 2; // extreme was too hard with 3.5 to 2 s, pictures gone after 1.2 s and the shapes of hard (Joao)
const LINE_WIDTH = [64, 32, 16], RADIUS = [96, 48, 24], LEVEL = ["easy", "medium", "hard", "extreme"], SIZES = LEVEL.slice(0, 3); // extreme uses the lines and circles of medium
const SIDE_COLORS = [[6, 7, 8], [2, 5, 8], [0, 1, 2], [0, 3, 6]]; // north, east, south, west
const PIC = { line: 1, circle: 2, ladders: 3, corners: 4, jump: 13, crouch: 14, walk: 24, run: 25, cross: 26, go: [12, 10, 11, 9], face: [8, 6, 7, 5], color: [21, 15, 22, 20, 23, 19, 18, 16, 17] };
const DAMAGE_PIC = { 0: 0, 5: 1, 10: 2, 15: 3, 20: 4, 25: 5, 50: 6, 75: 7, 100: 8 };
// Every picture comes on every level (Joao, play test 6; the original had corners, go to, walk and run only on easy). Each list is played like a pack of cards: nothing twice before all were shown.
const COMMANDS = [
    ["corners", "side", "colors", "direction", "line", "cross", "circle", "jump", "crouch", "ladders", "walk", "run"],
    ["corners", "colors", "direction", "line", "cross", "circle", "jump", "crouch", "ladders", "walk", "run"],
    ["corners", "side", "direction", "line", "cross", "circle", "jump", "crouch", "ladders", "walk", "run"],
    ["corners", "side", "colors", "line", "cross", "circle", "ladders"], // always together with one of these:
];
const EXTRA = { corners: ["direction", "jump", "crouch", "walk"], side: ["direction", "jump", "crouch", "walk", "run"], colors: ["direction", "jump", "crouch", "walk"], line: ["direction", "jump", "crouch", "walk", "run"], cross: ["direction", "jump", "crouch"], circle: ["direction", "jump", "crouch"], ladders: ["direction"] };
const colors = {};
function resetColors() { Object.assign(colors, { on: false, level: 0, nextLevel: 0, auto: true, damage: 50, round: 0, next: 0, checkAt: 0, endAt: 0, order: null, jumped: new Set(), packs: {}, last: "", hideAt: 0 }); }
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
// The four faces on the walls: Homer, Bart, Marge, Lisa. Turning to that wall counts, and so does looking straight at the face from a corner.
const FACES = [[1568, 1848], [1640, 1488], [1280, 1416], [1208, 1776]];
function looksAtFace(pawn, d) {
    const o = pawn.GetAbsOrigin(), yaw = Math.atan2(FACES[d][1] - o.y, FACES[d][0] - o.x) * 180 / Math.PI, off = Math.abs(((pawn.GetEyeAngles().yaw - yaw) % 360 + 540) % 360 - 180);
    return off < 25 || facing(pawn, d);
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
    const level = colors.level, size = [0, 1, 2, 1][level], order = { kind, tests: [], list: null, off: [], jump: false }, any = (list) => list[random(0, list.length - 1)];
    const show = (name, position) => { if (position) for (const e of Entities.FindByName(name)) e.Teleport({ position }); tell(name, "Enable"); order.off.push(name); };
    const stand = (list) => { order.list = list; order.tests.push((p) => onColors(p, list)); };
    const line = (flat, up) => { // the whole room long, player width counts
        const wide = LINE_WIDTH[size], x = flat ? AREA.x0 : between(AREA.x0, AREA.x1 - wide), y = flat ? between(AREA.y0, AREA.y1 - wide) : AREA.y0;
        order.tests.push((p) => { const o = p.GetAbsOrigin(); return o.x >= x - 16 && o.x <= x + (flat ? 384 : wide) + 16 && o.y >= y - 16 && o.y <= y + (flat ? wide : 384) + 16; });
        show(`colors_line_${SIZES[size]}_${flat ? "horizontal" : "vertical"}`, { x, y, z: AREA.floor + up });
    };
    // Each one adds its test and gives back its picture. The first seven say where to be, the others what to do.
    const DO = {
        corners() { stand([0, 2, 6, 8]); return PIC.corners; },
        side() { const side = random(0, 3); stand(SIDE_COLORS[side]); return PIC.go[side]; },
        colors() { const [color] = pickColors(1); stand([color]); return PIC.color[color]; },
        line() { line(random(0, 1) === 0, 1.5); return PIC.line; },
        cross() { line(true, 1.5); line(false, 1.75); return PIC.cross; }, // two lines: stand where they cross
        circle() {
            const r = RADIUS[size], x = between(AREA.x0 + r, AREA.x1 - r), y = between(AREA.y0 + r, AREA.y1 - r);
            order.tests.push((p) => { const o = p.GetAbsOrigin(); return Math.hypot(o.x - x, o.y - y) <= r; }); show(`colors_circle_${SIZES[size]}`, { x, y, z: AREA.floor + 1.5 }); return PIC.circle;
        },
        ladders() { order.tests.push((p) => p.GetAbsOrigin().z >= AREA.floor + 65); show(`colors_ladder_brush_${SIZES[size]}`); show("colors_ladder"); return PIC.ladders; },
        direction() { const d = random(0, 3); order.tests.push((p) => looksAtFace(p, d)); return PIC.face[d]; },
        jump() { order.jump = true; colors.jumped.clear(); order.tests.push((p) => colors.jumped.has(slotOf(p))); return PIC.jump; },
        crouch() { order.tests.push((p) => p.IsDucked()); return PIC.crouch; },
        // Original limits: walk = 0 to 130 units per second, run = 194 to 250. One unit of room for rounding.
        walk() { order.tests.push((p) => speed2d(p) <= 131); return PIC.walk; },
        run() { order.tests.push((p) => { const s = speed2d(p); return s >= 193 && s <= 251; }); return PIC.run; },
    };
    const both = (where, what) => { const a = DO[where](), b = DO[what](); panels(0, a, b); }, doing = ["direction", "jump", "crouch", "walk", "run"].includes(kind);
    if (level === 3) both(kind, any(EXTRA[kind]));
    else if (level === 0 && kind === "colors") { const list = pickColors(2); stand(list); panels(0, PIC.color[list[0]], PIC.color[list[1]]); } // easy: one of two colors
    else if (level > 0 && doing) both(level === 1 || kind === "run" ? "side" : "colors", kind); // medium adds "go to a side", hard "go to a color"
    else if (level === 2 && (kind === "corners" || kind === "side")) both(kind, any(["direction", "jump", "crouch"]));
    else panels(DO[kind]());
    colors.order = order;
}
function endOrder() {
    for (const name of colors.order?.off ?? []) tell(name, "Disable");
    colors.order = null; colors.checkAt = colors.endAt = 0; colors.jumped.clear(); panels(0);
}
function nextCommand() { // one pack per level
    const pack = (colors.packs[colors.level] ??= []); if (!pack.length) { pack.push(...COMMANDS[colors.level]); for (let i = pack.length - 1; i > 0; i--) { const j = random(0, i); [pack[i], pack[j]] = [pack[j], pack[i]]; } if (pack.at(-1) === colors.last) pack.unshift(pack.pop()); }
    return (colors.last = pack.pop());
}
const colorsWait = () => { let t = ROUND_TIME[colors.level]; if (colors.level >= 2) t = Math.max(MIN_ROUND_TIME[colors.level], t - colors.round * 0.1); return t; };
function levelSigns(level) { LEVEL.forEach((n, i) => setSign("colors_" + n, i === level ? 1 : 0)); }
function setColorsLevel(level) { colors.nextLevel = level; levelSigns(level); if (!colors.on) colors.level = level; }
function hideColors() { // everything an order can show. The map starts with these hidden, this is for a round that ended in the middle of an order
    tell("colors_ladder", "Disable");
    for (const n of SIZES) for (const e of [`ladder_brush_${n}`, `circle_${n}`, `line_${n}_horizontal`, `line_${n}_vertical`]) tell("colors_" + e, "Disable");
}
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
    // One real jump at any time during the order counts. The original froze the player in the air instead: in CS2 that shakes and gets stuck.
    if (order?.jump) for (const pawn of pawns) if (inColors(pawn) && pawn.GetAbsOrigin().z >= AREA.floor + 25) colors.jumped.add(slotOf(pawn));
    if (order && colors.hideAt && now >= colors.hideAt) { colors.hideAt = 0; panels(0); }
    if (order && colors.checkAt && now >= colors.checkAt) {
        colors.checkAt = 0;
        for (const pawn of pawns) if (inColors(pawn) && !order.tests.every((test) => test(pawn))) hurt(pawn, colors.damage);
    }
    if (order && now >= colors.endAt) endOrder();
    if (now < colors.next) return;
    if (colors.nextLevel !== colors.level) { colors.level = colors.nextLevel; colors.round = 0; }
    else if (colors.round >= ROUNDS_PER_DIFFICULTY && colors.auto && colors.level < LEVEL.length - 1) { colors.round = 0; colors.level++; setColorsLevel(colors.level); }
    else {
        const wait = colorsWait(); giveOrder(nextCommand()); colors.hideAt = colors.level === 3 && colors.round >= MEMORY_FROM ? now + MEMORY_TIME : 0; // extreme, after 10 orders: remember the pictures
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
    onInput(name + "_winner", ({ activator: pawn }) => safely(name + " winner", () => panelWin(name, pawn)));
}
const ORDINAL = (n) => n + (n === 1 ? "st" : n === 2 ? "nd" : n === 3 ? "rd" : "th");
// The map always teleports to 1st place (CS2 can't change the target of a teleport). The script then moves the player to the right step.
function toStep(pawn, position, yaw, place) {
    later(0.05, () => { if (isPlayer(pawn)) pawn.Teleport({ position: point(position), angles: { pitch: 0, yaw, roll: 0 }, velocity: STILL }); });
    tip(slotOf(pawn), `You finished ${ORDINAL(place + 1)}`);
}
function panelWin(name, pawn) {
    if (!isPlayer(pawn) || !once(pawn, "win", 1)) return;
    const panel = PANELS[name], place = panel.winners++; panel.won?.(pawn, place); toStep(pawn, panel.podium[place < 3 ? place : place < panel.most ? 3 : 4], panel.yaw, place);
}
// Climb: one order for all ways up (normal, hard, super easy, strafe), until the round ends or a guard presses Reset.
const CLIMB_STEPS = [[3743, -832, 73], [3807, -832, 1], [3871, -832, -71], [3936, -832, -143]], climbOrder = { next: 0 };
function climbWin(pawn) { if (isPlayer(pawn) && once(pawn, "win", 1)) { const place = climbOrder.next++; toStep(pawn, CLIMB_STEPS[Math.min(place, 3)], 270, place); } }
for (const way of ["normal", "hard", "supereasy", "strafe"]) onInput("climb_winner_" + way, ({ activator }) => safely("climb winner", () => climbWin(activator)));
onInput("climb_winners_reset", () => { climbOrder.next = 0; });
// Second way to notice a winner, without the map: the player was at a finish line and now stands on the top step.
const FINISHES = [
    [[[-2496, 5930, -4676], [-2433, 6359, -4661]], PODIUM[0], (p) => panelWin("surf", p)], [[[1826, 4056, -196], [1838, 4312, -68]], PODIUM[0], (p) => panelWin("decathlon", p)],
    [[[1152, -1184, -16072], [1408, -928, -16000]], SJ_PODIUM[0], (p) => panelWin("sj", p)], [[[1088, -6720, -16064], [1600, -6208, -15872]], SJ_PODIUM[0], (p) => panelWin("sj", p)],
    ...[[[3845, -2847, 376], [3907, -2785, 472]], [[4962, -2848, 952], [5022, -2786, 1048]], [[5697, -1159, 272], [5759, -1097, 368]], [[4688, -2848, -80], [4736, -2800, 16]]].map((box) => [box, CLIMB_STEPS[0], climbWin]),
];
const lastSeen = new Map();
function updateWinners(pawns) {
    for (const pawn of pawns) {
        const slot = slotOf(pawn), o = pawn.GetAbsOrigin(), was = lastSeen.get(slot); lastSeen.set(slot, o); if (!was || Math.hypot(o.x - was.x, o.y - was.y, o.z - was.z) < 100) continue;
        const hit = FINISHES.find(([[lo, hi], [x, y, z]]) => Math.hypot(o.x - x, o.y - y) < 24 && Math.abs(o.z - z) < 48 && was.x > lo[0] - 120 && was.x < hi[0] + 120 && was.y > lo[1] - 120 && was.y < hi[1] + 120 && was.z > lo[2] - 150 && was.z < hi[2] + 150);
        if (hit) hit[2](pawn);
    }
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
// Low gravity button: everybody in the climb room falls with 40% of the normal gravity. The script pushes players in the air up a bit, every tick.
const CLIMB_ROOM = [[3640, -2900, -260], [5860, -802, 1500]], LOW_PUSH = 800 * 0.6 / 64, climb = { low: false, bhop: false };
function setLowGravity(on) { climb.low = on; setSign("climb_lowgrav", on ? 1 : 0); }
onInput("climb_lowgrav", () => safely("low gravity", () => setLowGravity(!climb.low)));
function updateLowGravity(pawns) {
    if (!climb.low) return;
    for (const pawn of pawns) if (!pawn.GetGroundEntity() && pawn.GetMoveType() === CSMoveType.WALK && touches(pawn, CLIMB_ROOM, 0)) { const v = pawn.GetAbsVelocity(); pawn.Teleport({ velocity: { x: v.x, y: v.y, z: v.z + LOW_PUSH } }); }
}

// Auto bhop: hold jump. Always in the surf rooms, in the climb room only when the button is on. The speed of the last moment in the air is kept.
const SURF_ROOMS = [[[1088, 3232, -520], [1232, 3744, -160]], [[-1280, 2816, -1380], [1088, 4576, 96]], [[-1280, 4576, -1990], [2496, 5664, -512]], [[1136, 5664, -1990], [2496, 6624, -1056]], [[-1280, 5664, -4080], [1136, 6624, -1056]], [[-2496, 5152, -5510], [48, 7136, -3392]]];
const JUMP_SPEED = 301.99, hops = new Map(); // slot -> { v: speed in the air, ticks: time on the ground, at: last hop }
function setBhop(on) { climb.bhop = on; setSign("climb_bhop", on ? 1 : 0); }
onInput("climb_bhop", () => safely("auto bhop", () => setBhop(!climb.bhop)));
function updateBhop(pawns, now) {
    for (const pawn of pawns) {
        const slot = slotOf(pawn), h = hops.get(slot);
        if (pawn.GetMoveType() !== CSMoveType.WALK || !(climb.bhop && touches(pawn, CLIMB_ROOM, 0) || SURF_ROOMS.some((box) => touches(pawn, box, 0)))) { hops.delete(slot); continue; }
        const v = pawn.GetAbsVelocity(); if (!pawn.GetGroundEntity()) { hops.set(slot, { v, ticks: 0, at: h?.at ?? 0 }); continue; }
        if (!h || now < h.at + 0.05) continue; // standing for a while: the first jump is the normal one
        if (++h.ticks > 4) { hops.delete(slot); continue; }
        if (!pawn.IsInputPressed(CSInputs.JUMP)) continue;
        const keep = Math.hypot(h.v.x, h.v.y) > Math.hypot(v.x, v.y) ? h.v : v; h.at = now; pawn.Teleport({ velocity: { x: keep.x, y: keep.y, z: JUMP_SPEED } });
    }
}

// ---------------------------------------------------------------- dodge course: everything that kills
function kill(pawn) { if (isPlayer(pawn)) hurt(pawn, 500); }
onInput("kill_touch", ({ activator: pawn }) => safely("kill", () => kill(pawn))); // green water, wrecking balls and toxic barrels of the map
const PIPES = [
    ...[2208, 2272, 2336, 2400, 2464, 2528].map((x) => [[x, 1504, -1024], [x + 32, 1536, -800]]), ...[2304, 2368, 2432, 2496, 2560, 2624].map((x) => [[x, 1696, -1024], [x + 32, 1728, -800]]),
    [[2176, 1344, -944], [2688, 1376, -912]], [[2656, 1344, -944], [2688, 1376, -800]], [[1824, 1696, -872], [2336, 1728, -840]],
    [[2632, 1470, -1024], [2687, 1560, -896]], [[2176, 1664, -1024], [2232, 1754, -896]], // green slabs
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
const SEAT = { x: 4204, y: 676 }, CAMERA = { position: { x: 4204, y: 702, z: -88 }, angles: { pitch: 0, yaw: 90, roll: 0 } }; // the player sits behind the camera, which sees the whole board
const rogue = { board: [], x: 3, y: 3, won: false, user: undefined, knife: false };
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
    if (tile === "$" && !rogue.won) { rogue.won = true; tell("secret_teleportation_template", "ForceSpawn"); }
    if (stay || ".'$".includes(tile)) {
        if (!stay) { b[rogue.x][rogue.y] = b[rogue.x][rogue.y] === "D" ? "'" : "."; b[x][y] = tile === "'" ? "D" : "@"; rogue.x = x; rogue.y = y; } // D = player in an open door
        if (rogueLasers()) rogueSetup();
    } else if (tile === "+") { b[x][y] = "'"; if (rogueLasers()) rogueSetup(); }
    else if (tile === "^") rogueSetup();
    rogueDraw();
}
function rogueLeave() {
    const pawn = rogue.user; rogue.user = undefined; if (!pawn?.IsValid()) return;
    safely("board camera off", () => pawn.GetCustomCamera().SetMode(CustomCameraMode.DISABLED));
    if (!pawn.IsAlive()) return;
    pawn.SetMoveType(CSMoveType.WALK);
    if (rogue.knife && !pawn.FindWeaponBySlot(CSGearSlot.KNIFE)) pawn.GiveNamedItem("weapon_knife", true);
}
function rogueEnter(pawn) {
    rogue.user = pawn; const o = pawn.GetAbsOrigin();
    pawn.Teleport({ position: { ...SEAT, z: o.z }, angles: { pitch: 0, yaw: 90, roll: 0 }, velocity: STILL }); pawn.SetMoveType(CSMoveType.NONE);
    const knife = pawn.FindWeaponBySlot(CSGearSlot.KNIFE); rogue.knife = !!knife; if (knife) pawn.DestroyWeapon(knife);
    safely("board camera", () => { const camera = pawn.GetCustomCamera(); camera.Teleport(CAMERA); camera.SetMode(CustomCameraMode.CONTROLLED); });
}
function rogueNewRound() { rogueLeave(); rogue.won = false; rogueSetup(); rogueDraw(); }
function updateRogue(pawns) {
    const user = rogue.user;
    if (user) {
        const o = user.IsValid() ? user.GetAbsOrigin() : STILL;
        if (!isPlayer(user) || Math.hypot(o.x - SEAT.x, o.y - SEAT.y) > 40 || user.WasInputJustPressed(CSInputs.USE)) return rogueLeave();
        for (const [key, dx, dy] of [[CSInputs.FORWARD, 0, -1], [CSInputs.BACK, 0, 1], [CSInputs.LEFT, -1, 0], [CSInputs.RIGHT, 1, 0], [CSInputs.ATTACK, 0, 0], [CSInputs.ATTACK2, 0, 0]]) if (user.WasInputJustPressed(key)) return rogueMove(dx, dy);
        return;
    }
    for (const pawn of pawns) if (pawn.GetTeamNumber() === 2 && pawn.WasInputJustPressed(CSInputs.USE) && touches(pawn, SCREEN) && facing(pawn, 0)) return rogueEnter(pawn);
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

// ---------------------------------------------------------------- HUD: one status line per player and the help card (custom_hud_layout "arcade_hud")
const hud = { status: new Map(), help: new Map() };
const hudEntity = () => { const e = Entities.FindByName("arcade_hud")[0]; return e?.IsValid() ? e : undefined; };
function setStatus(slot, text = "") {
    if ((hud.status.get(slot) ?? "") === text) return;
    const e = hudEntity(); if (!e) return;
    hud.status.set(slot, text); if (text) e.SetDialogVariableStringForPlayer(slot, "status", "text", text);
    e.SetHasClassForPlayer(slot, "status", "Hidden", !text);
}
function showHelp(slot, card, panel = "help", hint = "Press E: close") {
    const e = hudEntity(); if (!e) return; const write = (name, text) => e.SetDialogVariableStringForPlayer(slot, panel, name, text);
    if (card) { write("title", card.title); for (let i = 0; i < 6; i++) write(`line${i + 1}`, card.lines[i] ?? ""); write("hint", hint); }
    e.SetHasClassForPlayer(slot, panel, "Hidden", !card);
}
function resetHud() { for (const slot of hud.status.keys()) setStatus(slot); for (const slot of hud.help.keys()) { showHelp(slot); showHelp(slot, undefined, "page"); showHelp(slot, undefined, "board"); } hud.status.clear(); hud.help.clear(); }

// ---------------------------------------------------------------- teleport doors on the upper floor (surf and climb): terrorists go to the game, guards to the buttons
const DOORS = {
    surf: { boxes: [[[1464, 792, -160], [1544, 800, -32]], [[1416, 792, -512], [1592, 800, -312]]], to: { 2: "surf_start_tp_dest", 3: "surf_button_tpdest" } },
    climb: { boxes: [[[1464, -736, -160], [1544, -728, -32]], [[1416, -736, -512], [1592, -728, -312]]], to: { 2: "climb_t_tp_dest", 3: "climb_ct_tp_dest" } },
};
function setDoor(name, open) {
    DOORS[name].open = open; tell("entryhall_tp_" + name, open ? "Enable" : "Disable");
    setSign(name + "_tp_open", open ? 1 : 0); setSign(name + "_tp_close", open ? 0 : 1);
}
for (const name of Object.keys(DOORS)) for (const [word, open] of [["open", true], ["close", false]]) onInput(`door_${name}_tp_${word}`, () => safely("door", () => setDoor(name, open)));
function resetDoors() { for (const name of Object.keys(DOORS)) setDoor(name, false); }
function updateDoors(pawns) {
    for (const door of Object.values(DOORS)) if (door.open) for (const pawn of pawns) {
        if (!door.boxes.some((box) => touches(pawn, box)) || !once(pawn, "door", 1)) continue;
        const places = Entities.FindByName(door.to[pawn.GetTeamNumber()] ?? door.to[3]); if (!places.length) continue;
        const place = places[random(0, places.length - 1)]; pawn.Teleport({ position: place.GetAbsOrigin(), angles: place.GetAbsAngles(), velocity: STILL });
    }
}

// ---------------------------------------------------------------- escalators: the button stops and starts them again
const escalators = { escalator1: true, escalator2: true };
function setEscalator(name, on) { escalators[name] = on; tell(name + "_up", "SetSpeed", on ? 128 : 0); tell(name + "_down", "SetSpeed", on ? -128 : 0); }
for (const name of Object.keys(escalators)) onInput(name + "_toggle", () => safely("escalator", () => setEscalator(name, !escalators[name])));
function resetEscalators() { for (const name of Object.keys(escalators)) if (!escalators[name]) setEscalator(name, true); }

// ---------------------------------------------------------------- deathrace: the red squares and the beam with heavy gravity
const HOPS = [[2352, 4160], [2248, 4232], [2248, 4088]].map(([x, y]) => [[x, y, -172], [x + 48, y + 48, -164]]), HOP_START = { x: 2504, y: 4280, z: -167 };
const HEAVY = [[1825, 4056, -296], [2112, 4312, 96]], HEAVY_PULL = 800 * 19 / 64; // the original gravity there was 20 times normal: 19 more, per tick
const hopping = new Map();
function updateDeathrace(pawns, now) {
    for (const pawn of pawns) {
        const slot = slotOf(pawn), ground = !!pawn.GetGroundEntity();
        // Standing longer than 0.1 second on a red square sends you back: only a chain of jumps gets across.
        if (!ground || !HOPS.some((box) => touches(pawn, box))) hopping.delete(slot);
        else if (!hopping.has(slot)) hopping.set(slot, now);
        else if (now >= hopping.get(slot) + 0.1) { hopping.delete(slot); pawn.Teleport({ position: HOP_START, velocity: STILL }); }
        if (!ground && pawn.GetMoveType() === CSMoveType.WALK && touches(pawn, HEAVY)) { const v = pawn.GetAbsVelocity(); pawn.Teleport({ velocity: { x: v.x, y: v.y, z: Math.max(-2000, Math.min(0, v.z) - HEAVY_PULL) } }); }
    }
}

// ---------------------------------------------------------------- surf times: clock while surfing, times on the podium, records on the wall (kept between maps)
const RECORDS = "arcade surf 2", surfing = new Map(), seconds = (t) => t.toFixed(2) + "s";
const records = [0, 0, 0];
safely("load records", () => { const old = JSON.parse(Instance.GetSaveData() || "{}")[RECORDS]; if (Array.isArray(old)) old.forEach((t, i) => { if (i < 3 && t > 0) records[i] = t; }); });
function resetSurfTimes() { surfing.clear(); for (let i = 1; i <= 3; i++) tell("surf_timer_score" + i, "SetMessage", ""); records.forEach((t, i) => tell("surf_timer_record" + i, "SetMessage", t ? seconds(t) : "--------")); }
onInput("surf_timer_start", ({ activator: pawn }) => safely("surf timer", () => { if (isPlayer(pawn)) surfing.set(slotOf(pawn), Instance.GetGameTime()); }));
PANELS.surf.won = (pawn, place) => {
    const slot = slotOf(pawn), start = surfing.get(slot); surfing.delete(slot); if (start === undefined) return;
    const time = Instance.GetGameTime() - start, level = shown.surf_difficulty_sign ?? 0; setStatus(slot, "Your time: " + seconds(time)); later(6, () => setStatus(slot));
    if (place < 3) tell("surf_timer_score" + (place + 1), "SetMessage", seconds(time));
    if (records[level] && time >= records[level]) return;
    records[level] = time; tell("surf_timer_record" + level, "SetMessage", seconds(time));
    safely("save records", () => { let all = {}; try { all = JSON.parse(Instance.GetSaveData() || "{}"); } catch { /* unreadable: start again */ } delete all["arcade surf 1"]; all[RECORDS] = records; /* 1 held a time of a test with bots */ Instance.SetSaveData(JSON.stringify(all)); });
};
let surfHud = 0; // the speed on the screen changes 10 times per second, that is enough to read
function updateSurfTimes(pawns, now) {
    for (const [slot, start] of surfing) {
        const pawn = pawns.find((p) => slotOf(p) === slot), o = pawn?.GetAbsOrigin();
        if (!pawn || o.y < 2600 || o.x > 2600 || touches(pawn, [[1100, 3300, -520], [1400, 3680, -200]])) { surfing.delete(slot); setStatus(slot); } // dead, gone or back at the start
        else if (now >= surfHud) setStatus(slot, `Time: ${Math.floor(now - start)}s   |   Speed: ${Math.round(speed2d(pawn))}`);
    }
    if (now >= surfHud) surfHud = now + 0.1;
}

// ---------------------------------------------------------------- secret bombs: whoever carries one gets decoys with a power
const POWERS = { secret_teleportation_c4: "teleport", secret_concussion_c4: "blast" }, DEAGLE_SPOT = { x: 4728, y: 2384 };
const DANCERS = [["secret_teleportation", 16, 110], ["secret_concussion", 10, 110], ["secret_flight", 12, 110], ["secret_grab", 20, 60], ["secret_lunge", 34, 110, 10]]; // name, pictures, height above the bomb, pictures per second
const powers = { has: new Map(), decoys: [], next: 0, dance: 0, blast: false };
function resetPowers() { powers.has.clear(); powers.decoys = []; powers.next = 0; powers.blast = false; }
function givePower(pawn, power) {
    const slot = slotOf(pawn), mine = powers.has.get(slot) ?? new Set(); if (mine.has(power)) return;
    mine.add(power); powers.has.set(slot, mine); powers.next = 0;
    setStatus(slot, power === "teleport" ? "Secret power: your decoys teleport you" : "Secret power: your decoys blast players away"); later(8, () => setStatus(slot));
}
// CS2 erases the name of a weapon when somebody takes it (measured). Remember it, so a dropped secret still works for the next player.
const weaponNames = new Map();
Instance.OnWeaponPickup(({ weapon }) => safely("pickup", () => {
    if (!weapon?.IsValid()) return; const own = weapon.GetEntityName(); if (POWERS[own] || SECRETS[own]) weaponNames.set(weapon, own);
    const name = weaponNames.get(weapon), power = POWERS[name], other = SECRETS[name], pawn = weapon?.GetOwner(); if (!isPlayer(pawn)) return; if (power) givePower(pawn, power); if (other) takeSecret(other[0], other[1], pawn, weapon);
}));
Instance.OnGrenadeThrow(({ weapon, projectile }) => safely("decoy", () => {
    const pawn = weapon?.GetOwner(); if (!isPlayer(pawn) || !/decoy/.test(projectile.GetClassName()) || !powers.has.has(slotOf(pawn))) return;
    powers.decoys.push({ pawn, projectile, thrown: Instance.GetGameTime(), still: 0 });
}));
function useDecoy({ pawn, projectile }) {
    const o = projectile.GetAbsOrigin(), mine = powers.has.get(slotOf(pawn)); projectile.Remove(); if (!mine || !pawn.IsAlive()) return;
    if (mine.has("teleport")) {
        const from = pawn.GetAbsOrigin(), to = { x: o.x, y: o.y, z: o.z + 0.5 }, room = Instance.TraceBox({ start: { ...to, z: to.z + 2 }, end: { ...to, z: to.z + 3 }, mins: { x: -16, y: -16, z: 0 }, maxs: { x: 16, y: 16, z: 70 }, ignoreEntity: pawn, ignorePlayers: true });
        playAt("secret_teleportation_sound", pawn);
        if (!room.startedInSolid) pawn.Teleport({ position: to, velocity: STILL }); else pawn.Teleport({ position: from, velocity: STILL }); // too close to a wall: stay
    }
    if (mine.has("blast")) {
        for (const e of Entities.FindByName("secret_concussion_sound")) { e.Teleport({ position: o }); e.FireInput({ input: "StartSound" }); }
        for (const other of alivePawns()) {
            if (other !== pawn && other.GetTeamNumber() === pawn.GetTeamNumber()) continue;
            const p = other.GetAbsOrigin(), d = { x: p.x - o.x, y: p.y - o.y, z: p.z + 36 - o.z }, far = Math.hypot(d.x, d.y, d.z); if (far > 512 || far < 0.01) continue;
            other.Teleport({ velocity: { x: d.x / far * 600, y: d.y / far * 600, z: Math.max(300, d.z / far * 600) } });
        }
    }
}
function updatePowers(pawns, now) {
    // Secret: leave a Deagle on the floor below the small picture of one.
    if (!powers.blast && pawns.some((p) => p.GetTeamNumber() === 2 && Math.hypot(p.GetAbsOrigin().x - DEAGLE_SPOT.x, p.GetAbsOrigin().y - DEAGLE_SPOT.y) < 140)) for (const gun of Entities.FindByClass("weapon_deagle")) {
        const o = gun.GetAbsOrigin(); if (gun.GetOwner() || Math.hypot(o.x - DEAGLE_SPOT.x, o.y - DEAGLE_SPOT.y) > 48 || o.z < -175 || o.z > -100) continue;
        powers.blast = true; tell("secret_concussion_template", "ForceSpawn"); break;
    }
    if (now >= powers.next) { // the original gave a new decoy every 5 seconds
        powers.next = now + 5;
        for (const pawn of pawns) if (powers.has.has(slotOf(pawn)) && !pawn.FindWeapon("weapon_decoy")) pawn.GiveNamedItem("weapon_decoy", false);
    }
    for (const decoy of [...powers.decoys]) {
        const { projectile, pawn } = decoy, drop = () => powers.decoys.splice(powers.decoys.indexOf(decoy), 1);
        if (!projectile.IsValid() || !pawn.IsValid()) { drop(); continue; }
        const v = projectile.GetAbsVelocity(); if (now < decoy.thrown + 0.3 || Math.hypot(v.x, v.y, v.z) > 3) { decoy.still = 0; continue; }
        if (!decoy.still) decoy.still = now; else if (now >= decoy.still + 0.1) { drop(); useDecoy(decoy); }
    }
}
function updateDancers(now) { // a dancing picture above each secret bomb: 15 pictures per second, turning slowly
    for (const [name, frames, up, rate = 15] of DANCERS) {
        const frame = Math.floor(now * rate), step = frame !== Math.floor(powers.dance * rate);
        const picture = Entities.FindByName(name + "_character")[0]; if (!picture?.IsValid()) continue;
        const bomb = Entities.FindByName(name === "secret_grab" || name === "secret_lunge" ? name + "_item" : name + "_c4")[0]; if (!bomb?.IsValid()) { picture.Remove(); continue; }
        const o = bomb.GetAbsOrigin(); picture.Move({ position: { x: o.x, y: o.y, z: o.z + up }, angles: { pitch: 0, yaw: now * 100 % 360, roll: 0 } });
        if (step) picture.FireInput({ input: "Skin", value: frame % frames });
    }
    powers.dance = now;
}

// ---------------------------------------------------------------- cell games: lasers, no jumping, swimming, and the rewards of cellrewards.nut
const LASER_ROOM = [[-576, 1040, -704], [-68, 2048, -448]], LASER_BACK = [[-450, 1074, -678, 90], [-194, 1862, -678, 270]]; // both starts: x, y, z, yaw
const LASER_BODY = { half: 8, feet: 6, head: 2 }; // what a laser can hit: half width, free space under the feet, space above the eyes
const LASERS = [ // from the 36 beams of the original
    [[-326.0, 1196.0, -663.1], [-574.0, 1196.0, -663.1]], [[-326.0, 1774.0, -631.1], [-574.0, 1774.0, -631.1]], [[-326.0, 1288.0, -658.0], [-574.0, 1288.0, -614.0]], [[-326.0, 1288.0, -614.0], [-574.0, 1288.0, -658.0]],
    [[-326.0, 1288.0, -600.0], [-574.0, 1288.0, -600.0]], [[-326.0, 1372.0, -663.1], [-574.0, 1372.0, -663.1]], [[-326.0, 1426.0, -663.1], [-574.0, 1426.0, -663.1]], [[-326.0, 1774.0, -663.1], [-575.0, 2047.0, -663.1]],
    [[-326.0, 1774.0, -606.0], [-574.0, 1774.0, -606.0]], [[-322.0, 1794.0, -628.0], [-322.0, 1956.0, -694.0]], [[-322.0, 1794.0, -657.0], [-322.0, 2042.0, -634.0]], [[-322.0, 1794.0, -599.0], [-322.0, 2042.0, -599.0]],
    [[-70.0, 1612.0, -631.1], [-318.0, 1612.0, -631.1]], [[-70.0, 1196.0, -654.1], [-318.0, 1196.0, -654.1]], [[-70.0, 1196.0, -622.1], [-318.0, 1196.0, -622.1]], [[-70.0, 1196.0, -590.1], [-318.0, 1196.0, -590.1]],
    [[-70.0, 1196.0, -558.1], [-318.0, 1196.0, -558.1]], [[-70.0, 1612.0, -606.0], [-318.0, 1612.0, -606.0]], [[-208.0, 1140.0, -688.0], [-318.0, 1140.0, -560.1]], [[-208.0, 1164.0, -690.0], [-318.0, 1164.0, -562.1]],
    [[-208.0, 1116.0, -688.0], [-318.0, 1116.0, -560.1]], [[-70.0, 1356.0, -646.1], [-318.0, 1356.0, -646.1]], [[-70.0, 1484.0, -646.1], [-318.0, 1484.0, -646.1]], [[-70.0, 1096.0, -631.1], [-318.0, 1096.0, -631.1]],
    [[-70.0, 1096.0, -590.1], [-318.0, 1096.0, -590.1]], [[-70.0, 1096.0, -558.1], [-318.0, 1096.0, -558.1]], [[-70.0, 1096.0, -526.1], [-318.0, 1096.0, -526.1]], [[-70.0, 1096.0, -494.1], [-318.0, 1096.0, -494.1]],
    [[-70.0, 1740.0, -646.1], [-318.0, 1740.0, -646.1]], [[-328.0, 1484.0, -631.1], [-576.0, 1484.0, -631.1]], [[-328.0, 1484.0, -606.0], [-576.0, 1484.0, -606.0]], [[-328.0, 1586.0, -663.1], [-576.0, 1586.0, -663.1]],
    [[-328.0, 1640.0, -663.1], [-576.0, 1640.0, -663.1]], [[-328.0, 1694.0, -663.1], [-576.0, 1694.0, -663.1]], [[-70.0, 1064.0, -631.1], [-318.0, 1064.0, -631.1]], [[-70.0, 1658.0, -646.1], [-318.0, 1658.0, -646.1]],
];
const NO_JUMP = [[-2912, 176, -1728], [-768, 1088, -631]], noJump = new Map(); // slot -> until when the jump is held down
const POOL = [[-1976, -568, -1216], [-768, -224, -712]], SWIM_SPEED = 200;
const GOALS = [ // the end of each cell game
    [[153, -2111, -320], [215, -2049, -242]], [[-374, -1885, -528], [-312, -1823, -450]], [[-1979, -568, -1216], [-1971, -224, -704]], [[-4351, -1449, -6656], [-4289, -1387, -6639]], [[-2711, 785, -1304], [-2633, 863, -1226]],
    [[269, 983, -542], [299, 1013, -464]], [[452, 924, -512], [956, 1002, -447]], [[-320, 1024, -691], [-68, 1040, -613]], [[587, -2111, -496], [649, -2049, -418]],
];
const TO_ARMORY = [3863, 1208, 129], TO_MAP = [[3731, -846, 609], [3090, 4494, -511], [2961, -2241, -512], [5742, 782, 193]];
const cells = { open: false, won: new Set(), armory: 0, map: 0, guns: 0, armor: 3, pistols: [] };
function resetCells() {
    const roll = (two, one) => (Math.random() < two ? 2 : Math.random() < one ? 1 : 0); // odds of the original
    cells.open = false; cells.won.clear(); noJump.clear(); cells.armory = roll(1 / 16, 1 / 4); cells.map = roll(1 / 16, 11 / 16); cells.guns = roll(1 / 16, 0.626); cells.armor = 3; cells.pistols = ["glock", "p250", "hkp2000"];
    tell("cell_lasers_beams", "Enable");
}
onInput("cells_opened", () => safely("cells opened", () => { cells.open = true; tell("cell_lasers_beams", "Disable"); }));
function boxHitsLine(lo, hi, a, b) { // does the line a-b go through the box?
    let from = 0, to = 1;
    for (let k = 0; k < 3; k++) {
        const d = b[k] - a[k]; if (Math.abs(d) < 1e-6) { if (a[k] < lo[k] || a[k] > hi[k]) return false; continue; }
        const t = [(lo[k] - a[k]) / d, (hi[k] - a[k]) / d].sort((x, y) => x - y); from = Math.max(from, t[0]); to = Math.min(to, t[1]); if (from > to) return false;
    }
    return true;
}
function rewardCell(pawn) {
    cells.won.add(slotOf(pawn)); const to = ([x, y, z]) => pawn.Teleport({ position: { x, y, z }, angles: { pitch: 0, yaw: 0, roll: 0 }, velocity: STILL }); let text;
    if (cells.armory > 0) { cells.armory--; to(TO_ARMORY); text = "a way into the armory"; }
    else if (cells.map > 0) { cells.map--; to(TO_MAP[random(0, 3)]); text = "you are out of the cells"; }
    else if (cells.guns > 0) { cells.guns--; pawn.GiveNamedItem("weapon_" + cells.pistols.splice(random(0, cells.pistols.length - 1), 1)[0], true); text = "a pistol"; }
    else { pawn.GiveNamedItem("weapon_decoy", false); text = "a decoy"; if (cells.armor > 0) { cells.armor--; pawn.SetArmor(100); text += " and armor"; } }
    say(pawn, "Cell game finished: " + text);
}
function say(pawn, text, time = 6) { const slot = slotOf(pawn); setStatus(slot, text); later(time, () => { if (hud.status.get(slot) === text) setStatus(slot); }); }
function updateCells(pawns, now) {
    for (const pawn of pawns) {
        const slot = slotOf(pawn), o = pawn.GetAbsOrigin(); if (o.x > 960) continue; // everything here is west of the hall
        if (!cells.open && touches(pawn, LASER_ROOM)) {
            // a slim body instead of the 32 wide player box. The eyes give the real height while crouching down or up
            const lo = [o.x - LASER_BODY.half, o.y - LASER_BODY.half, o.z + LASER_BODY.feet], hi = [o.x + LASER_BODY.half, o.y + LASER_BODY.half, pawn.GetEyePosition().z + LASER_BODY.head], hit = LASERS.find(([a, b]) => boxHitsLine(lo, hi, a, b));
            if (hit) { const [x, y, z, yaw] = LASER_BACK[(hit[0][0] + hit[1][0]) / 2 < -321 ? 0 : 1]; pawn.Teleport({ position: { x, y, z }, angles: { pitch: 0, yaw, roll: 0 }, velocity: STILL }); continue; }
        }
        if (now < (noJump.get(slot) ?? -1)) { const v = pawn.GetAbsVelocity(); if (v.z > 0) pawn.Teleport({ velocity: { x: v.x, y: v.y, z: -20 } }); }
        if (touches(pawn, POOL, 0) && o.z + 40 < POOL[1][2] && pawn.GetMoveType() === CSMoveType.WALK) swim(pawn, o);
        if (!cells.open && !cells.won.has(slot) && GOALS.some((box) => touches(pawn, box))) rewardCell(pawn);
    }
}
function aim(pawn) { const a = pawn.GetEyeAngles(), r = Math.PI / 180, flat = Math.cos(a.pitch * r); return { x: flat * Math.cos(a.yaw * r), y: flat * Math.sin(a.yaw * r), z: -Math.sin(a.pitch * r) }; }
function swim(pawn, o) { // CS2 water can't be swum in here, so the script moves the player: W A S D along the view, jump = up, crouch = down
    const key = (k) => (pawn.IsInputPressed(k) ? 1 : 0), f = aim(pawn), yaw = pawn.GetEyeAngles().yaw * Math.PI / 180, v = pawn.GetAbsVelocity();
    const ahead = key(CSInputs.FORWARD) - key(CSInputs.BACK), side = key(CSInputs.RIGHT) - key(CSInputs.LEFT), up = key(CSInputs.JUMP) - key(CSInputs.DUCK);
    const want = { x: f.x * ahead + Math.sin(yaw) * side, y: f.y * ahead - Math.cos(yaw) * side, z: f.z * ahead + up }, long = Math.hypot(want.x, want.y, want.z), k = long > 0 ? SWIM_SPEED / long : 0;
    const go = (is, to) => is + (to - is) * 0.12; let z = go(v.z, long > 0 ? want.z * k : -20) + 800 / 64;
    if (up > 0 && o.z + 60 > POOL[1][2]) z = 300; // at the surface: out of the water
    else if (pawn.GetGroundEntity() && want.z > 0.1) z = Math.max(z, 160);
    pawn.Teleport({ velocity: { x: go(v.x, want.x * k), y: go(v.y, want.y * k), z } });
}

// ---------------------------------------------------------------- secrets: weapons and bombs with a power, for whoever carries them
const SECRETS = {
    secret_lunge_item: ["lunge", "Left click: lunge forward"], secret_flight_c4: ["flight", "You fly where you look. Right click: on / off"], secret_grab_item: ["grab", "Right click, or A + D together: grab a player"],
    secret_compass_c4: ["compass", "Follow the arrow and stand on the spot for 3 seconds"], secret_car_item: ["car", "You drive! Much faster while you are on the ground"], poison_item: ["poison", "Left click: poison the nearest enemy"], lightning_item: ["lightning", "Left click: lightning on nearby enemies"],
    rocket_jump_gun: ["rocket", "Shoot the floor: rocket jump"], secret_sj_item: ["glow", "You glow"], fidgetspinner_item: ["fidget", "Run to spin it"],
};
const carry = new Map(), poisoned = new Map(), gear = new Map(), exo = new Set(), secret = { lightning: 0, compass: false, spin: 0, next: 0, taken: new Set(), models: [], swirls: {} };
const ROOMS = [[1152, -612, 3648, 800], [-564, -564, 448, 504], [1536, -2287, 3072, -800], [3712, -736, 5760, 800], [4000, 864, 4736, 2400], [1152, 2528, 3136, 4512], [1152, 864, 3936, 2400], [3712, -2848, 4672, -800], [4672, -1824, 5760, -800]];
const DZ = [["parachute", 1864, 1088, -112], ["parachute", 3096, 2624, -504], ["exojump", 1864, 982, -104], ["exojump", 3618, -575, -504], ["helmet", 4709, -817, 616]];
const DZ_TEXT = { parachute: "Parachute: hold E while you fall", exojump: "Exojump: crouch and jump for a very high jump", helmet: "Armor and helmet" };
const same = (a, b) => !!a && !!b && slotOf(a) === slotOf(b), distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
const inMinigame = (pawn) => SJ_AREAS.some((box) => touches(pawn, box, 0)) || blob.on && inBlob(pawn);
function resetSecrets() { for (const b of bolts) b.pieces.forEach(unpiece); bolts.length = 0; for (const [kind, c] of carry) safely("secret end", () => dropSecret(kind, c)); carry.clear(); poisoned.clear(); gear.clear(); exo.clear(); Object.assign(secret, { lightning: 0, compass: false, spin: 0, next: 0 });
    // resetPieces removes the old models right after this; the next tick makes new ones. Show the words again.
    for (const w of [...weaponNames.keys()]) if (!w.IsValid()) weaponNames.delete(w);
    secret.taken = new Set(); secret.swirls = {}; secret.models = []; DZ.forEach((_, i) => tell("dz_item" + i, "Enable"));
}
function takeSecret(kind, hint, pawn, weapon) {
    const old = carry.get(kind); if (old) dropSecret(kind, old); const now = Instance.GetGameTime(), c = { pawn, weapon, ready: now + 0.5, next: now }; carry.set(kind, c);
    if (kind === "flight") { c.on = true; c.ready = now; }
    if (kind === "compass" && !secret.compass && !secret.target) newTarget();
    if (kind === "car") Entities.FindByName("secret_car_model")[0]?.SetParent(undefined);
    if (kind === "glow") c.disc = piece("disc", pawn.GetAbsOrigin(), 0, 5);
    say(pawn, hint, 8);
}
function dropSecret(kind, c) {
    if (kind === "glow") { unpiece(c.disc); if (c.pawn.IsValid()) { c.pawn.Unglow(); c.pawn.SetColor({ r: 255, g: 255, b: 255, a: 255 }); } }
    if (kind === "car") { const car = Entities.FindByName("secret_car_model")[0]; if (car?.IsValid() && c.weapon.IsValid()) { const o = c.weapon.GetAbsOrigin(); car.Teleport({ position: { x: o.x, y: o.y, z: o.z - 5 } }); car.SetParent(c.weapon); } }
}
function newTarget() { const [x0, y0, x1, y1] = ROOMS[random(0, ROOMS.length - 1)]; secret.target = { x: x0 + Math.random() * (x1 - x0), y: y0 + Math.random() * (y1 - y0) }; }
function enemiesNear(from, reach, team, skip = []) { return alivePawns().filter((p) => p.GetTeamNumber() !== team && !skip.some((s) => same(s, p)) && distance(from, p.GetAbsOrigin()) <= reach).sort((a, b) => distance(from, a.GetAbsOrigin()) - distance(from, b.GetAbsOrigin())); }
function strike(pawn, damage, attacker) { // always the whole damage: armor or a protection right after the spawn would eat it. Gives back the health that was lost
    const before = pawn.GetHealth(); pawn.TakeDamage({ damage, damageTypes: CSDamageTypes.GENERIC, damageFlags: CSDamageFlags.IGNORE_ARMOR, attacker });
    if (isPlayer(pawn) && pawn.GetHealth() > before - damage) { if (before > damage) pawn.SetHealth(before - damage); else pawn.Kill(); }
    return Math.min(before, damage);
}
function throwPlayer(pawn, dir, speed) { pawn.Teleport({ velocity: { x: dir.x * speed, y: dir.y * speed, z: dir.z * speed + 10 } }); }
const CAR_SPEED = 380; // walking is 250, the original car 350
// Lightning bolt: pieces of 64 units from one player to the other, laid again 12 times a second so that it flickers. env_beam crashes CS2.
const bolts = [], BOLT_TIME = 1.2, chest = (p) => { const o = p.GetAbsOrigin(); return { x: o.x, y: o.y, z: o.z + 50 }; };
function addBolt(from, to, now) { bolts.push({ from, to, a: chest(from), b: chest(to), until: now + BOLT_TIME, next: now, pieces: [] }); }
function updateBolts(now) {
    for (const bolt of [...bolts]) {
        if (now >= bolt.until) { bolt.pieces.forEach(unpiece); bolts.splice(bolts.indexOf(bolt), 1); continue; } if (now < bolt.next) continue;
        bolt.next = now + 0.08; if (isPlayer(bolt.from)) bolt.a = chest(bolt.from); if (isPlayer(bolt.to)) bolt.b = chest(bolt.to);
        const { a, b } = bolt, n = bolt.count ??= Math.min(16, Math.max(1, Math.round(distance(a, b) / 64))), at = (i) => { const j = i > 0 && i < n ? 14 : 0, q = (k) => a[k] + (b[k] - a[k]) * i / n + between(-j, j); return { x: q("x"), y: q("y"), z: q("z") }; };
        for (let i = 0, p = at(0); i < n; i++) {
            const q = at(i + 1), x = q.x - p.x, y = q.y - p.y, z = q.z - p.z, angles = { pitch: -Math.atan2(z, Math.hypot(x, y)) * 180 / Math.PI, yaw: Math.atan2(y, x) * 180 / Math.PI, roll: random(0, 3) * 90 }, scale = Math.max(0.1, Math.hypot(x, y, z) / 64);
            if (bolt.pieces[i]?.IsValid()) { bolt.pieces[i].Teleport({ position: p, angles }); bolt.pieces[i].SetModelScale(scale); } else bolt.pieces[i] = piece("bolt", p, i % 3 === 2 ? 1 : 0, scale, angles);
            p = q;
        }
    }
}
const POWER = {
    lunge(c, now) {
        if (c.pawn.WasInputJustPressed(CSInputs.ATTACK) && now >= c.ready && !inMinigame(c.pawn)) { c.ready = now + 3; throwPlayer(c.pawn, aim(c.pawn), 900); }
        if (now >= c.next) { c.next = now + 0.5; say(c.pawn, now >= c.ready ? "Lunge ready!" : `${Math.ceil(c.ready - now)}s until lunge ready`, 2); }
    },
    flight(c, now) {
        const p = c.pawn, o = p.GetAbsOrigin(), off = inMinigame(p) || o.x > 2176 && o.x < 2688 && o.y > -1824 && o.y < 3744 && o.z < -800;
        if (p.WasInputJustPressed(CSInputs.ATTACK2) && now >= c.ready && !off) { c.ready = now + 6; c.on = !c.on; c.next = now; say(p, c.on ? "Flight on" : "Flight off", 3); }
        if (off) c.on = false; if (!c.on) return;
        if (now >= c.next) { c.next = now + 2; throwPlayer(p, aim(p), 600); }
        else if (!p.GetGroundEntity() && p.GetMoveType() === CSMoveType.WALK) { const v = p.GetAbsVelocity(); p.Teleport({ velocity: { x: v.x, y: v.y, z: v.z + 800 * 0.99 / 64 } }); }
    },
    grab(c) {
        const p = c.pawn, both = p.IsInputPressed(CSInputs.LEFT) && p.IsInputPressed(CSInputs.RIGHT), e = p.GetEyePosition(), f = aim(p), at = { x: e.x + f.x * 64, y: e.y + f.y * 64, z: e.z + f.z * 64 - 32 };
        const pressed = p.WasInputJustPressed(CSInputs.ATTACK2) || both && !c.both; c.both = both;
        if (pressed) c.held = c.held ? undefined : alivePawns().filter((q) => !same(q, p) && distance(at, q.GetAbsOrigin()) < 96).sort((a, b) => distance(at, a.GetAbsOrigin()) - distance(at, b.GetAbsOrigin()))[0];
        if (!c.held) return; if (!isPlayer(c.held)) { c.held = undefined; return; }
        const o = c.held.GetAbsOrigin(); if (distance(at, o) > 512) { c.held = undefined; return; }
        c.held.Teleport({ velocity: { x: (at.x - o.x) * 10, y: (at.y - o.y) * 10, z: (at.z - o.z) * 10 } });
    },
    compass(c, now) {
        if (secret.compass || now < c.next) return; c.next = now + 0.1; const o = c.pawn.GetAbsOrigin(), dx = secret.target.x - o.x, dy = secret.target.y - o.y, far = Math.hypot(dx, dy);
        if (far > 64) { c.stand = undefined; const turn = ((Math.atan2(dy, dx) * 180 / Math.PI - c.pawn.GetEyeAngles().yaw) % 360 + 360) % 360; setStatus(slotOf(c.pawn), "Compass: " + "↑↖←↙↓↘→↗"[Math.round(turn / 45) % 8]); return; }
        c.stand ??= now; if (now < c.stand + 3) { setStatus(slotOf(c.pawn), "Stand here: " + Math.ceil(c.stand + 3 - now)); return; }
        secret.compass = true; Entities.FindByName("rocketjump_template")[0]?.ForceSpawn({ x: o.x, y: o.y, z: o.z + 32 }, { pitch: 0, yaw: 0, roll: 0 }); say(c.pawn, "Secret found!");
    },
    poison(c, now) {
        if (!c.pawn.WasInputJustPressed(CSInputs.ATTACK) || now < c.ready) return; const [victim] = enemiesNear(c.pawn.GetAbsOrigin(), 1024, c.pawn.GetTeamNumber()); if (!victim) return;
        c.ready = now + 5; const old = poisoned.get(slotOf(victim)); poisoned.set(slotOf(victim), { pawn: victim, by: c.pawn, left: 5, next: old?.next ?? now + 1 });
    },
    lightning(c, now) {
        if (c.charging && now >= c.next) { c.next = now + 0.5; if (now >= c.ready) c.charging = false; say(c.pawn, c.charging ? `${Math.ceil(c.ready - now)}s until lightning ready` : "Lightning ready! Left click", 2); }
        if (!c.pawn.WasInputJustPressed(CSInputs.ATTACK) || now < c.ready) return; const team = c.pawn.GetTeamNumber(), [victim] = enemiesNear(c.pawn.GetAbsOrigin(), 1024, team); if (!victim) { say(c.pawn, "No enemy is close enough for lightning", 2); return; }
        c.ready = now + 10; c.charging = true; c.next = now + 3; const more = enemiesNear(victim.GetAbsOrigin(), 512, team, [victim]).slice(0, 4); playAt("lightning_sound1", c.pawn); playAt("lightning_sound2", victim);
        addBolt(c.pawn, victim, now); for (const p of more) addBolt(victim, p, now);
        let total = 0; for (const p of [victim, ...more]) { const lost = strike(p, p === victim ? 20 : 10, c.pawn); total += lost; if (isPlayer(p)) say(p, `You were hit by lightning! -${lost} health`, 2); } say(c.pawn, `Lightning hit ${more.length + 1} player${more.length ? "s" : ""}: ${total} damage`, 3);
    },
    // Faster, and the car goes with the player. CS2 has no player_speedmod. The push must be complete every tick: a part of it was eaten by the ground friction.
    // A pushed player counts as in the air for a tick and can not climb steps: when the car hardly moved, normal walking gets 0.2 seconds.
    car(c, now) {
        const p = c.pawn, o = p.GetAbsOrigin(), yaw = p.GetEyeAngles().yaw; Entities.FindByName("secret_car_model")[0]?.Move({ position: { x: o.x, y: o.y, z: o.z + 1 }, angles: { pitch: 0, yaw: yaw + 90, roll: 0 } });
        const was = c.pushed; c.pushed = undefined; if (was && Math.hypot(o.x - was.x, o.y - was.y) < CAR_SPEED * (now - was.now) * 0.4) c.wait = now + 0.2;
        const key = (k) => (p.IsInputPressed(k) ? 1 : 0), a = key(CSInputs.FORWARD) - key(CSInputs.BACK), s = key(CSInputs.RIGHT) - key(CSInputs.LEFT), r = yaw * Math.PI / 180;
        if (!a && !s || now < (c.wait ?? 0) || !p.GetGroundEntity() || key(CSInputs.JUMP) || p.IsDucked() || key(CSInputs.WALK)) return;
        const x = Math.cos(r) * a + Math.sin(r) * s, y = Math.sin(r) * a - Math.cos(r) * s, k = CAR_SPEED / Math.hypot(x, y); p.Teleport({ velocity: { x: x * k, y: y * k, z: p.GetAbsVelocity().z } }); c.pushed = { x: o.x, y: o.y, now };
    },
    glow(c, now) { // you can't see your own outline, so the player is coloured too and stands on a light disc
        const o = c.pawn.GetAbsOrigin(); if (c.disc?.IsValid()) c.disc.Move({ position: { x: o.x, y: o.y, z: o.z + 1 } }); if (now < c.next) return;
        c.next = now + 0.5; c.step = ((c.step ?? 2) + 1) % 3; const strong = [0, 1, 2].map((k) => (k === [1, 0, 2][c.step] ? 255 : random(0, 120))), color = { r: strong[0], g: strong[1], b: strong[2], a: 255 };
        c.pawn.Glow(color); c.pawn.SetColor(color); if (c.disc?.IsValid()) paint(c.disc, c.step); // disc skins: green, red, blue
    },
    fidget(c, now) { if (now >= c.next) { c.next = now + 0.5; secret.spin = Math.min(1, Math.max(0, secret.spin + (speed2d(c.pawn) > 194 ? 0.1 : -0.05))); tell("fidgetspinner_model", "SetSpeed", secret.spin); } },
    rocket(c, now) { // like the original: it reacts to the attack button, 0.7 s between jumps
        if (!c.pawn.WasInputJustPressed(CSInputs.ATTACK) || now < c.next || c.pawn.GetActiveWeapon() !== c.weapon) return;
        c.next = now + 0.7; const f = aim(c.pawn), v = c.pawn.GetAbsVelocity(); c.pawn.Teleport({ velocity: { x: v.x - f.x * 600, y: v.y - f.y * 600, z: v.z - f.z * 600 } }); playAt("rocketjump_sound", c.pawn);
    },
};
onInput("secret_lightning", () => { secret.lightning = Instance.GetGameTime() + 22; }); // the button far away opens the hidden spot for 22 seconds
onInput("secret_car", () => safely("secret car", () => { for (const n of ["secret_car_model_static", "secret_car_brush"]) tell(n, "Kill"); const item = Entities.FindByName("secret_car_item")[0]; if (item?.IsValid()) item.Teleport({ position: { x: -63.2, y: -275.2, z: -698.6 }, velocity: STILL }); }));
function updateSecrets(pawns, now) {
    if (bolts.length) safely("lightning bolt", () => updateBolts(now));
    for (const [kind, c] of [...carry]) {
        if (!c.weapon.IsValid() || !isPlayer(c.pawn) || !same(c.weapon.GetOwner(), c.pawn)) { carry.delete(kind); dropSecret(kind, c); if (kind === "compass" && c.pawn.IsValid()) setStatus(slotOf(c.pawn)); continue; }
        safely("secret " + kind, () => POWER[kind](c, now));
    }
    for (const [slot, p] of [...poisoned]) {
        if (!isPlayer(p.pawn) || p.left <= 0) { poisoned.delete(slot); continue; } if (now < p.next) continue;
        p.next = now + 1; p.left--; say(p.pawn, "You are poisoned!", 2); strike(p.pawn, 3, p.by.IsValid() ? p.by : undefined);
    }
    if (now < secret.lightning && pawns.some((p) => touches(p, [[1164, 2704, -336], [1165, 2706, -334]]))) { secret.lightning = 0; tell("lightning_item_template", "ForceSpawn"); }
    // Danger Zone items: the entities do not exist in CS2, so a model and a still word mark the place. E takes it, one player per round.
    DZ.forEach(([kind, x, y, z], i) => { if (!secret.taken.has(i) && !secret.models[i]?.IsValid()) secret.models[i] = piece(kind, { x, y, z }, 0); });
    // Coloured swirl above the two gift weapons, until somebody takes the weapon
    for (const [name, skin] of [["secret_sprite_weapon2", 0], ["secret_sprite_weapon", 1]]) {
        const gun = Entities.FindByName(name)[0], old = secret.swirls[name]; if (old === null) continue;
        if (!gun?.IsValid()) { if (old) { unpiece(old); secret.swirls[name] = undefined; } continue; }
        if (gun.GetOwner()) { unpiece(old); secret.swirls[name] = null; continue; }
        const o = gun.GetAbsOrigin(), place = { x: o.x, y: o.y, z: o.z + 48 }, swirl = old?.IsValid() ? old : secret.swirls[name] = piece("swirl", place, skin);
        swirl.Move({ position: place, angles: { pitch: now * 42 % 360, yaw: now * 180 % 360, roll: 0 } });
    }
    for (const pawn of pawns) {
        const slot = slotOf(pawn), o = pawn.GetAbsOrigin(), mine = gear.get(slot);
        if (pawn.WasInputJustPressed(CSInputs.USE)) {
            const i = DZ.findIndex(([, x, y, z], k) => !secret.taken.has(k) && Math.hypot(o.x - x, o.y - y) < 64 && Math.abs(o.z - z) < 80), item = DZ[i];
            if (item) { secret.taken.add(i); unpiece(secret.models[i]); tell("dz_item" + i, "Disable");  if (item[0] === "helmet") { pawn.SetArmor(100); pawn.SetHasHelmet(true); } else gear.set(slot, (mine ?? new Set()).add(item[0])); say(pawn, DZ_TEXT[item[0]], 8); }
        }
        if (!mine) { exo.delete(slot); continue; } const v = pawn.GetAbsVelocity();
        if (exo.delete(slot) && !inMinigame(pawn)) pawn.Teleport({ velocity: { x: v.x * 1.4, y: v.y * 1.4, z: 480 } });
        else if (mine.has("parachute") && v.z < -130 && !pawn.GetGroundEntity() && pawn.IsInputPressed(CSInputs.USE) && !inMinigame(pawn)) pawn.Teleport({ velocity: { x: v.x, y: v.y, z: -130 } });
    }
    for (const slot of [...gear.keys()]) if (!pawns.some((p) => slotOf(p) === slot)) gear.delete(slot);
}
Instance.OnPlayerJump(({ player } = {}) => {
    wake(); safely("jump", () => {
        if (!isPlayer(player)) return; const slot = slotOf(player), now = Instance.GetGameTime();
        if (touches(player, NO_JUMP, 0)) { noJump.set(slot, now + 0.2); const v = player.GetAbsVelocity(); if (v.z > 0) player.Teleport({ velocity: { x: v.x, y: v.y, z: -20 } }); }
        if (gear.get(slot)?.has("exojump") && player.IsInputPressed(CSInputs.DUCK)) exo.add(slot);
    });
});

// ---------------------------------------------------------------- flat pieces for agar.io, Tron and lightning, spawned from templates. kind: disc, face, tile, bolt
const pieces = new Set();
function piece(kind, position, skin, scale = 1, angles = { pitch: 0, yaw: 0, roll: 0 }) {
    const maker = Entities.FindByName(`piece_${kind}_maker`)[0], e = maker?.ForceSpawn(position, angles)?.[0]; if (!e) throw Error("no piece " + kind);
    pieces.add(e); e.SetModelScale(scale); if (skin) paint(e, skin); return e;
}
function paint(e, skin) { e.FireInput({ input: "Skin", value: skin }); }
function unpiece(e) { if (!e) return; pieces.delete(e); if (e.IsValid()) e.Remove(); }
function resetPieces() { for (const e of pieces) if (e.IsValid()) e.Remove(); pieces.clear(); }
const clock = (t) => `${Math.floor(t / 60)}:${String(t % 60).padStart(2, "0")}`;
const YELLOW = { r: 255, g: 210, b: 30, a: 255 };

// ---------------------------------------------------------------- CSG.AR.IO: agar.io below the glass floor. The players stand still on the glass and see the field from above
// Mass 10 = radius 1 = 8 units. Every player has 1 to 8 cells.
const BLOB = { x: 2048, y: -3104, floor: -1036, pellets: 688, box: [[1280, -3872, -515], [2816, -2336, -176]], size: 8, food: 256, viruses: 8, virus: 48, warmup: 4, start: 10, most: 2560, cells: 8, split: 20, feed: 18, back: 3, low: 170, high: 480 };
const BLOB_SKINS = ["white", "csgo", "thorgot", "steam", "", "homer", "marge", "bart", "lisa", "maggie", "itchy", "scratchy", "doge", "thinking", "pokeball", "rainbow"], FOOD_SKINS = [0, 2, 3, 4, 5, 6, 7];
const SKIN_SPOTS = BLOB_SKINS.map((_, i) => ({ x: BLOB.x + 624 * Math.cos(i * Math.PI / 8), y: BLOB.y + 624 * Math.sin(i * Math.PI / 8) }));
const blob = { on: false, time: 90, left: 0, most: 4, tick: 0, step: 0, startFrom: 0, players: new Map(), pellets: [], viruses: [], queue: 0, skins: new Map(), spots: [], last: 0 };
const radiusOf = (mass) => Math.sqrt(Math.max(0, mass) / 10), massOf = (p) => p.cells.reduce((sum, c) => sum + c.m, 0);
const inBlob = (pawn) => touches(pawn, BLOB.box, 0);
function blobText(text, color) { tell("blob_timer_text0", "SetMessage", text); tell("blob_timer_text0", "SetTextColor", color); }
function pelletSpot() { const a = Math.random() * 2 * Math.PI, r = Math.sqrt(Math.random()) * BLOB.pellets; return { x: BLOB.x + r * Math.cos(a), y: BLOB.y + r * Math.sin(a), z: BLOB.floor }; }
const cellPlace = (p, c) => ({ x: c.x, y: c.y, z: BLOB.floor + 2 + Math.min(16, radiusOf(c.m)) + p.slot * 0.01 }); // bigger ones lie above smaller ones
function newCell(p, x, y, m, now) { const c = { x, y, m, vx: 0, vy: 0, ready: now + Math.min(15, 8 + m * 0.01) }; c.piece = piece("face", cellPlace(p, c), p.skin, radiusOf(m)); p.cells.push(c); return c; }
function dropCell(p, c) { unpiece(c.piece); p.cells.splice(p.cells.indexOf(c), 1); }
function blobLeave(p) { // gives the player the normal view, legs and knife back
    p.cells.forEach((c) => unpiece(c.piece)); p.cells = []; setStatus(p.slot); showHelp(p.slot, undefined, "board"); if (!p.pawn?.IsValid()) return;
    safely("blob camera off", () => p.pawn.GetCustomCamera().SetMode(CustomCameraMode.DISABLED)); if (!p.pawn.IsAlive()) return;
    p.pawn.SetMoveType(CSMoveType.WALK); if (p.knife && !p.pawn.FindWeaponBySlot(CSGearSlot.KNIFE)) p.pawn.GiveNamedItem("weapon_knife", true);
}
function blobClear() {
    for (const q of [...blob.pellets, ...blob.viruses]) unpiece(q.piece); for (const p of blob.players.values()) blobLeave(p);
    blob.pellets = []; blob.viruses = []; blob.players.clear(); blob.queue = 0; blob.on = false;
}
function blobSpots(show) { if (show === blob.spots.length > 0) return; if (show) blob.spots = SKIN_SPOTS.flatMap((o, i) => (i === 4 ? [] : [piece("face", { ...o, z: BLOB.floor }, i, 8.25)])); else { blob.spots.forEach(unpiece); blob.spots = []; } }
function resetBlob() { blobClear(); blob.spots = []; Object.assign(blob, { time: 90, left: 0, most: 4, startFrom: 0 }); blobText(clock(90), WHITE); }
function blobStop() { const was = blob.on; blobClear(); setSign("blob_start", 0); setSign("blob_reset", 1); setSign("cycle_start", tron.on ? 1 : 0); blob.startFrom = Instance.GetGameTime() + 1; blobText(clock(blob.time), WHITE); return was; }
function blobEnter(pawn, now) {
    const slot = slotOf(pawn), used = new Set([...[...blob.players.values()].map((p) => p.skin), ...blob.skins.values()]), free = BLOB_SKINS.map((_, i) => i).filter((i) => i && i !== 4 && !used.has(i)); // nobody picked a face: everybody gets a different one
    const o = pawn.GetAbsOrigin(), knife = pawn.FindWeaponBySlot(CSGearSlot.KNIFE), p = { slot, pawn, skin: blob.skins.get(slot) ?? (free.length ? free[random(0, free.length - 1)] : random(5, 15)), cells: [], best: 0, dead: 0, by: "", dx: 0, dy: 1, knife: !!knife, cam: undefined, name: pawn.GetOriginalPlayerController()?.GetPlayerName?.() ?? "Player" };
    if (knife) pawn.DestroyWeapon(knife); pawn.Teleport({ velocity: STILL }); pawn.SetMoveType(CSMoveType.NONE); blob.players.set(slot, p);
    const far = Math.hypot(o.x - BLOB.x, o.y - BLOB.y), k = Math.min(1, 640 / (far || 1)); newCell(p, BLOB.x + (o.x - BLOB.x) * k, BLOB.y + (o.y - BLOB.y) * k, BLOB.start, now); // starts where the player stands
    blobCamera(p); safely("blob camera", () => { const c = pawn.GetCustomCamera(); c.Teleport(blobView(p)); c.SetMode(CustomCameraMode.CONTROLLED); });
}
const blobView = (p) => ({ position: { x: p.cam.x, y: p.cam.y, z: BLOB.floor + p.cam.h }, angles: { pitch: 90, yaw: 90, roll: 0 } }); // up on the screen is +y, right is +x
function blobCamera(p) { // looks at the middle of your cells. More mass, or cells far apart = further away
    if (!p.cells.length) return; const m = massOf(p), x = p.cells.reduce((s, c) => s + c.x * c.m, 0) / m, y = p.cells.reduce((s, c) => s + c.y * c.m, 0) / m;
    const wide = Math.max(...p.cells.map((c) => Math.hypot(c.x - x, c.y - y) + radiusOf(c.m) * BLOB.size)), h = Math.min(BLOB.high, Math.max(BLOB.low * radiusOf(m) ** 0.4, wide * 1.7));
    if (!p.cam) p.cam = { x, y, h }; else { p.cam.x += (x - p.cam.x) * 0.15; p.cam.y += (y - p.cam.y) * 0.15; p.cam.h += (h - p.cam.h) * 0.05; }
}
onInput("blob_start", () => safely("blob start", () => {
    const now = Instance.GetGameTime(), pawns = alivePawns().filter(inBlob); if (blob.on || tron.on || now < blob.startFrom || !pawns.length) return;
    blobSpots(false); Object.assign(blob, { on: true, left: blob.time + BLOB.warmup, tick: now + 1, step: now, last: now, queue: BLOB.food + BLOB.viruses });
    for (const pawn of pawns) blobEnter(pawn, now);
    setSign("blob_start", 1); setSign("blob_reset", 0); setSign("cycle_start", 2);
}));
onInput("blob_stop", () => safely("blob stop", blobStop));
for (const [word, step] of [["more", 30], ["less", -30]]) onInput("blob_time_" + word, () => safely("blob time", () => { if (blob.on) return; blob.time = Math.min(120, Math.max(30, blob.time + step)); blobText(clock(blob.time), WHITE); }));
for (const [word, step] of [["more", 1], ["less", -1]]) onInput("blob_winners_" + word, () => safely("blob winners", () => { blob.most = Math.min(32, Math.max(3, blob.most + step)); setSign("blob_winners_sign", blob.most); }));
const blobRank = () => [...blob.players.values()].sort((a, b) => massOf(b) - massOf(a) || b.best - a.best);
function blobEnd() {
    const order = blobRank().map((p) => p.pawn); blobStop(); // first everybody can move again, then the podium
    order.forEach((pawn, place) => { if (isPlayer(pawn)) pawn.Teleport({ position: point(SJ_PODIUM[place < 3 ? place : place < blob.most ? 3 : 4]), angles: { pitch: 0, yaw: 0, roll: 0 }, velocity: STILL }); });
    blobText("0:00", WHITE);
}
function blobSplit(p, now) { // Space: every cell that is big enough becomes two, one half shoots forward
    for (const c of [...p.cells]) { if (c.m < BLOB.split || p.cells.length >= BLOB.cells) continue; c.m /= 2; c.ready = now + Math.min(15, 8 + c.m * 0.01); const n = newCell(p, c.x + p.dx, c.y + p.dy, c.m, now), v = 380 + 45 * radiusOf(c.m); n.vx = p.dx * v; n.vy = p.dy * v; }
}
function blobFeed(p, now) { // E: throws a bit of mass away, for friends or to be faster
    for (const c of p.cells) { if (c.m < BLOB.feed) continue; c.m -= 4; const r = radiusOf(c.m) * BLOB.size + 6, at = { x: c.x + p.dx * r, y: c.y + p.dy * r, z: BLOB.floor }; blob.pellets.push({ ...at, m: 3, vx: p.dx * 420, vy: p.dy * 420, by: p.slot, wait: now + 0.6, thrown: true, piece: piece("disc", at, FOOD_SKINS[p.slot % FOOD_SKINS.length], radiusOf(3)) }); }
}
function blobBurst(p, c, now) { // a big cell on a virus breaks into many
    const n = Math.min(BLOB.cells - p.cells.length, Math.floor(c.m / 15) - 1); if (n <= 0) return; const part = c.m / (n + 1); c.m = part; c.ready = now + 10;
    for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n + Math.random(), q = newCell(p, c.x, c.y, part, now); q.vx = Math.cos(a) * 330; q.vy = Math.sin(a) * 330; }
}
function inside(q, r) { const x = q.x - BLOB.x, y = q.y - BLOB.y, far = Math.hypot(x, y), most = BLOB.pellets + 24 - r * 0.6; if (far > most) { q.x = BLOB.x + x * most / far; q.y = BLOB.y + y * most / far; } }
function blobMove(p, now, dt) {
    const down = (k) => p.pawn.IsInputPressed(k), x = down(CSInputs.RIGHT) - down(CSInputs.LEFT), y = down(CSInputs.FORWARD) - down(CSInputs.BACK), n = Math.hypot(x, y); if (n) { p.dx = x / n; p.dy = y / n; }
    const cells = p.cells, slow = Math.exp(-5 * dt), m = massOf(p), mx = cells.reduce((s, c) => s + c.x * c.m, 0) / m, my = cells.reduce((s, c) => s + c.y * c.m, 0) / m;
    for (const c of cells) {
        const v = n ? 150 * radiusOf(c.m) ** -0.45 : 0, pull = cells.length < 2 ? 0 : now >= c.ready ? 60 : v * 0.35, far = Math.max(1, Math.hypot(mx - c.x, my - c.y)); // your cells stay together, and join when they are ready
        c.x += (p.dx * v + (mx - c.x) / far * pull + c.vx) * dt; c.y += (p.dy * v + (my - c.y) / far * pull + c.vy) * dt; c.vx *= slow; c.vy *= slow;
        if (c.m > 100) c.m *= 1 - 0.004 * dt; // big cells lose mass slowly
    }
    for (let i = 0; i < cells.length; i++) for (let j = cells.length - 1; j > i; j--) {
        const a = cells[i], b = cells[j], ra = radiusOf(a.m) * BLOB.size, rb = radiusOf(b.m) * BLOB.size, x = b.x - a.x, y = b.y - a.y, far = Math.hypot(x, y); if (far >= ra + rb) continue;
        if (now >= a.ready && now >= b.ready) { if (far < Math.max(ra, rb)) { a.x = (a.x * a.m + b.x * b.m) / (a.m + b.m); a.y = (a.y * a.m + b.y * b.m) / (a.m + b.m); a.m = Math.min(BLOB.most, a.m + b.m); dropCell(p, b); } continue; }
        if (Math.hypot(b.vx, b.vy) > 60 || Math.hypot(a.vx, a.vy) > 60) continue; // still flying out of the other one
        const push = Math.min(ra + rb - far, 200 * dt) / 2, ux = far > 0.01 ? x / far : 1, uy = far > 0.01 ? y / far : 0; a.x -= ux * push; a.y -= uy * push; b.x += ux * push; b.y += uy * push;
    }
    for (const c of cells) inside(c, radiusOf(c.m) * BLOB.size);
}
function blobStep(now) { // who eats what
    const list = [...blob.players.values()], all = list.flatMap((p) => p.cells.map((c) => ({ p, c })));
    for (const { p, c } of all) {
        if (!p.cells.includes(c)) continue; let eaten = 0; const r = () => radiusOf(c.m), reach = Math.min(16, r()) * BLOB.size;
        for (let i = blob.pellets.length - 1; i >= 0 && eaten < 8; i--) {
            const q = blob.pellets[i]; if (r() <= radiusOf(q.m) * 1.05 || Math.hypot(q.x - c.x, q.y - c.y) >= reach || q.by === p.slot && now < q.wait) continue;
            eaten++; c.m = Math.min(BLOB.most, c.m + q.m); if (q.thrown) { unpiece(q.piece); blob.pellets.splice(i, 1); } else { Object.assign(q, pelletSpot()); q.piece.Teleport({ position: { x: q.x, y: q.y, z: q.z } }); }
        }
        for (const v of blob.viruses) if (c.m > BLOB.virus * 1.25 && Math.hypot(v.x - c.x, v.y - c.y) < reach - radiusOf(BLOB.virus) * BLOB.size * 0.4) { c.m = Math.min(BLOB.most, c.m + 10); Object.assign(v, pelletSpot()); v.piece.Teleport({ position: { x: v.x, y: v.y, z: virusZ } }); blobBurst(p, c, now); break; }
        for (const o of all) { // another player: 25% more mass, and the middle of the cell must be covered
            if (o.p === p || !o.p.cells.includes(o.c) || c.m <= o.c.m * 1.25 || Math.hypot(o.c.x - c.x, o.c.y - c.y) >= (r() - radiusOf(o.c.m) * 0.35) * BLOB.size) continue;
            c.m = Math.min(BLOB.most, c.m + o.c.m); dropCell(o.p, o.c); if (!o.p.cells.length) { o.p.dead = now + BLOB.back; o.p.by = p.name; }
        }
        p.best = Math.max(p.best, massOf(p));
    }
    for (const p of list) { if (p.dead && now >= p.dead) { p.dead = 0; blobBack(p, now); } for (const c of p.cells) c.piece.SetModelScale(Math.min(16, radiusOf(c.m))); }
    const order = blobRank(); order.forEach((p) => setStatus(p.slot, p.dead ? `Eaten by ${p.by}! Back in ${Math.ceil(p.dead - now)}s` : `Mass ${Math.floor(massOf(p))}  |  ${clock(Math.min(blob.time, blob.left))}  |  WASD move, SPACE split, E feed`));
}
const virusZ = BLOB.floor + 2 + radiusOf(BLOB.virus); // small cells can hide below a virus
function blobBack(p, now) { // a new start, far from everybody who could eat you
    const others = [...blob.players.values()].filter((o) => o !== p).flatMap((o) => o.cells), room = (s) => Math.min(...others.map((c) => Math.hypot(c.x - s.x, c.y - s.y) - radiusOf(c.m) * BLOB.size), 9999);
    const at = Array.from({ length: 10 }, pelletSpot).sort((a, b) => room(b) - room(a))[0]; newCell(p, at.x, at.y, BLOB.start, now);
}
function blobBoard() { // the best six, on the right side of the screen
    const order = blobRank(), row = (p, i) => `${i + 1}. ${p.name.slice(0, 16)}  ${Math.floor(massOf(p))}`;
    order.forEach((me, place) => { const lines = order.slice(0, 6).map((p, i) => (p === me ? "> " : "") + row(p, i)); if (place > 5) lines[5] = "> " + row(me, place); showHelp(me.slot, { title: "Leaderboard", lines }, "board", `You: place ${place + 1} of ${order.length}`); });
}
function updateBlob(pawns, now) {
    if (!blob.on) {
        const inside = tron.on ? [] : pawns.filter(inBlob); blobSpots(inside.length > 0);
        for (const pawn of inside) { const o = pawn.GetAbsOrigin(), i = SKIN_SPOTS.findIndex((s) => Math.hypot(s.x - o.x, s.y - o.y) < 66); if (i >= 0 && i !== 4 && blob.skins.get(slotOf(pawn)) !== i) { const slot = slotOf(pawn); blob.skins.set(slot, i); setStatus(slot, "Skin: " + BLOB_SKINS[i]); later(3, () => { if (!blob.on) setStatus(slot); }); } }
        return;
    }
    for (let n = 0; n < 24 && blob.queue > 0; n++) { // a few per tick, so the start does not stutter
        const at = pelletSpot(), kind = random(0, 100), m = kind === 0 ? 40 : kind <= 5 ? 10 : 2.5;
        if (blob.queue-- <= BLOB.viruses) { at.z = virusZ; blob.viruses.push({ ...at, piece: piece("virus", at, 0, radiusOf(BLOB.virus)) }); } else blob.pellets.push({ ...at, m, piece: piece("disc", at, FOOD_SKINS[random(0, FOOD_SKINS.length - 1)], radiusOf(m)) });
    }
    const dt = Math.min(0.1, Math.max(0, now - blob.last)), running = blob.left <= blob.time; blob.last = now;
    for (const p of [...blob.players.values()]) {
        if (!isPlayer(p.pawn) || !inBlob(p.pawn) || p.pawn.GetTeamNumber() === 3 && p.pawn.WasInputJustPressed(CSInputs.RELOAD)) { blobLeave(p); blob.players.delete(p.slot); continue; } // a guard can go with R
        if (running && !p.dead) {
            blobMove(p, now, dt); if (p.pawn.WasInputJustPressed(CSInputs.JUMP)) blobSplit(p, now); if (p.pawn.WasInputJustPressed(CSInputs.USE)) blobFeed(p, now);
            for (const c of p.cells) c.piece.Move({ position: cellPlace(p, c) });
        }
        blobCamera(p); safely("blob camera moves", () => p.pawn.GetCustomCamera().Move(blobView(p)));
    }
    for (const q of blob.pellets) if (q.thrown && (Math.abs(q.vx) > 4 || Math.abs(q.vy) > 4)) { const slow = Math.exp(-5 * dt); q.x += q.vx * dt; q.y += q.vy * dt; q.vx *= slow; q.vy *= slow; inside(q, 0); q.piece.Move({ position: { x: q.x, y: q.y, z: q.z } }); }
    if (!blob.players.size) { blobStop(); return; }
    if (now >= blob.step) { blob.step = now + 0.05; if (running) blobStep(now); }
    if (now < blob.tick) return;
    blob.tick += 1; blob.left--; if (blob.left > 0) blobBoard();
    if (blob.left <= 0) blobEnd();
    else if (blob.left === blob.time) { blobText("GO!!", GREEN); tell("blob_start_sound", "StartSound"); }
    else if (blob.left > blob.time) { const n = blob.left - blob.time; blobText(`${n}!`, RED); tell("blob_warmup_sound", "StartSound"); for (const slot of blob.players.keys()) setStatus(slot, `Starts in ${n}  |  WASD move, SPACE split, E feed`); }
    else blobText(clock(blob.left), WHITE);
}

// ---------------------------------------------------------------- Tron: light cycles on the black wall, 20 x 20 squares
const TRON = { step: 0.2, wait: 3, start: [[18, 18, -1, 0], [18, 3, -1, 0], [3, 18, 1, 0], [3, 3, 1, 0]] }; // the players look at the wall from the front: +x is their left side
const TRON_LEVELS = [
    [], [[10, 10], [10, 11], [11, 10], [11, 11], [7, 7], [6, 7], [7, 6], [7, 14], [7, 15], [6, 14], [14, 7], [15, 7], [14, 6], [14, 14], [14, 15], [15, 14]],
    [[9, 9], [9, 12], [12, 9], [12, 12], [1, 2], [2, 1], [1, 19], [2, 20], [19, 1], [20, 2], [19, 20], [20, 19]], [[4, 10], [4, 11], [10, 4], [11, 4], [17, 10], [17, 11], [10, 17], [11, 17]],
];
const TRON_SEATS = [1638.5, 1545.5, 1452.5, 1359.5].map((x) => ({ x, y: -1945.5 }));
const TRON_KEYS = [[CSInputs.FORWARD, 0, 1], [CSInputs.BACK, 0, -1], [CSInputs.LEFT, 1, 0], [CSInputs.RIGHT, -1, 0]];
const tron = { on: false, over: 0, next: 0, count: 0, board: new Map(), players: [] };
const cell = (x, z) => x * 100 + z, tronAt = (x, z, near = 0) => ({ x: x * 16 + 1331, y: -2348 + near, z: z * 16 - 508 }), ON_WALL = { pitch: 0, yaw: 0, roll: -90 };
const onBoard = (x, z) => x >= 1 && x <= 20 && z >= 1 && z <= 20;
function tronPut(x, z, skin) { tron.board.set(cell(x, z), { x, z, piece: piece("tile", tronAt(x, z), skin, 1, ON_WALL) }); }
function tronFree(p) { if (p.pawn.IsValid() && p.pawn.IsAlive()) p.pawn.SetMoveType(CSMoveType.WALK); setStatus(p.slot); }
function tronClear() { for (const p of tron.players) { unpiece(p.rocket?.piece); if (p.alive) tronFree(p); } for (const c of tron.board.values()) unpiece(c.piece); tron.board.clear(); tron.players = []; tron.on = false; tron.over = 0; }
function resetTron() { tronClear(); }
function tronStop() { tronClear(); setSign("cycle_start", blob.on ? 2 : 0); setSign("cycle_stop", 1); if (!blob.on) setSign("blob_start", 0); }
function tronDie(p) {
    if (!p.alive) return;
    const living = tron.players.filter((q) => q.alive).length; p.alive = false; tronFree(p); unpiece(p.rocket?.piece); p.rocket = undefined;
    if (isPlayer(p.pawn)) p.pawn.Teleport({ position: point(SJ_PODIUM[living >= 4 ? 4 : living - 1]), angles: { pitch: 0, yaw: 0, roll: 0 }, velocity: STILL });
}
onInput("tron_start", () => safely("tron start", () => {
    if (tron.on || blob.on) return;
    const now = Instance.GetGameTime(), players = [];
    for (const pawn of alivePawns()) {
        const o = pawn.GetAbsOrigin(), i = TRON_SEATS.findIndex((s) => Math.abs(o.x - s.x) < 20 && Math.abs(o.y - s.y) < 20 && o.z > -515 && o.z < -420);
        if (i >= 0 && !players.some((p) => p.i === i)) { const [x, z, dx, dz] = TRON.start[i]; players.push({ i, slot: slotOf(pawn), pawn, x, z, dx, dz, last: [dx, dz], alive: true }); }
    }
    if (!players.length) return;
    Object.assign(tron, { on: true, over: 0, count: TRON.wait, next: now, players });
    for (const [x, z] of TRON_LEVELS[random(0, 3)]) tronPut(x, z, 8);
    for (const p of players) { tronPut(p.x, p.z, p.i); const o = p.pawn.GetAbsOrigin(); p.pawn.Teleport({ position: { ...TRON_SEATS[p.i], z: o.z }, angles: { pitch: 0, yaw: 270, roll: 0 }, velocity: STILL }); p.pawn.SetMoveType(CSMoveType.NONE); }
    setSign("cycle_start", 1); setSign("cycle_stop", 0); setSign("blob_start", 2);
}));
onInput("tron_stop", () => safely("tron stop", tronStop));
function tronBoom(p) { // the rocket clears 3 x 3 squares and everybody whose cycle is there
    const { x, z } = p.rocket; unpiece(p.rocket.piece); p.rocket = undefined;
    for (let a = x - 1; a <= x + 1; a++) for (let b = z - 1; b <= z + 1; b++) {
        const hit = tron.board.get(cell(a, b)); if (hit) { unpiece(hit.piece); tron.board.delete(cell(a, b)); }
        for (const q of tron.players) if (q.alive && q.x === a && q.z === b) tronDie(q);
    }
}
const shuffled = (list) => { const out = [...list]; for (let i = out.length - 1; i > 0; i--) { const j = random(0, i); [out[i], out[j]] = [out[j], out[i]]; } return out; };
function rocketStep(p) { // true when it hit something
    const r = p.rocket, x = r.x + r.dx, z = r.z + r.dz; if (!onBoard(x, z)) { tronBoom(p); return true; }
    r.x = x; r.z = z; if (tron.board.has(cell(x, z))) { tronBoom(p); return true; } return false;
}
function tronStep() {
    for (const p of shuffled(tron.players)) if (p.rocket) { for (let i = 0; i < 2 && p.rocket; i++) rocketStep(p); if (p.rocket) p.rocket.piece.Teleport({ position: tronAt(p.rocket.x, p.rocket.z, 1) }); }
    for (const p of shuffled(tron.players)) {
        if (!p.alive) continue;
        const x = p.x + p.dx, z = p.z + p.dz; p.last = [p.dx, p.dz];
        if (!onBoard(x, z) || tron.board.has(cell(x, z))) { tronDie(p); continue; }
        const trail = tron.board.get(cell(p.x, p.z)); if (trail) paint(trail.piece, 4 + p.i);
        p.x = x; p.z = z; tronPut(x, z, p.i);
    }
}
function updateTron(pawns, now) {
    if (!tron.on) return;
    if (tron.over) { if (now >= tron.over) tronStop(); return; }
    for (const p of tron.players) {
        if (!p.alive) continue;
        if (!isPlayer(p.pawn)) { tronDie(p); continue; }
        for (const [key, dx, dz] of TRON_KEYS) if (p.pawn.WasInputJustPressed(key) && !(dx === -p.last[0] && dz === -p.last[1])) { p.dx = dx; p.dz = dz; }
        if (p.pawn.WasInputJustPressed(CSInputs.ATTACK) && !p.rocket && tron.count <= 0) {
            p.rocket = { x: p.x, z: p.z, dx: p.last[0], dz: p.last[1] }; if (!rocketStep(p)) p.rocket.piece = piece("tile", tronAt(p.rocket.x, p.rocket.z, 1), p.i, 0.5, ON_WALL);
        }
    }
    if (now < tron.next) return;
    if (tron.count > 0) { for (const p of tron.players) setStatus(p.slot, `Starts in ${tron.count}`); tell("cycle_warmup_sound", "StartSound"); tron.count--; tron.next = now + 1; if (!tron.count) later(0.95, () => { tell("cycle_start_sound", "StartSound"); for (const p of tron.players) if (p.alive) setStatus(p.slot, "WASD turns  |  attack fires a rocket"); }); return; }
    tron.next = now + TRON.step; tronStep(); if (!tron.players.some((p) => p.alive)) tron.over = now + 5;
}

// ---------------------------------------------------------------- Spelling Bee and maths
const BEE_BOOTHS = [[3807, 865, -515], [3935, 2400, -215]], BEE_CONTROLS = [[3392, 1504, -165], [3518, 1728, 32]], KEY = 16, LONGEST = { spell: 15, math: 4 };
const DEL = 0, CLEAR = -1, MODE = -2;
const LETTERS = [[..."qwertyuiop"], [..."asdfghjkl", ""], [..."zxcvbnm", "", DEL, DEL], [CLEAR, " ", " ", " ", " ", " ", " ", "", "", ""]];
const NUMBERS = [["", "", "", "7", "8", "9", "", "", MODE, MODE], ["", "", "", "4", "5", "6", "", "", "", ""], ["", "", "", "1", "2", "3", "", "", DEL, DEL], [CLEAR, "", "", "", "0", "", "", "", "", ""]];
const BOOTH_LIST = Array.from({ length: 16 }, (_, i) => ({ n: i + 1, y: 2304 - (i % 8) * 192, z: i < 8 ? -479 : -327 }));
const LEVEL_TIME = [15, 20, 25], BLOCKED = /n[il][gb]/;
const bee = { game: "spell", answer: "", question: "", time: 0, damage: 0, started: false, running: false, next: 0, input: [], left: [], lang: 0, typing: false, level: 0, limit: 15 };
const beeText = (name, text, color) => { tell(name, "SetMessage", text); if (color) tell(name, "SetTextColor", color); };
const boothOf = (pawn) => { const o = pawn.GetAbsOrigin(); return touches(pawn, BEE_BOOTHS, 0) ? BOOTH_LIST.findIndex((b) => Math.abs(o.y - b.y) < 96 && o.z > b.z - 34 && o.z < b.z + 100) : -1; };
function beeLine(i) {
    const text = bee.input[i], cursor = bee.time > 0 && text.length < LONGEST[bee.game] ? "_" : "";
    return !bee.started ? "" : bee.game === "spell" ? text + cursor : bee.question + (bee.left[i] ? cursor + text : text + cursor);
}
function beeDraw(i, color = WHITE) { beeText("bee_input" + (i + 1), beeLine(i) + (bee.started && bee.time > 0 ? "   " + bee.time : ""), color); }
function beeDrawAll() { for (let i = 0; i < 16; i++) beeDraw(i); }
function beeEmpty() { bee.input = Array(16).fill(""); bee.left = Array(16).fill(false); }
function beeDefinition(text) { // five lines of 52 letters on the guard's wall
    const lines = [""]; for (const word of text.split(" ")) { if (lines.at(-1) && (lines.at(-1) + " " + word).length > 52) lines.push(word); else lines[lines.length - 1] += (lines.at(-1) ? " " : "") + word; }
    for (let i = 0; i < 5; i++) beeText("bee_currentdefinition" + (i + 1), lines[i] ?? "");
}
function beeClock() { beeText("bee_timer", clock(bee.time)); }
function beeSigns(level = -1) { ["easy", "medium", "hard"].forEach((n, i) => setSign("bee_randomword_" + n, i === level ? 1 : 0)); setSign("bee_starttimer", bee.running ? 1 : 0); setSign("bee_pausetimer", bee.started && !bee.running && bee.time > 0 ? 1 : 0); }
function beeGame(game) {
    Object.assign(bee, { game, answer: "", question: "", time: 0, started: false, running: false }); beeEmpty(); beeText("bee_currentword", ""); beeDefinition(""); beeDrawAll(); beeClock(); beeSigns();
    setSign("bee_spell", game === "spell" ? 1 : 0); setSign("bee_math", game === "math" ? 1 : 0); setSign("bee_keys", game === "math" ? 1 : 0);
}
function resetBee() { bee.damage = 0; bee.level = 0; bee.limit = LEVEL_TIME[0]; setSign("bee_damage_sign", 0); beeGame("spell"); setSign("bee_lang", bee.lang); setSign("bee_typing", bee.typing ? 1 : 0); } // language and typing stay as the guards left them
function mathProblem(level) { // returns [question, answer]. Simple on purpose: 5+12 | 8*12 | 3+2*5
    if (level === 0) { const a = random(2, 30), b = random(2, 30); return [`${a}+${b}`, a + b]; }
    if (level === 1) {
        if (random(0, 2) === 0) { const a = random(11, 60), b = random(11, 39); return [`${a}+${b}`, a + b]; }
        const a = random(2, 10), b = random(2, 12); return [`${a}*${b}`, a * b];
    }
    const kind = random(0, 2), a = random(2, 20), b = random(2, 9), c = random(2, 10);
    return kind === 0 ? [`${a}+${b}*${c}`, a + b * c] : kind === 1 ? [`${b}*${c}+${a}`, b * c + a] : [`${a}+${b}+${a + c}`, a + b + a + c];
}
const plain = (text) => text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); // irmão -> irmao: the keyboard on the wall has no accents
const allWords = () => [WORDS, WORDS_PT][bee.lang];
function beeNew(level, limit = LEVEL_TIME[level]) {
    const old = bee.shown; bee.started = bee.running = false; Object.assign(bee, { level, limit, time: limit }); beeEmpty();
    if (bee.game === "spell") {
        const list = allWords()[level]; let line; do line = list[random(0, list.length - 1)]; while (line.startsWith(old + "|")); // never the same word again
        const [word, meaning] = line.split("|"); bee.shown = word; bee.answer = plain(word); bee.question = ""; beeText("bee_currentword", word); beeDefinition(meaning);
    } else {
        let question, answer; do [question, answer] = mathProblem(level); while (question === old);
        bee.shown = question; bee.question = question + "="; bee.answer = String(answer); beeText("bee_currentword", bee.question); beeDefinition("");
    }
    beeClock(); beeDrawAll(); beeSigns(level);
}
onInput("bee_change", () => safely("bee change", () => beeNew(bee.level, bee.limit))); // another one, same difficulty and time
onInput("bee_lang", () => safely("bee language", () => { if (bee.running) return; bee.lang = 1 - bee.lang; setSign("bee_lang", bee.lang); if (bee.game === "spell" && bee.answer) beeNew(bee.level, bee.limit); }));
onInput("bee_typing", () => safely("bee typing", () => { bee.typing = !bee.typing; setSign("bee_typing", bee.typing ? 1 : 0); }));
// Typing mode: maps can not read the letters of a real keyboard, only the chat. So a chat message from a booth becomes the answer of that booth.
Instance.OnPlayerChat(({ player, text }) => safely("bee chat", () => {
    const speaker = player?.GetPlayerPawn?.(); if (text.startsWith("!")) { if (isPlayer(speaker)) testCommand(speaker, text); return; }
    const pawn = player?.GetPlayerPawn?.(); if (!bee.typing || !bee.running || !isPlayer(pawn)) return; const i = boothOf(pawn); if (i < 0) return;
    const answer = plain(text).replace(bee.game === "spell" ? /[^a-z ]/g : /[^0-9]/g, "").trim().slice(0, LONGEST[bee.game]);
    if (!answer || BLOCKED.test(answer.replaceAll(" ", ""))) return; bee.input[i] = answer; beeDraw(i);
}));
for (const game of ["spell", "math"]) onInput("bee_" + game, () => safely("bee game", () => { if (bee.game !== game) beeGame(game); }));
[1, 2, 3].forEach((n) => onInput("bee_word_" + n, () => safely("bee word", () => beeNew(n - 1))));
onInput("bee_start", () => safely("bee start", () => {
    if (bee.running || !bee.answer || bee.time <= 0) return;
    if (!bee.started) beeEmpty(); // after a pause the players keep what they typed
    bee.started = bee.running = true; bee.next = Instance.GetGameTime() + 1; tell("bee_start_sound", "StartSound"); beeDrawAll(); setSign("bee_starttimer", 1); setSign("bee_pausetimer", 0);
}));
onInput("bee_pause", () => safely("bee pause", () => { if (!bee.running) return; bee.running = false; setSign("bee_starttimer", 0); setSign("bee_pausetimer", 1); }));
for (const [word, step] of [["more", 5], ["less", -5]]) onInput("bee_time_" + word, () => safely("bee time", () => { if (step < 0 && bee.time + step < 5) return; bee.time = Math.min(40, Math.max(5, bee.time + step)); if (!bee.started) bee.limit = bee.time; beeClock(); if (bee.started) beeDrawAll(); }));
for (const [word, step] of [["more", 25], ["less", -25]]) onInput("bee_damage_" + word, () => safely("bee damage", () => { bee.damage = Math.min(100, Math.max(0, bee.damage + step)); setSign("bee_damage_sign", DAMAGE_PIC[bee.damage]); }));
function beeKey(pawn) { // which key does the player look at? The keyboards are on the wall at x = 3934.
    const eye = pawn.GetEyePosition(), a = pawn.GetEyeAngles(), r = Math.PI / 180, ahead = Math.cos(a.pitch * r) * Math.cos(a.yaw * r); if (ahead < 0.05 || eye.x >= 3934) return;
    const far = (3934 - eye.x) / ahead; if (far > 200) return;
    const y = eye.y + Math.cos(a.pitch * r) * Math.sin(a.yaw * r) * far, z = eye.z - Math.sin(a.pitch * r) * far, i = BOOTH_LIST.findIndex((b) => Math.abs(y - b.y) <= 80 && Math.abs(z - b.z) <= 32); if (i < 0) return;
    const b = BOOTH_LIST[i], limit = (v, top) => Math.min(top, Math.max(0, v)); return { i, key: (bee.game === "spell" ? LETTERS : NUMBERS)[limit(Math.floor((b.z + 32 - z) / KEY), 3)][limit(Math.floor((b.y + 80 - y) / KEY), 9)] };
}
function beeType(pawn) {
    const hit = beeKey(pawn); if (!hit || boothOf(pawn) !== hit.i) return;
    const { i, key } = hit; let text = bee.input[i];
    if (key === DEL) text = bee.left[i] ? text.slice(1) : text.slice(0, -1);
    else if (key === CLEAR) text = "";
    else if (key === MODE) bee.left[i] = !bee.left[i];
    else if (key === "" || key === " " && !text || text.length >= LONGEST[bee.game]) return;
    else text = bee.left[i] ? key + text : text + key;
    if (BLOCKED.test(text.replaceAll(" ", ""))) text = ""; // the original also blocked these
    bee.input[i] = text; beeDraw(i);
}
function beeCheck(pawns) {
    const solved = bee.game === "spell" ? "Correct spelling: " + bee.shown : "Correct solution: " + bee.question + bee.answer;
    for (let i = 0; i < 16; i++) beeDraw(i, bee.input[i] === bee.answer ? GREEN : RED);
    for (const pawn of pawns) {
        const i = boothOf(pawn), slot = slotOf(pawn); if (i < 0 && !touches(pawn, BEE_CONTROLS)) continue;
        setStatus(slot, solved); later(6, () => setStatus(slot)); if (i >= 0 && bee.input[i] !== bee.answer) hurt(pawn, bee.damage);
    }
}
function updateBee(pawns, now) {
    if (!bee.running) return;
    for (const pawn of pawns) if (pawn.WasInputJustPressed(CSInputs.USE)) beeType(pawn);
    if (now < bee.next) return;
    bee.next += 1; bee.time--; beeClock();
    if (bee.time > 0) beeDrawAll(); else { bee.running = false; beeSigns(); beeCheck(pawns); }
}

// ---------------------------------------------------------------- help cards: shown for a while to a player who walks into a game
const near = (x, y, z, wide = 160) => (pawn) => { const o = pawn.GetAbsOrigin(); return Math.abs(o.x - x) < wide && Math.abs(o.y - y) < wide && Math.abs(o.z - z) < 100; };
const HELP = [
    { title: "Colors", inside: (p) => inColors(p, 40), lines: ["Do what the pictures on the wall show. Two pictures = do both.", "GO TO + face: stand on the 3 squares next to that face.", "LOOK AT + face: turn to that face on the wall.", "A color: stand on it. Jump: one jump is enough.", "Wrong when the pictures go away = you lose health.", "All pictures are explained on the wall outside."] },
    { title: "Colors (guard)", inside: (p) => touches(p, [[1153, 1870, -170], [1290, 2060, -60]], 0), lines: ["Start / Stop: begins and ends the orders.", "Easy, Med, Hard: less time and harder orders.", "Extreme: always two orders. Later the pictures", "go away after 2 seconds: remember them!", "Auto On: gets harder by itself every 6 orders.", "Auto Off: stays on the difficulty you picked.", "Damage: health a prisoner loses for a mistake."] },
    { title: "Extreme Jumprope", inside: (p) => touches(p, ROPE_AREA), lines: ["Jump over the rope. Two hits and you are dead.", "With COLORS on: look at the color on the wall", "and stand on the floor of that color in time.", "The last one alive wins."] },
    { title: "CSG.AR.IO", inside: inBlob, lines: ["Like agar.io. Walk on a face at the edge to pick it.", "W A S D: move. Eat dots and smaller players.", "Space: split, to catch somebody. E: give mass away.", "Green spiky virus: breaks big cells, hides small ones.", "Eaten: you come back small after 3 seconds.", "Most mass at the end wins."] },
    { title: "Tron", inside: (p) => { const o = p.GetAbsOrigin(); return o.x > 1336 && o.x < 1662 && o.y > -1968 && o.y < -1880 && o.z < -420; }, lines: ["Stand in a booth and look at the black wall.", "W A S D turns your light cycle.", "Attack (left mouse) fires a rocket that makes a hole.", "Do not hit a line or the border.", "The last one alive wins."] },
    { title: "Tapper", inside: (p) => { const o = p.GetAbsOrigin(); return o.x > 4030 && o.x < 4200 && o.y > 1200 && o.y < 2096 && o.z < -60; }, lines: ["Press E on the $ button as fast as you can.", "Buy the guns on the left: they tap for you.", "Buy the items on the right: your own taps give more.", "Most money at the end wins."] },
    { title: "Spelling Bee", inside: (p) => bee.game === "spell" && boothOf(p) >= 0, lines: ["Listen to the word and what it means. Wait for the bell.", "Aim at the letters on your wall and press E.", "Words have no accents: write \"irmao\".", "If the guard turned on Typing: press Y, write the", "word in the chat and press Enter. Others can read it!", "Finish before the time is over."] },
    { title: "Maths", inside: (p) => bee.game === "math" && boothOf(p) >= 0, lines: ["Wait for the bell, then solve the problem.", "Aim at the numbers on your wall and press E.", "* means times. Times comes before plus: 3+2*5 = 13.", "MODE: type from right to left.", "If the guard turned on Typing: answer in the chat (Y).", "Finish before the time is over."] },
    { title: "Spelling Bee (guard)", inside: (p) => touches(p, BEE_CONTROLS), lines: ["1. Pick Spell or Math, the language and the damage.", "2. Easy, Med or Hard gives a word or problem.", "3. Change: another one, same difficulty.", "4. Read it out loud, then press Start.", "Typing on: prisoners can also answer in the chat (Y).", "The keyboards on the wall always work."] },
    { title: "Surf", inside: near(1177, 3488, -511), lines: ["Slide along the ramps: hold only A or D", "towards the ramp, and turn with the mouse.", "Never press W on a ramp. Hold jump: auto bhop.", "First at the end wins. Your time is measured."] },
    { title: "Deathrace", inside: near(1608, 2792, -511), lines: ["Race through all the rooms.", "Red squares: keep jumping, never stand still.", "Last room: very heavy gravity, you can not jump.", "Walk along the beam."] },
    { title: "Strafe Jump", inside: near(1600, -1048, -510, 110), lines: ["Jump, let go of W,", "and turn with A or D together with the mouse", "to fly further.", "No knife and no legs while you play."] },
    { title: "Climb", inside: near(4224, -1120, -158), lines: ["Climb to the top. Easy, medium and hard ways.", "Blue donuts heal you.", "The green river burns.", "Guards can turn on Low Gravity and Auto Bhop."] },
    { title: "Dodge Course", inside: (p) => { const o = p.GetAbsOrigin(); return o.x > 2176 && o.x < 2688 && o.y > -1824 && o.y < 3744 && o.z < -540; }, lines: ["Get to the other side.", "Balls, barrels and green water kill.", "Do not let the platform push you into a pipe or slab."] },
];
// Every Colors picture on the wall next to the Colors sign, 4 in a row. Same order as WALL in fix_playtest4.py.
const WALL_CARDS = [
    ["Line", "Stand on the line that appears on the floor."], ["Circle", "Stand inside the circle that appears on the floor."], ["Ladders", "Climb one of the ladders on the walls", "and stay on it until the picture goes away."], ["Corners", "Stand on one of the 4 corner squares."],
    ["Jump", "Jump one time before the picture goes away."], ["Crouch", "Be crouched when the picture goes away."], ["Walk", "Walk (hold Shift) or stand still.", "Do not run."], ["Run", "Be running at normal speed", "when the picture goes away."],
    ["Look at", "Turn to this face on the wall", "and keep looking at it.", "Homer, Bart, Marge and Lisa have a wall each."], ["Go to", "Stand on one of the 3 squares", "next to the wall with this face."], ["Color", "Stand on the square with this color.", "Two colors: both are good."], ["Cross", "Two lines appear on the floor.", "Stand where they cross."],
].map(([title, ...lines]) => ({ title: "Colors: " + title, lines }));
function wallCard(pawn) {
    const eye = pawn.GetEyePosition(); if (eye.x < 1154 || eye.x > 1560 || eye.y < 900 || eye.y > 1500 || eye.z > -330) return;
    const a = pawn.GetEyeAngles(), r = Math.PI / 180, ahead = -Math.cos(a.pitch * r) * Math.cos(a.yaw * r); if (ahead < 0.2) return;
    const far = (eye.x - 1153) / ahead, y = eye.y + Math.cos(a.pitch * r) * Math.sin(a.yaw * r) * far, z = eye.z - Math.sin(a.pitch * r) * far, col = Math.floor((y - 1112) / 56), row = Math.floor((-324 - z) / 56);
    return col >= 0 && col < 4 && row >= 0 && row < 3 ? WALL_CARDS[row * 4 + col] : undefined;
}
// The 9 cells: areas (x0, y0, x1, y1) and first lines from the original cell_instructions.nut.
const CELLS = [
    [452, -2112, 960, -572, "Strafe Climb", "Climb and strafe to reach the goal.", "Strafe: jump, let go of W, then turn with A or D", "together with the mouse."],
    [-60, -2112, 444, -572, "Climb", "Climb to reach the goal."],
    [-576, -2112, -68, -572, "Ice Climb", "Climb the ice to reach the goal."],
    [-960, -576, -572, -224, "Water Race", "Swim and avoid the walls", "to reach the green wall at the end."],
    [-960, -216, -572, 152, "Surf", "Ski, surf and drop to reach the goal.", "On a ramp hold only A or D, towards the ramp."],
    [-960, 160, -572, 512, "No Jump", "Crouch over the gaps to reach the goal.", "Jumping is not allowed here."],
    [-576, 508, -68, 2048, "Lasers", "Avoid the lasers to reach the goal."],
    [-60, 508, 444, 2048, "Bunny Hop", "Bunny hop on the platforms to reach the goal.", "Jump again as soon as you land."],
    [452, 508, 960, 2048, "Long Jump", "Jump and strafe in midair over the gaps", "to reach the goal."],
].map(([x0, y0, x1, y1, title, ...lines]) => ({ title, lines, far: (o) => Math.hypot(Math.max(x0 - o.x, 0, o.x - x1), Math.max(y0 - o.y, 0, o.y - y1)) }));
function openPage(pawn) { // the Tutorial button of a cell explains the game of that cell; a second press closes it
    const slot = slotOf(pawn), me = helpOf(slot), o = pawn.GetAbsOrigin(); if (me.page !== undefined) return closePage(slot, me);
    if (Instance.GetGameTime() < me.shut + 0.3) return; // this same press of E has just closed it
    me.page = CELLS.reduce((a, b) => b.far(o) < a.far(o) ? b : a); me.at = o; me.opened = Instance.GetGameTime(); showHelp(slot, me.page, "page", "Press E: close");
}
function closePage(slot, me) { if (me.page === undefined) return; me.page = undefined; showHelp(slot, undefined, "page"); }
onInput("tutorial", ({ activator: pawn }) => safely("tutorial", () => { if (isPlayer(pawn)) openPage(pawn); }));
// The card of a minigame opens with inspect (F) and closes with E, with inspect again or when you leave. It never opens by itself:
// the first time in each minigame a short line says that it is there. Looking at a Colors picture while it is open explains that picture.
const helpTold = new Map(); // slot > cards that were announced, for the whole map
function helpOf(slot) { let me = hud.help.get(slot); if (!me) hud.help.set(slot, me = { card: undefined, open: false, page: undefined, opened: 0, shut: -1, next: 0, here: undefined, wall: undefined }); return me; }
function updateHelp(pawns, now) {
    for (const slot of [...hud.help.keys()]) if (!pawns.some((p) => slotOf(p) === slot)) { const me = hud.help.get(slot); if (me.card) showHelp(slot); closePage(slot, me); hud.help.delete(slot); } // dead or gone
    for (const pawn of pawns) {
        const slot = slotOf(pawn), me = helpOf(slot);
        if (now >= me.next) { me.next = now + 0.2; me.wall = wallCard(pawn); me.here = rogue.user === pawn ? undefined : me.wall ?? HELP.find((h) => h.inside(pawn)); }
        const card = me.here;
        if (me.page !== undefined) { const o = pawn.GetAbsOrigin(); if (Math.hypot(o.x - me.at.x, o.y - me.at.y) > 120) closePage(slot, me); }
        const inspect = pawn.WasInputJustPressed(CSInputs.LOOK_AT_WEAPON), use = pawn.WasInputJustPressed(CSInputs.USE);
        if (me.page !== undefined) { if (inspect || use && now > me.opened + 0.3) { closePage(slot, me); me.shut = now; } }
        else if (inspect) me.open = !me.open && !!card;
        else if (use || !card) me.open = false;
        const want = me.open ? card : undefined;
        if (want !== me.card) { me.card = want; showHelp(slot, want); }
        if (card && !me.wall && !me.open && !hud.status.get(slot)) {
            let told = helpTold.get(slot); if (!told) helpTold.set(slot, told = new Set());
            if (!told.has(card)) { told.add(card); tip(slot, HOW_TO); }
        }
    }
}
const HOW_TO = "F (inspect): how to play";
function tip(slot, text) { if (hud.status.get(slot) && hud.status.get(slot) !== HOW_TO) return; // real messages may replace this one
    setStatus(slot, text); later(3, () => { if (hud.status.get(slot) === text) setStatus(slot); }); }

// ---------------------------------------------------------------- test commands in the chat, like in Undertale. Only with DEBUG and while just one team has players (bots do not count)
const PLACES = {                 // !go <name>: x, y, z of the feet, view direction
    cells: [448, -32, -680, 180], cellbutton: [749, -40, -160, 90], hall: [2000, 0, -505, 0], armory: [1936, 1100, -160, 90], colors: [1424, 1632, -508, 180], colorsguard: [1230, 1980, -160, 180], rope: [4504, -300, -155, 90], ropeguard: [4500, -680, 192, 90],
    blob: [2048, -2700, -510, 270], blobguard: [2048, -2470, -160, 270], tron: [1638, -1930, -510, 270], tapper: [4140, 1296, -157, 180], tapperguard: [4660, 1632, -150, 0], bee: [3860, 2304, -510, 0], beeguard: [3470, 1616, -160, 0], surf: [1177, 3488, -507, 180], surfguard: [1216, 2960, -160, 270],
    deathrace: [1608, 2792, -507, 0], strafe: [1600, -1048, -507, 180], climb: [4224, -1120, -154, 0], climbguard: [4260, -860, 200, 90], dodge: [2432, 3500, -960, 270], dodgeguard: [2900, -1570, -170, 0], disco: [5160, 32, 200, 0], discoguard: [5500, 32, 300, 0], blackboard: [4204, 720, -157, 90],
};
const SECRET_PLACES = {          // !go <name> too, and the chat says what to do. All as Terrorist, except fidget
    lunge: [1041, -1585, -145, 180, "touch the purple wall: Lisa's bomb falls to the floor"], flight: [3917, 1632, -204, 0, "take the bomb: you fly where you look, right click = on / off"], grab: [2087, 775, 5, 0, "take the bomb: right click grabs a close player"],
    compass1: [1726, 725, -505, 90, "press E on this arcade cabinet, then !go compass2"], compass2: [3060, 725, -505, 90, "press E on the cabinet, then !go compass3"], compass3: [2980, 575, -505, 90, "press E on the cabinet, then !go compass4"], compass4: [2900, -665, -505, 270, "press E on the cabinet, then !go compass"],
    compass: [2047, 30, -120, 0, "take the bomb and follow the arrow. Stand on the spot for 3 seconds: rocket jump gun"], poison: [5743, -876, -155, 0, "touch this wall, then !go poison2"], poison2: [4174, -719, 5, 90, "the Tec-9: left click poisons the nearest enemy"],
    lightning: [1180, 3936, -505, 180, "press E on the tiny button, then !go lightning2 within 22 seconds"], lightning2: [1170, 2705, -328, 180, "stand on the wall lamp: Five-SeveN, left click"], glow: [2457, -817, -350, 90, "the P250 makes you glow"],
    car: [1880, 32, -481, 0, "press E on the button near the floor, then !go car2"], car2: [-63, -230, -658, 0, "take the pistols: you drive"], fidget: [980, 40, 290, 180, "only as guard: press E on the wall"], blackboard2: [4204, 720, -157, 90, "press E on the blackboard and reach the $: teleport decoys"],
    deagle: [4712, 2376, -150, 0, "drop a Deagle here: decoys that push"], parachute: [1864, 1088, -110, 0, "press E, then hold E while falling"], parachute2: [3096, 2624, -500, 0, "press E"], exojump: [1864, 982, -100, 0, "press E, then crouch and jump"], exojump2: [3618, -575, -500, 0, "press E"], helmet: [4709, -817, 620, 0, "press E"],
    ropegun: [4719, 776, 86, 0, "Deagle"], tappergun: [4017, 960, 110, 0, "CZ75"], climbgun: [3729, -2016, 180, 0, "then !go climbgun2: Glock"], climbgun2: [4192, -2800, -185, 270, "Glock"], gift: [5736, -1376, -185, 0, "press E on the wall, then !go gift2 within 15 seconds"], gift2: [4192, -2825, -185, 270, "press E: Deagle"],
    colorsgun: [1169, 1982, 10, 180, "touch the wall, then !go colorsgun2"], colorsgun2: [1200, 1078, -505, 180, "press E: P2000"], decathlon: [2208, 4461, -370, 90, "press E on the tiny button: Tec-9"], darude: [5343, 770, 262, 90, "press the letters D A R U D E"], creator: [1938, 32, -505, 180, "press E: flashbang of the map maker"],
    mac: [2048, -2536, 50, 270, "touch this, then !go mac2"], mac2: [2048, -3815, -150, 270, "MAC-10"],
};
const chat = (text) => { Console.Log(`${TAG}: ${text}`); Console.ServerCommand("say " + text); };
function testAllowed() { const teams = new Set(); for (const c of Instance.GetAllPlayerControllers()) { if (c?.IsValid() && !c.IsBot() && c.GetTeamNumber() > 1) teams.add(c.GetTeamNumber()); } return DEBUG && teams.size < 2; }
function pressButton(name, pawn) { const list = Entities.FindByName(name).filter((e) => e.IsValid() && e.GetClassName() === "func_button"); for (const b of list) b.FireInput({ input: "Press", activator: pawn, caller: pawn }); return list.length; }
function checkMap() { // does everything exist that the script switches on and off?
    const missing = []; for (const [sign, { frames }] of Object.entries(SIGNS)) for (let i = 0; i < frames; i++) if (!(i === 0 && sign.startsWith("colors_commands")) && !Entities.FindByName(`${sign}__f${i}`).length) missing.push(`${sign}__f${i}`);
    for (const n of ["arcade_hud", "rope", "by_platform", "surf_easybrush", "surf_mediumbrush", "surf_hardbrush", "surf_ramp_hulls", "entryhall_tp_surf", "entryhall_tp_climb", "cell_lasers_beams", ...["disc", "face", "tile", "parachute", "exojump", "helmet", "swirl", "bolt"].map((k) => `piece_${k}_maker`)]) if (!Entities.FindByName(n).length) missing.push(n);
    chat(`CHECK: ${missing.length} things missing, ${reported.size} script problems`); if (missing.length) Console.Log(`${TAG}: missing: ${missing.join(", ")}`); for (const r of reported) Console.Log(`${TAG}: had a problem in: ${r}`); return missing;
}
function goTo(pawn, name) { const to = PLACES[name] ?? SECRET_PLACES[name]; if (!to) return false; pawn.Teleport({ position: point(to), angles: { pitch: 0, yaw: to[3], roll: 0 }, velocity: STILL }); return true; }
function testCommand(pawn, line) {
    const [word, a, b, ...rest] = line.trim().split(/\s+/); if (!["!go", "!open", "!press", "!fire", "!where", "!check"].includes(word.toLowerCase()) || !testAllowed()) return; const o = pawn.GetAbsOrigin();
    switch (word.toLowerCase()) {
        case "!check": checkMap(); break;
        case "!go": if (!a || !goTo(pawn, a.toLowerCase())) { chat("!go " + Object.keys(PLACES).join(" ")); chat("secrets: !go " + Object.keys(SECRET_PLACES).join(" ")); } else if (SECRET_PLACES[a.toLowerCase()]) chat(SECRET_PLACES[a.toLowerCase()][4]); break;
        case "!open": pressButton("cells", pawn); break;
        case "!press": if (!a || !pressButton(a, pawn)) chat(`no button ${a ?? ""}`); break;
        case "!fire": if (a && b) for (const e of Entities.FindByName(a)) e.FireInput({ input: b, value: rest.join(" ") || undefined, activator: pawn }); break;
        case "!where": chat(`${Math.round(o.x)} ${Math.round(o.y)} ${Math.round(o.z)}, view ${Math.round(pawn.GetEyeAngles().yaw)}, team ${pawn.GetTeamNumber()}`);
    }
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
    for (const slot of [...droppers.keys()]) safely("dropper reset", () => endDropper(slot));
    for (const pawn of alivePawns()) safely("unghost", () => setGhost(pawn, false));
    safely("colors reset", endOrder); safely("colors hide", hideColors); // also hides a line, circle or ladder that was still out
    ghosts.clear(); hidden.clear(); pickedUp.clear(); boosted.clear(); resetColors();
    Object.assign(rope, { on: false, last: undefined, autoOff: false, colors: false, drawn: false, hurtAt: 0, speed: 0 }); rope.touching.clear();
    levelSigns(0); setSign("colors_damage_sign", DAMAGE_PIC[colors.damage]); safely("rope text", ropeText);
    safely("panels reset", resetPanels); safely("heal reset", () => setHeal(true)); safely("gravity reset", () => { setLowGravity(false); setBhop(false); hops.clear(); climbOrder.next = 0; lastSeen.clear(); }); safely("dodge reset", () => { dodge.last = undefined; });
    safely("disco reset", () => playSong(0)); safely("tapper reset", tapperNewRound); safely("rogue reset", rogueNewRound); safely("follower reset", resetFollower);
    for (const [what, reset] of [["doors", resetDoors], ["escalators", resetEscalators], ["powers", resetPowers], ["cells", resetCells], ["secrets", resetSecrets], ["pieces", resetPieces], ["blob", resetBlob], ["tron", resetTron], ["bee", resetBee], ["surf times", resetSurfTimes], ["hud", resetHud]]) safely(what + " reset", reset);
    later(1, refreshSigns); later(3, refreshSigns); // in case the map puts its brushes back after the script
    tell("round_start", "CancelPending"); later(0.2, () => tell("round_start", "Trigger")); // gates, cells after 45 s, grenade, drone gun: see fix_rounds.py
    settings.clock = true;
}
function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    const now = Instance.GetGameTime();
    Instance.SetNextThink(now); // first line, so an error below can't stop the loop
    const pawns = alivePawns();
    safely("jumprope", () => updateRope(pawns, now));
    safely("colors", () => updateColors(pawns, now));
    safely("dropper", () => updateDroppers(pawns));
    safely("ghosts", () => updateGhosts(pawns));
    safely("low gravity", () => updateLowGravity(pawns));
    safely("winners", () => updateWinners(pawns)); // before the waiting moves to a step
    updateWaiting(now);
    safely("auto bhop", () => updateBhop(pawns, now));
    safely("cells", () => updateCells(pawns, now));
    safely("settings", () => updateSettings(now));
    safely("boost", () => updateBoost(pawns, now));
    safely("river", () => updateRiver(pawns));
    safely("surf floor", () => updateSurf(pawns, now));
    safely("dodge", () => updateDodge(pawns));
    safely("disco", () => updateDisco(pawns, now));
    safely("tapper", () => updateTapper(pawns, now));
    safely("rogue", () => updateRogue(pawns));
    safely("follower", () => updateFollower(pawns, now));
    safely("doors", () => updateDoors(pawns));
    safely("deathrace", () => updateDeathrace(pawns, now));
    safely("powers", () => updatePowers(pawns, now));
    safely("secrets", () => updateSecrets(pawns, now));
    safely("dancers", () => updateDancers(now));
    safely("blob", () => updateBlob(pawns, now));
    safely("tron", () => updateTron(pawns, now));
    safely("bee", () => updateBee(pawns, now));
    safely("surf times", () => updateSurfTimes(pawns, now));
    safely("help", () => updateHelp(pawns, now));
    safely("button test", () => logUse(pawns));
});
const repeatSettings = () => { const now = Instance.GetGameTime(); settings.repeat = [now + 1, now + 4]; };
Instance.OnActivate(() => { wake(); repeatSettings(); safely("reset", resetRound); debug("script started"); });
Instance.OnRoundStart(() => { wake(); applyRules(); safely("reset", resetRound); safely("settings", reportRules); });
Instance.OnPlayerReset(({ player }) => {
    wake();
    Instance.QueueAfterThinks(() => safely("spawn", () => {
        if (!player?.IsValid() || !player.IsAlive()) return;
        if (!player.FindWeaponBySlot(CSGearSlot.KNIFE)) player.GiveNamedItem("weapon_knife", true);
        setGhost(player, false);
    }));
});
Instance.OnScriptReload({ before: () => ({ ...shown }), after: (old) => { Object.assign(shown, old); wake(); repeatSettings(); applyRules(); safely("reload", resetRound); debug("script reloaded"); } });

// ---------------------------------------------------------------- words of the Spelling Bee (easy, medium, hard), from the original bee.nut: "word|definition"
var WORDS = [
    ["stalk|v. to seek out game for food or sport; n. the stem of a plant", "fault|n. a defect in character; responsibility for wrongdoing or failure", "pause|v. to stop for a short time before going on; n. a short break or rest from what has been going on.", "cause|n. something or someone that brings about a result or effect; an idea or goal that many are interested in; v. to make happen; be the cause of", "vault|n. a strongroom or compartment often made of steel for safekeeping of valuables; v. and adj. 1 jump across or leap over; 2 having a hemispherical vault or dome", "because|conj. or prep. on account of", "fawn|n. a young deer less than one year old", "draw|v. 1 make a mark or lines on a surface; 2 cause to move by pulling; n. a gully that is shallower than a ravine", "thaw|v. to go from a solid to a liquid state", "yawn|n. an opening of the mouth wide while taking a deep breath often as an involuntary reaction; v. to open the mouth wide and take a deep breath", "dawn|n. the first light of day; v. become clear or enter one's consciousness or emotions", "lawn|n. a plot of grass usually tended or mowed as one around a residence or in a park or estate", "straw|n. 1 hollow stalks or stems of grain after threshing; 2 a thin paper or plastic tube used to suck liquids into the mouth", "chalk|n. a hard powdery substance that is used as a blackboard crayon; v. to record or note something", "haunt|v. 1 to stay in ones mind continually; 2 to visit frequently 3 to appear in the form of a ghost.", "collect|v. get or gather together", "animal|n. a living organism characterized by voluntary movement; adj. marked by the appetites and passions of the body", "angry|adj. feeling or showing an intense emotional state of displeasure", "announcer|n. a person who ann.ces; specif; one who introduces radio or television programs; identifies the station; reads the news; etc.", "angle|n. and v. 1 the figure made by two lines or rays coming from a single point; 2.the space between such lines measured in degrees.", "cousin|n. the child of your aunt or uncle", "count|v. to find the sum of by noting each one as it is being added; to place reliance or trust", "anchor|n. a device usually of metal that is attached to a boat by a cable and that when thrown overboard digs into the earth and holds the boat in place", "coast|n. the shore of a sea or ocean; v. move effortlessly by force of gravity", "coil|v. to wind or move in a spiral course; n. a structure consisting of something wound in a continuous series of loops", "couch|n. an upholstered seat for more than one person; v. formulate in a particular style or language", "cough|v. and n. to force air from the lungs with a sharp short noise or series of noises", "angel|n. 1.a spiritual being who acts as a servant or messenger of God; 2.a person who has great goodness and kindness.", "collar|n. the part of a garment at the neck especially of a shirt or jacket; v. to take physical control or possession of something suddenly or forcibly", "answered|v. something spoken or written in reaction especially to a question; reply or respond to", "tuesday|n. the third day of the week; abbrev. Tue;Tues; Tu; or T", "wednesday|n. the fourth day of the week. Wednesday comes between Tuesday and Thursday", "thursday|n. the fifth day of the week; abbrev. Thur; Thurs; Thu; Th; or T", "yesterday|adv. on the day before today; n. 1 the day before today; 2 the recent past", "holiday|n. a day on which most people do not work in honor or celebration of some person or event", "pray|v. 1 to ask for something in a serious or sincere manner; 2 to thank ask or speak to God or some other spiritual being.", "betray|v. to be disloyal to; to show; to reveal.", "flight|n. 1 an act of passing through air or space by flying; 2 a trip on a plane from one place to another; 3 an act or instance of fleeing.", "height|n. the distance of something or someone from bottom to top; the highest part or point; the most extreme or advanced point", "eight|adj. or n. totaling one more than seven", "delight|n. great pleasure or joy; v. 1 to give great pleasure or joy; 2 to take or find pleasure", "slight|adj. of a size that is less than average; lacking bodily strength; small in degree; v. to cause hurt feelings or deep resentment in", "weight|n. the amount that something weighs; a heavy object -as a metal ball- used in athletic exercises and contests", "fright|n. 1 strong fear caused by sudden danger; 2 something or someone that causes such fear.", "afternoon|n. the time of day from noon to evening any period of beginning decline", "anyone|any person; anybody.", "asleep|adj. sleeping; lacking in sensation or feeling", "cupboard|n. a closet or cabinet with shelves for holding cups; plates; food; and the like", "downstairs|n. the lower floor or floors of a building; adj. on or of lower floors of a building; adv. down the flight of steps;", "everybody|pron. every person", "everyone|pron. every person", "maybe|adv. it is possible", "myself|pron. 1 used as an intensive of me or I; 2 used reflexively in place of me as the object of a preposition or as the direct or indirect object of a verb", "overboard|adv. over the side of a ship into the water", "sailboat|n. a boat having a sail or sails by means of which it is propelled", "snowstorm|n. a storm with widespread snowfall accompanied by strong winds", "sometimes|plural adv. on some occasions", "surfboard|n. a long; narrow board used in the sport of surfing", "upstairs|n. and adj and adv. the part of a building above the ground floor", "gentle|adj. soft and mild; not harsh or stern; v. to tame or calm", "taught|v. impart skills or knowledge to", "caught|v. to take physical control or possession of", "wear|v. 1 be dressed in; 2 have on one's person; n. impairment resulting from long use", "weigh|v. 1 to measure the weight of by using a scale; 2 to think about carefully before making a decision. 3 to have a particular amount of weight.", "through|adj. having completed an action or process; prep. in at one end or side and out at the other", "enough|adj. adequate for the want or need; pron. an adequate quantity.", "field|n. a piece of land cleared of trees and usually enclosed; v. catch or pick up balls in baseball", "believe|v. to regard as right or true; to have as an opinion", "favorite|adj. best liked", "loose|adj. not tightly fastened or tied or stretched; v. to set free", "scarf|n. a broad band of cloth worn about the shoulders or around the neck or over the head or about the waist", "surprise|n. something that makes a strong impression because it is so unexpected; v. come upon or take unawares", "whether|conj. if; used to introduce two or more situations of which only one can occur", "wrestle|v. to take part in the sport of wrestling or to struggle to throw and hold another to the ground; to struggle or fight usually followed by with", "busy|adj. 1 occupied in some activity; at work; 2 crowded with or characterized by much activity", "video|n. the picture part of television; adj. having to do with the picture part of television or any images shown on a screen.", "gold|symbol-Au; atomic number-79; a precious yellow metallic element highly malleable and ductile and not subject to oxidation or corrosion", "safe|adj. free from danger or the risk of harm; n. strongbox where valuables can be safely kept", "hello|Interjection. an expression of greeting", "secret|adj. not known or meant to be known by the general population; n. information shared only with another or with a select few", "maine|n. a state in New England", "spray|v. to cover by or as if by scattering something over or on", "coach|n. a person who trains performers or athletes; v. to give advice and instruction to someone regarding the course or process to be followed", "week|n. 1 a period of seven consecutive days starting on Sunday; 2 any period of seven consecutive days", "seem|v. 1 to appear to be or do; 2 to appear to be real", "tight|adj. 1 snug; trim; close in fit or timing; 2.fastened or shut in a secure way; fixed in place.", "load|n. 1 a quantity that can be processed or transported at one time; 2 a considerable amount; v. fill or place a burden on", "toast|n. 1 slices of bread that have been browned; 2 a drink in honor of or to the health of a person or event; v. make brown and crisp by heating", "why|adv. for what? for what reason cause or purpose?; n. the cause or intention underlying an action or situation", "dismiss|v. 1 to send away or allow to go away; 2.to remove from a job; fire. 3 to reject as not worth considering.", "disgrace|n. a cause of shame", "disable|v. 1 make unable to perform a certain action; 2 injure permanently", "disapprove|v. consider bad or wrong or inappropriate", "disrepair|n. the condition of needing repairs; state of neglect; dilapidation", "disregard|v. to pay no attention to; ignore; n. lack of attention or respect", "display|n. a public show or exhibition; v. to show or make visible or apparent", "disappear|v. to cease to be seen", "displaced|v. 1 to force to leave an area; 2 to change the place or position of", "disbelief|n. a condition of being unable or not willing to believe.", "dishonor|v. bring shame upon; n. a state of shame or disgrace", "discuss|v. to talk together about; to consider in writing or speech", "discussion|n. an exchange of views on some topic", "disconnect|v. to break off or stop the connection of or between; to break the flow of electric current to; separate from the power source", "discard|v. to throw away or abandon; get rid of as having no value", "checking|v. to make sure that something is correct or satisfactory", "lightning|n. a brilliant electric spark discharge in the atmosphere occurring within a thundercloud between clouds or between a cloud and the ground", "something|pron. 1 a certain undetermined or unspecified thing; 2 an unspecified or unknown amount; 3 an impressive or important person or thing or event", "hoping|v. expect and wish", "smiling|n. a facial expression characterized by turning up the corners of the mouth; usually shows pleasure or amusement; v. change one's facial expression by turning up the lips", "smelling|v. 1 inhale the odor of; 2 emit an odor; n. the act of perceiving the odor of something", "lying|v. to occupy a place or location; v. or n. not telling the truth", "writing|to form letters or words on a surface with an instrument -as a pen or pencil-", "drawing|n. the art of representing something by lines made on a surface with a pencil or pen; v. cause to move by pulling", "hurrying|v. to move or act with speed; to rush", "studying|v. contemplate; learn; n. learning; analysis", "anything|pron. a thing of any kind", "swimming|v. travel through water; n. the act of traveling through water; adj. filled or brimming with tears", "hiking|v. 1 walk a long way; 2 increase", "worrying|v. to experience concern or anxiety; n. an uneasy state of mind usually over the possibility of an anticipated misfortune", "happiness|n. the fact or condition of being glad.", "happen|v. to take place; occur; befall to be or occur by chance or without plan; to have the luck or occasion; chance", "arrival|n. 1 coming to stopping-place or destination; 2 accomplishment of an objective", "arrive|v. reach a destination", "earrings|n. a ring or other small ornament for the lobe of the ear; either passed through a hole pierced in the lobe or fastened with a screw or clip", "carry|v. to support and take from one place to another", "hopped|v. jump lightly", "stripped|v. 1 to remove; 2 make naked; undress to deprive or disposses", "shipped|v. transport commercially", "skipped|v. 1 jump lightly; 2 bypass; 3 intentionally fail to attend", "supplies|plural v. to make available for use; n. an amount of something available for use", "squirrel|n. a small rodent with a long tail", "mirror|n. a reflecting surface; a pattern for imitation", "tomorrow|adv. on or during the day after today at some time in the indefinite future", "worry|v. to experience concern or anxiety; n. an uneasy state of mind usually over the possibility of an anticipated misfortune", "minute|n. a unit of time equal to sixty seconds; adj. very small in size", "excuse|n. 1 a reason offered to explain or ask for pardon for a fault; 2 a reason or explanation used to escape blame; v. to allow someone to leave", "due|adj. owed and payable immediately or on demand; n. that which is deserved or owed; adv. directly or exactly", "tale|n. 1 a trivial lie; narrative a literary composition in narrative form a piece of gossip a falsehood; 2 a message that tells the particulars of an act or occurrence", "soar|v. to fly high", "sauce|n. flavorful relish or dressing or topping served as an accompaniment to food; v. add zest or flavor to", "special|adj. being unusual and especially better in some way", "dream|n. 1 a series of mental images and emotions occurring during sleep; someone or something wonderful; 2 a cherished desire; v. indulge in a fantasy", "fought|v. to oppose someone in physical conflict; to try hard", "thought|v. to have as an opinion; n. something imagined or pictured in the mind", "friend|n. a person who has a strong liking for and trust in another", "screech|n. a shrill harsh cry usually expressing pain or terror", "stitches|plural n. a single complete in-and-out movement of the threaded needle in sewing; v. fasten by sewing", "clothes|plural n. a covering designed to be worn on a person's body", "wrote|v. to form letters or words on a surface with an instrument -as a pen or pencil", "bank|n. 1 the land around a body of water; 2 a place of business that lends or exchanges or takes care of or issues money", "theater|n. a building for housing dramatic presentations or stage entertainments or motion-picture shows; place in which military operations are in progress", "feather|n. one of the things that grow from a bird's skin that form the covering of its body; v. to line or cover or decorate with feathers", "weather|n. the meteorological conditions - temperature and wind and clouds and precipitation; v. face or endure with courage", "death|n. the act or fact of dying; permanent ending of all life in a person or animal", "breath|n. 1 the air that flows into and out of the lungs during breathing; respiration; 2 a slight movement of the air", "beat|v. 1 to hit again and again; 2 to win against; defeat; 3 to stir rapidly; n. 1 a hit or blow; 2 musical rhythm; adj. very tired; exhausted", "speed|n. 1 distance travelled per unit time; 2 changing location rapidly; v. step on it", "greed|n. excessive desire for getting or having; esp. wealth; desire for more than one needs or deserves; avarice; cupidity", "needle|n. 1 a slender pointed steel instrument used in sewing or piercing tissues; 2 the leaf of a conifer; v. goad or provoke as by constant criticism", "hook|n. a curved or bent tool for catching or holding or pulling; v. to catch -a fish- with a hook; v. to hold hang or pull with a hook; to bend sparply", "shook|v. move or cause to move back and forth; stir one's feelings or emotions", "brook|n. a small stream", "crook|n. and v. 1 someone who has committed or been legally convicted of a crime; 2 a circular segment of a curve; 3 a long staff with one end being hook shaped", "thank|v. 1 to say that one is grateful to; 2.used ironically to assign blame or responsibility for something; 3 to hold responsible", "almost|adv. very close to but not completely", "again|adv. anew", "airplane|n. an aircraft that has a fixed wing and is powered by propellers or jets", "alarm|n. a warning of danger; v. to strike with fear", "around|adv. 1 in a circle; 2 in the area or vicinity", "aware|adj. knowing or realizing", "area|n. 1 a particular geographical region of indefinite boundary; 2 a particular geographical region of indefinite boundary", "always|adv. at all times", "agree|v. to have or come to the same opinion or point of view", "alley|n. a narrow street or passageway between buildings", "along|adv. 1 in accompaniment or as a companion", "alone|adj. or adv. not being in the company of others", "author|n. a person who creates a written work", "alphabet|n. the letters of a written language given in proper order.", "attic|n. floor consisting of open space at the top of a house just below roof", "scared|v. 1 to fill with fear or terror; 2 cause to lose courage; adj. made afraid", "laughed|v. the manifestation of joy or mirth or scorn", "planned|v. think out; prepare in advance", "named|v. assign a specified usually proper proper name to", "hundred|adj. being ten more than ninety; ten tens", "hoped|v. expect and wish", "turned|v. change orientation or direction", "spied|v. to watch or observe closely and secretly", "fried|v. cook on a hot surface using fat; adj. cooked in fat", "cried|v. 1 shed tears; 2 utter a sudden loud noise", "tried|v. make an effort or attempt", "studied|v. contemplate; learn", "dried|v. remove the moisture from; adj. not still wet", "scrubbed|v. to clean or wash by rubbing or brushing hard", "watched|v. 1 to look closely or carefully; 2.to look or wait in anticipation; 3 to be careful.", "habit|n. 1 something that a person does so often that it is done without thinking; 2 a special kind of clothing worn by certain groups.", "split|v. 1.to divide along the length or in layers; 2.to break up or separate by force or as though by force; tear apart; 3.to divide into parts", "rabbit|n. a small mammal with long ears and long back legs for running or jumping; also called a hare", "credit|n. 1 honor or praise; a way of expressing thanks; 2 a way of buying things and paying for them later -He has a lot of good credit.-", "practice|v. to do over and over so as to become skilled; n. working at a profession or occupation", "price|n. the sum or amount of money or its equivalent for which anything is bought sold or offered for sale.", "slice|n. 1 a serving that has been cut from a larger portion; 2 a share of something; v. make a clean cut through", "voice|n. the sounds from the mouth made in speaking or singing; v. to make known", "choice|n. an act of choosing or selecting; selection; adj. of high quality; excellent.", "twice|adv. on two occasions or in two instances two times two times as much or as many; twofold; doubly", "police|n. the governmental department organized for keeping order and enforcing the law; v. maintain the security of by carrying out a control", "nice|adj. 1 pleasant or pleasing or agreeable in nature or appearance; 2 done with delicacy and skill", "knit|v. 1 to make by joining together loops of yarn by hand with long needles or by machine; 2 to bring into a whole; unite", "visit|v. and n. 1 to go or come to see; 2.to stay with for a short time as a guest.", "quit|v. to give up or stop doing something", "people|n. human beings in general", "custom|n. a long-standing tradition; adj. made specially for individual customers", "praise|v. 1 to speak well of; 2 to honor with words or song; n. words that show admiration or respect.", "raisin|n. dried grape", "stair|n. a flight of steps; stairway a single step; esp. one of a series forming a stairway", "stare|v. look at with fixed eyes; n. a fixed look with eyes open wide", "hare|n. swift timid long-eared mammal larger than a rabbit having a divided upper lip and long hind legs", "laugh|n. the sound of the manifestation of joy or mirth; v. the manifestation of joy or mirth or scorn", "survey|v. to look over; to examine; n. a study designed to gather information about a subject.", "august|n. the eighth month of the year. It has thirty-one days.", "guess|n. an opinion or judgment based on little or no evidence; v. to form an opinion from little or no evidence", "grieve|v. to feel deep sadness or mental pain", "together|adv. 1 in each other's company; 2 at the same time", "build|v. 1 make by putting together materials and parts; 2 to produce or bring about especially by long or repeated effort", "bruise|v. to wound or damage without causing a break in the skin or bone; n. an injury due to bruising; contusion.", "fair|adj. free from favoritism or self-interest; attractive in appearance; n. a traveling show with rides and games", "pair|n. and v. 1 two things that are alike and meant to be used together; 2.a single object made up of two parts joined together. 3 two persons together like a couple", "hair|n. any of the cylindrical filaments characteristically growing from the epidermis of a mammal", "stairs|n. a flight of steps; stairway a single step; esp. one of a series forming a stairway", "near|not far; close;", "clear|adj. free from clouds; v. remove", "heard|v. to take in through the ear", "fear|n. an unpleasant often strong emotion caused by expectation or awareness of danger; v. concern about what may happen", "search|v. try to locate or discover; n. the activity of looking thoroughly in order to find something", "steer|v. to guide or control the course of; n. a type of male cow raised to produce beef", "stereo|n. a stereophonic high-fidelity sound reproduction device; adj. designating sound transmission from two sources through two channels", "turkey|n. any of a family -Meleagrididae- of large; gallinaceous North American birds with a small; naked head and spreading tail", "third|adj. coming next after the second and just before the fourth in position; n. one of three equal parts of a divisible whole", "nurse|n. a person who is trained to care for sick and injured people v. 1 to give medical care to; 2 to feed from a breast.", "world|n. 1 the universe; everything that exists; 2.the earth and all those who live on it. 3 the whole human race; all people. 4 a great amount.", "unfold|v. 1 extend or stretch out to a greater or the full length; 2 develop or come to a promising stage", "insect|n. small animals without backbones -as spiders or flies- that have bodies made up of segments", "invite|v. to ask in a polite way to come somewhere or do something; to welcome or ask for; to bring about by doing or saying; to risk causing", "unusual|adj. noticeably different from what is generally found or experienced", "uncommon|adj. unusual or rare", "unafraid|adj. 1 oblivious of dangers or perils or calmly resolute in facing them; 2 free from fear or doubt; easy in mind", "unlucky|adj. unfortunate", "instead|adv. in place of the person or thing mentioned", "untie|v. 1 undo the ties of; 2 cause to become loose", "unload|v. 1 to remove the load from; 2 to remove; 3 to remove the ammunition from.", "inventor|n. a person who invents; esp; one who devises a new contrivance; method; etc.", "initial|adj. coming before all others in time or order; v. mark with the first letters of one's name", "until|prep. up to the time of", "unsure|adj. lacking or indicating lack of confidence or assurance", "unwrap|v. to remove or open the wrapping of", "tired|v. 1 to become in need of rest; 2 become bored or impatient; adj. depleted of strength or energy", "dyed|v. to give color or a different color to", "mixed|v. to put different things together so that the parts become one; 2.to put together in a confused way; 3.to meet and greet other people", "listened|v. to try to hear; to pay attention to", "shouted|v. utter in a loud voice; talk in a loud voice", "returned|v. 1 to go back or come back; 2.to send put give or take back to an earlier place", "acted|v. to give the impression of being; to present a portrayal or performance of", "stated|v. express in words; adj. declared as fact", "raced|v. to engage in a contest -especially of speed-", "remarked|v. make mention of; make or write a comment on", "fed|v. to provide food or meals for", "pierced|v. 1 make a hole into; 2 cut or make a way through; 3 move or affect deeply or sharply", "died|v. pass from physical life and lose all bodily attributes and functions necessary to sustain life", "delighted|v. 1 to give great pleasure or joy; 2 to take or find pleasure", "smiled|v. change one's facial expression by turning up the corners of the mouth; usually shows pleasure or amusement", "happily|adv. merrily or in a joyous manner", "barrel|n. 1 a cylindrical container that holds liquids; 2 a tube through which a bullet travels when a gun is fired; 3 a bulging cylindrical shape; hollow with flat ends", "rearrange|v. put into a new order or arrangement", "dripped|v. fall in drops; n. flowing in drops", "terrace|n. 1.a flat paved surface outside of a house or other building; patio; 2.a flat raised section of ground; 3.a small balcony with a roof.", "puppies|n. a young dog", "happier|adj. merrily or in a joyous manner", "applied|v. to occupy oneself diligently or with close attention", "supplying|n. an amount of something available for use", "sorry|adj. 1 feeling regret sympathy or sadness; 2 of low quality; terrible; poor; 3 without honor; low; Interjection. used as an expression of apology", "correct|adj. being in agreement with the truth or a fact or a standard ; v. to point out or mark the errors in", "hurry|verb and noun. to move or act with speed; to rush", "surrounds|plural v. to enclose on all sides", "purr|n. and v. a low; vibratory sound made by a cat when it seems to be pleased any sound like this", "currency|n. 1 something that is used as a medium of exchange; money; 2 general acceptance; prevalence; vogue", "giant|adj. unusually large", "ninety|adj. or n. nine times ten", "want|v. to have an earnest wish to own or enjoy; n. the state of lacking sufficient money or material possessions", "sequel|n. something that follows", "trade|n. and v. 1 the act of exchanging or buying and selling goods; 2 a job that involves a particular skill", "said|v. express in words; adj. being the one previously mentioned or spoken of", "wreck|n. an action or event that results in great or total destruction; v. 1 to ruin or destroy; 2 to tear down or apart.", "bridge|n. a structure built over something so people can cross; v. to make a passage over", "sneak|v. to go stealthily or furtively; n. person who is very dishonest; adj. marked by quiet and caution and secrecy", "bought|v. obtain by purchase", "soak|v. submerge in a liquid; adj. wet through and through", "lose|v. to be unable to find or have at hand; to fail to win or gain or obtain", "doubt|n. the state of being unsure of something; v. consider unlikely or lack confidence in", "sure|adj. exercising or taking care great enough to bring assurance; adv. definitely or positively", "whirl|to turn or spin quickly on a central point; to turn or change direction suddenly; wheel about; to have a feeling of spinning quickly; reel;", "full|adj. containing as much or as many as is possible or normal; adv. to the greatest degree or extent", "puddle|n. a small pool of water; v. wade in or dabble in a small pool of wtaer", "illness|n. impairment of normal physiological function affecting part or all of an organism", "gallon|n. abbrev. gal. a unit of liquid measure; equal to four liquid quarts", "smell|v. 1 inhale the odor of; 2 emit an odor; n. any property detected by the olfactory system", "odd|adj. 1 miscellaneous; 2 not divisible by two; 3 not easily explained", "million|n. the number that is represented as a one followed by six zeros; a very large indefinite number", "paddle|n. and v. 1 an oar with a wide flat blade and long handle; 2 a similar smaller device with a short handle used to hit the ball in table tennis.", "village|n. a community of people smaller than a town", "dollar|n. the basic monetary unit of the U.S; equal to 100 cents; symbol - $", "ladder|n. a framework consisting of two parallel sidepieces connected by a series of rungs or crosspieces on which a person steps in climbing up or down", "collie|n. any of a breed of large; long-haired dog with a long; narrow head; first bred in Scotland for herding sheep", "balloon|n. 1 small thin inflatable rubber bag with narrow neck; 2 large tough nonrigid bag filled with gas or heated air; v. ride in a hot-air blimp", "yellow|the color of an egg yolk or ripe lemon; the color between orange and green on the color spectrum; cowardly.", "hollow|empty out; make concave; an empty space inside something; hole; cavity; gap.", "recycle|v. to obtain a raw material by separating it from a by-product or waste product", "refill|v. make full again; n. a prescription drug that is provided again", "recess|n. a momentary halt in an activity; a period during which the usual routine of school or work is suspended; a hollowed-out space in a wall", "rebel|n. a person who rises up against authority", "remain|v. to go on being; continue in a particular way without a change; to stay or be left in the same place after others have gone", "recipe|n. a list of ingredients and instructions for making a food dish", "ready|v. to cause to be ready or to make ready; prepare; adj. 1 prepared; 2 able to perform or be used; fit; 3 quick to answer; 4 willing.", "reread|v. read again", "really|adv. in fact; actually; certainly; truly; interjection . used to show disgust surprise or doubt.", "reduce|v. make less; decrease; to lower in degree intensity", "rewrite|v. revise", "review|v. to examine or look over again; to give a report on the strengths and weaknesses of; to look back over; think back on; n. a looking back over past", "record|v. set down in permanent form; n. the sum of recognized accomplishments", "report|n. a written document or verbal account describing the findings of some individual or group; v. to give an account or representation of in words", "resource|n. a new or a reserve source of supply or support; the ability to meet and deal with difficult situations", "graceful|adj. moving easily; having beauty of movement.", "lively|adj. full of life and energy", "suddenly|adv. happening without warning or in a short space of time", "finally|adv. after a long time", "helpful|adj. giving help or aid", "careful|adj. taking care in one's actions; cautious; done with care and effort.", "beautiful|adj. very pleasing to look at ; of weather highly enjoyable", "early|before the usual or expected time; in the first part of something; near the beginning of something", "wonderful|adj. extraordinarily good; used especially as intensifiers", "quietly|adv. free of noise or uproar; refraining or free from activity", "noisily|adv. with much noise or loud and unpleasant sound", "slowly|adv. not moving or not able to move quickly; taking a long time;", "silly|adj. without good sense; foolish.", "multiply|v. to increase the number degree or amount of;", "surely|adv. definitely or positively", "wagon|n. any of various kinds of wheeled vehicles drawn by a horse or tractor", "final|adj. not to be altered or undone; n. an examination administered at the end of an academic term", "travel|v. to take a trip especially of some distance", "cents|plural n. a bronze coin of the U.S. the 100th part of a U.S. dollar; a monetary coin", "garden|n. a plot of ground where plants are cultivated; v. work in above", "sugar|n. a sweet substance that is made up wholly or mostly of sucrose is colorless or white when pure is obtained from plants and is used as a sweetener", "chance|n. a possibility due to a favorable conditions; a risk involving danger", "circle|a closed curve made up of points that are all the same distance from a fixed center point; a group of people who are related by blood", "pencil|n. a thin cylindrical pointed writing implement; v. write or draw or trace with a pencil", "circus|n. a traveling show that usually includes performances by acrobats and clowns and trained animals", "nickel|Symbol-Ni; atomic number-28; a silver-white hard malleable ductile metallic element capable of a high polish and resistant to corrosion", "center|n. the middle point; the object upon which interest and attention focuses", "erase|v. to rub or scrape or wipe out -esp. written or engraved letters-", "paper|n. 1 a thin flexible material made usually in sheets from a pulp prepared from rags or wood or other fibrous material; 2 an essay", "since|adv. 1 from then until now; 2 at some or any time between then and now; subsequently; 3 before the present time; before now; ago", "place|1. a certain area of space that is taken up by something; 2 a duty or job 3 one's home 4 a point in a series 5 a proper position", "pretty|adj. pleasing or attractive to the eyes or ears; adv. somewhat or fairly; very; quite", "wife|n. a married woman; a man's partner in marriage", "pale|adj. lacking a healthy skin color", "cheek|n. 1 either side of the face between the nose and ear and below the eye; 2 either of the two large fleshy masses of muscular tissue that form the human rump", "cheese|n. a food made by pressing together a mass of soft thick soured milk solids.", "chocolate|n. candy made from the seeds of cacao roasted and husked and ground; a dark brown color", "knuckle|n. a joint of the finger", "breakfast|n. the first meal of the day", "wheel|n. and v. 1 a round frame that turns on the axle; 2.any instrument or device that looks or acts like such a frame. 3 plural moving forces.", "sought|v. 1 try to locate or discover; 2 try to get or reach", "foal|n. a young horse; mule; donkey; etc; colt or filly", "foam|n. a light mass of fine bubbles formed in or on a liquid", "would|v. past tense of will that is used to express desire or intent", "shrink|v. to become smaller in size or volume through the drawing together of particles of matter", "began|v. 1 to do the first step in a process; 2 set in motion cause to start", "woman|n. an adult female human being", "gain|v. 1 obtain; 2 derive a benefit from; 3 increase in; n. a quantity that is added", "pain|n. a sharp unpleasant sensation usually felt in some specific part of the body", "brain|n. 1.the organ inside the skull of humans and animals; 2 intelligence.", "stain|v. 1 make dirty or spotty; 2 color with a liquid dye or tint; n. 1 a soiled or discolored appearance; 2 a dye or other coloring material", "chain|n. 1 a flexible series of joined links; usually of metal; 2 a series of things depending on each other as if linked together; v. fasten or secure with above", "plain|adj. 1 not complicated or fancy; without anything extra; 2 easily seen or heard; n. a large flat area of land without trees;", "certain|adj. having or showing a mind free from doubt", "grain|n. 1 a small hard seed or seedlike fruit; esp. that of any cereal plant; 2 a small hard particle; 3 the direction or texture of fibers found in wood or leather", "ocean|n. the whole body of salt water that covers nearly three-fourths of the earth", "clean|v. to remove dirt or stains from; adj. 1 not dirty or stained; 2 pure; free from pollution", "groan|v. and n. to make a deep sound made to show pain grief or sadness.", "moan|n. a long low sound of pain grief or sorrow; v. to make a moan or a similar sound; to express unhappiness; complain", "loan|n. the temporary provision of money usually at interest; v. give temporarily", "onion|n. a round bulb vegetable with a sharp taste and smell", "once|adv. one time only", "oatmeal|n. oats ground or rolled into meal or flakes a porridge made from such oats", "dimmed|v and adj. 1.not well lighted; dark; 2.faint or dull; 3.not clear to the senses or mind; 4.not able to see or understand clearly.", "different|adj. being not of the same kind", "dirt|n. 1 any unclean or soiling matter; 2 earth or garden soil", "dirty|adj. soiled or likely to soil with dirt or grim", "odor|n. any property detected by the olfactory system", "order|n. a tidy state; v. to give a request or demand for; to put in order; organize", "oregon|NW coastal state of the U.S; admitted in 1859; 95,997 sq mi 248,631 sq km; pop. 3,421,000; capital Salem", "orange|n. or adj. of the color between red and yellow; n. round fruit of any of several citrus trees", "owl|n. nocturnal bird of prey with hawk-like beak and claws and large head with front-facing eyes", "division|n. the act or process of a whole separating into two or more parts or pieces", "dinosaur|n. any of numerous extinct terrestrial reptiles of the Mesozoic era", "our|pron. that which belongs to us", "losing|v. to fail to win or gain or obtain; to be unable to find or have at hand", "freezing|n. the withdrawal of heat to change something from a liquid to a solid; v. 1 change to ice; 2 be cold", "crying|v. 1 shed tears; 2 utter aloud; n. the process of shedding tears; adj. noisy with or as if with loud weeping and shouts", "frying|v. cook on a hot surface using fat; n. cooking in fat or oil in a pan or griddle", "dropping|v. 1 fall to a lower place or level; 2 let fall to the ground", "surviving|v. stay alive or continue to exist", "hopping|v. jump lightly", "stopping|v. come to a halt", "planning|v. think out; prepare in advance; n. an act of formulating a program for a definite course of action", "snapping|v. 1 separate; break 2 to snatch or grasp quickly or eagerly; 3 utter in an angry sharp or abrupt tone; 4 click", "dancing|v. to move the body and feet in rhythm; ordinarily to music; n. moving feet and body to music", "happening|n. something that happens; occurrence; incident; event a theatrical performance of unrelated and bizarre or ludicrous actions", "morning|n. 1 the first part of the day ending at or around noon; 2 sunrise; daybreak; dawn", "using|v. 1 to bring into service; 2 to spend; consume.", "pleasing|v. to give pleasure or satisfaction to; adj. giving pleasure and satisfaction", "salmon|n. any of various large food and game fishes of northern waters; adj. of orange tinged with pink", "common|adj. 1 widely existing; 2 belonging to or participated in by a community as a whole", "lesson|n. something to be learned; an exercise or assignment that a student is to prepare or learn within a given time; unit of instruction", "cannon|n. a large heavy gun usually mounted on wheels", "dragon|n. an imaginary monster that looks like a giant lizard with wings claws and a long tail", "crayon|n. a stick of colored wax or charcoal or chalk used for drawing or writing", "lick|v. 1 to pass the tongue over 2 beat thoroughly and conclusively in a competition or fight", "thick|adj. having or being of great depth or extent from one surface to its opposite", "quick|adj. or adv. rapid or swift", "dead|adj.1. no longer living; 2 not working", "spread|v. distribute or disperse widely; n. process or result of distributing or extending over a wide expanse of space", "head|n. 1 the top or leading part of an animal body; 2.mind; intellect; understanding. 3 a position of leadership or authority or the person in such a position.", "thread|n. a thin string made of strands twisted together; v. 1 to go along on carefully or with difficulty; 2 pass a cord of fibers through", "vegetation|n. green leaves or plants; dull or inactive living", "subtraction|n. 1 the taking away of a part of something; 2.an operation that finds the difference between two numbers or how many are left when some are taken away.", "globe|n. the planet Earth; a sphere on which is depicted a map of the earth", "stole|v. 1 to take the property of another without permission or right; 2 move stealthily", "central|adj. coming before all others in importance", "perch|v. to come to rest after descending from the air", "speech|n. a usually formal discourse delivered to an audience; communication by word of mouth", "launch|v. to hurl or discharge or send off; to get started or to make a move", "squeak|n. a short high shrill sound or cry; v. to give off a high shrill sound", "sweep|v. to remove from a surface with or as if with a broom or brush", "frighten|v. to cause fear in; scare", "climb|v. and n. 1 to move upward; go towards the top; rise; 2 to grow upward on a tall support; 3 to go up by foot.", "float|v. to rest or move along the surface of a liquid or in the air; n. a drink with ice cream in it", "survivor|n. a person who lives through a difficult event or experience; someone or something that survives", "crowd|n. a great number of persons or things gathered together; v. to gather into a closely packed group", "truth|n. agreement with fact or reality", "measure|v. to find out the size of ; n. something set up as an example against which others of the same type are compared"],
    ["stunned|v. 1 surprise greatly; 2 make senseless or dizzy by or as if by a blow; adj. filled with the emotional impact of overwhelming surprise or shock", "happened|v. to take place; occur; befall to be or occur by chance or without plan; to have the luck or occasion; chance", "transferred|v. to convey or carry or remove or send from one person or place or position to another", "acquitted|v. to free from a charge of wrongdoing", "referred|v. 1 to send or direct to a source for help; 2 to pass or hand over for advice or help; 3 to speak of; mention.", "committed|v. to carry through as a process to completion", "omitted|v. leave undone or leave out", "permitted|v. to give permission for or to approve of", "propeller|n. a mechanical device consisting of revolving blades that rotates to push against air or water", "spinning|v. revolve quickly and repeatedly around one's own axis; n. creating thread", "knitting|v. 1 to make by joining together loops of yarn by hand with long needles or by machine; 2 to bring into a whole; unite", "upsetting|v. 1 to disturb mentally or emotionally or physically; 2 to overturn; 3 defeat suddenly and unexpectedly; adj. causing an emotional disturbance", "excelling|v. to be better or greater than; superior to", "occurring|v. 1 to take place or happen; 2 come to one's mind; 3 to be found to exist", "submitting|v. to present for the approval or consideration or decision of another or others; to give over or yield to the power or authority of another;", "airmail|n. mail transported by air; esp; in the U.S; mail going overseas by air a system for transporting mail by air -example-send it by airmail- Also", "skateboard|n. a board with wheels that is ridden in a standing or crouching position and propelled by foot; v. ride on a flat board with rollers attached to the bottom", "quarterback|n. the position of the football player in the backfield who directs the offensive play of his team", "fainthearted|adj. lacking courage or conviction; timid.", "overdue|adj. past due as a delayed train or a bill not paid by the assigned date; late", "viewpoint|n. 1 a mental position from which things are viewed; 2 a place from which something can be viewed", "afterthought|n. a later or second thought", "thoroughbred|n. a pedigreed animal of unmixed lineage; adj. having a list of ancestors as proof of being a purebred animal", "eyesight|n. the power of seeing; sight; vision the range of vision", "outstanding|adj. standing apart from others due to being excellent; unpaid", "headphones|n. an earphone held over the ear by a band worn on the head", "xylophone|n. a musical instrument consisting of a series of wooden bars varying in length and sounded by striking with two wooden hammers", "postpone|v. to assign to a later time", "furthermore|adv. in addition; besides; moreover", "yourselves|pronoun. 1 used to emphasize you; your own self; 2.your usual or healthy self.", "wolves|plural n. any of various predatory carnivorous canine mammals that usually hunt in packs", "dungarees|n. pants made of this cloth; blue jeans; a heavy cotton fabric; blue denim", "measles|n. an acute; infectious; communicable disease caused by a paramyxovirus and characterized by small; red spots on the skin; high fever; nasal discharge; etc. and occurring most frequently in childhood", "abilities|plural n. the physical or mental power to do something; talents or special skills or aptitudes", "factories|plural n. a building or set of buildings where products are made by machines", "memories|plural n. the power or process of recalling what has been previously learned or experienced", "butterflies|plural n. diurnal insect typically having a slender body with knobbed antennae and broad colorful wings", "hobbies|plural n. an interest or activity that one does for pleasure in one's spare time.", "groceries|plural n. n. a store where food and other household supplies are sold; grocery store; a place to buy groceries", "volcanoes|n. a vent in the earth's crust from which melted or hot rock and steam come out", "buffaloes|plural n. large shaggy-haired brown bison of North American plains; v. intimidate or overawe", "dominoes|n. 1 any of several games played with small rectangular blocks; 2 a loose hooded cloak worn with a half mask as part of a masquerade costume", "coordinates|plural n. a set of numbers or a single number that locates a point on a line on a plane or in space; v. v. to arrange to work well together", "businesses|plural n. 1 an occupation or profession or trade; 2 a commercial or industrial enterprise and the people who constitute it", "temperatures|n. the degree of hotness or coldness of a body or environment corresponding to its molecular activity", "disseminate|v. to cause to be known over a considerable area or by many people", "distress|n. a state of physical or mental suffering v. to cause sorrow or misery", "disability|n. lack of ability or power or fitness to do something", "disdainfully|adv. feeling or showing scorn contempt or aloofness.", "disguised|v. to change the dress or looks of so as to conceal true identity", "disagreeable|adj. having or showing a habitually bad temper", "disobedience|n. failure or refusal to obey", "disobedient|adj. refusing to obey; naughty", "disastrous|adj. bringing about ruin or misfortune", "discontinue|v. to stop or put an end to", "disciple|n. one who follows the opinions or teachings of another", "dissipate|v. to disperse or disappear", "disinfectant|n. a substance used to destroy the germs of infectious diseases", "distinctive|adj. of a feature that helps to distinguish a person or thing", "disturbance|n. a disturbing or being disturbed any departure from normal anything that disturbs the state of being worried; troubled; or anxious commotion; disorder", "immigrant|n. one that leaves one place to settle in another", "hangar|n. a shelter for housing and repairing aircraft", "fare|n. the price of a journey on a train or bus or ship; substances intended to be eaten; v. proceed or get along", "magician|n. a person who has skill in magic and entertains people with magic tricks.", "cathedral|n. a large and important church", "guacamole|n. mashed avocado that is seasoned with condiments and often served as a spread or dip", "tongue|n. 1 the movable muscular structure attached to the floor of the mouth in most vertebrates; 2 a human written or spoken language used by a community", "noticeable|adj. easy to see; likely to be observed; worthy of attention", "dilemma|n. a situation in which one has to choose between two or more equally unsatisfactory choices", "colonel|n. a military officer ranking above a lieutenant colonel and below a brigadier general; and corresponding to a captain in the navy", "symphony|n. a cominposition for a full ochestra; an elaborate instrumental composition in three or more movements", "consistent|adj. 1 in agreement or reliable; 2 the same throughout in structure or composition", "illustration|n. an illustrating or being illustrated an example; story; analogy; etc. used to help explain or make something clear a picture; design; diagram; etc. used to decorate or explain something", "identical|adj. resembling another in every respect; being one and not another", "resourceful|adj. capable of dealing with difficult situations quickly and imaginatively.", "assure|v. to make sure or certain or safe", "bureau|n. 1 furniture with drawers for keeping clothes; 2 an administrative unit of government", "bureaucratic|n. an official in a government office esp. one who follows rules and routines rather than personal judgment", "cure|n. and v. something that makes a sick person healthy or well; v. to preserve by salting or smoking or drying.", "enclosure|n. 1 an area that is fenced off and used for a special purpose; 2 something -usually a supporting document- that is included in an envelope with a covering letter", "ensure|v. to make sure or certain or safe", "immature|adj. not completely grown or developed", "lecture|n. a talk given before an audience or class especially for instruction; v. to criticize someone severely or angrily especially for personal failings", "leisure|n. freedom from activity or labor", "manufacture|v. 1 to make from raw materials by hand or by machinery; 2 to make into a product suitable for use; n. the making of something especially using machinery", "mature|adj. fully grown or developed; v. to bring or come to full development", "miniature|adj. being on a small or greatly reduced scale; n. a representation or image of something on a small or reduced scale", "pertinent|adj. having to do with the matter at hand", "pressure|n. the burden on one's emotional or mental well-being created by demands on one's time; v. to force someone toward a particular end", "temperature|n. the degree of hotness or coldness of a body or environment corresponding to its molecular activity", "indefinitely|adv. in a vague or uncertain way", "illustrate|v. 1 depict with pictures or drawings; 2 clarify by giving an example of", "elude|v. to keep away from", "illegible|adj. not able to be read", "equivalent|adj. equal in some way", "exhilaration|n. a pleasurably intense stimulation of the feelings", "electrician|n. a person whose work is the construction; repair; or installation of electric apparatus", "immediate|adj. happening right away; instant; happening right away; instant; close in space or time; near", "interrupt|v. to cause to stop; break off; to begin to speak over in the middle of in a way that breaks off.", "irrelevant|adj. not having anything to do with the matter being considered or talked about.", "enormous|adj. very large", "extraordinary|adj. beyond what is usual or ordinary; rare", "irresistible|adj. too strong or delightful or tempting to be resisted", "expression|n. facial appearance regarded as an indication of mood or feeling", "essential|adj. impossible to do without; n. something necessary or indispensable or unavoidable", "hazardous|adj. involiving risk or danger", "treacherous|adj. dangerous or hazardous; deceptive or untrustworthy or unreliable", "precipitous|adj. very steep or sudden; rising or dropping abruptly.", "atrocious|adj. outrageously or wantonly wicked or criminal or vile or cruel", "ferocious|adj. violently unfriendly or aggressive in disposition; extreme in degree or power or effect", "conspicuous|adj. likely to attract attention", "monotonous|adj. 1 dull as a result of not changing in any way; 2 causing weariness or restlessness or lack of interest", "pretentious|adj. showy; pompous; claiming unjustified distinction", "fictitious|adj. not real and existing only in the imagination", "numerous|adj. a large number; very many; being of a large but indefinite number", "posthumous|adj. occurring after one's death", "preposterous|adj. utterly ridiculous or absurd", "ridiculous|adj. silly; foolish; laughable.", "continuous|adj. going on and on without any interruptions", "superstitious|adj. showing ignorance or the laws of nature and faith in magic or chance", "appropriate|adj. suitable or fitting for a particular purpose or person or occasion; v. to take or make use of without authority or right", "sloppiness|n. 1 a lack of order and tidiness; not cared for; 2 the wetness of ground that is covered or soaked with water", "approximate|adj. not quite exact or correct; v. to estimate; be close or similar;", "supplement|n. 1 something necessary to complete a whole or make up for a deficiency; 2 something extra or additional; tr. v. provide an addition to.", "apparel|n. the things that are worn by a person; clothing", "applaud|v. to declare enthusiastic approval of", "appreciation|n. 1 a feeling of thanks; 2 the act of judging worth or quality; 3 a rise in value.", "appreciative|adj. feeling or expressive of gratitude", "appeal|n. the power of irresistible attraction; v. take a court case to a higher court for review; to make an earnest request.", "slippery|adj. 1.having a slick surface that is difficult to move upon without sliding; 2.difficult to grasp because of a slick surface; 3.not to be trusted", "appoint|v. to name or assign to a position an office or the like; designate", "oppose|v. to be or act against; to refuse to give in to; to strive to reduce or eliminate", "opposite|adj. radically different or contrary in action or movement", "mississippi|n. 1 a state in the Deep South on the gulf of Mexico; one of the Confederate States during the American Civil War; 2 a major North American river", "appetizer|n. a small portion of a tasty food or a drink to stimulate the appetite at the beginning of a meal a bit of something that excites a desire for more", "broccoli|n. an open branching form of cauliflower that bears young green flowering shoots used as a vegetable", "marriage|n. a union representing a special kind of social and legal partnership between two people", "macaroni|n. pasta in the form of tubes or in various other shapes; often baked with cheese; ground meat; etc. pl. an English dandy in the 18th cent. who affected foreign mannerisms and fashions", "commercial|n. an advertisement on television or radio. adj. 1 having to do with trade or business; 2 having to do with making money.", "beneficial|adj. having a good or favorable effect; helpful", "plateau|n. a broad flat area of high ground", "drought|n. 1 a long time without rain; 2 a prolonged shortage", "cologne|n. a liquid similar to perfume but not as strongly scented or as long-lasting", "monologue|n. a long speech or reading given by a single speaker; a speech in a play given by an actor alone -From the Greek root 'mono' meaning One-", "intrigue|v. to draw the strong interest of; puzzle; fascinate; n. a secret plot or scheme.", "bungalow|n. a small house with a single story", "cantaloupe|n. 1 a variety of muskmelon vine having fruit with a tan rind and orange flesh; 2 the fruit of the above vine", "inexpensive|adj. relatively low in price or charging low prices", "extension|n. an extra part or addition; something that extends another thing; an extra telephone line connected to the main line", "courtesy|n. polite or thoughtful or considerate behavior; a polite act; a favor", "cookware|n. cooking utensils; pots; pans; etc.", "career|n. activity pursued as a livelihood.", "proceeding|n. 1 a particular action or course or manner of action; 2 doing a series of activities or events; happenings. -Law- a legal step or measure", "tepee|n. a cone-shaped tent of animal skins or bark used by North American Indian peoples of the plains and Great Lakes regions a similarly shaped Indian dwelling of other materials; such as canvas", "heel|n. 1 the rounded back part of the human foot or a part like it in an animal or shoe; 2 the end piece of something; v. 1 to follow closely behind.", "tennessee|n. 1 a state in east central United States; 2 a river formed by the confluence of two other rivers near Knoxville; it follows a U-shaped course", "neighborhood|n. the people living in a particular area", "bookkeeper|n. the person who keeps the financial records for a business.", "roommate|n. one of two or more persons sharing a room or dwelling", "cooperative|adj. done with or working with others for a common purpose or benefit; n. an association formed and operated for the benefit of those using it", "whoosh|v. to move swiftly with a gushing or hissing noise; n. a loud rushing noise", "macaroon|n. a cookie made chiefly of egg whites and sugar and coconut or almond paste; a small cake composed chiefly of the white of eggs and almonds and sugar", "coordination|n. harmonious combination or interaction; the working together of different muscles to carry out a complicated movement", "moose|n. a deer -Alces alces- of N regions; the male of which has huge spatulate antlers and weighs up to 815 kg -c. 1;800 lb-; it is the largest of the deer family", "indiscreet|adj. showing poor judgment especially in personal relationships or social situations", "pretzel|n. a brown cracker that is salted and usually hard and shaped like a loose knot", "presence|n. 1 the state or condition of being in a place at a certain time; 2.the condition of being near in time and space.", "prepare|v. to make ready in advance", "precipitation|n. water or the amount of water that falls to the earth as hail or mist or rain or sleet or snow", "prearrange|v. to arrange beforehand", "preceding|v. to go or come before in time; rank or position.", "preserved|v. 1 to keep in good condition; 2 to protect; 3 to keep from rotting or spoiling", "preserve|v. 1 to keep in good condition; 2 to protect; 3 to keep from rotting or spoiling", "prefer|v. to like better; to choose first.", "prey|n. an animal that is hunted and eaten by another animal; v. to seize and eat", "prejudice|n. an attitude that always favors one way of feeling or acting especially without considering any other possibilities", "prevailed|v. 1 to emerge as dominant; 2 to successfully encourage; 3 to exist widely or generally; 4 to be currently in effect", "precursor|n. something belonging to an earlier time from which something else was later developed", "preposition|n. a word that shows a connection or relation between a noun or pronoun and some other word. In the sentence -example in; on; by; to; since-", "premonition|n. an advance sign or warning; forewarning; an intuition of a future occurrence; presentiment.", "indolence|n. indulging in ease; avoiding exertion; lazy.", "diligence|n. careful and persevering effort to accomplish what is undertaken", "sentence|n. 1 string of words satisfying the grammatical rules of a language; 2 a final judgment of guilty in a criminal case and the punishment that is imposed", "brilliance|n. the fact of being brilliant; great brightness; radiance; intensity; splendor; intelligence", "hindrance|n. something that makes movement or progress more difficult", "elegance|n. the quality of refinement; taste and grace", "intelligence|n. capacity to know or understand", "lance|v. to pierce or strike with or as if with a spear; n. a long metal-tipped weapon", "sequence|n. serial arrangement in which things follow in a logical order", "arrogance|n. a feeling of too much pride in oneself.", "patience|n. the capacity quality or fact of being patient", "ordinance|n. a rule of conduct or action laid down by a governing authority and especially a legislator", "announce|v. to make known; declare", "conscience|n. the faculty in man by which he distinguishes between right and wrong in character and conduct", "significance|n. importance; meaning.", "electric|adj. 1 using or providing or producing or transmitting or operated by electricity; 2 affected by emotion as if by electricity; thrilling", "abbreviate|v. to shorten the time or length of", "envelop|v. to cover wrap enclose or surround", "accompaniment|n. a subordinate part or parts enriching or supporting the leading part", "assent|v. to give ones consent; to agree; n. an act of agreeing or acceptance.", "entertaining|v. to interest and amuse; to have guests; to have in mind; consider", "artificial|adj. being such in appearance only and made with or manufactured from usually cheaper materials; lacking in natural or spontaneous quality", "assault|n. the act or action of setting upon with force or violence; v. to take sudden violent action against", "exercised|v. 1 energetic movement of the body for the sake of physical fitnes; 2 an act of putting into practice; use.", "illiterate|adj. unable to read or write.", "efficient|adj. operating or working in a way that gets results with little wasted effort", "equator|n. an imaginary circle around the earth everywhere equally distant from the north pole and the south pole", "encounter|v. to meet unexpectedly; to be faced with; n. a chance meeting; a battle or fight", "insincere|adj. showing false or dishonest feelings or opinions; phony", "inconsiderate|adj. not thinking of other people's feelings; thoughtless or rude", "debt|n. something owed by one person to another or others an obligation or liability to pay or return something the condition of owing", "solemn|adj. having or showing a serious and reserved manner", "barricade|n. a physical object that blocks the way", "pedestal|n. a columnlike stand for displaying a piece of sculpture or other decorative article", "mediocre|adj. of average to below average quality", "imperfect|n. and adj. 1 not perfect; defective or inadequate; 2 having the attributes of man as opposed to", "ceremony|n. a formal act or set of formal acts established by custom or authority as proper to a special occasion", "phonics|n. a method of teaching reading and spelling based upon the phonetic interpretation of ordinary spelling", "susceptible|adj. readily taken advantage of", "schedule|n. a plan of when certain actions or events will be carried out; v. to set the date or time of; table of events and times they happen", "descendant|n. a person who is an offspring -however remote- of a certain ancestor or family or group", "commotion|n. a state of noisy and confused activity", "antibiotic|n. a chemical substance derivable from a mold or bacterium that kills microorganisms and cures infections", "concentration|n. giving total attention to something; consolidation of effort", "inaccurate|adj. 1 not correct; 2 not exact; in error", "manipulate|v. handled skillfully or cleverly", "eliminate|v. 1 do away with; 2 terminate or take out; 3 dismiss from consideration or a contest", "propel|v. to push or drive forward", "condemn|v. to declare to be morally wrong or evil; to express one's unfavorable opinion of the worth or quality of", "strategy|n. a method worked out in advance for achieving some objective; the means or procedure for doing something", "companion|n. 1 a person frequently seen in the company of another; 2 either of a pair of something matched in one or more qualities", "boulevard|n. a broad avenue in a city usually having areas at the sides or center for trees or grass or flowers.", "laughter|n. the sound of the manifestation of joy or mirth", "chauffeur|n. a person hired to drive a private automobile for someone else", "beautician|n. a person who does hair styling; manicures; etc. in a beauty salon; cosmetologist", "civilian|n. a person not on active duty in the armed services or not on a police or firefighting force; adj. performed by persons who are not active military", "neutral|adj. not favoring or joined to either side in a quarrel or contest or war", "lasagna|n. 1 large flat rectangular strips of pasta; 2 baked dish of layers of the above pasta with sauce and cheese and meat or vegetables", "guardian|n. one who protects; one who legally has the care of another person", "interior|adj. situated farther in; n. an internal part", "colossal|adj. amazingly large or great or powerful in size or degree", "unnecessary|adj. not needed or required", "associate|n. a person frequently seen in the company of another; a fellow worker; v. to come or be together as friends", "embassy|n. 1 an ambassador and his staff; 2 the official headquarters or residence of an ambassador.", "ambassador|n. 1.a person who is sent by the government of one country to be its official representative in another country; anyone who is sent as a messenger", "croissant|n. a flaky rich crescent-shaped roll", "commissioner|n. an official in charge of a government department; a member of a group of persons directed to perform some duty", "stubbornness|adj. unreasonably obstinate; obstinately unmoving", "permission|n. the approval by someone in authority for the doing of something", "assist|v. to give help or support. n. the act of helping; a pass as in basketball or ice hockey that enables the receiver to score a goal", "compression|n. the act or process of reducing the size or volume of something", "aggressive|adj. having or showing a bold forcefulness in the pursuit of a goal; feeling or displaying eagerness to fight", "necessity|n. something that cannot be avoided or done without; great need", "compassion|n. feeling of sorrow or pity caused by the suffering or misfortune of another", "pessimism|n. the belief that events will turn out badly; tendency to expect the worst.", "cactus|n. any of a family of flowering plants able to live in dry regions and having fleshy stems and branches that bear scales or prickles instead of leaves", "platypus|n. small densely furred aquatic monotreme of Australia and Tasmania having a broad bill and tail and webbed feet; only species in the family Ornithorhynchidae", "focus|n. the center of the activity or interest; v. to adjust a camera or binoculars in order to get a clear picture; direct one's attention on something", "genius|n. a very smart person; a special and usually inborn ability", "spacious|n. very large in expanse or scope", "beauteous|adj. very pleasing to look at", "zealous|adj. marked by active interest and enthusiasm", "asparagus|n. any of a genus -Asparagus- of plants of the lily family; with small; scalelike leaves; many flat or needlelike branches; and whitish flowers; including several plants -asparagus fernshaving fleshy roots and fine fernlike leaves the tender shoot", "ambitious|adj. eagerly desirous and aspiring", "ingenious|adj. showing a use of the imagination and creativity especially in inventing", "unanimous|adj. having or marked by agreement in feeling or action -From the Latin root 'unus' meaning ONE-", "pious|adj. having or showing religious devotion", "oblivious|adj. unmindful; unconscious; unaware", "industrious|adj. involved in often constant activity", "devious|adj. clever at attaining one's ends by indirect and often deceptive means", "accidentally|adv. not happening or done on purpose", "attention|n. a focusing of the mind on something", "anticipate|v. to believe in the future occurrence of", "apologize|v. to say you are sorry and ask pardon", "admiration|n. a feeling of great approval and liking", "access|n. a way of approaching or coming to a place; v. to get to; reach; to obtain or reach on a computer", "autonomy|n. the state of being free from the control or power of another; freedom and independence; self-governance", "assume|v. to take as true or as a fact without actual proof ; to take to or upon oneself", "ascent|n. the act or an instance of rising or climbing up", "allude|v. to mention usually followed by to; hint at", "affect|v. to act upon so as to cause a response; to be the business or affair of", "annual|adj. occurring or performed once a year; covering the period of a year; n. a plant that completes the life cycle in one growing season or single year", "accomplish|v. to bring about by effort", "acquire|v. come into the possession of something; to gain gradually over time", "allocate|v. 1 to set aside for a specific purpose; to allot; 2 distribute according to a plan.", "traitor|n. a person who is disloyal to his or her country his or her friends or another group", "terrain|n. the surface features of an area of land", "barbecue|n. 1 a cookout in which food is cooked over an open fire; 2 meat that has been grilled in a highly seasoned sauce; v. cook outdoors on a grill", "quarantine|n. isolation to prevent the spread of infectious disease; v. place into enforced isolation", "stationary|adj. fixed in a place or position; not undergoing a change in condition", "peculiar|adj. odd or curious; not like the normal or usual; belonging to a particular group or person or place or thing", "interpret|v. to decide on or explain the meaning of; to understand in a particular way; to change or translate from one language into another.", "permanent|adj. lasting forever", "verdict|n. a position arrived at after consideration; an idea that is believed to be true or valid without positive knowledge", "attorney|n. any person legally empowered to act as agent for; or in behalf of; another; esp; a lawyer", "exterior|n. 1 the region that is outside of something; 2 the outer side or surface of something; adj. situated in or suitable for the outdoors or outside of a building", "deodorant|n. a product or preparation that destroys or masks unpleasant odors", "alligator|n. 1 either of two amphibious reptiles related to crocodiles but with shorter broader snouts; 2 leather made from the above's hide", "temporary|adj. lasting only for a short time", "similar|adj. having resemblance or likeness.", "collide|v. to bump into hard; come together with force; to clash", "gallant|adj. large and impressive in size or grandeur or extent or conception; feeling or displaying no fear by temperament", "illogical|adj. using or based on or caused by faulty reasoning", "vanilla|n. and adj. 1 Vanilla having fleshy leaves and clusters of large waxy highly fragrant white or green or topaz flowers 2 a flavoring prepared from vanilla beans", "attend|v. 1 be present at; 2 take charge of or deal with", "rebuttal|n. a statement or contention as in a debate or legal case that is intended to disprove or confute another.", "illuminate|v. to provide cover or fill with light", "attain|v. to obtain -as a goal- through effort", "latter|adj. of relating to or being the second of two things referred to; more recent", "forgotten|v. to be unable to recall or think of; adj. left unoccupied or unused", "attractive|adj. pleasing to the eye or mind; charming", "attitude|n. a person' manner of acting or his feelings; position or posture of the body appropriate to or expressive of an action or emotion", "attraction|n. something that draws attention", "cancellation|n. the act of omission deletion or invalidation; something that has been done away with abolished withdrawn or annulled such as a hotel reservation.", "settlement|n. an arrangement about action to be taken", "exactly|adv. as stated or indicated without the slightest difference", "definitely|adv. without any question", "unusually|adv. noticeably different from what is generally found or experienced", "absolutely|adv. having no exceptions or restrictions; without flaws or imperfections; without doubt", "truly|adv. 1 in a truthful manner; 2 authentically; genuinely; 3 of course; indeed. 4 sincerely; honestly.", "approximately|adv. reasonably close to", "unbearably|adj. so unpleasant distasteful or painful as to be intolerable", "undoubtedly|adv. not called in question; accepted as beyond doubt; undisputed.", "neighborly|adj. exhibiting the qualities expected in a friendly person who lives or is located near another", "formally|adv. of or according to prescribed or fixed customs or rules or ceremonies; n. a gown for evening wear", "formerly|adv. having been such at some previous time", "sincerely|adv. without any attempt to impress by deception or exaggeration", "hastily|adv. in a hurried manner", "relatively|adv. in comparison to something else.", "naturally|adv. 1 according to nature; without artificial help; 2 as might be expected", "reluctant|adj. unwilling; disinclined; struggling in opposition", "recommend|v. to put forward as one's choice for a wise or proper course of action", "repellent|adj. serving or tending to drive away or ward off", "reign|n. the authority or rule of a monarch; v. to govern as a monarch; to be usual or widespread", "receipt|n. a written statement saying that money or goods have been received", "received|v. to take or get something that is given or paid or sent", "recognize|v. to identify as something or someone previously seen or known", "retrieval|n. the act or process of retrieving possibility of recovery or restoration", "refrigerator|n. a box or room or cabinet in which food and drink are kept cool by means of ice or mechanical cooling methods", "remorseful|adj. filled with remorse; marked or caused by deep regret.", "resign|v. to give up deliberately", "relative|n. a person connected with another by blood or marriage; adj. being such only when compared to something else", "resolution|n. 1 strong purpose or determination; 2 something officially decided upon by a group or organization; 3 a solution or end to a conflict", "repetition|n. the act of saying or doing over again", "reception|n. a receiving or being received the manner of this -example-a friendly reception- a social function; often formal; for the receiving of guests response or reaction", "conceal|v. to put into a hiding place; to keep secret or shut off from view", "nuclear|adj. operated or powered by atomic energy", "weary|adj. worn out in strength or energy or freshness", "heir|n. a person who has the right to inherit property", "neither|adj. not one or the other of two; not either -usually paired with nor in a sentence-", "receiver|n. 1 a person who receives; 2 earphone that converts electrical signals into sounds 3 a football player who catches -or is supposed to catch- a forward pass", "vein|n. 1.a small vessel that carries blood to the heart; 2.one of a series of thin ribs that form the structure of a leaf or insect wing", "interview|n. a meeting of people face to face -as to evaluate or question a job applicant-", "yield|v. to give up and cease resistance; n. something produced by physical or intellectual effort", "impatient|adj. not patient; not willing or able to wait calmly; showing a lack of patience", "shield|n. a protective covering or structure; v. protect or hide or conceal from danger or harm", "orientation|n. an introduction as to guide one in new surroundings or activities; introductory instruction concerning a new situation", "siege|n. the cutting off of an area by military means to stop the flow of people or supplies", "diesel|n. a fuel designed for use in diesel engines", "endeavor|v. to devote serious and sustained effort", "ballet|n. a theatrical representation of a story that is performed to music by trained dancers", "individual|n. a human regarded as a unique personality; a person distinguished from others by a special quality; a member of a collection or set; specimen", "sprawl|v. to lie or sit with arms and legs spread out; to spread out in an uneven or awkward way; n. the spreading of urban structures into areas surrounding", "immaterial|adj. of no essential consequence", "desperate|adj. being beyond or almost beyond hope", "universe|n. everything that exists anywhere; the whole world", "vague|adj. 1 inexact unclear or indistinct in form or character; 2 not clearly expressed understood or perceived; 3 unclear in conveying; uncertain.", "glacier|n. a slowly moving mass of ice", "juvenile|adj. having or showing the annoying qualities - as silliness - associated with children; n. a young person who is between infancy and adulthood", "crocodile|n. a large reptile that is found in tropical swamps. It has a thick tough skin a long tail and a long pointed snout.", "dungeon|n. a dark usually underground prison", "roam|v. to move about from place to place aimlessly", "informal|adj. not officially recognized or controlled", "invasion|n. a sudden attack on and entrance into hostile territory", "sincere|adj. free from any intent to deceive or impress others", "exhibit|v. to show by outward signs 2 to put on display 3 n. a public showing of objects of interest", "definite|adj. 1 clear or exact; 2 known without a doubt; certain; sure.", "impolite|adj. not showing regard for others in manners or speech or behavior", "equality|n. the quality of being the same in quantity or measure or value or status", "inability|n. the quality or state of being unable; lack of ability; capacity; means; or power", "arthritis|n. inflammation of the joints", "criticize|v. 1 to find fault with; 2 to make judgments as to merits and faults", "inherit|v. to receive by legal right from a person at the person's death", "exploit|n. 1 a deed of daring or courage; v. 1 to make full use of and gain from; 2 to use for one's own advantage and in a way that is unfair", "positive|adj.expressing approval; having or showing a mind free from doubt", "position|n. the manner in which a person or thing is placed or arranged", "hesitant|adj. not feeling sure; in doubt.", "exquisite|adj. finely done or made; very beautiful", "audition|n. a short performance to test the talents of a musician singer dancer or actor; v. to test or try out in an audition", "aptitude|n. an inherent ability as for learning; a talent", "accumulate|v. 1 to pile up collect or gather; 2 to grow in amount or mass", "abrupt|adj. sudden; being or characterized by direct and brief and potentially rude speech or manner", "address|n. a usually formal discourse delivered to an audience; a place where a person or organization can usually be reached", "ascertain|v. to find out for certain.", "archaeologist|n. an anthropologist who studies prehistoric people and their culture", "alternate|n. someone who takes the place of another person; v. to do or use by turns; adj. occurring or following by turns", "average|n. The usual amount or kind of something; The result of adding a set of numbers and then dividing the total by the number in the set; adj. ordinary", "awhile|adv. for a short time", "ancestor|n. a family member who lived at an earlier time; something from an earlier time from which something else was later developed", "accountable|adj. subject to the obligation to report explain or justify something; responsible; answerable.", "amphibian|n. a small animal that spends part of its life cycle in water and part of its life cycle on land; they hatch in water and breathe with gills.", "autobiography|n. the story of one's life written by himself", "adolescent|n. a boy or a girl from puberty to adulthood", "antique|adj. belonging to earlier periods; n. an object of an earlier period", "aquatic|adj. growing or living in or on water; 2 done in or upon water.", "tomato|n. edible fleshy usually red round fruit", "subtle|adj. so slight as to be not easily seen or understood; 2 able to understand fine shades of meaning", "spectacle|n. something to look at -esp. some strange or remarkable sight-", "isle|n. a fairly small area of land completely surrounded by water", "gauge|v. to find out the size or extent or amount of; n. an instrument for measuring testing or registering; thickness of something -as wire or screw-", "poncho|n. garment with a slit in the center for the head.", "cleanse|v. 1 remove dirt or stains from; 2 remove unwanted substances from", "desperado|n. a bold or reckless criminal", "fatigue|n. a complete depletion of energy or strength; v. to use up all the physical energy of", "league|n. 1 an association of sports teams; 2 an association of organizations for common action; 3 unit of distance of variable length usually 3 miles", "license|n. a document or printed tag or permit showing approval by someone in authority for the doing of something", "privilege|n. something granted as a special favor", "fascinate|v. to attract and hold attentively by a unique power personal charm unusual nature or some other special quality; enthrall", "irresponsible|adj. not having or showing responsibility; not able to be counted on or trusted", "genuine|adj. real; actually being what something appears to be; true or reliable; sincere or honest", "communicate|v. 1 to engage in an exchange of information or ideas; 2 to cause something to pass from one to another", "college|n. a school of higher learning that one attends after high school. Most college programs require four years of study.", "toboggan|n. a long narrow sled without runners; boards curve upward in front; v. move along on a luge", "banana|n. any of a genus -Musa- of treelike tropical plants of the banana family; with long; broad leaves and large clusters of edible fruit; esp; any of the various hybrids widely cultivated in the Western Hemisphere the long; curved fruit of these plant", "realistic|adj. willing to see things as they really are and deal with them sensibly", "earnest|adj. not joking or playful in mood or manner", "ingredient|n. one of the parts of a mixture", "grief|n. deep sadness especially for the loss of someone or something loved", "playwright|n. a person who writes plays", "fragile|adj. easily broken; easily injured without careful handling", "irrational|adj. not possessed of reasoning powers or understanding", "saxophone|n. a musical wind instrument consisting of a conical usually brass tube with keys or valves and a mouthpiece with one reed", "enforce|v. to carry out effectively", "informative|adj. providing information or adding to one's knowledge or understanding; educational", "sponsor|n. a person who takes the responsibility for some other person or item; v. to take on financial responsibility as a form of advertising or charity", "construct|v. to build; to make by fitting the parts together", "contribute|v. to make a donation as part of a group effort to make a donation as part of a group effort", "consent|n. the approval by someone in authority for the doing of something; v. to permit or approve or agree", "concentrate|v. to fix one's powers or efforts or attention on one thing", "contradict|v. to make an assertion that is contrary to one made by another", "conclude|v. to come to an end; to come to a judgment after discussion or consideration", "condominium|n. an individually owned unit in a structure as an apartment building with many units", "conserve|v. to keep safe from loss destruction or waste.", "controversy|n. a dispute or an argument", "congruent|adj. having the same size and shape", "confiscate|v. to take ownership or control of something by right of one's authority", "concussion|n. injury to the brain or spinal cord due to jarring from a blow or fall or the like", "consist|v. to be made up of", "confetti|n. small bits of brightly colored paper made for throwing", "convention|n. a formal meeting or gathering where people discuss shared interests."],
    ["aardwolf|a hyena-like animal of southern and eastern Africa", "aberration|departing from the usual course", "abridgment|a shortened form of a book", "abscission|sudden termination", "acerbate|to make sour or bitter", "aficionado|a devotee of something", "algorithm|a set of rules for solving a problem", "alignment|arrangement in a straight line", "allocution|a formal speech", "ancillary|a subordinate or subsidiary", "apocalypse|widespread destruction or disaster", "applique|ornamentation applied to a material", "archetype|the original model", "avenge|to exact satisfaction for", "babushka|a woman's scarf", "baccalaureate|a religious service held before commencement day", "balalaika|a Russian musical instrument", "baroque|pertains to architecture and art from 17th century Italy", "barracuda|a long, predaceous fish", "bayou|a marshy arm of a river, usually sluggish or stagnant", "beleaguer|to surround with troubles", "belligerence|a hostile attitude", "beret|a soft, visorless cap", "bivouac|a military encampment", "blithe|joyous, glad or cheerful", "boatswain|a warrant officer on a warship", "bourgeois|to be a member of the middle class", "boutique|a small shop within a larger store", "boutonniere|a flower worn by a man in his lapel", "boysenberry|a blackberry-like fruit", "buoy|a float used to mark a water channel", "cabaret|a restaurant providing food, drink and music", "calisthenics|are gymnastic exercises", "callous|hard or indifferent", "camouflage|hiding oneself from one's enemy", "cannoneer|an artilleryman", "cantankerous|disagreeable to deal with", "cardiopulmonary|pertaining to the heart and lungs", "carnivorous|flesh-eating", "catastrophe|a sudden and widespread disaster", "celerity|swiftness, speed", "censer|a container in which incense is burned", "changeable|liable to change or to be changed", "chaparral|a dense growth of shrubs or trees in the southwest US", "commemorate|to serve as a reminder of", "committal|an act or instance of committing", "connoisseur|a person competent to pass critical judgment", "convalescence|the gradual recovery to health after illness", "cornucopia|the horn of plenty in mythology", "corruptible|that which can be corrupted", "crevasse|a fissure in ice or the earth", "croissant|a rich, buttery crescent-shaped roll", "curmudgeon|a bad-tempered, cantankerous person", "cynic|a person who believes in selfishness as prime motivation", "dachshund|a long, German dog", "decaffeinate|to extract caffeine from", "deliverance|an act or instance of delivering", "denouement|the final resolution of the intricacies of a plot", "diaphragm|a part of the human body", "dichotomy|division into two parts", "dietitian|a person who is an expert on nutrition", "diphthong|an unsegmented gliding speech soun", "docile|easily handled or manageable", "eczema|an inflammatory condition of the skin", "effervescent|bubbling, vivacious or gay", "eloquence|using language with fluency and aptness", "encumbrance|something burdensome", "exquisite|of special beauty or charm", "extemporaneous|done without special preparation", "facsimile|an exact copy", "fallacious|logically unsound", "fascinate|to attract and hold attentively", "fauna|the animals of a region considered as a whole", "flocculent|like a clump of wool", "foliage|the leaves of a plant", "forage|food for cattle or horses", "forsythia|a shrub of the olive family", "fraught|full of or accompanied by", "fuchsia|a bright, purplish-red color", "gauche|lacking in social grace", "genre|a class of artistic endeavor having a particular form", "germane|relevant", "gerrymander|dividing election districts to suit one group or party", "glockenspiel|a musical instrument", "gnash|to grind or strike the teeth together", "granary|a storehouse for grain", "grippe|the former name for influenza", "guillotine|a device for execution", "hallelujah|praise ye the Lord", "handwrought|formed or shaped by hand, especially metal objects", "harebrained|giddy or reckless", "harpsichord|a keyboard instrument, precursor of the piano", "haughty|disdainfully proud", "heir|a person who inherits", "hemorrhage|a profuse discharge of blood", "heterogeneous|different in kind, unlike", "hoard|a supply that is carefully guarded or hidden", "holocaust|a great or complete destruction", "homogenize|to form by blending unlike elements", "homonym|a word the same in spelling and sound, but different in meaning", "horde|a large group, a multitude", "humoresque|a musical composition of humorous character", "hydraulic|employing water or other liquids in motion", "hydrolysis|chemical decomposition by reacting with water", "hypothesis|a proposition set forth to explain some occurrence", "hysterical|of or pertaining to hysteria", "idyll|a composition, usually describing pastoral scenes or any appealing incident, or the like", "iguana|a large lizard native to Central and South America", "imperceptible|very slight, gradual or subtle", "impetuous|characterized by sudden or rash action", "impromptu|done without previous preparation", "incidence|the rate of change or occurrence", "indicator|a person or thing that indicates", "infallible|absolutely trustworthy or sure", "inferior|lower in station, rank or degree", "insurgence|an act of rebellion", "interfere|to meddle in the affairs of others", "invoice|an itemized bill for goods or services", "iridescent|displaying a play of bright colors, like a rainbow", "isle|a small island", "isthmus|a narrow strip of land with water on both sides, connecting two larger strips of land", "jackal|a wild dog of Asia and Africa", "jacuzzi|a trade name for a whirlpool bath and related products", "joist|a beam used to support ceilings or floors or the like", "juxtaposition|the act of placing close together", "kaiser|a German or Austrian emperor", "kaleidoscope|a continually shifting pattern or scene", "ketch|a two-masted sailing vessel", "knave|an unprincipled or dishonest person", "knell|the sound made by a bell rung slowly, at a death", "knoll|a small, rounded hill", "labyrinth|an intricate combination of paths in which it is difficult to find the exit", "laconic|using few words, being concise", "laggard|a lingerer or loiterer", "lagoon|an area of shallow water separated from the sea by sandy dunes", "laryngitis|the inflammation of the larynx", "larynx|the structure in which the vocal cords are located", "lavender|a pale bluish purple", "legionnaire|a member of any legion", "leprechaun|a dwarf or sprite in Ireland", "liege|a Feudal lord entitled to allegiance or service", "luau|a feast of Hawaiian food", "luscious|highly pleasing to the taste or smell", "lyre|a musical instrument of ancient Greece, harp-like", "lymphatic|pertaining to, containing or conveying lymph", "magnanimous|generous in forgiving insult or injury", "magnify|to increase the apparent size of, as does a lens", "malfeasance|wrongdoing by a public official", "maneuver|a planned movement of troops or warships, etc", "mantle|a loose, sleeveless cloak or cape", "marquee|a projection above a theater entrance, usually containing the name of the feature at the theater", "masquerade|a party of people wearing masks and other disguises", "maul|a heavy hammer", "melee|a confused, hand-to-hand fight among several people", "memento|a keepsake or souvenir", "mercenary|working or acting merely for money or reward", "mesquite|a spiny tree found in western North America", "mettle|courage or fortitude", "minuscule|very small", "momentous|of great or far-reaching importance", "monastery|a house occupied by usually monks", "monocle|an eyeglass for one eye", "morgue|a place in which bodies are kept", "morphine|a narcotic used as a pain-killer or sedative", "mosque|a Muslim temple or place of public worship", "motif|a recurring subject, theme or idea", "mousse|a sweetened dessert with whipped cream as a base", "mozzarella|a mild, white, semi-soft Italian cheese", "muenster|a white cheese made from whole milk", "municipal|of or pertaining to a town or city or its government", "mysterious|full of or involving mystery", "mystique|an aura of mystery or mystical power surrounding a particular occupation or pursuit", "naughty|disobedient or mischievous", "neuter|gender that is neither masculine nor feminine", "nickel|a coin of the U.S., 20 of which make a dollar", "nickelodeon|an early motion-picture theater", "nomenclature|are names or terms comprising a set or system", "nonchalant|coolly unconcerned, unexcited", "nonpareil|having no equal", "noxious|harmful or injurious to health", "nuance|a subtle difference in meaning", "nucleus|the core", "nuisance|an obnoxious or annoying person", "nuptial|of or pertaining to marriage or the ceremony", "nylons|are stockings worn by women", "obnoxious|highly objectionable or offensive", "obsolescent|passing out of use, as a word", "occurrence|the action, fact or instance of happening", "ocelot|a spotted, leopard-like cat, ranging from Texas to South America", "ogre|a monster in fairy tales", "onyx|black", "ophthalmology|the branch of medicine dealing with anatomy, functions and diseases of the eye", "ordnance|cannon or artillery", "orphan|a child who has lost both parents through death", "oscillate|to swing or move to and fro, as a pendulum", "overwrought|extremely excited or agitated", "oxygen|the element constituting about one-fifth of the atmosphere", "pacifist|a person who is opposed to war or to violence of any kind", "palette|a board with a thumb hole, used by painters to mix colors", "palomino|a horse with a golden coat, and a white mane and tail", "pamphlet|a short essay, generally controversial, on some subject of contemporary interest", "pantomime|the art of conveying things through gestures, without speech", "papacy|the office, dignity or jurisdiction of the pope", "parable|a short story designed to illustrate some truth", "paralysis|a loss of movement in a body part, caused by disease or injury", "paraphernalia|apparatus necessary for a particular activity", "parishioner|one of the inhabitants of a parish", "parochial|of or pertaining to a parish or parishes", "parody|a humorous imitation of a serious piece of literature", "parquet|a floor composed of strips or blocks of wood forming a pattern", "partition|a division into portions or shares", "pasture|grass used to feed livestock", "patriarch|the male head of a family or tribal line", "patrician|a person of noble rank or an aristocrat", "paunchy|having a large and protruding belly", "pause|a temporary stop or rest", "pavilion|a building used for shelter, concerts, or exhibits", "peak|the pointed top of a mountain", "penchant|a strong inclination or liking for something", "penguin|a flightless bird of the Southern Hemisphere", "penicillin|an antibiotic of low toxicity", "penitentiary|a prison maintained for serious offenders", "perennial|lasting for a long time; enduring", "periphery|the external boundary of any area", "perjury|lying under oath", "perseverance|doggedness, steadfastness", "persuade|to prevail on a person to do something", "peruse|to read through with care", "pesticide|a chemical preparation to destroy pests", "petition|a formally drawn request", "phalanx|a body of troops in close array", "phenomenon|a fact or occurrence observed or observable", "philosopher|one who offers views on profound subjects", "phoenix|a mythical bird able to rise from its own ashes", "physics|the science that deals with matter, energy, motion and force", "picturesque|visually charming or quaint", "peace|a country's condition when not involved in war", "pinnacle|a lofty peak", "pinafore|a child's apron", "pixie|a fairy or sprite, especially a mischievous one", "placard|a paperboard sign or notice", "placebo|a pill with no medicine but used to soothe a patient", "plaid|any fabric woven of differently colored yarns in a cross-barred pattern", "plight|a condition or situation especially an unfavorable one", "plumber|a person who installs and repairs piping, fixtures, etc", "pneumonia|inflammation of the lungs with congestion", "poignant|keenly distressing to the feelings", "poinsettia|sometimes called the Christmas flower", "politicize|to bring a political flavor to", "populous|heavily populated", "porridge|a food made of cereal, boiled to a thick consistency in water or milk", "posse|a force armed with legal authority", "posthumous|arising, occurring, or continuing after one's death", "potpourri|any mixture of unrelated objects, subjects, etc", "practitioner|a person engaged in the practice of a profession or occupation", "prairie|a tract of grassland or meadow", "precise|definitely or strictly stated", "prerogative|an exclusive right or privilege", "prestigious|having a high reputation", "prey|an animal hunted or seized for food", "principle|an accepted or professed rule of action or conduct", "pronunciation|an accepted standard of the sound and stress patterns of a syllable or word", "psalm|a sacred song or hymn", "psychology|the science of the mind or of mental states and processes", "purge|to cleanse or to purify", "quaff|to drink a beverage", "quandary|a state of uncertainty", "quarantine|a strict isolation", "questionnaire|a list of questions submitted for replies", "queue|a braid of hair or a line of people", "quiche|a dish with cheeses and other vegetables", "quintessence|the pure and concentrated essence of a substance", "rabble|a disorderly crowd or a mob", "raffle|a form of a lottery", "rambunctious|difficult to control or handle", "rancid|having an unpleasant smell or taste", "raspberry|the fruit of a shrub", "ratchet|a tool", "rationale|the fundamental reason serving to account for something", "recede|to go or move away", "recluse|a person who lives apart or in seclusion", "reconnaissance|the act of reconnoitering", "rectify|to make or set right", "recurrence|an act of something happening again", "reggae|a style of Jamaican popular music", "rehearse|to practice", "reign|the period during which a sovereign sits on a throne", "rein|the leather strap used to control a horse", "remembrance|a memory", "reminiscence|the process of recalling experiences", "requisition|the act of requiring or demanding", "rescind|to annul or repeal", "respondent|a person who responds or makes replies", "resume|a summing up, a summary", "resurrection|the act of rising from the dead", "revise|to amend or alter", "rhapsodic|ecstatic or extravagantly enthusiastic", "rhetoric|bombast or the undue use of exaggeration or display", "rhubarb|a plant of the buckwheat family", "rigor|strictness, severity or hardness", "rotor|a rotating part of a machine", "rouge|any of various red cosmetics for cheek and lips", "roulette|a game of chance", "rubella|a disease also called German measles", "sable|an Old World weasel-like animal", "sachet|a small bag containing perfuming powder or the like", "sacrilegious|pertaining to the violation of anything sacred", "saffron|a crocus having showy, purple flowers", "salutatorian|the person ranking second in the graduating class", "sanctimonious|making a hypocritical show of religious devotion", "sapphire|a gem with a blue color", "sarcasm|harsh or bitter derision or irony", "satellite|a body that revolves around a planet, a moon", "sauerkraut|cabbage allowed to ferment until sour", "sauna|a bath that uses dry heat to induce perspiration", "scandalous|disgraceful or shocking behavior", "scarab|a beetle regarded as sacred by the ancient Egyptians", "scenario|the outline of a plot of a dramatic work", "scepter|a rod held as an emblem of regal or imperial power", "schizophrenia|a severe mental disorder", "schnauzer|a German breed of medium-sized dogs", "sciatic|pertaining to the back of the hip", "scour|to remove dirt by hard scrubbing", "scourge|a cause of affliction or calamity", "scrod|a young Atlantic codfish or haddock", "scruple|a moral standard that acts as a restraining force", "sculptor|a person who practices the art of sculpture", "seance|a meeting in which people try to communicate with spirits", "seclude|to withdraw into solitude", "seine|a fishing net", "semaphore|an apparatus for conveying visual signals", "sensuous|pertaining to or affecting the senses", "separate|to keep apart or divide", "sepulcher|a tomb, grave or burial place", "sequoia|a large tree, aka redwood", "sergeant|a noncommissioned officer above the rank of corporal", "serial|anything published in short installments at regular intervals", "sew|to join or attach by stitches", "shackle|something used to secure the wrist, leg, etc", "sheathe|to put a sword into a sheath", "sheen|luster, brightness, radiance", "shrew|a woman of violent temper and speech", "sierra|a chain of hills or mountains, the peaks of which suggest the teeth of a saw", "silhouette|a two-dimensional representation of the outline of an object", "simile|a figure of speech in which two unlike things are compared, as in she is like a rose", "simultaneous|occurring or operating at the same time", "singe|to burn slightly, to scorch", "siphon|a tube bent into legs of unequal length, for getting liquid from one container to another", "skeptic|a person who questions the validity of something", "skew|to turn aside or swerve", "slaughter|the killing of cattle, etc., for food", "sleigh|a vehicle on runners, especially used over snow or ice", "sleight|skill or dexterity", "sleuth|a detective", "slough|(sloo) is an area of soft, muddy ground", "sojourn|a temporary stay", "solder|an alloy fused and applied to the joint between metal objects to unite them", "solemn|grave or sober or mirthless", "sovereign|a monarch or a king", "spasm|a sudden involuntary muscular contraction", "specter|a ghost, phantom or apparition", "sponsor|a person who vouches for or is responsible for a person", "squabble|to engage in a petty quarrel", "squeak|a short, sharp, shrill cry", "squint|to look with the eyes partly closed", "stationery|writing paper", "stimulus|something that incites to action or exertion", "strait|a narrow passage of water between 2 larger bodies of water", "straitjacket|a garment made of strong material and designed to bind the arms", "stroganoff|a dish of meet sauteed with onions and cooked in a sauce of sour cream", "suave|smoothly agreeable or polite", "subpoena|the usual writ for the summoning of witnesses", "subtle|thin, tenuous or delicate in meaning", "succinct|expressed in few words, concise, terse", "sufficiency|adequacy", "suite|a number of things forming a set", "supersede|to replace in power, or acceptance", "supposition|something that is supposed; assumption", "surety|security against loss or damage", "surrey|a light carriage for four persons", "surrogate|a person appointed to act for another; a deputy", "surveillance|a watch kept over a person or group", "swerve|to turn aside abruptly", "symposium|a meeting to discuss some subject", "synod|an assembly of church delegates", "synonym|a word having nearly the same meaning as another", "syntax|the study of the rules for the formation of grammatical sentences in a language", "tabernacle|a place or house of worship", "tableau|a picture of a scene", "tabular|arranged into a table", "tachometer|a machine to measure velocity or speed", "tacky|not tasteful or fashionable", "tact|a sense of what to say without raising offense", "taffy|a chewy candy", "taint|a trace of something bad or harmful", "tally|an account or reckoning", "tambourine|a small drum consisting of a circular frame with skin stretched over it and several pairs of metal jingles attached", "tandem|one following or behind the other", "tangible|capable of being touched", "tantalize|to torment with", "tapestry|a fabric used for wall hangings or furniture coverings", "tassel|an ornament consisting of a bunch of threads hanging from a round knob, used on clothing or jewelry", "taught|the past participle of teach", "taunt|to mock", "tawdry|showy or cheap", "technique|the manner in which the technical skills of a particular art or field of endeavor are used", "tedious|long and tiresome", "teeter|to move unsteadily", "telegraph|an apparatus to send messages to a distant place", "telepathy|communication between minds", "temblor|a tremor; earthquake", "tempt|to entice or allure to do something often considered wrong", "tenor|the meaning that runs through something written or spoken", "tense|stretched tight; high-strung or nervous", "terrain|a tract of land", "terse|neatly or effectively concise; brief and pithy", "tetanus|a disease, commonly called lockjaw", "thatch|a material used to cover roofs", "thermometer|a device for measuring temperature", "thesaurus|a dictionary of synonyms and antonyms", "thesis|a proposition put forth to be considered", "thigh|between the hip and the knee", "thimble|a small cap, worn over the fingertip to protect it when pushing a needle through a cloth in sewing", "thistle|a prickly plant", "thorough|executed without negligence or omissions", "thumb|the short, thick inner digit of the human hand", "tier|one of a series of rows rising one behind or above another", "tinsel|a glittering, metallic substance, usually in strips", "titanic|gigantic", "titlist|a titleholder, champion", "tobacco|the plant used in making cigarettes", "tongue|the movable organ in the mouth of humans", "tonsillectomy|the operation removing one or both tonsils", "topaz|a mineral used as a gem", "torque|something that produces rotation", "tout|to solicit business", "toxicity|the degree of being poisonous", "traceable|capable of being traced", "trachea|the windpipe", "trait|a distinguishing characteristic or quality", "tranquil|calm or peaceful", "transcend|to rise above or go beyond", "transient|not lasting or enduring", "translucent|letting pass through, but not clearly", "trapeze|an apparatus consisting of a horizontal bar attached to two suspending ropes", "trauma|a body wound or shock produced by sudden physical injury", "trestle|a type of frame, used in railroad spans", "trichotomy|divided into three parts", "trivial|of little significance or importance", "trough|a receptacle, usually for drinking from", "troupe|a group of actors or performers, especially travelers", "truancy|the act of being truant or late", "tyrannize|to exercise absolute control or power", "ulcer|a sore on the skin", "uncollectible|it can't be collected", "unkempt|disheveled or messy", "vaccinal|pertaining to vaccine or vaccination", "vague|not clearly expressed or identified", "vaudeville|a theatrical entertainment", "vehemence|ardor or fervor", "veneer|a thin layer of wood", "vengeance|violent revenge or getting back", "vermicelli|a form of pasta", "victuals|are food supplies", "viscount|a nobleman just below an earl or count", "vogue|something in fashion", "vying|competing or contending", "waive|to give up or to forgo", "whack|to strike with a sharp blow or blows", "wheelwright|a person whose trade is to make wheels", "wherever|in, at or to whatever place", "wince|to draw back or tense the body", "wrack|wreck or wreckage", "wreak|to inflict or execute as punishment or vengeance", "wren|a small, active songbird", "yeoman|a petty officer in a navy", "zeppelin|a rigid airship or dirigible", "zoological|of or pertaining to zoology", "zucchini|a variety of summer squash."],
];
// Brazilian Portuguese, written for this map.
var WORDS_PT = [
    ["casa|lugar onde uma pessoa mora", "bola|objeto redondo usado em muitos esportes", "gato|animal que mia e gosta de dormir", "porta|serve para entrar e sair de um lugar", "livro|tem folhas e serve para ler", "escola|lugar onde os alunos estudam", "amigo|pessoa de quem a gente gosta e em quem confia", "banana|fruta amarela que o macaco adora", "chuva|água que cai das nuvens", "dente|fica na boca e serve para mastigar", "janela|abertura na parede por onde entra luz", "mesa|móvel onde se come ou se trabalha", "peixe|animal que vive na água e tem escamas", "rua|caminho por onde passam os carros", "sapato|calçado que protege o pé", "tempo|o que o relógio mede", "vento|ar em movimento", "verde|cor das folhas", "queijo|alimento feito de leite", "cavalo|animal em que se monta", "dinheiro|usado para comprar coisas", "estrela|brilha no céu durante a noite", "floresta|lugar com muitas árvores", "garrafa|recipiente para guardar líquidos", "irmão|filho dos mesmos pais", "jogo|atividade com regras, feita para divertir", "leite|bebida branca que vem da vaca", "martelo|ferramenta para bater pregos", "noite|parte do dia em que está escuro", "ovelha|animal que dá lã", "pedra|pedaço duro de rocha", "relógio|mostra as horas", "sorriso|expressão de quem está feliz", "telefone|aparelho para falar com quem está longe", "uva|fruta pequena que cresce em cachos", "vidro|material transparente das janelas", "cozinha|lugar da casa onde se faz comida", "cadeira|móvel para sentar", "planta|ser vivo que cresce na terra", "música|arte de combinar sons"],
    ["bicicleta|veículo de duas rodas movido a pedal", "chocolate|doce feito de cacau", "aniversário|dia em que se completa mais um ano de vida", "borboleta|inseto de asas coloridas que já foi lagarta", "cachoeira|queda de água de um rio", "dinossauro|réptil gigante que não existe mais", "elefante|maior animal terrestre, tem tromba", "ferramenta|objeto usado para fazer um trabalho", "geladeira|aparelho que conserva os alimentos frios", "hospital|lugar onde se tratam os doentes", "jacaré|réptil de boca grande que vive em rios", "lanterna|luz portátil", "mochila|bolsa que se leva nas costas", "natureza|tudo o que não foi feito pelo homem", "orquestra|grupo grande de músicos", "passageiro|quem viaja em um veículo sem dirigir", "quadrado|figura com quatro lados iguais", "refrigerante|bebida doce com gás", "semáforo|sinal com luz verde, amarela e vermelha", "travesseiro|apoia a cabeça na hora de dormir", "universo|tudo o que existe", "vassoura|serve para varrer o chão", "xadrez|jogo de tabuleiro com reis e rainhas", "prisioneiro|pessoa que está presa", "carcereiro|guarda que cuida dos presos", "algema|prende os pulsos de alguém", "churrasco|carne assada na brasa", "trabalho|atividade que se faz para ganhar a vida", "campeonato|competição com vários jogos", "astronauta|pessoa que viaja pelo espaço", "biblioteca|lugar com muitos livros", "caranguejo|animal que anda de lado", "detetive|pessoa que investiga mistérios", "esqueleto|conjunto dos ossos do corpo", "foguete|veículo que vai ao espaço", "helicóptero|aeronave com hélices no topo", "liquidificador|aparelho que tritura alimentos", "mentiroso|quem não diz a verdade", "tempestade|chuva forte com vento e raios"],
    ["exceção|algo que foge da regra", "privilégio|vantagem que só alguns têm", "paralelepípedo|bloco de pedra usado para calçar ruas", "excesso|quantidade maior que a necessária", "ascensão|ato de subir", "obsessão|ideia fixa que não sai da cabeça", "reivindicar|exigir um direito", "beneficente|que ajuda quem precisa", "empecilho|coisa que atrapalha", "cabeleireiro|profissional que corta cabelos", "mortadela|embutido fatiado, famoso no sanduíche", "espontâneo|que acontece naturalmente, sem ser planejado", "superstição|crença sem base, como medo de gato preto", "discussão|debate entre pessoas que discordam", "enxergar|conseguir ver", "sobrancelha|pelos acima dos olhos", "meteorologia|ciência que estuda o tempo e o clima", "consciência|noção do que se faz e do que é certo", "digladiar|lutar, brigar", "prazeroso|que dá prazer", "hesitar|ficar em dúvida antes de agir", "cônjuge|marido ou esposa", "adolescência|fase entre a infância e a vida adulta", "psicologia|estudo da mente e do comportamento", "rinoceronte|animal grande com chifre no focinho", "estrangeiro|quem vem de outro país", "caleidoscópio|tubo com espelhos que forma desenhos coloridos", "sequestro|crime de prender alguém contra a vontade", "impeachment|processo para tirar um presidente do cargo", "ressuscitar|voltar à vida", "fascinante|que encanta muito", "ansiedade|preocupação forte com o que vai acontecer", "otorrino|médico de ouvido, nariz e garganta", "extravagante|fora do comum, exagerado", "piscina|tanque de água para nadar", "excêntrico|pessoa de hábitos estranhos", "assessoria|ajuda dada por especialistas", "intercessão|ato de pedir em favor de alguém", "ziguezague|linha que vai e volta em ângulos", "quinquênio|período de cinco anos"],
];

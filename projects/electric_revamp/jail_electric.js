// ba_jail_electric_revamp - map script for CS2
// Replaces CS:GO logic that no longer works: armory, knife, healing, soccer ball, trampolines, random spawns, round rules.
import {
    Instance, Entities, Console, CSGearSlot, CSDamageTypes, CSInputs, CSWeaponAttackType,
} from "cs_script/point_script";

// ---------- Easy settings ----------
const TRAMPOLINE_SPEED = 955;    // higher = jump higher
const HEAL_AMOUNT = 25;          // health given every half second on an infirmary bed
const RANDOM_T_SPAWNS = true;
const RANDOM_CT_SPAWNS = true;
const ROUND_MINUTES = 10;
const WEAPON_COOLDOWN = 5;       // seconds before the same player can take the same weapon again
const PREPARE_SECONDS = 0;       // frozen time at the start of the round

const TEAM_T = 2;
const TEAM_CT = 3;

// ---------- Soccer settings ----------
const SOCCER = {
    reach: 90,            // how close you must be to use E or the knife on the ball
    dribbleSpeed: 1.2,    // ball speed compared to yours when you run into it
    dribbleMin: 140,
    popUp: 400,           // E: how high the ball goes
    shot: 950,            // left knife: shot power
    lobForward: 560,      // right knife: long high ball
    lobUp: 520,
    header: 700,          // touching the ball with your head while jumping
    volleyBonus: 1.25,    // extra power when the ball is in the air
    curve: 650,           // how much A / D bends a shot
    curveTime: 1.1,       // seconds the bend lasts
    actionDelay: 0.35,    // seconds before the same player can act again after a shot or header
    popUpDelay: 0.28,     // the same, after popping the ball up with E
    goalPause: 3,         // seconds before the ball can be played after a goal
};

// ---------- Round rules ----------
// A server's own config or Jailbreak plugin can still override these.
function applyRules() {
    Console.SetConvar("mp_freezetime", PREPARE_SECONDS);
    Console.SetConvar("mp_roundtime", ROUND_MINUTES);
    Console.SetConvar("mp_roundtime_defuse", ROUND_MINUTES);
    Console.SetConvar("mp_roundtime_hostage", ROUND_MINUTES);
}
applyRules();

// ---------- Places in the map ----------
const BALL_HOME = { x: -2764, y: -1024, z: 75.2 }; // grass (64) + ball radius (11.1) + a hair
const GOALS = [
    { min: [-2890, -1960, 30], max: [-2638, -1842, 190] },
    { min: [-2890, -208, 30], max: [-2638, -90, 190] },
];
const TRAMPOLINES = [
    { min: [-328, 2640, 34], max: [-272, 2688, 224] },
    { min: [-328, 2512, 34], max: [-272, 2560, 224] },
    { min: [-328, 2384, 34], max: [-272, 2432, 224] },
];
const BEDS = [
    { min: [-595, -1064, 72], max: [-515, -1024, 128] },
    { min: [-595, -952, 72], max: [-515, -912, 128] },
    { min: [-594, -794, 72], max: [-514, -754, 128] },
    { min: [-749, -873, 72], max: [-666, -788, 128] },
    { min: [-760, -960, 72], max: [-680, -920, 128] },
];

// Is the point inside the box? "pad" widens the box sideways, "tall" extends it down for a player's height.
function inside(p, box, pad = 0, tall = 0) {
    return p.x >= box.min[0] - pad && p.x <= box.max[0] + pad
        && p.y >= box.min[1] - pad && p.y <= box.max[1] + pad
        && p.z >= box.min[2] - tall && p.z <= box.max[2];
}

function alivePawns() {
    const pawns = [];
    for (const controller of Instance.GetAllPlayerControllers()) {
        const pawn = controller?.GetPlayerPawn();
        if (pawn?.IsValid() && pawn.IsAlive()) pawns.push(pawn);
    }
    return pawns;
}

// ---------- Armory ----------
const WEAPONS = {
    ak47: ["weapon_ak47", CSGearSlot.RIFLE],
    m4a4: ["weapon_m4a1", CSGearSlot.RIFLE],
    m4a1: ["weapon_m4a1_silencer", CSGearSlot.RIFLE],
    awp: ["weapon_awp", CSGearSlot.RIFLE],
    p90: ["weapon_p90", CSGearSlot.RIFLE],
    nova: ["weapon_nova", CSGearSlot.RIFLE],
    deagle: ["weapon_deagle", CSGearSlot.PISTOL],
    p250: ["weapon_p250", CSGearSlot.PISTOL],
    fiveseven: ["weapon_fiveseven", CSGearSlot.PISTOL],
    elites: ["weapon_elite", CSGearSlot.PISTOL],
};

let lastTaken = new Map(); // "player slot:weapon" -> game time

for (const [key, [weapon, slot]] of Object.entries(WEAPONS)) {
    Instance.OnScriptInput("give_" + key, ({ activator }) => {
        const pawn = activator;
        if (!pawn?.IsValid() || typeof pawn.GiveNamedItem !== "function" || !pawn.IsAlive()) return;
        const now = Instance.GetGameTime();
        const cooldownKey = `${pawn.GetOriginalPlayerController().GetPlayerSlot()}:${weapon}`;
        const elapsed = now - (lastTaken.get(cooldownKey) ?? -Infinity);
        if (elapsed >= 0 && elapsed < WEAPON_COOLDOWN) return;
        const current = pawn.FindWeaponBySlot(slot);
        if (current) {
            if (current.GetData().GetName() === weapon) return;
            pawn.DestroyWeapon(current); // delete the old one, so weapons don't pile up on the floor
        }
        lastTaken.set(cooldownKey, now);
        pawn.GiveNamedItem(weapon, true);
    });
}

// ---------- Knife and random spawns ----------
let usedSpawns = new Set();
Instance.OnBeginRoundRestart(() => {
    // Stop the disco music, or it would keep playing into the new round.
    for (const song of ["song1", "song2", "song3", "song4"]) {
        safely("music", () => Entities.FindByName(song).forEach((s) => s.FireInput({ input: "StopSound" })));
    }
    usedSpawns = new Set();
    lastTaken = new Map();
    applyRules();
});

function randomSpawn(pawn, spawnClass) {
    const others = alivePawns().filter((p) => p !== pawn).map((p) => p.GetAbsOrigin());
    const free = Entities.FindByClass(spawnClass).filter((spawn) => {
        const o = spawn.GetAbsOrigin();
        const key = `${Math.round(o.x)},${Math.round(o.y)},${Math.round(o.z)}`;
        return !usedSpawns.has(key)
            && others.every((p) => Math.hypot(p.x - o.x, p.y - o.y) > 40 || Math.abs(p.z - o.z) > 80);
    });
    if (free.length === 0) return; // more players than spawns: keep the game's choice
    const spawn = free[Math.floor(Math.random() * free.length)];
    const o = spawn.GetAbsOrigin();
    usedSpawns.add(`${Math.round(o.x)},${Math.round(o.y)},${Math.round(o.z)}`);
    pawn.Teleport({ position: o, angles: spawn.GetAbsAngles(), velocity: { x: 0, y: 0, z: 0 } });
}

Instance.OnPlayerReset(({ player }) => {
    wake();
    Instance.QueueAfterThinks(() => {
        if (!player?.IsValid() || !player.IsAlive()) return;
        const team = player.GetTeamNumber();
        if (team !== TEAM_T && team !== TEAM_CT) return;
        if (RANDOM_T_SPAWNS && team === TEAM_T) randomSpawn(player, "info_player_terrorist");
        if (RANDOM_CT_SPAWNS && team === TEAM_CT) randomSpawn(player, "info_player_counterterrorist");
        if (!player.FindWeaponBySlot(CSGearSlot.KNIFE)) player.GiveNamedItem("weapon_knife", true);
    });
});

// ---------- Soccer ----------
// Run into the ball: dribble      CTRL + touch: stop the ball
// E: pop the ball up              Jump into a high ball: header
// Left knife: shot                Right knife: long high ball
// Hold A or D while shooting: curve
const FLOOR = 64;
const FIELD = { min: [-3270, -1940, -20], max: [-2260, -110, 600] };
let score = [0, 0];
let lastTouch = "";
let frozenUntil = 0;
let outsideSince = 0;
let spin = null;               // { x, y, until } sideways push that bends a shot
const nextAction = new Map();  // player slot -> game time
const nextDribble = new Map();
const spawned = {};            // text and sound objects created by this script

function getBall() {
    return Entities.FindByName("foot_ball_end").find((b) => b.IsValid());
}

function slotOf(pawn) {
    return pawn.GetOriginalPlayerController().GetPlayerSlot();
}

// Sounds and texts are extras: if one fails, write it in the console and carry on with the game.
const reported = new Set();
function safely(what, action) {
    try {
        action();
    } catch (error) {
        if (!reported.has(what)) Console.Log(`jail_electric: ${what} problem: ${error}`);
        reported.add(what);
    }
}

// Creates an object once, and again if a new round removed it.
function helper(key, keyvalues) {
    try {
        if (!spawned[key]?.IsValid()) spawned[key] = Entities.Spawn([keyvalues])[0];
        return spawned[key];
    } catch (error) {
        Console.Log(`jail_electric: could not create ${key}: ${error}`);
        return undefined;
    }
}

function playSound(name, position) {
    safely("sound", () => {
        const sound = helper("sound_" + name, {
            classname: "point_soundevent", origin: position, soundName: name, startOnSpawn: false, stopOnNew: false,
        });
        sound?.Teleport({ position });
        sound?.FireInput({ input: "StartSound" });
    });
}

function showText(key, message, position, size, color) {
    safely("text", () => {
        const text = helper("text_" + key, {
            classname: "point_worldtext", origin: position, message, enabled: true, fullbright: true,
            color, font_size: size, font_name: "Arial Black", world_units_per_pixel: 0.5,
            justify_horizontal: 1, justify_vertical: 1, reorient_mode: 1,
        });
        text?.FireInput({ input: "SetMessage", value: message });
    });
}

function updateScoreboard() {
    showText("score", `${score[0]} - ${score[1]}`, { x: -2764, y: -1024, z: 330 }, 90, "255 220 60 255");
}

function resetBall(ball) {
    spin = null;
    ball.Teleport({
        position: BALL_HOME,
        angles: { pitch: 0, yaw: 90, roll: 0 },
        velocity: { x: 0, y: 0, z: 0 },
        angularVelocity: { x: 0, y: 0, z: 0 },
    });
}

function moveBall(ball, pawn, velocity, loud) {
    lastTouch = pawn.GetOriginalPlayerController().GetPlayerName();
    ball.Teleport({ velocity });
    if (loud) playSound("Soccer.Kick", ball.GetAbsOrigin());
}

// Where the player is looking, flattened to the ground, plus how far up they look (0 = level, 1 = straight up).
function aim(pawn) {
    const { pitch, yaw } = pawn.GetEyeAngles();
    const y = (yaw * Math.PI) / 180;
    return { x: Math.cos(y), y: Math.sin(y), up: Math.max(0, -Math.sin((pitch * Math.PI) / 180)) };
}

// The ball, if this player is close enough and roughly facing it.
function reachableBall(pawn) {
    const ball = getBall();
    if (!ball || Instance.GetGameTime() < frozenUntil) return undefined;
    const b = ball.GetAbsOrigin();
    const p = pawn.GetAbsOrigin();
    const dx = b.x - p.x;
    const dy = b.y - p.y;
    const distance = Math.hypot(dx, dy);
    if (distance > SOCCER.reach || b.z < p.z - 20 || b.z > p.z + 110) return undefined;
    const look = aim(pawn);
    if (distance > 40 && (dx * look.x + dy * look.y) / distance < 0.2) return undefined;
    return ball;
}

function ready(pawn, delay = SOCCER.actionDelay) {
    const now = Instance.GetGameTime();
    const slot = slotOf(pawn);
    const next = nextAction.get(slot) ?? 0;
    if (now < next && next - now <= SOCCER.actionDelay) return false;
    nextAction.set(slot, now + delay);
    nextDribble.set(slot, now + 0.25); // so running does not cancel the shot
    return true;
}

function shoot(pawn, long) {
    const ball = reachableBall(pawn);
    if (!ball || !ready(pawn)) return;
    const look = aim(pawn);
    const inAir = ball.GetAbsOrigin().z > FLOOR + 40;
    const bonus = inAir ? SOCCER.volleyBonus : 1;
    const forward = (long ? SOCCER.lobForward : SOCCER.shot) * bonus;
    const up = long ? SOCCER.lobUp : SOCCER.shot * (0.12 + 0.7 * look.up);
    const side = (pawn.IsInputPressed(CSInputs.LEFT) ? 1 : 0) - (pawn.IsInputPressed(CSInputs.RIGHT) ? 1 : 0);
    // Start slightly to the opposite side, then bend back.
    const start = -side * 0.22;
    const x = look.x - look.y * start;
    const y = look.y + look.x * start;
    const n = Math.hypot(x, y);
    moveBall(ball, pawn, { x: (x / n) * forward, y: (y / n) * forward, z: up }, true);
    spin = side === 0 ? null : {
        x: -look.y * side * SOCCER.curve,
        y: look.x * side * SOCCER.curve,
        until: Instance.GetGameTime() + SOCCER.curveTime,
    };
}

Instance.OnKnifeAttack(({ weapon, attackType }) => {
    wake();
    const pawn = weapon.GetOwner();
    if (pawn?.IsValid() && pawn.IsAlive()) shoot(pawn, attackType === CSWeaponAttackType.SECONDARY);
});

function popUp(pawn) {
    const ball = reachableBall(pawn);
    if (!ball || !ready(pawn, SOCCER.popUpDelay)) return;
    const v = pawn.GetAbsVelocity();
    const look = aim(pawn);
    spin = null;
    moveBall(ball, pawn, { x: v.x * 0.9 + look.x * 60, y: v.y * 0.9 + look.y * 60, z: SOCCER.popUp }, true);
}

function goal(side, ball, now) {
    const where = ball.GetAbsOrigin();
    score[side]++;
    frozenUntil = now + SOCCER.goalPause;
    resetBall(ball); // always first: nothing below may stop it
    Console.Log(`jail_electric: goal ${score[0]}-${score[1]} by ${lastTouch || "nobody"}`);
    playSound("Soccer.Goal", where);
    updateScoreboard();
    showText("goal", lastTouch ? `GOAL! ${lastTouch}` : "GOAL!", { x: -2764, y: -1024, z: 250 }, 60, "255 255 255 255");
}

function touchBall(ball, pawn, now) {
    const b = ball.GetAbsOrigin();
    const p = pawn.GetAbsOrigin();
    const dx = b.x - p.x;
    const dy = b.y - p.y;
    const distance = Math.hypot(dx, dy);
    if (distance > 40 || b.z < p.z - 16 || b.z > p.z + 95) return false;

    // Header: in the air, with the ball at head height.
    if (!pawn.GetGroundEntity() && b.z > p.z + 45) {
        if (!ready(pawn)) return false;
        const look = aim(pawn);
        spin = null;
        moveBall(ball, pawn, { x: look.x * SOCCER.header, y: look.y * SOCCER.header, z: SOCCER.header * (0.1 + 0.6 * look.up) }, true);
        return true;
    }

    // Stop the ball.
    if (pawn.IsDucking() || pawn.IsDucked()) {
        const v = ball.GetAbsVelocity();
        if (Math.hypot(v.x, v.y) > 30 && b.z < p.z + 50) {
            spin = null;
            moveBall(ball, pawn, { x: v.x * 0.1, y: v.y * 0.1, z: Math.min(v.z, 0) }, false);
        }
        return true;
    }

    // Dribble.
    const slot = slotOf(pawn);
    const next = nextDribble.get(slot) ?? 0;
    if (now < next && next - now < 1) return false;
    const v = pawn.GetAbsVelocity();
    const speed = Math.hypot(v.x, v.y);
    if (speed < 20 || v.x * dx + v.y * dy <= 0 || b.z > p.z + 40) return false;
    const d = Math.max(distance, 1);
    const x = 0.75 * (v.x / speed) + 0.25 * (dx / d); // mostly where you run, a little from the side you touch
    const y = 0.75 * (v.y / speed) + 0.25 * (dy / d);
    const n = Math.hypot(x, y) || 1;
    const power = Math.max(SOCCER.dribbleMin, speed * SOCCER.dribbleSpeed);
    spin = null;
    moveBall(ball, pawn, { x: (x / n) * power, y: (y / n) * power, z: 15 }, false);
    nextDribble.set(slot, now + 0.1);
    return true;
}

let lastTick = 0;
function updateBall(pawns, now) {
    const step = Math.min(0.05, Math.max(0, now - lastTick));
    lastTick = now;

    for (const pawn of pawns) {
        if (pawn.WasInputJustPressed(CSInputs.USE)) popUp(pawn);
    }

    const ball = getBall();
    if (!ball) return;
    if (now < frozenUntil) {
        if (frozenUntil - now <= SOCCER.goalPause) {
            // Still waiting after a goal: if the ball isn't back in the middle, put it there again.
            const at = ball.GetAbsOrigin();
            if (Math.hypot(at.x - BALL_HOME.x, at.y - BALL_HOME.y) > 60) resetBall(ball);
            return;
        }
        frozenUntil = 0; // the game clock was reset
    } else if (spawned.text_goal?.IsValid() && frozenUntil > 0) {
        showText("goal", "", BALL_HOME, 60, "255 255 255 255");
        frozenUntil = 0;
    }

    const b = ball.GetAbsOrigin();
    const side = GOALS.findIndex((area) => inside(b, area));
    if (side >= 0) return goal(side, ball, now);

    // Bring the ball back if it falls out of the map or stays outside the field for 10 seconds.
    if (inside(b, FIELD)) outsideSince = now;
    if (b.z < -20 || now - outsideSince > 10) {
        outsideSince = now;
        return resetBall(ball);
    }

    if (pawns.some((pawn) => touchBall(ball, pawn, now))) return;

    if (spin) {
        if (now >= spin.until || spin.until - now > SOCCER.curveTime + 0.1) {
            spin = null;
        } else {
            const v = ball.GetAbsVelocity();
            ball.Move({ velocity: { x: v.x + spin.x * step, y: v.y + spin.y * step, z: v.z } });
        }
    }
}

function restartSoccer() {
    score = [0, 0];
    lastTouch = "";
    frozenUntil = 0;
    spin = null;
    outsideSince = Instance.GetGameTime();
    nextAction.clear();
    nextDribble.clear();
    const ball = getBall();
    if (ball) resetBall(ball); // the map places the ball a little above the grass
    updateScoreboard();
}

// ---------- Trampolines ----------
function updateTrampolines(pawns) {
    for (const pawn of pawns) {
        if (!pawn.GetGroundEntity()) continue;
        if (!TRAMPOLINES.some((t) => inside(pawn.GetAbsOrigin(), t, 16))) continue;
        const v = pawn.GetAbsVelocity();
        pawn.Teleport({ velocity: { x: v.x, y: v.y, z: TRAMPOLINE_SPEED } });
    }
}

// No fall damage when landing on a trampoline. Falling anywhere else still hurts.
// The glass room door by the pool is set to crush players in the map; it never hurts now.
Instance.OnModifyPlayerDamage(({ player, damageTypes, inflictor }) => {
    if (inflictor?.IsValid() && inflictor.GetEntityName().endsWith("pool_door")) return { abort: true };
    if ((damageTypes & CSDamageTypes.FALL) && TRAMPOLINES.some((t) => inside(player.GetAbsOrigin(), t, 16))) {
        return { abort: true };
    }
});

// ---------- Infirmary ----------
let nextHeal = 0;
function updateHealing(pawns, now) {
    if (now < nextHeal && nextHeal - now < 1) return;
    nextHeal = now + 0.5;
    for (const pawn of pawns) {
        const health = pawn.GetHealth();
        const max = Math.max(100, pawn.GetMaxHealth());
        if (health >= max) continue;
        if (BEDS.some((bed) => inside(pawn.GetAbsOrigin(), bed, 16, 72))) {
            pawn.SetHealth(Math.min(max, health + HEAL_AMOUNT));
        }
    }
}

// ---------- Disco ----------
// The two buttons on the DJ table call disco_on and disco_off. Two colors are lit at a time.
const DISCO_COLORS = ["red", "orange", "yellow", "green", "blue", "purple", "pink"];
const DISCO_STEP = 0.25; // seconds between colors
let discoOn = false;
let discoStep = -1;

function discoLight(color, input) {
    const lights = Entities.FindByName("disco_rainbow_" + color);
    for (const light of lights) light.FireInput({ input });
    return lights.length;
}
function stopDisco() {
    discoOn = false;
    discoStep = -1;
    safely("disco", () => DISCO_COLORS.forEach((color) => discoLight(color, "Disable")));
}
Instance.OnScriptInput("disco_on", () => {
    if (discoOn) return;
    stopDisco();
    discoOn = true;
    const count = DISCO_COLORS.reduce((sum, color) => sum + Entities.FindByName("disco_rainbow_" + color).length, 0);
    Console.Log(`jail_electric: disco on, ${count} lights`);
    wake();
});
Instance.OnScriptInput("disco_off", () => {
    stopDisco();
    Console.Log("jail_electric: disco off");
});
function updateDisco(now) {
    if (!discoOn) return;
    const step = Math.floor(now / DISCO_STEP) % DISCO_COLORS.length;
    if (step === discoStep) return;
    discoStep = step;
    const next = (step + 1) % DISCO_COLORS.length;
    DISCO_COLORS.forEach((color, i) => discoLight(color, i === step || i === next ? "Enable" : "Disable"));
}

// ---------- Rolling doors ----------
// A door that comes down on a player bounces back up, so standing under it trapped the player in a loop.
// Players are now pushed out to the side they are closest to, just before the door reaches them.
// closedZ = height of the door's center when closed, axis = the thin direction of the door.
const GATES = [
    { name: "soccer_door", closedZ: 128, bottom: 64, axis: "x", center: -1544, half: 4, along: [-1120, -928] },
    { name: "armory_door", closedZ: 128, bottom: 64, axis: "x", center: -496, half: 4, along: [-1408, -1216] },
    { name: "disco_door", closedZ: 128, bottom: 64, axis: "y", center: -1593.5, half: 5.5, along: [-1216, -1024] },
];
const GATE_PUSH = 260;
const gateHeight = new Map();

function updateGates(pawns) {
    for (const gate of GATES) {
        const door = Entities.FindByName(gate.name).find((d) => d.IsValid());
        if (!door) continue;
        const z = door.GetAbsOrigin().z;
        const closing = z < (gateHeight.get(gate.name) ?? z) - 0.01;
        gateHeight.set(gate.name, z);
        const doorBottom = gate.bottom + (z - gate.closedZ);
        const other = gate.axis === "x" ? "y" : "x";
        for (const pawn of pawns) {
            const p = pawn.GetAbsOrigin();
            const offset = p[gate.axis] - gate.center;
            const reach = gate.half + 16; // half the door plus half the player
            if (Math.abs(offset) >= reach - 0.5) continue;
            if (p[other] < gate.along[0] - 12 || p[other] > gate.along[1] + 12) continue;
            if (p.z < gate.bottom - 8 || p.z > gate.bottom + 110) continue;
            const head = p.z + 72;
            const side = offset >= 0 ? 1 : -1;
            if (doorBottom < head) {
                // Already touching or inside the door: put the player right beside it.
                pawn.Teleport({ position: { ...p, [gate.axis]: gate.center + side * (reach + 1) } });
            } else if (closing && doorBottom < head + 24) {
                pawn.Teleport({ velocity: { ...pawn.GetAbsVelocity(), [gate.axis]: side * GATE_PUSH } });
            }
        }
    }
}

// The door by the pool opens DOWN into the floor and comes back up. Anyone standing on it was lifted into the frame.
const POOL_DOOR = { center: 482, half: 2, along: [1968, 2032], halfHeight: 66, frameTop: 196 };
let poolDoorZ;
function updatePoolDoor(pawns) {
    const door = Entities.FindByName("pool_door").find((d) => d.IsValid());
    if (!door) return;
    const z = door.GetAbsOrigin().z;
    const closing = z > (poolDoorZ ?? z) + 0.01;
    poolDoorZ = z;
    const top = z + POOL_DOOR.halfHeight;
    const reach = POOL_DOOR.half + 16; // half the door plus half the player
    for (const pawn of pawns) {
        const p = pawn.GetAbsOrigin();
        const offset = p.x - POOL_DOOR.center;
        if (Math.abs(offset) >= reach - 0.5) continue;
        if (p.y < POOL_DOOR.along[0] - 12 || p.y > POOL_DOOR.along[1] + 12) continue;
        if (p.z < 56 || p.z >= POOL_DOOR.frameTop) continue;
        // Coming up under the player, or the player is inside the door: put the player right beside it.
        if (closing || top > p.z + 4) {
            pawn.Teleport({ position: { ...p, x: POOL_DOOR.center + (offset >= 0 ? 1 : -1) * (reach + 1) } });
        }
    }
}

// ---------- Main loop ----------
// The loop runs every tick. If it ever stops, any of the events below starts it again.
function wake() {
    Instance.SetNextThink(Instance.GetGameTime());
}

function think() {
    const now = Instance.GetGameTime();
    Instance.SetNextThink(now);
    const pawns = alivePawns();
    // Each part runs on its own, so a problem in one never stops the others.
    safely("ball", () => updateBall(pawns, now));
    safely("trampoline", () => updateTrampolines(pawns));
    safely("healing", () => updateHealing(pawns, now));
    safely("disco", () => updateDisco(now));
    safely("doors", () => updateGates(pawns));
    safely("pool door", () => updatePoolDoor(pawns));
}

Instance.SetThink(think);
Instance.OnActivate(() => {
    wake(); // always first: nothing below may stop it
    nextHeal = 0;
    safely("soccer start", restartSoccer);
    stopDisco();
});
Instance.OnRoundStart(() => {
    wake();
    safely("soccer start", restartSoccer);
    stopDisco();
});
Instance.OnPlayerJump(wake);
Instance.OnScriptReload({ after: wake });

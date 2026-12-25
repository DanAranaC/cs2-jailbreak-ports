// Skeleton for a new map script. Save as content/csgo_addons/ADDON/maps/scripts/MAP.js
// In the map: a point_script entity named "jail_script" with cs_script = maps/scripts/MAP.vjs
// Lessons built in: the loop restarts itself, one broken part never stops the others, one handler per event.
import { Instance, Entities, Console, CSGearSlot } from "cs_script/point_script";

const TAG = "my_map";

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

// Boxes are { min: [x, y, z], max: [x, y, z] } in world units. A pawn's origin is at its feet, half width 16, height 72.
function inside(p, box, pad = 0) {
    return p.x >= box.min[0] - pad && p.x <= box.max[0] + pad && p.y >= box.min[1] - pad && p.y <= box.max[1] + pad
        && p.z >= box.min[2] && p.z <= box.max[2];
}

// Map button -> script: output OnPressed, target jail_script, input RunScriptInput, parameter "example_button"
Instance.OnScriptInput("example_button", ({ activator }) => {
    Console.Log(`${TAG}: example_button pressed`);
});

function resetRound() {
    // Put minigames back to their starting state here.
}

function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    const now = Instance.GetGameTime();
    Instance.SetNextThink(now); // first line, so an error below can't stop the loop
    const pawns = alivePawns();
    safely("example", () => { /* updateExample(pawns, now) */ });
});
Instance.OnActivate(() => { wake(); safely("reset", resetRound); });
Instance.OnRoundStart(() => { wake(); safely("reset", resetRound); });
Instance.OnPlayerJump(wake);
Instance.OnPlayerReset(({ player }) => {
    wake();
    Instance.QueueAfterThinks(() => {
        if (!player?.IsValid() || !player.IsAlive()) return;
        if (!player.FindWeaponBySlot(CSGearSlot.KNIFE)) player.GiveNamedItem("weapon_knife", true);
    });
});
Instance.OnScriptReload({ after: wake });

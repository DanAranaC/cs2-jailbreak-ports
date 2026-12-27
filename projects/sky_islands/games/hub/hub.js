// The hub as a design map: walk around, nothing is played here. Who falls comes back to the plaza.
import { Instance, Console } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const SETTINGS = { sv_cheats: false, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, sv_falldamage_scale: 0 };
const settings = () => { for (const [k, v] of Object.entries(SETTINGS)) if (k !== "sv_cheats") Console.SetConvar(k, v); };
let reported = false;
function tick() {
    Instance.SetNextThink(Instance.GetGameTime() + .1);
    try { for (const c of Instance.GetAllPlayerControllers()) { const p = c?.GetPlayerPawn(); if (p?.IsValid() && p.IsAlive() && p.GetAbsOrigin().z < MAP.low) p.Teleport({ position: { x: MAP.back[0], y: MAP.back[1], z: MAP.back[2] }, velocity: { x: 0, y: 0, z: 0 } }); } }
    catch (e) { if (!reported) Console.Log("hub: " + e); reported = true; }
}
Instance.SetThink(tick); Instance.SetNextThink(Instance.GetGameTime());
Instance.OnActivate(settings); Instance.OnRoundStart(settings);

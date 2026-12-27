// The hub as a design map: walk around, nothing is played here. Who falls comes back to the plaza.
import { Instance, Console, Entities, CSInputs } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const SETTINGS = { sv_cheats: false, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, sv_falldamage_scale: 0 };
const settings = () => { for (const [k, v] of Object.entries(SETTINGS)) if (k !== "sv_cheats") Console.SetConvar(k, v); };
// ---- the HUD, only the look (João, 2026-12-26: "design only for now"). All texts and numbers are examples, no button does anything in the map
const ORDERS = [["GO TO ARENAS", "stay together, no shortcuts", 45], undefined, ["FREE TIME", "until the clock is over", 60], ["LOOK AT THE ANGEL", "last one loses", 9]], SHOW = 11, HOLD = .35;
const SECRETS = ["A pot near you is awake", "One feather is not a feather", "The horn is quiet for 60 seconds"], sent = new Map(), hold = new Map(), open = new Set();
const hud = () => Entities.FindByName("hub_jail_hud")[0];
function once(key, value) { if (sent.get(key) === value) return false; sent.set(key, value); return true; }
const plain = t => /\p{L}/u.test(t) && t.length < 60 ? t + "\u00a0" : t;        // CS2 translates a text that is exactly one of its own names (checkers = Xadrez, green = Verde). The invisible space at the end stops that
const word = (s, id, t) => { if (once(s + id, t)) hud()?.SetDialogVariableStringForPlayer(s, id, id, plain(t)); }, css = (s, id, c, on) => { if (once(s + id + "." + c, on)) hud()?.SetHasClassForPlayer(s, id, c, on); };
function map(s, on) { if (on) open.add(s); else open.delete(s); css(s, "menu", "Off", !on); hud()?.SetInputCaptureEnabled(s, on); }
function screen(s, c, p, now, warden) {
    const live = p.IsAlive(), guard = live && p.GetTeamNumber() === 3, prisoner = live && p.GetTeamNumber() === 2, step = Math.floor(now / SHOW), order = ORDERS[step % ORDERS.length], since = now - step * SHOW;
    if (order) { const left = Math.max(0, order[2] - Math.floor(since)); word(s, "ordertext", order[0]); word(s, "orderinfo", order[1]); word(s, "orderclock", `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`); css(s, "order", "Hurry", left < 10); }
    css(s, "order", "Off", !order || !live || since > SHOW - .4); css(s, "guard", "Off", !guard || open.has(s)); css(s, "hand", "Off", !prisoner); css(s, "secret", "Off", !prisoner || since < 3 || since > 8.5);
    if (guard) { word(s, "warden", warden); word(s, "alive", "14"); word(s, "group", "12"); word(s, "missing", "2"); word(s, "running", "none"); }
    if (prisoner) { word(s, "handname", "SEED"); word(s, "handinfo", "press E at a pot"); if (since > 2.5 && since < 3) word(s, "secrettext", SECRETS[step % SECRETS.length]); else if (!sent.has(s + "secrettext")) word(s, "secrettext", SECRETS[0]); }
    if (!guard) { hold.delete(s); if (open.has(s)) map(s, false); return; }
    if (!p.IsInputPressed(CSInputs.LOOK_AT_WEAPON)) hold.delete(s); else if (!hold.has(s)) hold.set(s, now); else if (now - hold.get(s) >= HOLD && !open.has(s)) map(s, true);
}
let reported = false;
const safely = f => { try { f(); } catch (e) { if (!reported) Console.Log("hub: " + e); reported = true; } };
function tick() {
    const now = Instance.GetGameTime(); Instance.SetNextThink(now + .1);
    const all = Instance.GetAllPlayerControllers().filter(c => c?.GetPlayerPawn()?.IsValid()), warden = all.find(c => c.GetPlayerPawn().GetTeamNumber() === 3)?.GetPlayerName() ?? "";
    for (const c of all) safely(() => { const p = c.GetPlayerPawn(); if (p.IsAlive() && p.GetAbsOrigin().z < MAP.low) p.Teleport({ position: { x: MAP.back[0], y: MAP.back[1], z: MAP.back[2] }, velocity: { x: 0, y: 0, z: 0 } }); if (!c.IsBot()) screen(c.GetPlayerSlot(), c, p, now, warden); });
}
function fresh() { for (const s of [...open]) map(s, false); hud()?.Reset(); sent.clear(); hold.clear(); }
Instance.OnCustomHudClicked(({ player, layout, buttonId }) => safely(() => {
    const s = player.GetPlayerSlot(); if (layout !== hud() || !open.has(s)) return; if (buttonId.startsWith("go_")) for (const id of MAP.places) css(s, "go_" + id, "On", "go_" + id === buttonId); if (buttonId === "close") map(s, false);
}));
Instance.OnPlayerDisconnect(({ playerSlot }) => { open.delete(playerSlot); hold.delete(playerSlot); for (const k of [...sent.keys()]) if (k.startsWith(String(playerSlot))) sent.delete(k); });
Instance.OnScriptReload({ before: () => { for (const s of [...open]) map(s, false); }, after: () => { settings(); safely(fresh); } });
Instance.SetThink(tick); Instance.SetNextThink(Instance.GetGameTime());
Instance.OnActivate(settings); Instance.OnRoundStart(() => { settings(); safely(fresh); });

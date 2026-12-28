// The SNES in a room: TV, two controllers, and a shop screen next to it that changes the cartridge. Made by build_snes_console.py: it puts the parts, the own cartridge and your ROMs into this file.
// The emulator is based on SnesJs (c) 2019 angelo_wf, MIT license, see emulator/LICENSE-SnesJs.txt. No sound: a map script can only start sound files, it can not make sound.
import { Instance, Console, Entities, CSInputs, CSMoveType, CustomCameraMode } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
/*INCLUDE emulator/cart.js*/
/*INCLUDE emulator/cpu.js*/
/*INCLUDE emulator/fast.js*/
/*INCLUDE emulator/spc.js*/
/*INCLUDE emulator/apu.js*/
/*INCLUDE emulator/ppu.js*/
/*INCLUDE emulator/snes.js*/
/*INCLUDE console/picture.js*/
let now = 0;
/*INCLUDE console/tv.js*/
/*INCLUDE console/saves.js*/
/*INCLUDE console/pace.js*/
const SETTINGS = { mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_t_default_secondary: "", mp_ct_default_secondary: "", mp_t_default_melee: "", mp_ct_default_melee: "", mp_autokick: false };
// the 12 buttons of a controller on the keys that a script can read. Bits as the SNES has them
const KEYS = [[CSInputs.JUMP, 0x8000], [CSInputs.ATTACK, 0x4000], [CSInputs.SHOW_SCORES, 0x2000], [CSInputs.LOOK_AT_WEAPON, 0x1000], [CSInputs.FORWARD, 0x0800], [CSInputs.BACK, 0x0400], [CSInputs.LEFT, 0x0200], [CSInputs.RIGHT, 0x0100], [CSInputs.ATTACK2, 0x0080], [CSInputs.RELOAD, 0x0040], [CSInputs.WALK, 0x0020], [CSInputs.DUCK, 0x0010]];
const SPEEDS = [10, 15, 20, 30];           // pictures per second to choose from. How much time the emulator may take: console/pace.js
const V = ([x, y, z]) => ({ x, y, z }), reported = new Set();
function safely(what, action) { try { return action(); } catch(error) { if(!reported.has(what)) Console.Log(`snes: ${what} problem: ${error}\n${error?.stack ?? ""}`); reported.add(what); } }
const tell = (name, input, value) => { for(const e of Entities.FindByName(name)) if(e?.IsValid()) e.FireInput(value === undefined ? { input } : { input, value }); };
const texts = new Map(), write = (name, text) => { if(texts.get(name) !== text) { texts.set(name, text); tell(name, "SetMessage", text); } };
const click = () => tell("snd_click", "StartSound");

// ------------------------------------------------------------ the console
const box = { snes: undefined, rom: undefined, error: "", key: "", debt: 0, nextPicture: 0, rate: 2, played: false, frames: 0, work: 0, from: 0, speed: 100, ms: 0 };
const roms = MAP.roms.map(r => { const bytes = fromBase64(r.data), head = readHeader(withoutCopier(bytes)); r.data = ""; return { name: r.name, bytes, head, note: head.chip ? (head.chip === "no SNES program" ? "NOT A SNES ROM" : `NEEDS THE ${head.chip.toUpperCase()} CHIP`) : `${Math.round(bytes.length / 1024)} KB${head.battery ? "  SAVES" : ""}${head.pal ? "  PAL" : ""}` }; });

function insert(rom) {
  keep(); eject(); if(rom.head.chip) { box.error = rom.note; return; }
  const s = safely("insert " + rom.name, () => new Snes(rom.bytes)); if(!s) { box.error = "THIS CARTRIDGE DOES NOT START"; return; }
  box.rom = rom; box.key = keyOf(rom); if(rom.head.battery) load(box.key, s.sram); box.snes = s; box.nextPicture = 0; box.from = now; box.frames = box.work = 0; box.speed = 100; tv.picture.forget();
}
function eject() { box.snes = box.rom = undefined; box.error = ""; box.played = false; box.debt = 0; idleScreen(); }
/** the saved game goes to the disk: when somebody stops, when the cartridge changes, and once a minute */
function keep() { if(box.snes && box.rom.head.battery) safely("save", () => save(box.key, box.snes.sram)); }

function runConsole(dt) {
  const s = box.snes; if(!s) return; if(box.played && !seats.some(q => q.pawn)) { if(!tv.picture.shown) tv.picture.encode(s.ppu); box.from = now; box.frames = box.work = 0; return; }         // nobody holds a controller any more: the game waits
  box.debt = Math.min(box.debt + dt * s.fps, 4); const start = Date.now(); let done = 0; pace.busy = true;
  while(box.debt >= 1) {
    if(pace.credit <= 0) { box.debt = 0; break; }                 // too slow for this PC: the game runs slower, the server does not
    const last = box.debt < 2, draw = last && now >= box.nextPicture && (tv.done || now >= box.nextPicture + .4), began = Date.now(); box.debt--; done++;          // first the whole picture, then the next one
    try { s.runFrame(draw); } catch(error) { Console.Log(`snes: ${box.rom.name} crashed: ${error}\n${error?.stack ?? ""}`); eject(); box.error = "THE GAME CRASHED"; return; }
    if(draw) { tv.picture.encode(s.ppu); box.nextPicture = Math.max(now, box.nextPicture + 1 / SPEEDS[box.rate]); }
    pace.credit -= Date.now() - began;
  }
  box.frames += done; box.work += Date.now() - start;
  if(now - box.from >= 2) { if(box.frames) { box.speed = Math.round(box.frames / (now - box.from) / s.fps * 100); box.ms = box.work / box.frames; } box.frames = box.work = 0; box.from = now; }
}

// ------------------------------------------------------------ who plays
const seats = MAP.seats.map((s, i) => ({ ...s, i, pawn: undefined, slot: -1, name: "" }));
/** near enough, and looks at it: how far the middle of the view passes by */
function aimOff(pawn, at, reach) { const a = pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, e = pawn.GetEyePosition(), d = [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)], v = [at[0] - e.x, at[1] - e.y, at[2] - e.z], l = v.reduce((s, q, i) => s + q * d[i], 0); return l > 0 && l < reach ? Math.hypot(...v.map((q, i) => q - d[i] * l)) : Infinity; }
const gameHud = (pawn, on) => safely("hud", () => pawn.FireInput({ input: "SetHUDVisibility", value: on }));          // radar, health and score lie over the TV
function sit(seat, pawn, slot, name) {
  seat.pawn = pawn; seat.slot = slot; seat.name = name; seat.since = now; pawn.Teleport({ velocity: V([0, 0, 0]) }); pawn.SetMoveType(CSMoveType.NONE); const c = pawn.GetCustomCamera(); c.Teleport({ position: V(MAP.camera), angles: { pitch: 0, yaw: 90, roll: 0 } }); c.SetMode(CustomCameraMode.CONTROLLED); gameHud(pawn, false);
  if(box.snes) box.played = true; else if(!box.error && roms.length === 1) { insert(roms[0]); box.played = true; } click();
}
/** the only way out, for every reason: E, death, disconnect, new round, new script */
function leave(seat) {
  const pawn = seat.pawn; if(!pawn) return; seat.pawn = undefined; seat.slot = -1; seat.name = ""; if(box.snes) box.snes.pads[seat.i] = 0; keep();
  safely("leave", () => free(pawn));
}
/** asks the game, not our own list: a script that was saved while somebody played knows nobody */
function free(pawn) { if(!pawn.IsValid()) return; const c = pawn.GetCustomCamera(); if(c.GetMode() === CustomCameraMode.CONTROLLED) { c.SetMode(CustomCameraMode.DISABLED); gameHud(pawn, true); } if(pawn.IsAlive() && pawn.GetMoveType() === CSMoveType.NONE) pawn.SetMoveType(CSMoveType.WALK); }
function runPlayers() {
  const men = []; for(const c of Instance.GetAllPlayerControllers()) { const pawn = c?.GetPlayerPawn(); if(c?.IsConnected() && pawn?.IsValid() && pawn.IsAlive()) men.push([c, pawn]); }
  for(const seat of seats) if(seat.pawn) {
    const pawn = seat.pawn; if(!men.some(m => m[1] === pawn && m[0].GetPlayerSlot() === seat.slot) || pawn.IsNoclipping()) { leave(seat); continue; }
    pawn.GetCustomCamera().Move({ position: V(MAP.camera), angles: { pitch: 0, yaw: 90, roll: 0 } });
    if(pawn.WasInputJustPressed(CSInputs.USE) && now > seat.since) { seat.left = now; leave(seat); continue; }
    let pad = 0; for(const [key, bit] of KEYS) if(pawn.IsInputPressed(key) || pawn.WasInputJustPressed(key)) pad |= bit;
    if((pad & 0x0c00) === 0x0c00) pad &= ~0x0c00; if((pad & 0x0300) === 0x0300) pad &= ~0x0300;           // up and down together can not happen on the real controller, some games break
    if(box.snes) { box.snes.pads[seat.i] = pad; box.played = true; }
  }
  for(const [c, pawn] of men) {
    if(!seats.some(s => s.pawn === pawn)) free(pawn);
    if(c.IsBot() || !pawn.WasInputJustPressed(CSInputs.USE) || seats.some(s => s.pawn === pawn || s.left === now && s.last === pawn)) continue;
    const seat = seats.filter(s => !s.pawn).map(s => [aimOff(pawn, s.at, 120), s]).sort((a, b) => a[0] - b[0])[0]; if(seat && seat[0] < 16) { sit(seat[1], pawn, c.GetPlayerSlot(), c.GetPlayerName()); seat[1].last = pawn; continue; }
    const button = MAP.buttons.map(b => [aimOff(pawn, b.at, 120), b.id]).sort((a, b) => a[0] - b[0])[0]; if(button && button[0] < 9) { click(); safely("button " + button[1], BUTTONS[button[1]]); }
  }
}

// ------------------------------------------------------------ the shop screen: choose a cartridge
const shop = { at: 0 }, ROWS = MAP.rows, cut = (t, n) => t.length > n ? t.slice(0, n - 1) + "." : t;
const BUTTONS = {
  up() { if(roms.length) shop.at = (shop.at + roms.length - 1) % roms.length; }, down() { if(roms.length) shop.at = (shop.at + 1) % roms.length; },
  insert() { if(roms.length) insert(roms[shop.at]); }, eject() { keep(); eject(); },
  reset() { if(box.snes) { box.snes.reset(); tv.picture.forget(); box.nextPicture = 0; } }, rate() { box.rate = (box.rate + 1) % SPEEDS.length; box.nextPicture = 0; }
};
function runShop() {
  const first = Math.max(0, Math.min(shop.at - (ROWS >> 1), roms.length - ROWS)); for(let i = 0; i < ROWS; i++) { const r = roms[first + i]; write("shop_" + i, !r ? " " : `${first + i === shop.at ? ">" : "  "} ${cut(r.name, 30)}${r === box.rom ? "  (ON)" : ""}`); write("mark_" + i, !r || first + i !== shop.at ? " " : r.note); }
  const playing = seats.some(s => s.pawn); write("shop_state", test.text || drawing.text || box.error || (box.rom ? `${cut(box.rom.name, 26)}: ${box.played && !playing ? "PAUSED, NOBODY PLAYS" : `SPEED ${box.speed}%, GAME ${pace.fps()} FPS`}` : "NO CARTRIDGE")); write("shop_rate", `${SPEEDS[box.rate]} PICTURES PER SECOND${box.rom && box.ms ? `, ${box.ms.toFixed(1)} MS EACH` : ""}`);
  write("tv_note", box.rom ? " " : roms.length === 1 ? "PRESS E AT A CONTROLLER" : "CHOOSE A CARTRIDGE AT THE SCREEN ON THE RIGHT");
  for(const s of seats) write("seat_" + s.i, s.pawn ? cut(s.name, 16) : `E: PLAYER ${s.i + 1}`);
}

// ------------------------------------------------------------ events
let minute = 0, shopAt = 0;
function tick() {
  Instance.SetNextThink(Instance.GetGameTime()); const time = Instance.GetGameTime(), dt = Math.max(0, Math.min(.1, time - now)); now = time;
  safely("players", runPlayers); if(test.on) safely("test", runTest); else if(drawing.on) safely("draw", runDraw); else { safely("pace", runPace); safely("console", () => runConsole(dt)); safely("tv", sendPieces); } if(now >= shopAt) { shopAt = now + .1; safely("shop", runShop); } if(now >= minute) { minute = now + 60; if(seats.some(s => s.pawn)) keep(); }
}
function fresh(restarted) { now = Instance.GetGameTime(); minute = shopAt = box.nextPicture = 0; box.from = now; for(const s of seats) leave(s); texts.clear(); for(const [k, v] of Object.entries(SETTINGS)) safely("setting " + k, () => Console.SetConvar(k, v)); findPieces(restarted === true); if(!box.snes) idleScreen(); }
const wake = () => Instance.SetNextThink(Instance.GetGameTime());
Instance.SetThink(tick); wake(); Instance.OnActivate(() => { wake(); safely("start", () => fresh()); }); Instance.OnRoundStart(() => { wake(); safely("round", () => fresh()); });
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => { if(!player.IsValid()) return; for(const s of seats) if(s.pawn === player) leave(s); free(player); player.DestroyWeapons(); })); });       // mouse buttons are controller buttons: no weapon in the hands
Instance.OnPlayerChat(({ text }) => { if(/^!test\b/i.test(text ?? "")) { wake(); safely("test", startTest); } else if(/^!draw\b/i.test(text ?? "")) { wake(); safely("draw", startDraw); } else { const m = /^!detail\s+(\d+)/i.exec(text ?? ""); if(m && !test.on && !drawing.on) safely("detail", () => setDetail(+m[1])); } });
Instance.OnPlayerDisconnect(({ playerSlot }) => { for(const s of seats) if(s.slot === playerSlot) leave(s); });
Instance.OnScriptReload({ before: () => { for(const s of seats) leave(s); keep(); }, after: () => safely("reload", () => fresh(true)) });

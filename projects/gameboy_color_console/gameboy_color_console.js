// The Game Boy Color in a room: a big one on the wall, a controller, and a shop screen next to it that changes the cartridge. Made by build_gameboy_color_console.py: it puts the parts, the own cartridge and your ROMs into this file.
// No sound: a map script can only start sound files, it can not make sound.
import { Instance, Console, Entities, CSInputs, CSMoveType, CustomCameraMode } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
/*INCLUDE emulator/gameboy.js*/
/*INCLUDE console/picture.js*/
let now = 0;
/*INCLUDE console/saves.js*/
/*INCLUDE console/screen.js*/
/*INCLUDE console/pace.js*/
const SETTINGS = { mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_t_default_secondary: "", mp_ct_default_secondary: "", mp_t_default_melee: "", mp_ct_default_melee: "", mp_autokick: false };
// the 8 buttons of the Game Boy on the keys that a script can read. Bits: right, left, up, down, A, B, select, start
const KEYS = [[CSInputs.RIGHT, 1], [CSInputs.LEFT, 2], [CSInputs.FORWARD, 4], [CSInputs.BACK, 8], [CSInputs.JUMP, 16], [CSInputs.ATTACK2, 16], [CSInputs.ATTACK, 32], [CSInputs.SHOW_SCORES, 64], [CSInputs.LOOK_AT_WEAPON, 128]];
const SPEEDS = [10, 15, 20, 30, 45, 60];           // pictures per second to choose from. The game itself always runs at full speed. 45 = 60, but 30 while more than MOVING cells change. How much time the emulator may take: console/pace.js
const V = ([x, y, z]) => ({ x, y, z }), reported = new Set();
function safely(what, action) { try { return action(); } catch(error) { if(!reported.has(what)) Console.Log(`gameboy color: ${what} problem: ${error}\n${error?.stack ?? ""}`); reported.add(what); } }
const tell = (name, input, value) => { for(const e of Entities.FindByName(name)) if(e?.IsValid()) e.FireInput(value === undefined ? { input } : { input, value }); };
const texts = new Map(), write = (name, text) => { if(texts.get(name) !== text) { texts.set(name, text); tell(name, "SetMessage", text); } };
const click = () => tell("snd_click", "StartSound");

// ------------------------------------------------------------ the console
const box = { gb: undefined, rom: undefined, error: "", key: "", debt: 0, nextPicture: 0, rate: SPEEDS.length - 1, played: false, frames: 0, work: 0, pictures: 0, from: 0, speed: 100, ms: 0, shown: 0 };
const roms = MAP.roms.map(r => { const bytes = fromBase64(r.data), head = readHeader(bytes); r.data = ""; return { name: r.name, bytes, head, note: head.missing || `${Math.round(bytes.length / 1024)} KB${head.color ? "  COLOR" : ""}${head.battery ? "  SAVES" : ""}` }; });

const ONE = roms.length === 1 || roms.length > 0 && !!MAP.publish;          // whoever sits down gets the first cartridge at once: nothing to choose, or the Workshop version, where nobody knows the map
function insert(rom) {
  keep(); eject(); if(rom.head.missing) { box.error = rom.note; return; }
  const g = safely("insert " + rom.name, () => new GameBoy(rom.bytes, () => Date.now() / 1000)); if(!g) { box.error = "THIS CARTRIDGE DOES NOT START"; return; }
  g.paintOld(screen.old); box.rom = rom; box.key = keyOf(rom); if(rom.head.battery) { load(box.key, g.sram); safely("clock", () => g.setClock(allSaves().clocks?.[box.key])); } box.gb = g; box.nextPicture = 0; box.from = now; box.frames = box.work = box.pictures = 0; box.speed = 100;
}
function eject() { box.gb = box.rom = undefined; box.error = ""; box.played = false; box.debt = 0; showPicture(idle); }
/** the saved game goes to the disk: when somebody stops, when the cartridge changes, and once a minute */
function keep() { if(!box.gb || !box.rom.head.battery) return; safely("save", () => { const clock = box.gb.getClock(); if(!save(box.key, box.gb.sram) && !(clock && clocks.get(box.key) !== clock.join())) return; if(clock) { const all = allSaves(); (all.clocks ??= {})[box.key] = clock; clocks.set(box.key, clock.join()); Instance.SetSaveData(JSON.stringify(all)); } }); }
const clocks = new Map();

const speed = () => SPEEDS[box.rate] !== 45 ? SPEEDS[box.rate] : (screen.lite ? screen.grey : screen.picture).moving > MOVING ? 30 : 60;
/** the .008: half a tick early is fine. A tick is a little shorter than 1/60 s, waiting for the next one would show only 30 pictures instead of 60 */
function runConsole(dt) {
  const g = box.gb; if(!g) return; if(box.played && !seats.some(q => q.pawn)) { box.from = now; box.frames = box.work = box.pictures = 0; return; }         // nobody holds the controller any more: the game waits
  box.debt = Math.min(box.debt + dt * g.fps, 4); const start = Date.now(); let done = 0; pace.busy = true;
  while(box.debt >= 1) {
    if(pace.credit <= 0) { box.debt = 0; break; }                 // too slow for this PC: the game runs slower, the server does not
    const draw = box.debt < 2 && now >= box.nextPicture - .008 && (screen.done || now >= box.nextPicture + .4), began = Date.now(); box.debt--; done++;          // first the whole picture, then the next one
    try { g.runFrame(draw); } catch(error) { Console.Log(`gameboy color: ${box.rom.name} crashed: ${error}\n${error?.stack ?? ""}`); eject(); box.error = "THE GAME CRASHED"; return; }
    if(g.ready) { g.ready = false; showPicture(g); box.pictures++; box.nextPicture = Math.max(now - .008, box.nextPicture + 1 / speed()); }
    const took = Date.now() - began; pace.credit -= took; pace.send -= took;
  }
  box.frames += done; box.work += Date.now() - start;
  if(now - box.from >= 2) { if(box.frames) { box.speed = Math.round(box.frames / (now - box.from) / g.fps * 100); box.ms = box.work / box.frames; box.shown = Math.round(box.pictures / (now - box.from)); } box.frames = box.work = box.pictures = 0; box.from = now; }
}

// ------------------------------------------------------------ who plays
const seats = MAP.seats.map((s, i) => ({ ...s, i, pawn: undefined, slot: -1, name: "" }));
/** near enough, and looks at it: how far the middle of the view passes by */
function aimOff(pawn, at, reach) { const a = pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, e = pawn.GetEyePosition(), d = [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)], v = [at[0] - e.x, at[1] - e.y, at[2] - e.z], l = v.reduce((s, q, i) => s + q * d[i], 0); return l > 0 && l < reach ? Math.hypot(...v.map((q, i) => q - d[i] * l)) : Infinity; }
const VIEW = { position: V(MAP.camera), angles: { pitch: 0, yaw: 90, roll: 0 } };
const gameHud = (pawn, on) => safely("hud", () => pawn.FireInput({ input: "SetHUDVisibility", value: on }));          // radar, health and score lie over the screen
function sit(seat, pawn, slot, name) {
  seat.pawn = pawn; seat.slot = slot; seat.name = name; seat.since = now; pawn.Teleport({ velocity: V([0, 0, 0]) }); pawn.SetMoveType(CSMoveType.NONE); const c = pawn.GetCustomCamera(); c.Teleport(VIEW); c.SetMode(CustomCameraMode.CONTROLLED); gameHud(pawn, false);
  showPicture(box.gb ?? idle); if(box.gb) box.played = true; else if(!box.error && ONE) { insert(roms[0]); box.played = true; } click();
}
/** the only way out, for every reason: E, death, disconnect, new round, new script */
function leave(seat) {
  const pawn = seat.pawn; if(!pawn) return; seat.pawn = undefined; seat.slot = -1; seat.name = ""; if(box.gb) box.gb.press(0); keep();
  safely("leave", () => free(pawn));
}
/** asks the game, not our own list: a script that was saved while somebody played knows nobody */
function free(pawn) { if(!pawn.IsValid()) return; const c = pawn.GetCustomCamera(); if(c.GetMode() === CustomCameraMode.CONTROLLED) { c.SetMode(CustomCameraMode.DISABLED); gameHud(pawn, true); } if(pawn.IsAlive() && pawn.GetMoveType() === CSMoveType.NONE) pawn.SetMoveType(CSMoveType.WALK); }
function runPlayers() {
  const men = []; for(const c of Instance.GetAllPlayerControllers()) { const pawn = c?.GetPlayerPawn(); if(c?.IsConnected() && pawn?.IsValid() && pawn.IsAlive()) men.push([c, pawn]); }
  for(const seat of seats) if(seat.pawn) {
    const pawn = seat.pawn; if(!men.some(m => m[1] === pawn && m[0].GetPlayerSlot() === seat.slot) || pawn.IsNoclipping()) { leave(seat); continue; }
    pawn.GetCustomCamera().Move(VIEW);
    if(pawn.WasInputJustPressed(CSInputs.USE) && now > seat.since) { seat.left = now; leave(seat); continue; }
    let pad = 0; for(const [key, bit] of KEYS) if(pawn.IsInputPressed(key) || pawn.WasInputJustPressed(key)) pad |= bit;
    if((pad & 12) === 12) pad &= ~12; if((pad & 3) === 3) pad &= ~3;           // up and down together can not happen on the real controller, some games break
    if(box.gb) { box.gb.press(pad); box.played = true; }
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
  reset() { if(box.gb) { keep(); box.gb.reset(); box.nextPicture = 0; } }, rate() { box.rate = (box.rate + 1) % SPEEDS.length; box.nextPicture = 0; },
  color() { screen.old = (screen.old + 1) % OLD_COLORS.length; if(box.gb && !box.rom.head.color) { box.gb.paintOld(screen.old); showPicture(box.gb); } }
};
function runShop() {
  const first = Math.max(0, Math.min(shop.at - (ROWS >> 1), roms.length - ROWS)); for(let i = 0; i < ROWS; i++) { const r = roms[first + i]; write("shop_" + i, !r ? " " : `${first + i === shop.at ? ">" : "  "} ${cut(r.name, 30)}${r === box.rom ? "  (ON)" : ""}`); write("mark_" + i, !r || first + i !== shop.at ? " " : r.note); }
  const playing = seats.some(s => s.pawn); write("shop_state", test.text || box.error || (box.rom ? `${cut(box.rom.name, 26)}: ${box.played && !playing ? "PAUSED, NOBODY PLAYS" : `SPEED ${box.speed}%, GAME ${pace.fps()} FPS`}` : "NO CARTRIDGE")); write("shop_rate", `${SPEEDS[box.rate] === 45 ? "60, SCROLLING 30" : SPEEDS[box.rate]} PICTURES PER SECOND${box.rom && box.ms ? `, SHOWN ${box.shown}, ${box.ms.toFixed(1)} MS EACH` : ""}`);
  write("shop_screen", box.rom?.head.color ? "THIS GAME HAS ITS OWN COLORS" : `OLD GAMES IN: ${OLD_COLORS[screen.old]}`); write("tv_note", box.rom ? " " : ONE ? "PRESS E AT THE CONTROLLER" : "CHOOSE A CARTRIDGE AT THE SCREEN ON THE RIGHT");
  for(const s of seats) write("seat_" + s.i, s.pawn ? cut(s.name, 16) : "E: PLAY");
}

// ------------------------------------------------------------ events
let minute = 0, shopAt = 0;
function tick() {
  Instance.SetNextThink(Instance.GetGameTime()); const time = Instance.GetGameTime(), dt = Math.max(0, Math.min(.1, time - now)); now = time;
  safely("players", runPlayers); if(test.on) safely("test", runTest); else { safely("pace", runPace); safely("console", () => runConsole(dt)); safely("screen", sendPieces); } if(now >= shopAt) { shopAt = now + .1; safely("shop", runShop); } if(now >= minute) { minute = now + 60; if(seats.some(s => s.pawn)) keep(); }
}
function fresh() { now = Instance.GetGameTime(); minute = shopAt = box.nextPicture = 0; box.from = now; for(const s of seats) leave(s); texts.clear(); for(const [k, v] of Object.entries(SETTINGS)) safely("setting " + k, () => Console.SetConvar(k, v)); findPieces(); if(!box.gb) showPicture(idle); }
const wake = () => Instance.SetNextThink(Instance.GetGameTime());
Instance.SetThink(tick); wake(); Instance.OnActivate(() => { wake(); safely("start", () => fresh()); }); Instance.OnRoundStart(() => { wake(); safely("round", () => fresh()); });
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => { if(!player.IsValid()) return; for(const s of seats) if(s.pawn === player) leave(s); free(player); player.DestroyWeapons(); })); });       // mouse buttons are controller buttons: no weapon in the hands
Instance.OnPlayerChat(({ text }) => { if(!MAP.publish && /^!test\b/i.test(text ?? "")) { wake(); safely("test", startTest); } });
Instance.OnPlayerDisconnect(({ playerSlot }) => { for(const s of seats) if(s.slot === playerSlot) leave(s); });
Instance.OnScriptReload({ before: () => { for(const s of seats) leave(s); keep(); }, after: () => safely("reload", () => fresh()) });

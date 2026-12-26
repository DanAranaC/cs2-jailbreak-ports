// node projects/sky_islands/games/colors/colors.sim.mjs   The Colors script with a fake engine: floor with holes, gravity, players that follow or ignore orders. SEED=5 repeats a run.
// It knows rules, places and times. Not looks, sounds or feel.
import fs from "node:fs"; import { spawn } from "node:child_process"; import { fileURLToPath } from "node:url";
const PART = process.argv[2], PARTS = ["desk", ...[0, 1].flatMap(m => [0, 1, 2, 3].map(l => `rules${m}${l}`)), "winner", "drops", "rounds", "many"];
if (!PART) {        // all parts side by side, 5 at a time
    const todo = [...PARTS]; let good = 0, bad = 0; const worker = async () => { for (let p; p = todo.shift();) await new Promise(done => { const c = spawn(process.execPath, [fileURLToPath(import.meta.url), p]); let out = ""; c.stdout.on("data", d => out += d); c.stderr.on("data", d => out += d); c.on("close", code => { good += (out.match(/^ok/gm) ?? []).length; if (code) bad++; console.log(`== ${p}${code ? "  FAILED" : ""}\n${out.trimEnd()}`); done(); }); }); };
    await Promise.all(Array.from({ length: 5 }, worker)); console.log(`\n${good} checks ok, ${bad} parts with problems`); process.exit(bad ? 1 : 0);
}
const DIR = (process.env.GAMES_OUT ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games") + "/";
const full = fs.readFileSync(DIR + "maps/scripts/colors.js", "utf8"), src = full.replace(/^import .*$/m, ""), MAP = JSON.parse(src.match(/const MAP = (\{.*\});/)[1]);
const inMap = new Set(fs.readFileSync(DIR + "maps/colors.vmap", "latin1").split(/[^\x20-\x7e]+/)), xml = fs.readFileSync(DIR + "panorama/layout/custom_game/colors.xml", "utf8"), cssText = fs.readFileSync(DIR + "panorama/styles/custom_game/colors.css", "utf8");
let seed = Number(process.env.SEED ?? Date.now() % 1e6); console.log("SEED", seed); Math.random = () => { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; };
let bad = 0; const ok = (name, c) => { console.log(c ? "ok  " : "FAIL", name); if (!c) { bad++; process.exitCode = 1; } }, dt = 1 / 64, H = MAP.n * MAP.size / 2;
const PEEK = "\nreturn { game, options, floor, people, colorOf, cellsUnder, giveOrder, middle, place: () => place, PLACES, BLOCK_TOP };";
function world(count, teams = () => 2, extra = "") {
    const w = { now: 5, cb: {}, inputs: 0, colors: 0, errors: [], hudCalls: 0, players: [], ents: new Map(), convars: {}, heard: {} };
    const ent = name => { if (!inMap.has(name)) return undefined; let e = w.ents.get(name); if (e) return e; e = { name, on: !/^(block_|field)/.test(name), at: [0, 0, 0], color: "", IsValid: () => true, Teleport: o => { if (o.position) { e.at = [o.position.x, o.position.y, o.position.z]; if (e.at.some(x => !Number.isFinite(x))) throw Error("bad place " + name); } }, SetColor: c => { if (![c.r, c.g, c.b].every(x => Number.isInteger(x) && x >= 0 && x <= 255)) throw Error("bad color " + name); w.colors++; e.color = [c.r, c.g, c.b].join(); },
        FireInput: ({ input, value }) => { w.inputs++; if (input === "Enable") e.on = true; else if (input === "Disable") e.on = false; else if (input === "StartSound") w.heard[name] = (w.heard[name] ?? 0) + 1; else if (!["Start", "Stop", "SetMessage", "SetColor", "SetBrightnessScale"].includes(input)) throw Error(`${name} ${input}`); if (input === "SetMessage") e.message = value; } };
        if (name === "colors_hud") Object.assign(e, { SetDialogVariableStringForPlayer: (s, panel, k, v) => { w.hudCalls++; if (typeof v !== "string") throw Error("text " + panel); if (!xml.includes(`id="${panel}"`) || !xml.includes(`{s:${k}}`)) throw Error("no panel " + panel + " " + k); w.players[s].text[k] = v; }, SetHasClassForPlayer: (s, panel, c, on) => { w.hudCalls++; if (!xml.includes(`id="${panel}"`)) throw Error("no panel " + panel); if (!cssText.includes("." + c)) throw Error("no class " + c); w.players[s].css[panel + "." + c] = on; }, SetInputCaptureEnabled: (s, on) => w.players[s].cursor = on, Reset: () => { for (const p of w.players) { p.css = {}; p.text = {}; } } });
        w.ents.set(name, e); return e; };
    w.ent = ent; let think;
    const holds = (p, z) => { const under = []; for (const dx of [-16, 16]) for (const dy of [-16, 16]) { const x = p.p[0] + dx, y = p.p[1] + dy; if (Math.abs(x) >= H || Math.abs(y) >= H) under.push(true); else under.push(ent(`cell_${Math.floor((y + H) / 60) * 15 + Math.floor((x + H) / 60)}`).on); } return under.some(Boolean); };
    const ground = p => { for (let i = 0; i < 8; i++) { const b = ent("block_" + i); if (b.on && Math.abs(p.p[0] - b.at[0]) < 45 && Math.abs(p.p[1] - b.at[1]) < 45 && p.p[2] >= b.at[2] + 19) return b.at[2] + 20; } return p.p[2] >= -1 && holds(p) ? 0 : MAP.pit; };
    for (let slot = 0; slot < count; slot++) {
        const p = { slot, p: [slot * 37 % 400 - 200, slot * 53 % 400 - 200, 0], v: [0, 0, 0], yaw: 0, hp: 100, duck: false, team: teams(slot), keys: new Set(), text: {}, css: {}, cursor: false, cam: 0, bot: false };
        const cam = { SetMode: m => p.cam = m, GetMode: () => p.cam, SetFollowConfig() {} };
        p.pawn = { IsValid: () => true, IsAlive: () => p.hp > 0, GetTeamNumber: () => p.team, GetPlayerController: () => p.ctl, GetAbsOrigin: () => ({ x: p.p[0], y: p.p[1], z: p.p[2] }), GetAbsVelocity: () => ({ x: p.v[0], y: p.v[1], z: p.v[2] }), GetEyeAngles: () => ({ pitch: p.pitch ?? 0, yaw: p.yaw, roll: 0 }), GetEyePosition: () => ({ x: p.p[0], y: p.p[1], z: p.p[2] + 64 }), IsDucked: () => p.duck, GetGroundEntity: () => p.p[2] <= ground(p) + .01 ? {} : undefined, Glow() {}, Unglow() {}, GetCustomCamera: () => cam,
            WasInputJustPressed: k => p.keys.has(k), TakeDamage: d => { p.hp -= d.damage; if (p.hp <= 0) w.cb.OnPlayerKill?.({ player: p.pawn }); }, Reset: () => { p.hp = 100; w.cb.OnPlayerReset?.({ player: p.pawn }); }, Teleport: o => { if (o.position) p.p = [o.position.x, o.position.y, o.position.z]; if (o.velocity) p.v = [o.velocity.x, o.velocity.y, o.velocity.z]; if (o.angles) p.yaw = o.angles.yaw; } };
        p.ctl = { GetPlayerPawn: () => p.pawn, GetPlayerSlot: () => slot, GetPlayerName: () => "P" + slot, IsBot: () => p.bot, IsConnected: () => !p.gone }; w.players.push(p);
    }
    const Instance = new Proxy({ GetGameTime: () => w.now, SetNextThink() {}, SetThink: f => think = f, QueueAfterThinks: f => f(), GetAllPlayerControllers: () => w.players.map(p => p.ctl) }, { get: (t, k) => t[k] ?? (f => { w.cb[k] = f; }) });
    const Console = { Log: t => { if (/problem:/.test(t)) w.errors.push(t); }, SetConvar: (k, v) => w.convars[k] = v, ServerCommand() {} };
    Object.assign(w, new Function("Instance", "Console", "Entities", "CSInputs", "CSDamageTypes", "CSDamageFlags", "CustomCameraMode", src.replace("const DEBUG = true", `const DEBUG = ${w.debug ?? true}`) + extra + PEEK)(Instance, Console, { FindByName: n => { const e = ent(n); return e ? [e] : []; } }, { USE: "use", LOOK_AT_WEAPON: "f" }, {}, {}, { DISABLED: 0, FOLLOW_POSITION: 3 }));
    w.tick = (seconds, each) => { for (let n = Math.round(seconds / dt); n-- > 0;) { w.now += dt; each?.(); for (const p of w.players) { const g = ground(p); p.v[2] -= 800 * dt; p.p[2] += p.v[2] * dt; if (p.p[2] <= g) { p.p[2] = g; p.v[2] = 0; } } think(); for (const p of w.players) p.keys.clear(); } };
    w.click = (p, id) => { if (!xml.includes(`id="${id}"`)) throw Error("no button " + id); w.cb.OnCustomHudClicked({ player: p.ctl, layout: ent("colors_hud"), buttonId: id }); };
    w.chat = (p, text) => w.cb.OnPlayerChat({ player: p.ctl, text }); w.cb.OnActivate(); w.cb.OnRoundStart(); w.tick(4); return w;
}
// what a player does for the order, only from what he can see: the words on his screen and the colors of the floor
function follow(w, p) {
    const o = w.game.order; if (!o || o.judged) return; const said = o.parts.map(x => x.text), left = o.end - w.now; p.duck = false; p.v[0] = p.v[1] = 0; let cells;
    for (const t of said) {
        const c = MAP.colors.findIndex(q => q[0] === t), side = t.match(/^GO TO THE (\w+)$/), look = t.match(/^LOOK AT (\w+)$/);
        const lit = () => [...Array(225).keys()].filter(i => w.ent("cell_" + i).color === "248,248,248" || w.ent("cell_" + i).color === "255,255,255"), at = i => w.middle(i);
        if (c >= 0) { const [r, g, b] = MAP.colors[c].slice(1).map(x => Math.min(255, Math.round(x / 8) * 8)); cells = [...Array(225).keys()].filter(i => w.ent("cell_" + i).color === [r, g, b].join()); }
        else if (side) { const d = MAP.signs.indexOf(side[1]); cells = [...Array(225).keys()].filter(i => { const [x, y] = at(i); return [y > 150, x > 150, y < -150, x < -150][d]; }); }
        else if (t === "CORNERS") cells = [0, 14, 210, 224]; else if (["LINE", "CIRCLE"].includes(t)) cells = lit();
        else if (t === "CROSS") { const l = new Set(lit()); const rows = {}, cols = {}; for (const i of l) { (rows[Math.floor(i / 15)] ??= []).push(i); (cols[i % 15] ??= []).push(i); } cells = [...l].filter(i => rows[Math.floor(i / 15)].length === 15 && cols[i % 15].length === 15); }
        else if (t === "ON A BLOCK") { const b = [0, 1, 2, 3, 4, 5, 6, 7].map(i => w.ent("block_" + i)).filter(b => b.on); if (left < 1.5 && b.length) { p.p = [b[p.slot % b.length].at[0], b[p.slot % b.length].at[1], b[0].at[2] + 20]; } }
        else if (look) { const d = MAP.signs.indexOf(look[1]); p.yaw = [90, 0, 270, 180][d]; } else if (t === "JUMP") { if (left < 1.3 && left > 1.2) p.v[2] = 300; } else if (t === "CROUCH") p.duck = true; else if (t === "SLOW, DO NOT RUN") p.v[0] = 100; else if (t === "KEEP RUNNING") p.v[0] = 240; else throw Error("unknown order " + t);
    }
    if (cells && p.saw !== o && o.time - left > .5) { p.saw = o; p.cells = cells; }
    if (p.saw === o) cells = p.cells;
    if (cells && left < 1.5 && !p.went) { p.went = o; if (!cells.length) throw Error("no cell for " + said); const m = w.middle(cells[p.slot % cells.length]); p.p = [m[0], m[1], Math.max(0, p.p[2])]; } if (p.went !== o) p.went = undefined;
}
const press = (w, p, i = 0) => { const d = MAP.desks[i]; p.p = [d[0], d[1] + 60, d[2] - 42]; p.yaw = 270; p.pitch = Math.atan2(22, 60) * 180 / Math.PI; p.keys.add("use"); w.tick(dt); };

if (PART === "desk") {   // desk and menu
    const w = world(3, s => s ? 2 : 3), [g, a, b] = w.players; a.p = [100, 100, 0]; press(w, b); ok("a prisoner can not open the desk", !b.cursor && b.text.hinttext === "Only guards can use the desk"); press(w, g); ok("a guard opens the desk", g.cursor && g.css["menu.Off"] === false); ok("the desk shows the settings", g.text.level === "easy" && g.text.damage === "50");
    for (const id of ["level_more", "damage_more", "stop_less", "auto_more", "mode_more"]) w.click(g, id); ok("all buttons change something", g.text.level === "medium" && g.text.damage === "deadly" && g.text.stop === "never" && g.text.auto === "no" && g.text.mode === "floor drops");
    b.p = [0, 0, 0]; w.click(g, "start"); ok("start closes the menu", !g.cursor); w.tick(.2); ok("3 on every screen", a.text.bigtext === "3"); w.tick(4.2); ok("guards do not play", w.game.inside.size === 2 && !w.game.inside.has(0)); press(w, g, 1); w.click(g, "mode_more"); ok("mode stays while a game runs", w.options.mode === 1); w.click(g, "end"); w.tick(.1); ok("stop", !w.game.on && !w.game.order && w.ent("field").on === false && a.css["order.Off"] === true);
    a.keys.add("f"); w.tick(dt); ok("F opens the card", a.css["card.Off"] === false); a.keys.add("f"); w.tick(dt); ok("F closes it", a.css["card.Off"] === true); ok("no errors " + w.errors, !w.errors.length);
}
for (const mode of [0, 1]) for (const level of [0, 1, 2, 3]) if (PART === `rules${mode}${level}`) {      // who does what the screen says is never punished, on 150 orders of each level
    const w = world(4); w.options.level = level; w.options.mode = mode; w.options.auto = false; w.options.stop = 0; w.chat(w.players[0], "!start"); const kinds = new Set(); let least = 9, wrong = [];
    w.tick(40 * 6); const hp0 = w.players.map(p => p.hp);
    const v = world(4); Object.assign(v.options, { level, mode, auto: false, stop: 0 }); v.chat(v.players[0], "!start"); let guard = 0, seen;
    while (v.game.total < 150 && guard++ < 1200 * 64) { v.tick(dt, () => { for (const p of v.players) follow(v, p); }); const o = v.game.order; if (o && o !== seen) { seen = o; kinds.add(o.kind); least = Math.min(least, o.time); } for (const p of v.players) if ((p.hp < 100 || !v.game.inside.has(p.slot)) && v.game.on) { wrong.push(o?.parts.map(x => x.text).join("+") + " P" + p.slot + " " + p.text.why); p.hp = 100; } if (!v.game.on && !v.game.count) break; }
    ok(`${["classic", "drops"][mode]} level ${level}: ${v.game.total} orders, ${kinds.size} kinds, shortest ${least.toFixed(1)} s ${wrong.slice(0, 3)}`, v.game.total >= 150 && !wrong.length && kinds.size === (level === 3 || mode ? 7 : 12)); ok(`  who does nothing loses (${hp0})`, !w.game.on || w.game.inside.size < 4); ok("  no errors " + w.errors + v.errors, !w.errors.length && !v.errors.length);
}
if (PART === "winner") {   // elimination, winner, camera
    const w = world(5); w.chat(w.players[0], "!start"); let won; for (let i = 0; i < 64 * 200 && !won; i++) { w.tick(dt, () => follow(w, w.players[2])); if (w.game.party) won = w.now; } ok("the last one wins", !!won && w.players[2].text.bigtext === "P2" && !w.game.on); ok("he sees himself from outside", w.players[2].cam === 3 && w.players.every((p, i) => i === 2 || p.cam === 0)); w.tick(5); ok("camera back after the party", w.players[2].cam === 0 && !w.game.party); ok("level is back at the start value", w.options.level === 0);
    ok("order gone from all screens", w.players.every(p => p.css["order.Off"] !== false)); w.chat(w.players[0], "!start"); w.tick(5.5); ok("a second game starts", w.game.on && !!w.game.order); ok("no errors " + w.errors, !w.errors.length);
}
if (PART === "drops") {   // floor drops: hole, out, back
    const w = world(3); w.options.mode = 1; w.options.damage = 0; w.options.stop = 0; w.chat(w.players[0], "!order color"); w.chat(w.players[0], "!start"); while (!w.game.order) w.tick(dt); const o = w.game.order, good = w.middle([...o.safe][12]), wrongCell = w.middle([...Array(225).keys()].find(i => !o.safe.has(i) && i % 15 > 2 && i > 50)); const [a, b, c] = w.players; a.p = [...good, 0]; b.p = [...wrongCell, 0]; c.p = [...wrongCell, 0];
    w.tick(o.time + .8); ok("cells are gone, the right ones stay", [...Array(225).keys()].every(i => w.ent("cell_" + i).on === o.safe.has(i))); ok("the right one stands", a.p[2] === 0 && w.game.inside.has(0)); w.tick(.8); ok("who fell is out, next to the floor and alive", !w.game.inside.has(1) && Math.abs(b.p[1]) > H && b.p[2] === 0 && b.hp === 100); ok("the reason is on the screen", b.text.why.includes("fell")); w.tick(.6); ok("floor is closed again", [...Array(225).keys()].every(i => w.ent("cell_" + i).on));
    const guardFell = c; w.chat(a, "!stop"); w.chat(a, "!floor"); guardFell.p = [0, 0, 0]; w.tick(4); ok("nobody stays in the pit, also without a game", guardFell.p[2] === 0); ok("no errors " + w.errors, !w.errors.length);
}
if (PART === "rounds") {   // new round and script reload in the middle, player leaves, walls of light
    const w = world(4); w.options.mode = 1; w.options.stop = 0; w.chat(w.players[0], "!start"); w.tick(6); w.players[1].p = [470, 0, 0]; w.tick(dt * 2); ok("nobody runs off the floor", w.players[1].p[0] <= 434); w.players[3].gone = true; w.cb.OnPlayerDisconnect({ playerSlot: 3 }); w.tick(.1); ok("who leaves the server does not count", w.game.inside.size === 3);
    w.tick(3.6); w.cb.OnRoundStart(); w.tick(4); ok("new round: game off, floor closed, blocks away", !w.game.on && !w.game.count && [...Array(225).keys()].every(i => w.ent("cell_" + i).on) && [0, 1, 2, 3, 4, 5, 6, 7].every(i => !w.ent("block_" + i).on)); w.chat(w.players[0], "!win"); w.tick(1); w.cb.OnRoundStart(); w.tick(.1); ok("camera free after a new round", w.players[0].cam === 0); ok("no errors " + w.errors, !w.errors.length);
}
if (PART === "many") {   // 30 players: how much goes over the network
    const w = world(30); w.options.stop = 0; w.options.level = 3; w.options.auto = false; w.chat(w.players[0], "!start"); w.tick(6); w.colors = w.hudCalls = w.inputs = 0; w.tick(30, () => { for (const p of w.players) follow(w, p); }); console.log(`     30 players, extreme: per second ${Math.round(w.colors / 30)} cell colors, ${Math.round(w.hudCalls / 30)} HUD changes, ${Math.round(w.inputs / 30)} inputs`); ok("not too much", w.colors / 30 < 1200 && w.hudCalls / 30 < 600);
    w.game.on = false; w.tick(5); w.colors = 0; w.tick(10); console.log(`     waiting: ${Math.round(w.colors / 10)} cell colors per second`); const t = process.hrtime.bigint(); w.tick(10); console.log(`     one tick ${(Number(process.hrtime.bigint() - t) / 640 / 1e6).toFixed(2)} ms with the simulator`); ok("no errors " + w.errors, !w.errors.length);
}

// A small copy of the game for undertale.js: players, walls of the real map, doors, the lift, the rope, guns. Needs WORK/script_data.json and WORK/world.json
import fs from "node:fs";
const WORK = "C:/Joao/undertale_import/", HERE = new URL(".", import.meta.url), dt = 1 / 64;
export const DATA = JSON.parse(fs.readFileSync(WORK + "script_data.json", "utf8")), E = DATA.ents;
const src = fs.readFileSync(new URL("undertale.js", HERE), "utf8").replace(/^import .*$/m, "").replace("/*MAPDATA*/{}", "DATA_IN"), WORLD = JSON.parse(fs.readFileSync(WORK + "world.json", "utf8"));
const vmap = fs.readFileSync("C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_undertale/maps/jb_undertale.vmap", "latin1");
const IN_MAP = new Set(vmap.match(/(?<=\0)(?:e\d+(?:_[fb]\d+)?|(?:make|hang)_[a-z0-9_]+|fx_[a-z]+\d|draw_hud|draw_clue)(?=\0)/g));
export const byName = n => Object.entries(E).filter(([, e]) => e.n === n).map(([i, e]) => ({ id: Number(i), ...e }));
export const results = []; export const ok = (name, c) => { console.log(c ? "ok  " : "FAIL", name); if (!c) process.exitCode = 1; };
const V = (x, y, z) => ({ x, y, z }), arr = v => [v.x, v.y, v.z];
export function world(teams = [2]) {
    const w = { now: 100, said: [], logs: [], errors: [], heard: [], inputs: [], cb: {}, players: [], state: new Map(), guns: [], ents: new Map(), convars: {}, clips: false }; let think;
    const movers = {}, plat = { x: 160, y: 3384, z: 228, v: 0, dir: 1, i: 0 }, TRACK = [[160, 228, 0], [160, -342, 300], [160, -343, 75], [2367, -343, 75], [2368, -343, 250], [3457, -343, 75], [4352, -343, 0]], rope = { v: 0, a: 0 };
    for (const [i, e] of Object.entries(E)) if (["func_door", "func_movelinear"].includes(e.c) || Number(i) === DATA.stone) {
        const b = e.b[0], [p, y] = (e.k.movedir ?? "-90 0 0").split(" ").map(v => Number(v) * Math.PI / 180), v = [Math.cos(p) * Math.cos(y), Math.cos(p) * Math.sin(y), -Math.sin(p)], L = Number(i) === DATA.stone ? 1453 : e.c === "func_movelinear" ? 12 : Math.abs(v[0]) * (b[3] - b[0]) + Math.abs(v[1]) * (b[4] - b[1]) + Math.abs(v[2]) * (b[5] - b[2]) - Number(e.k.lip);
        const at = e.k.spawnpos === "1" ? 1 : 0; movers["e" + i] = { v, L, at, to: at, first: at, s: Number(e.k.speed) || 250, o: e.o }; // the brush is drawn at the CLOSED place, position 1 = open
    }
    const shift = i => { const m = movers["e" + i]; return m ? m.v.map(q => q * m.L * m.at) : undefined; }; w.movers = movers; w.plat = plat; w.rope = rope;
    function entity(name) {
        if (w.ents.has(name)) return w.ents.get(name); const m = movers[name], id = Number(name.match(/^e(\d+)/)?.[1]); let gone = false, pos, ang = { pitch: 0, yaw: 0, roll: 0 };
        const e = { IsValid: () => !gone, GetEntityName: () => name, Remove: () => { gone = true; }, GetAbsAngles: () => id === DATA.rope ? { pitch: rope.a, yaw: 0, roll: 0 } : ang,
            GetAbsOrigin: () => { if (id === DATA.platform) return V(plat.x, plat.y, plat.z); if (m) { const s = shift(id); return V(m.o[0] + s[0], m.o[1] + s[1], m.o[2] + s[2]); } return pos ?? V(...(E[id]?.o ?? [0, 0, 0])); },
            Teleport: o => { if (o.position) { for (const v of arr(o.position)) if (!Number.isFinite(v)) throw Error("bad position for " + name); pos = o.position; } if (o.angles) ang = o.angles; w.moved = (w.moved ?? 0) + 1; }, Move: o => e.Teleport(o),
            FireInput: o => { const i = o.input, v = o.value; w.inputs.push([w.now, name, i, v]);
                if (i === "Enable" || i === "Disable") w.state.set(name, i === "Enable"); if (i === "StartSound") w.heard.push([w.now, name, E[id]?.n ?? name, pos]); if (i === "Start") w.state.set(name, true); if (i === "Stop") w.state.set(name, false);
                if (m && i === "Open") m.to = 1; if (m && i === "Close") m.to = 0;
                if (id === DATA.rope) { if (i === "SetSpeed") rope.v = v * 600; if (i === "StopAtStartPos") rope.v = rope.a = 0; if (i === "Start") rope.v = 600; }
                if (id === DATA.platform) { if (i === "StartForward") { plat.dir = 1; plat.v ||= 300; } if (i === "StartBackward") { plat.dir = -1; plat.v ||= 300; } if (i === "Stop") plat.v = 0; if (i === "SetSpeedReal") plat.v = v; if (i === "TeleportToPathNode") { if (v !== "by_track1") throw Error("node " + v); Object.assign(plat, { x: 160, z: 228, i: 0 }); } }
            },
            ForceSpawn: (o, a) => { if (name.startsWith("make_ink")) { const d = thing("dot"); d.Teleport({ position: o, angles: a }); d.kind = Number(name.slice(8)); d.at = () => pos ?? d.GetAbsOrigin(); const give = d.FireInput; d.FireInput = q => { if (q.input === "Skin") d.skin = q.value; else give(q); }; d.SetModelScale = s => { d.scale = s; }; w.dots = (w.dots ?? []).filter(q => q.IsValid()); w.dots.push(d); return [d]; } const g = gun("weapon_" + name.slice(5), o); return [g]; } };
        if (name === "draw_hud") { const h = w.hud = { cls: {}, text: {}, mouse: {} }; e.SetHasClassForPlayer = (s, id, c, on) => { h.cls[`${s} ${id} ${c}`] = on; }; e.SetDialogVariableStringForPlayer = (s, id, v, x) => { if (typeof x !== "string") throw Error("text of " + id); h.text[`${s} ${id}`] = x; }; e.SetInputCaptureEnabled = (s, on) => { h.mouse[s] = on; }; e.Reset = () => { h.cls = {}; h.text = {}; }; }
        w.ents.set(name, e); return e;
    }
    function thing(name) { const keep = w.ents.get(name); w.ents.delete(name); const e = entity(name); w.ents.delete(name); if (keep) w.ents.set(name, keep); e.SetEntityName = n => { name = n; }; return e; }
    function gun(cls, o) { const g = thing("gun"), dmg = { weapon_deagle: 53, weapon_knife: 34, weapon_mag7: 30, weapon_sawedoff: 32, weapon_ssg08: 88, weapon_revolver: 86 }[cls] ?? 30; g.cls = cls; if (o) g.Teleport({ position: o }); g.GetOwner = () => g.owner; g.GetClassName = () => cls; g.GetData = () => ({ GetDamage: () => dmg, GetName: () => cls, GetType: () => (/mag7|sawed|nova|xm/.test(cls) ? 4 : 1) }); g.SetReserveAmmo = n => { g.reserve = n; }; w.guns.push(g); return g; }
    // walls: brushes of the map that are there at this moment
    const present = b => { if (!b[0]) return true; const e = E[b[0]]; if (!e) return true; if (movers["e" + b[0]] || b[0] === DATA.platform) return true; return w.state.get(e.f ? `e${b[0]}_f0` : "e" + b[0]) ?? !e.made; };
    function trace({ start, end }, clips = false) {
        const s = arr(start), t = arr(end); let best = 1, hit; const lo = s.map((v, i) => Math.min(v, t[i])), hi = s.map((v, i) => Math.max(v, t[i]));
        for (const b of WORLD) {
            if (b[1] & 2 || b[1] & 1 && !clips) continue; const sh = shift(b[0]) ?? (b[0] === DATA.platform ? [plat.x - 160, 0, plat.z - 228] : undefined), B = b[2]; let skip = false;
            for (let i = 0; i < 3; i++) if (hi[i] < B[i] + (sh?.[i] ?? 0) || lo[i] > B[i + 3] + (sh?.[i] ?? 0)) skip = true; if (skip || !present(b)) continue;
            let a = -1, z = 1; for (const [x, y, q, d] of b[3]) { const D = d + (sh ? x * sh[0] + y * sh[1] + q * sh[2] : 0), f = x * s[0] + y * s[1] + q * s[2] - D, g = x * t[0] + y * t[1] + q * t[2] - D; if (f > 0 && g > 0) { a = 2; break; } if (f <= 0 && g <= 0) continue; const k = f / (f - g); if (f > 0) a = Math.max(a, k); else z = Math.min(z, k); }
            if (a <= z && a >= 0 && a < best) { best = a; hit = b[0]; }
        }
        return { fraction: best, didHit: hit !== undefined, end: V(...s.map((v, i) => v + (t[i] - v) * best)), hitEntity: hit ? entity(E[hit]?.f ? `e${hit}_f0` : "e" + hit) : undefined, startedInSolid: false };
    }
    w.trace = trace;
    const Instance = new Proxy({ GetGameTime: () => w.now, SetNextThink() {}, SetThink: f => think = f, QueueAfterThinks: f => f(), GetAllPlayerControllers: () => w.players.map(p => p.ctl), TraceLine: c => trace(c) }, { get: (t, k) => t[k] ?? (k.startsWith("On") ? f => { w.cb[k] = f; } : (() => { throw Error("no function " + k); })) });
    const ConsoleX = { Log: t => { w.logs.push(t); if (/problem/.test(t)) w.errors.push(t); }, ServerCommand: c => w.said.push(c.slice(4)), SetConvar: (n, v) => { w.convars[n] = v; } }, Entities = { FindByName: n => (IN_MAP.has(n) ? [entity(n)] : []) };
    const D = { GENERIC: 0, FALL: 32 };
    teams.forEach((team, slot) => {
        const p = { p: team === 2 ? V(-2057 - 390 * (slot % 4), 563, 3) : V(-3824 + 64 * (slot % 3), 896, 3), v: V(0, 0, 0), a: { pitch: 0, yaw: 90, roll: 0 }, hp: 100, team, duck: false, ground: true, keys: new Set(), held: new Set(), items: [], armor: 0 };
        p.pawn = { IsValid: () => true, IsAlive: () => p.hp > 0, IsNoclipping: () => false, IsDucked: () => p.duck, GetTeamNumber: () => team, GetAbsOrigin: () => ({ ...p.p }), GetEyePosition: () => ({ ...p.p, z: p.p.z + (p.duck ? 46 : 64) }), GetEyeAngles: () => p.a, GetPlayerController: () => p.ctl, GetAbsVelocity: () => ({ ...p.v }), GetMoveType: () => 2, GetGroundEntity: () => (p.ground ? {} : undefined),
            GetHealth: () => p.hp, SetHealth: h => { p.hp = h; }, TakeDamage: o => { if (w.cb.OnModifyPlayerDamage?.({ player: p.pawn, damageTypes: o.damageTypes })?.abort) return 0; p.hits = (p.hits ?? 0) + 1; p.hp -= o.damage; if (p.hp <= 0) { p.diedAt = w.now; w.cb.OnPlayerKill({ player: p.pawn }); } return o.damage; },
            WasInputJustPressed: k => p.keys.has(k), IsInputPressed: k => p.held.has(k), SetColor: c => { p.color = c; }, SetArmor: n => { p.armor = n; }, SetHasHelmet() {}, DestroyWeapons: () => { p.items = []; }, GiveNamedItem: n => { const g = gun(n); g.owner = p.pawn; p.items.push(n); p.last = g; return g; }, FindWeapon: n => p.items.includes(n),
            Teleport: o => { if (o.position) { p.p = { ...o.position }; p.tp = (p.tp ?? 0) + 1; } if (o.velocity) p.v = { ...o.velocity }; if (o.angles) p.a = o.angles; } };
        p.ctl = { IsValid: () => true, GetPlayerPawn: () => p.pawn, GetPlayerSlot: () => slot, GetPlayerName: () => "P" + slot }; w.players.push(p);
    });
    const names = ["Instance", "Console", "Entities", "CSInputs", "CSDamageTypes", "CSDamageFlags", "CSMoveType", "CSGrenadeType", "CSWeaponType", "DATA_IN"];
    w.script = new Function(...names, src + "\n;return { tell, ENTS, BUTTONS, named, get events() { return events; }, strange, reported, people, canvas, quiz, answers, clue, WORDS, place, boxOf, touches, TRIGGERS };")(Instance, ConsoleX, Entities, { USE: "use", ATTACK: "attack", RELOAD: "reload", LOOK_AT_WEAPON: "look", JUMP: "jump", FORWARD: "forward", BACK: "back", LEFT: "left", RIGHT: "right" }, D, { IGNORE_ARMOR: 64 }, { WALK: 2 }, { HE: 0 }, { SHOTGUN: 4 }, DATA);
    w.tick = (seconds = dt, each) => { for (let n = Math.round(seconds / dt); n-- > 0;) {
        w.now += dt; each?.(); rope.a = (rope.a + rope.v * dt + 540) % 360 - 180; for (const m of Object.values(movers)) { const s = m.s * dt / Math.abs(m.L); m.at = m.to > m.at ? Math.min(m.to, m.at + s) : Math.max(m.to, m.at - s); }
        let step = plat.v * dt; while (step > 0) { const j = plat.i + plat.dir; if (j < 0 || j >= TRACK.length) { plat.v = 0; break; } const [x, z] = TRACK[j], d = Math.hypot(x - plat.x, z - plat.z); const bx = plat.x, bz = plat.z; if (d > step) { plat.x += (x - bx) / d * step; plat.z += (z - bz) / d * step; step = 0; } else { plat.x = x; plat.z = z; step -= d; plat.i = j; if (TRACK[j][2]) plat.v = TRACK[j][2]; } for (const p of w.players) if (p.ride) { p.p.x += plat.x - bx; p.p.z += plat.z - bz; } }
        think(); for (const p of w.players) p.keys.clear(); } };
    w.click = (p, id) => w.cb.OnCustomHudClicked({ player: p.ctl, layout: w.ents.get("draw_hud"), buttonId: id }); w.look = (p, x, y, z) => { const e = p.pawn.GetEyePosition(), dx = x - e.x, dy = y - e.y, dz = z - e.z; p.a = { yaw: Math.atan2(dy, dx) * 180 / Math.PI, pitch: -Math.atan2(dz, Math.hypot(dx, dy)) * 180 / Math.PI, roll: 0 }; };
    w.on = name => { const l = w.script.named(name); return l.length > 0 && l.every(e => e.exists && e.on); }; w.ent = name => w.script.named(name)[0];
    // walks up to a button and presses E: finds a free place in front of it, like a person would
    w.spot = b => { const q = w.script.boxOf(b), c = [0, 1, 2].map(i => (q[i] + q[i + 3]) / 2), size = [0, 1, 2].map(i => q[i + 3] - q[i]), thin = size.indexOf(Math.min(...size)), list = [];
        for (const far of [44, 32, 60, 24]) for (let a = 0; a < 16; a++) for (const up of [10, 30, -20, 45]) { const v = [far * Math.cos(a * Math.PI / 8), far * Math.sin(a * Math.PI / 8), up], L = Math.hypot(...v); list.push({ v, front: Math.abs(v[thin]) / L }); }
        for (const { v } of list.sort((a, b) => b.front - a.front)) { const eye = V(c[0] + v[0], c[1] + v[1], c[2] + v[2]), t = trace({ start: eye, end: V(...c) }); const miss = Math.hypot(t.end.x - c[0], t.end.y - c[1], t.end.z - c[2]); if ((t.hitEntity?.GetEntityName().startsWith("e" + b.id) || miss < 3.5) && !trace({ start: eye, end: V(eye.x, eye.y, eye.z - 30) }).didHit) return eye; } };
    w.press = (p, name) => { const b = typeof name === "string" ? w.ent(name) : name, eye = w.spot(b); if (!eye) return false; const q = w.script.boxOf(b), before = [p.p, p.v]; p.p = V(eye.x, eye.y, eye.z - 64); w.look(p, (q[0] + q[3]) / 2, (q[1] + q[4]) / 2, (q[2] + q[5]) / 2); p.keys.add("use"); p.at = p.p; w.tick(); return true; };
    w.put = (p, x, y, z) => { p.p = V(x, y, z); p.v = V(0, 0, 0); }; w.chat = (p, text) => w.cb.OnPlayerChat({ player: p.ctl, text });
    w.shoot = (p, x, y, z, g) => { g ??= p.last; w.look(p, x, y, z); const e = p.pawn.GetEyePosition(), t = trace({ start: e, end: V(x + (x - e.x) * .02, y + (y - e.y) * .02, z + (z - e.z) * .02) }); w.cb.OnBulletImpact({ weapon: g, position: t.end, hitEntity: t.hitEntity }); };
    w.take = (p, id) => { const g = w.script.ENTS[id].weapon; if (!g) return; g.owner = p.pawn; p.items.push(g.cls); p.last = g; w.cb.OnWeaponPickup({ weapon: g }); return g; };
    w.round = () => { for (const m of Object.values(movers)) m.at = m.to = m.first; Object.assign(plat, { x: 160, z: 228, v: 0, i: 0 }); rope.v = rope.a = 0; w.cb.OnRoundStart(); }; w.round(); return w;
}

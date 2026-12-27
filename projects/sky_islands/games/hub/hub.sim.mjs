// node projects/sky_islands/games/hub/hub.sim.mjs   The little script of the design map with a fake engine: who falls comes back, others stay.
import fs from "node:fs";
const DIR = process.env.GAMES_OUT ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games", src = fs.readFileSync(DIR + "/maps/scripts/hub.js", "utf8").replace(/^import .*$/m, "");
let good = 0, bad = 0, think, next = 0, moved = [], logs = []; const ok = (n, c) => { console.log(c ? "ok  " : "FAIL", n); c ? good++ : bad++; }, on = {}, sets = {};
const pawn = (z, live = true) => ({ z, IsValid: () => true, IsAlive: () => live, GetAbsOrigin() { return { x: 0, y: 0, z: this.z }; }, Teleport(o) { moved.push(this); this.z = o.position.z; } }), list = [pawn(4), pawn(-2000), pawn(-2000, false), undefined];
new Function("Instance", "Console", src)({ GetGameTime: () => 1, SetThink: f => think = f, SetNextThink: t => next = t, OnActivate: f => on.a = f, OnRoundStart: f => on.r = f, GetAllPlayerControllers: () => [...list.map(p => ({ GetPlayerPawn: () => p })), undefined] }, { SetConvar: (k, v) => sets[k] = v, Log: t => logs.push(t) });
on.a(); on.r(); think(); think();
ok("settings are set, cheats are left alone", sets.mp_roundtime === 60 && !("sv_cheats" in sets)); ok("only the living player who fell is put back, once", moved.length === 1 && moved[0] === list[1]); ok("he stands on the plaza", list[1].z > 0 && list[1].z < 20); ok("it goes on", next > 1); ok("no errors", !logs.length);
console.log(`\n${good} checks ok, ${bad} parts with problems`); process.exit(bad ? 1 : 0);

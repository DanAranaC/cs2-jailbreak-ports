// Arenas: up to 20 people fight 1 against 1 or 2 against 2 at the same time. Who wins goes one arena up, who loses goes one down. Nobody dies in a fight: the last hit is a knockout. Places come from build_arenas.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSHitGroup, CustomCameraMode } from "cs_script/point_script";

const GAME = "arenas", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the island. The final map moves it
const GUNS = {                  // name on the screen: what everybody gets
    pistols: ["glock", "usp_silencer", "p250", "fiveseven", "tec9", "cz75a"], deagle: ["deagle"], rifles: ["ak47", "m4a1", "m4a1_silencer", "galilar", "famas"], awp: ["awp"], scout: ["ssg08"], smg: ["mp9", "mac10", "mp7", "ump45", "p90"], shotgun: ["nova", "xm1014", "mag7"], revolver: ["revolver"], knife: [],
}, NICE = { usp_silencer: "USP", m4a1_silencer: "M4A1-S", m4a1: "M4A4", ssg08: "SCOUT", galilar: "GALIL", cz75a: "CZ75", ak47: "AK-47", fiveseven: "FIVE-SEVEN", tec9: "TEC-9", xm1014: "XM1014", mag7: "MAG-7", ump45: "UMP-45", mac10: "MAC-10" };
const PLAY = [["mode", "Mode", ["1 against 1", "2 against 2"]], ["guns", "Guns", ["new every round", ...Object.keys(GUNS)]], ["rounds", "Rounds", ["3", "5", "7", "10", "until stop"], "5"], ["time", "Seconds per fight", ["20", "30", "45", "60"], "30"], ["safe", "Who is safe", ["first half", "all but the last", "first 5", "first 3", "only the winner"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"]]];
const ADV = [["hp", "Health", ["35", "100", "200", "300"], "100"], ["cover", "Cover", ["new every round", "wall", "corners", "pillars", "long wall", "none"]], ["head", "Only heads count", ["off", "on"]], ["heal", "Even fights after time", ["more health wins", "both go down"]], ["zoom", "Knife too", ["on", "off"]], ["count", "Countdown", ["3", "5"], "3"]];
const MODS = [["moon", "MOON", "low gravity"], ["one", "ONE HIT", "every hit is enough"], ["vampire", "VAMPIRE", "your hits heal you"], ["camera", "FROM BEHIND", "you see yourself"]];
/*INCLUDE ../core.js*/
const COVERS = ["wall", "corners", "pillars", "long wall"], RISE = .7, SHOWN = 1.6;
const game = { phase: "off", round: 0, order: [], fights: [], ends: 0, gun: undefined, party: false }, up = MAP.covers.map(() => 0), shut = MAP.doors.map(() => 0), sent = {};       // up = how far each cover is out of the floor, shut = how far each wall between two arenas is up (0 to 1)
const running = () => game.phase !== "off", seconds = () => +options.play.time, health = () => options.mods.has("one") ? 1 : +options.adv.hp, fightOf = p => game.fights.find(f => !f.over && f.sides.some(s => s.includes(p))), sideOf = (f, p) => f.sides[0].includes(p) ? 0 : 1;
const still = p => p.pawn.IsValid() && alive(p) && !p.gone;

/** cuts the ladder into fights: rank 0 first. 2 against 2 needs a wide place, there are four. What does not fit waits */
function cut(order) {
    const wide = options.play.mode === "2 against 2" ? MAP.wide.map((_, i) => i) : [], used = new Set(), list = []; let i = 0;
    for (;;) {
        const left = order.length - i;
        if (left >= 4 && wide.length) { const w = wide.shift(), four = order.slice(i, i += 4); MAP.wide[w].forEach(c => used.add(c)); list.push({ wide: w, cells: MAP.wide[w], sides: [[four[0], four[3]], [four[1], four[2]]] }); continue; }
        const cell = MAP.cells.findIndex((_, k) => !used.has(k) && (!(options.play.mode === "2 against 2") || left < 4 || !wide.some(w => MAP.wide[w].includes(k)))); if (left < 2 || cell < 0) return { fights: list, bench: order.slice(i) };
        used.add(cell); list.push({ cells: [cell], sides: [[order[i]], [order[i + 1]]] }); i += 2;
    }
}
/** the new ladder: winners change with the losers of the arena above. Who waited comes in for the losers of the lowest arenas */
function ladder(fights, bench) {
    const out = [...(fights[0]?.won ?? [])]; fights.forEach((f, i) => { out.push(...(fights[i + 1]?.won ?? []), ...f.lost); });
    const rest = new Set(fights.flatMap(f => f.lost).slice(-bench.length || Infinity)); return [...out.filter(p => !rest.has(p)), ...bench, ...out.filter(p => rest.has(p))];
}
const placeOf = (f, side, i) => { const n = f.sides[side].length, x = f.cells.reduce((s, c) => s + MAP.cells[c][0], 0) / f.cells.length + (n > 1 ? (i ? 80 : -80) : 0), y = MAP.cells[f.cells[0]][1]; return { at: [x, y + (side ? 1 : -1) * MAP.start, 4], yaw: side ? 270 : 90 }; };
const seat = i => MAP.seats[i % MAP.seats.length];
function unarm(p) { if (p.pawn.IsValid()) p.pawn.DestroyWeapons(); }
function arm(p) { unarm(p); if (game.gun) p.pawn.GiveNamedItem("weapon_" + game.gun, true); if (!game.gun || options.adv.zoom === "on") p.pawn.GiveNamedItem("weapon_knife", !game.gun); }
function toSeat(p, i) { unarm(p); p.pawn.SetMaxHealth(100); p.pawn.SetHealth(100); const s = seat(i); move(p, s.slice(0, 3), s[3]); css(p, "duel", "Off"); }
const rules = on => { for (const [k, v] of Object.entries({ mp_friendlyfire: on, ff_damage_reduction_bullets: on ? 1 : .1, ff_damage_reduction_other: on ? 1 : .25, mp_autokick: false })) safely("rule " + k, () => Console.SetConvar(k, v)); };

function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = players.filter(q => q.alive && near(q)), t = all.filter(q => q.team === 2), list = t.length > 1 ? t : all;
    if (list.length < 2) return hint(p, "It needs two players"); game.order = mixed(list); game.round = 0; game.party = false; forget("party"); rules(true); for (const q of game.order) q.wins = 0; prepare();
}
function prepare() {
    game.order = game.order.filter(still); if (game.order.length < 2) return finish(); game.round++; const { fights, bench } = cut(game.order); game.fights = fights; game.bench = bench; game.phase = "count"; game.at = now + +options.adv.count; game.said = undefined;
    const kind = options.play.guns === "new every round" ? pick(Object.keys(GUNS).filter(k => k !== game.kind)) : options.play.guns; game.kind = kind; game.gun = GUNS[kind].length ? pick(GUNS[kind]) : undefined;
    const c = options.adv.cover === "new every round" ? pick(COVERS.filter(k => k !== game.cover)) : options.adv.cover; game.cover = c; game.want = COVERS.indexOf(c);
    fights.forEach((f, k) => { f.no = k + 1; f.sides.forEach((s, side) => s.forEach((p, i) => { const q = placeOf(f, side, i); p.start = q.at; move(p, q.at, q.yaw); unarm(p); p.pawn.SetMaxHealth(Math.max(100, health())); p.pawn.SetHealth(health()); camera(p, options.mods.has("camera") ? 1 : 0);
        const foes = f.sides[1 - side].map(x => x.name).join(" + "), mates = s.filter(x => x !== p).map(x => x.name); say(p, "arena", k ? `ARENA ${k + 1}` : "TOP ARENA"); say(p, "foe", foes); say(p, "mine", mates.length ? "you + " + mates[0] : "you"); css(p, "duel", "Off", false); big(p, "VS " + foes, `${k ? "Arena " + (k + 1) : "Top arena"}  -  ${gunName()}`, 2); })); });
    bench.forEach((p, i) => { toSeat(p, i); hint(p, "You wait this round, the next one is yours", 4); }); sound("round");
}
const gunName = () => game.gun ? NICE[game.gun] ?? game.gun.toUpperCase() : "KNIFE";
function begin() { game.phase = "fight"; game.ends = now + seconds(); for (const f of game.fights) for (const p of f.sides.flat()) if (still(p)) arm(p); big(undefined, "FIGHT", gunName(), .8); sound("go"); lights([255, 226, 150], 1.6); later(.5, () => lights([255, 236, 200], 1)); }
/** one side has won. down = who was hit last */
function decide(f, side, why) {
    if (f.over) return; f.over = true; f.won = f.sides[side].filter(still); f.lost = f.sides[1 - side].filter(still);
    for (const p of f.won) { p.wins = (p.wins ?? 0) + 1; result(p, true, f.no === 1 ? "YOU HOLD THE TOP" : "YOU WIN", f.no === 1 ? why : `up to arena ${f.no - 1}`); unarm(p); effect("spark", 6, add(p.at, [0, 0, 60]), 1); }
    for (const p of f.lost) { result(p, false, "YOU LOSE", f.no === game.fights.length ? why : `down to arena ${f.no + 1}`); unarm(p); }
    if (f.won.length) sound("win1", f.won[0].at); const round = game.round; later(1.4, () => { if (game.round === round && running()) for (const p of f.sides.flat()) if (still(p)) toSeat(p, game.order.indexOf(p)); });
}
function knock(f, p) {       // out, but alive
    p.out = f; p.pawn.SetHealth(1); unarm(p); sound("knock", p.at); effect("spark", 6, add(p.at, [0, 0, 50]), 1); const side = sideOf(f, p);
    if (f.sides[side].every(q => q === p || q.out === f || !still(q))) decide(f, 1 - side, "knockout"); else { result(p, false, "KNOCKED OUT", "your partner still fights"); const at = seat(game.order.indexOf(p)); later(.6, () => { if (!f.over && still(p)) { move(p, at.slice(0, 3), at[3]); } }); }
}
const power = (f, side) => f.sides[side].reduce((s, p) => s + (still(p) && p.out !== f ? p.pawn.GetHealth() : 0), 0);
function runGame() {
    if (game.phase === "count") {
        const left = Math.ceil(game.at - now); for (const f of game.fights) for (const p of f.sides.flat()) if (still(p) && p.start && Math.hypot(p.at[0] - p.start[0], p.at[1] - p.start[1]) > 3) { p.pawn.Teleport({ position: V(...add(O, p.start)), velocity: V(0, 0, 0) }); }
        if (left !== game.said) { game.said = left; if (left > 0 && left < 3) { big(undefined, String(left), gunName(), .7); sound("beep"); } } if (now >= game.at) begin();
    } else if (game.phase === "fight") {
        for (const f of game.fights) if (!f.over) {
            const there = f.sides.map(s => s.some(p => still(p) && p.out !== f)); if (!there[0] || !there[1]) { decide(f, there[0] ? 0 : 1, "nobody left"); continue; }
            if (now >= game.ends) { const a = power(f, 0), b = power(f, 1); if (options.adv.heal === "both go down" && a === b) { f.even = true; } decide(f, a >= b ? 0 : 1, a === b ? "same health: the higher rank stays" : "more health"); }
        }
        if (game.fights.every(f => f.over)) { game.phase = "pause"; for (const f of game.fights) { f.won = f.won.filter(still); f.lost = f.lost.filter(still); } game.order = ladder(game.fights, game.bench.filter(still)); later(2.6, () => { const n = +options.play.rounds; if (n && game.round >= n) finish(); else prepare(); }); }
    }
}
function safeCount(n) { return ({ "first half": Math.ceil(n / 2), "all but the last": n - 1, "first 5": 5, "first 3": 3, "only the winner": 1 })[options.play.safe]; }
function finish() {
    const list = game.order.filter(still), rounds = game.round; close(); if (!list.length) return; const safe = safeCount(list.length), d = DAMAGES[options.play.damage]; game.party = true; game.last = list.map(p => p.name); celebrate(list[0], `wins the arenas after ${rounds} rounds`);
    list.forEach((p, i) => { if (i) result(p, i < safe, `PLACE ${i + 1}`, i < safe ? "safe" : d ? "not safe" : "", 4); }); if (d) later(4.6, () => { for (const p of list.slice(safe)) if (alive(p)) hurt(p, d); }, "party"); later(5, () => { game.party = false; lights([255, 236, 200], 1); }, "party");
}
function close() {        // everything back, from every phase
    forget("game"); for (const p of people.values()) { p.out = p.start = undefined; css(p, "duel", "Off"); } if (running()) for (const p of game.order) if (still(p)) { toSeat(p, game.order.indexOf(p)); camera(p, 0); } game.phase = "off"; game.fights = []; game.bench = []; game.want = -1; rules(false);
}
function stop() { if (running()) { close(); big(undefined, "STOPPED", "", 1.2); } }

// who may hurt whom. A fighter only hits his own enemy, prisoners never hit each other outside. Guards keep their normal rights
Instance.OnModifyPlayerDamage(e => {
    if (!running()) return; const slot = x => x?.GetPlayerController?.()?.GetPlayerSlot?.(), v = people.get(slot(e.player)), a = people.get(slot(e.attacker)); if (!v || !a || v === a) return; const f = fightOf(a), g = fightOf(v);
    if (!f && !g) return v.team === a.team ? { abort: true } : undefined; if (!f && a.team === 3 && v.team === 2) return;
    if (game.phase !== "fight" || f !== g || a.out === f || v.out === f || sideOf(f, a) === sideOf(f, v)) return { abort: true }; if (options.adv.head === "on" && e.hitGroup !== CSHitGroup.HEAD && game.gun) return { abort: true };
    const hp = v.pawn.GetHealth(), d = Math.min(hp, e.damage); if (options.mods.has("vampire")) a.pawn.SetHealth(Math.min(health(), a.pawn.GetHealth() + Math.ceil(d / 2)));
    if (options.mods.has("one") || Math.round(e.damage) >= hp) { Instance.QueueAfterThinks(() => safely("knock", () => { if (running() && !f.over && v.out !== f && still(v)) knock(f, v); })); return { abort: true }; }
    return { damageFlags: e.damageFlags | CSDamageFlags.IGNORE_ARMOR };
});
Instance.OnWeaponDrop(({ weapon, dropper }) => { const p = people.get(dropper?.GetPlayerController?.()?.GetPlayerSlot()); if (p && fightOf(p)) later(.1, () => { if (weapon.IsValid() && !weapon.GetOwner()) weapon.Remove(); }, "effect"); });       // no gun leaves the arena

// cover comes out of the floor, walls between two arenas go down
function glide(list, k, want, dt, name, low) { const to = clamp(list[k] + clamp(want - list[k], -dt / RISE, dt / RISE), 0, 1); if (to === list[k] && sent[name] !== undefined) return; list[k] = to; const z = low * (1 - to) ** 2; if (sent[name] !== z) { sent[name] = z; put(name, [0, 0, z]); } }
function runFloor(dt) { const want = running() ? game.want ?? -1 : (Math.floor(now / 10) + (game.show ?? 0)) % (MAP.covers.length + 1) - 1;       // nobody plays: a little show
    MAP.covers.forEach((h, i) => glide(up, i, i === want ? 1 : 0, dt, "cover_" + i, -h)); MAP.doors.forEach((h, i) => glide(shut, i, game.fights.some(f => f.wide === i) ? 0 : 1, dt, "door_" + i, -h)); }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .2; const left = Math.max(0, Math.ceil(game.phase === "fight" ? game.ends - now : seconds()));
    for (const f of game.fights) f.sides.forEach((s, k) => { for (const p of s) if (still(p)) { const m = power(f, k), e = power(f, 1 - k), full = health(); say(p, "clock", String(left)); say(p, "myhp", String(Math.max(0, m))); say(p, "foehp", String(Math.max(0, e))); for (let i = 0; i < MAP.bars; i++) { css(p, "me" + i, "On", m / (full * s.length) > i / MAP.bars); css(p, "fo" + i, "On", e / (full * f.sides[1 - k].length) > i / MAP.bars); } } });
    const lines = running() ? [`ROUND ${game.round}${+options.play.rounds ? " OF " + options.play.rounds : ""}   ${gunName()}`, ...game.fights.slice(0, MAP.lines - 1).map((f, i) => `${i + 1}   ${f.sides.map((s, k) => (f.over && f.won !== undefined && k === (f.won.some(p => s.includes(p)) ? k : -1) ? "> " : "") + s.map(p => p.name.slice(0, 10)).join(" + ")).join("  vs  ")}`)] : game.last?.length ? ["LAST GAME", ...game.last.slice(0, MAP.lines - 1).map((n, i) => `${i + 1}   ${n}`)] : ["ARENAS", "winners go up", "losers go down", "press E at the desk"];
    for (let i = 0; i < MAP.lines; i++) { const t = lines[i] ?? "", k = "line" + i; if (sent[k] !== t) { sent[k] = t; for (const s of [0, 1]) tell(`board_${s}_${i}`, "SetMessage", t); } }
}
function runPlayers(dt) {
    if (options.mods.has("moon")) for (const p of players) if (p.alive && fightOf(p) && game.phase === "fight") moon(p, dt);
    for (const p of players) if (p.alive && p.at[2] < MAP.low && Math.hypot(p.at[0], p.at[1]) < 2400) move(p, seat(p.slot).slice(0, 3), seat(p.slot)[3]);
}
const game_ = {
    near: p => Math.abs(p.at[0]) < 1100 && Math.abs(p.at[1]) < 1100 && Math.abs(p.at[2]) < 900,
    help: ["Fight in your arena. Win: one arena up. Lose: one arena down.", "Nobody dies: the last hit is a knockout.", "Everybody has the same gun. It can change every round.", "The cover comes out of the floor and changes too.", "Whoever holds the top arena after the last round wins.", "Guards: press E at the golden desk. All other guns are taken away."],
    about: () => `Up to 20 people at the same time${options.play.mode === "2 against 2" ? " (16 in teams, 4 alone)" : ""}. About ${Math.ceil((+options.play.rounds || 5) * (seconds() * .7 + 8) / 60)} minutes.`, locked: key => running() && ["mode", "safe"].includes(key), changed: () => {}, start, stop,
    abort: () => { game.phase = "off"; game.party = false; game.fights = []; game.bench = []; game.want = -1; for (const p of people.values()) p.out = p.start = undefined; rules(false); }, tick: { game: runGame, floor: runFloor, players: runPlayers, screens: runScreens },
    reset: () => { for (const k of Object.keys(sent)) delete sent[k]; if (!game.party) lights([255, 236, 200], 1); }, spawned: p => { p.out = p.start = undefined; game.order = game.order.filter(q => q !== p); }, left: p => { p.gone = true; game.order = game.order.filter(q => q !== p); },
    tests: { win: p => { const f = fightOf(p); if (f && game.phase === "fight") decide(f, sideOf(f, p), "test"); else hint(p, "Only in a fight"); }, all: () => { if (game.phase === "fight") for (const f of game.fights) decide(f, random(0, 1), "test"); }, cover: () => { if (running()) game.want = ((game.want ?? -1) + 1) % MAP.covers.length; else game.show = (game.show ?? 0) + 1; }, seat: p => toSeat(p, random(0, 40)) },
};
run();

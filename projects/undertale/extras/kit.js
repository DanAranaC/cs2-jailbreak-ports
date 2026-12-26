// The kit: what every game of the map can use for tutorials, modes, options, records and effects. Read extras/README.md first.
// All files of this folder are put into undertale.js (at the EXTRAS mark). kit.js comes first, each other file gets a scope of its own.
const K = { games: [], best: {}, marks: new Set(), dirty: 0 };
const isGuard = p => p.team === 3 || solo;
const kitOf = p => p.kit ??= { seen: new Set(), page: 0, met: new Set() };

// ---------------------------------------------------------------- games
K.game = def => {
    const g = { modes: [], options: [], actions: [], help: [], tour: [], area: [], ...def }; g.areas = Array.isArray(g.area[0]) ? g.area : g.area.length ? [g.area] : [];
    g.room = Math.min(...g.areas.map(b => (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2])));
    for (const o of g.options) o.list = o.values.map(v => (Array.isArray(v) ? v : [v, String(v)]));
    K.games.push(g); K.fresh(g); return g;
};
K.fresh = g => { g.mode = g.modes[0]?.id; g.opt = {}; for (const o of g.options) g.opt[o.id] = o.list[o.start ?? 0][0]; };
K.inside = (p, g) => g.areas.some(b => within(p, b));
K.here = p => K.games.filter(g => K.inside(p, g)).sort((a, b) => a.room - b.room);       // the smallest area first
K.players = (g, team) => [...people.values()].filter(p => p.alive && (!team || p.team === team) && K.inside(p, g)).sort((a, b) => a.slot - b.slot);
K.all = team => [...people.values()].filter(p => p.alive && (!team || p.team === team)).sort((a, b) => a.slot - b.slot);
K.modeName = g => g.modes.find(m => m.id === g.mode)?.name ?? "";
K.setMode = (g, id, by) => {
    const m = g.modes.find(q => q.id === id); if (!m || g.mode === id) return; const old = g.mode; g.mode = id; safely(`${g.id} mode`, () => g.onMode?.(id, old, by));
    say(`${g.title}: ${m.name}${m.about ? ". " + m.about : ""}`); noise("power", by?.at ?? [0, 0, 0]); K.banner(g, m.name, m.about ?? "", 3);
};
K.setOption = (g, id, value, by) => { const o = g.options.find(q => q.id === id), v = o?.list.find(q => q[0] === value); if (!v || g.opt[id] === value) return; g.opt[id] = value; safely(`${g.id} option`, () => g.onOption?.(id, value, by)); say(`${g.title}: ${o.name} = ${v[1]}`); };

// ---------------------------------------------------------------- screens
const kitList = who => (who?.person ? [who] : Array.isArray(who) ? who : who ? K.players(who) : [...people.values()]);
K.banner = (who, big, small = "", seconds = 2, color = "Gold") => { for (const p of kitList(who)) kitOf(p).banner = { big: String(big), small: String(small), end: now + seconds, color }; };    // color: Gold White Good Bad
K.pop = (who, text) => { for (const p of kitList(who)) pop(p, text); };
K.time = s => `${Math.floor(s / 60)}:${(s % 60).toFixed(2).padStart(5, "0")}`;
const kitText = (p, id, value) => write(p, "k_" + id, id, value === undefined || value === null || value === "" ? " " : String(value));
function kitMouse(p) { const k = kitOf(p); safely("cursor", () => hud()?.SetInputCaptureEnabled(p.slot, !!(k.menu || k.ask || p.menu))); }
K.close = p => { const k = kitOf(p); k.menu = k.ask = undefined; kitMouse(p); };
K.open = (p, g) => { const k = kitOf(p); if (p.menu) return; if (k.tour) K.endTour(p); k.menu = g; k.ask = undefined; k.page = 0; k.card = 0; k.openAt = now; k.hp = p.pawn.GetHealth(); k.seen.add(g.id); kitMouse(p); };
K.ask = (p, title, labels, then) => { const k = kitOf(p); if (p.menu) return; k.menu = undefined; k.ask = { title, labels: labels.slice(0, 8).map(String), then }; k.openAt = now; k.hp = p.pawn.GetHealth(); kitMouse(p); };       // then(p, number of the label)
K.list = p => K.ask(p, "GAMES", K.games.filter(g => !g.hidden).slice((kitOf(p).from ?? 0), (kitOf(p).from ?? 0) + 7).map(g => g.title).concat("More ..."), (q, j) => { const all = K.games.filter(g => !g.hidden), from = kitOf(q).from ?? 0, g = all[from + j]; if (j < Math.min(7, all.length - from)) { kitOf(q).from = 0; K.open(q, g); } else { kitOf(q).from = from + 7 >= all.length ? 0 : from + 7; K.list(q); } });
function kitScreens() {
    for (const p of people.values()) {
        const k = kitOf(p), here = p.alive ? K.here(p) : [], g = here[0], card = p.alive && !k.menu && !k.ask && !k.tour && !p.menu && k.cardGame && now < (k.card ?? 0) ? k.cardGame : undefined;
        panel(p, "k_card", !!card); if (card) { kitText(p, "ctitle", card.title); kitText(p, "cgoal", card.goal); const lines = card.help[0]?.slice(1) ?? []; for (let j = 0; j < 5; j++) kitText(p, "c" + j, lines[j]); kitText(p, "cfoot", `Hold: ${isGuard(p) ? "modes, options and more help" : "more help"}`); }
        const show = p.alive ? here.map(q => safely(`${q.id} status`, () => q.status?.(p))).find(Boolean) : undefined; panel(p, "k_status", !!show && !k.tour);
        if (show) { kitText(p, "sbig", show.big); kitText(p, "ssmall", show.small); panel(p, "k_sbar", show.part !== undefined); if (show.part !== undefined) { const n = Math.max(0, Math.min(20, Math.round(show.part * 20))); if (k.width !== n) { if (k.width !== undefined) panel(p, "k_sfill", false, "w" + k.width); k.width = n; } panel(p, "k_sfill", true, "w" + n); } }
        const board = p.alive ? here.map(q => safely(`${q.id} board`, () => q.board?.(p))).find(Boolean) : undefined; panel(p, "k_board", !!board && !k.tour); if (board) { kitText(p, "btitle", board.title); for (let j = 0; j < 8; j++) kitText(p, "b" + j, board.lines[j]); }
        const b = k.banner, on = !!b && now < b.end; panel(p, "k_big", on); if (on) { kitText(p, "gbig", b.big); kitText(p, "gsmall", b.small); for (const c of ["White", "Good", "Bad"]) panel(p, "k_gbig", b.color === c, c); }
        panel(p, "k_caption", !!k.tour); if (k.tour) kitText(p, "ctext", k.tour.text);
        if ((k.menu || k.ask) && (!p.alive || p.pawn.GetHealth() < k.hp)) K.close(p);
        panel(p, "k_menu", !!k.menu); panel(p, "k_ask", !!k.ask);
        if (k.ask) { kitText(p, "atitle", k.ask.title); for (let j = 0; j < 8; j++) { panel(p, "kit_q" + j, k.ask.labels[j] !== undefined); kitText(p, "q" + j, k.ask.labels[j]); } }
        if (k.menu) kitMenu(p, k, k.menu, here);
        if (g && !k.met.has(g.id) && !k.tour) { k.met.add(g.id); k.cardGame = g; k.card = now + (k.seen.has(g.id) ? 5 : 14); k.seen.add(g.id); }     // the first time long, in later rounds short
        if (k.cardGame && now < (k.card ?? 0) && !here.includes(k.cardGame)) k.card = 0;
    }
}
function kitMenu(p, k, g, here) {
    const page = g.help[k.page] ?? ["", ""]; kitText(p, "mtitle", g.title); kitText(p, "mgoal", g.goal); kitText(p, "mpage", `${page[0]}${g.help.length > 1 ? `   ${k.page + 1}/${g.help.length}` : ""}`); for (let j = 0; j < 8; j++) kitText(p, "l" + j, page[j + 1]);
    panel(p, "kit_prev", g.help.length > 1); panel(p, "kit_next", g.help.length > 1); panel(p, "kit_tour", g.tour.length > 0); panel(p, "kit_other", true);
    for (let j = 0; j < 8; j++) { const m = g.modes[j]; panel(p, "kit_m" + j, !!m); if (m) { kitText(p, "m" + j, m.name); panel(p, "kit_m" + j, g.mode === m.id, "Chosen"); } }
    const chosen = g.modes.find(m => m.id === g.mode); kitText(p, "mabout", chosen?.about); panel(p, "k_mhead", g.modes.length > 0);
    panel(p, "k_ohead", g.options.length > 0); for (let j = 0; j < 6; j++) { const o = g.options[j]; panel(p, "kit_o" + j, !!o); if (o) { kitText(p, "o" + j, o.name); kitText(p, "v" + j, o.list.find(v => v[0] === g.opt[o.id])?.[1] ?? "?"); } }
    for (let j = 0; j < 4; j++) { const a = g.actions[j]; panel(p, "kit_a" + j, !!a); if (a) kitText(p, "a" + j, a.name); }
    const lines = safely(`${g.id} records`, () => g.recordLines?.(p)) ?? []; panel(p, "k_rhead", lines.length > 0); for (let j = 0; j < 4; j++) kitText(p, "r" + j, lines[j]);
    kitText(p, "mfoot", isGuard(p) ? " " : "Only guards can change modes and options. Click one to ask them for it.");
}
function kitClick(p, id) {
    const k = kitOf(p), [, what, n] = id.match(/^kit_([a-z]+?)(\d*)$/) ?? [], j = Number(n); noise("click", p.at); if (now < (k.openAt ?? 0) + .15) return;
    if (what === "close" || what === "leave") return K.close(p); if (what === "q") { const a = k.ask; if (!a || a.labels[j] === undefined) return; K.close(p); return a.then(p, j); }
    const g = k.menu; if (!g) return;
    if (what === "next") k.page = (k.page + 1) % g.help.length; else if (what === "prev") k.page = (k.page + g.help.length - 1) % g.help.length;
    else if (what === "tour") { K.close(p); K.startTour(p, g.tour); } else if (what === "other") { const here = K.here(p), at = here.indexOf(g); if (at >= 0 && at + 1 < here.length) K.open(p, here[at + 1]); else K.list(p); }
    else if (what === "a") { const a = g.actions[j]; if (!a) return; if (!a.any && !isGuard(p)) return kitWish(p, g, a.name); K.close(p); a.run(p); }
    else if (what === "m") { const m = g.modes[j]; if (!m) return; if (!isGuard(p)) return kitWish(p, g, m.name); K.setMode(g, m.id, p); }
    else if (what === "o") { const o = g.options[j]; if (!o) return; if (!isGuard(p)) return kitWish(p, g, o.name); const at = o.list.findIndex(v => v[0] === g.opt[o.id]); K.setOption(g, o.id, o.list[(at + 1) % o.list.length][0], p); }
}
function kitWish(p, g, what) { const k = kitOf(p); if (now < (k.wish ?? 0)) return pop(p, "You asked a moment ago"); k.wish = now + 10; pop(p, "The guards see your wish"); for (const q of people.values()) if (q.team === 3) pop(q, `${playerName(p)} wants ${g.title}: ${what}`); }

// ---------------------------------------------------------------- camera tours: the picture flies from step to step, with a text for each
// step: { at: [x, y, z], look: [x, y, z], text: "...", time: 4 }
K.startTour = (p, steps) => {
    if (!steps?.length || !p.alive || kitOf(p).tour) return; if (!p.pawn.GetGroundEntity()) return pop(p, "Stand still first");
    const k = kitOf(p); p.pawn.Teleport({ velocity: { x: 0, y: 0, z: 0 } }); k.tour = { steps, start: now, n: 0, text: "", hp: p.pawn.GetHealth(), stand: [...p.at] }; k.card = 0; const c = p.pawn.GetCustomCamera(); c.Teleport(kitView(steps[0].at, steps[0].look)); c.SetMode(CustomCameraMode.CONTROLLED); p.pawn.SetMoveType(CSMoveType.NONE);
};
const kitView = (at, look) => { const d = sub(look, at); return { position: xyz(at), angles: { pitch: -Math.atan2(d[2], Math.hypot(d[0], d[1])) / RAD, yaw: Math.atan2(d[1], d[0]) / RAD, roll: 0 } }; };
K.endTour = p => { const k = kitOf(p); if (!k.tour) return; k.tour = undefined; if (!p.pawn?.IsValid()) return; safely("camera off", () => p.pawn.GetCustomCamera().SetMode(CustomCameraMode.DISABLED)); if (p.pawn.IsAlive()) p.pawn.SetMoveType(CSMoveType.WALK); };
const kitMix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
function kitTour(p) {
    const t = kitOf(p).tour, step = t.steps[t.n], last = t.steps[t.n - 1], time = step.time ?? 4, part = (now - t.start) / time; t.text = `${step.text}      (E: skip)`;
    if (!p.alive || p.pawn.GetHealth() < t.hp || len(sub(p.at, t.stand)) > 24) return K.endTour(p); const skip = p.pawn.WasInputJustPressed(CSInputs.USE) && now > t.start + .3;
    if (part >= 1 || skip) { if (++t.n >= t.steps.length) return K.endTour(p); t.start = now; return; }
    const s = Math.min(1, (now - t.start) / Math.min(1.5, time * .6)), ease = s * s * (3 - 2 * s), from = last ?? step; p.pawn.GetCustomCamera().Move(kitView(kitMix(from.at, step.at, ease), kitMix(from.look, step.look, ease)));
}

// ---------------------------------------------------------------- records: five best per game and key, kept on the server's disk
const kitSaved = () => { try { return JSON.parse(Instance.GetSaveData() || "{}"); } catch { return {}; } };
K.load = () => { const all = kitSaved().undertale; if (all && typeof all === "object") { K.best = all.best ?? {}; K.gold = all.gold ?? {}; } };
K.gold = {};
K.save = () => { const all = kitSaved(); all.undertale = { best: K.best, gold: K.gold }; Instance.SetSaveData(JSON.stringify(all)); K.dirty = 0; };
K.touch = () => { K.dirty ||= now + 5; };       // saves a little later, many changes in one go
K.record = (g, key, p, value, low = true) => {   // gives the place (1 = new record), 0 = not in the list or not better than before. low: the smallest number wins
    const all = K.best[g.id] ??= {}, list = all[key] ??= [], name = playerName(p), old = list.findIndex(q => q[0] === name); value = Math.round(value * 1000) / 1000;
    if (old >= 0) { if (low ? list[old][1] <= value : list[old][1] >= value) return 0; list.splice(old, 1); } list.push([name, value]); list.sort((a, b) => (low ? a[1] - b[1] : b[1] - a[1])); list.length = Math.min(5, list.length); const at = list.findIndex(q => q[0] === name) + 1; if (at) K.touch(); return at;
};
K.top = (g, key) => K.best[g.id]?.[key] ?? [];
K.topLine = (g, key, label, show = K.time) => { const [first] = K.top(g, key); return `${label}: ${first ? `${show(first[1])}  ${first[0]}` : "nobody yet"}`; };

// ---------------------------------------------------------------- things in the world, made of the pieces of the paint game. Colors: numbers of PAINT in paint_ui.py
K.color = { red: 0, green: 1, blue: 2, cyan: 3, magenta: 4, yellow: 5, white: 6, gray: 7, dark: 8, black: 9, brown: 10, orange: 11, skin: 12, pink: 13, purple: 14, forest: 15, sky: 16, wine: 17 };
const MOST_MARKS = 700, UP = [0, 0, 1], cross3 = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const n = len(a) || 1; return a.map(v => v / n); };
function kitAngles(face, along) { const x = unit(face); let y = sub(along, x.map(v => v * dot(along, x))); if (len(y) < .001) y = Math.abs(x[2]) < .9 ? cross3(UP, x) : [0, 1, 0]; y = unit(y); const z = cross3(x, y); return anglesOf([x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]]); }
function kitInk(kind, at, angles, scale, color) { const e = engine("make_ink" + kind)?.ForceSpawn(xyz(at), angles)?.[0]; if (!e) return; if (scale !== 1) e.SetModelScale(scale); if (color > 0) e.FireInput({ input: "Skin", value: color }); return e; }
function kitMark(g, parts, more = {}) {
    const m = { g, parts: parts.filter(q => q?.e), gone: false, remove() { if (m.gone) return; m.gone = true; K.marks.delete(m); for (const q of m.parts) erase(q.e); },
        move(d) { for (const q of m.parts) { q.at = add(q.at, d); if (q.e.IsValid()) q.e.Move({ position: xyz(q.at) }); } if (m.at) m.at = add(m.at, d); }, to(at) { m.move(sub(at, m.at)); }, paint(color) { for (const q of m.parts) if (q.e.IsValid()) q.e.FireInput({ input: "Skin", value: color }); }, ...more };
    K.marks.add(m); return m;
}
const kitCount = () => { let n = 0; for (const m of K.marks) n += m.parts.length; return n; };
const kitRoom = n => { if (kitCount() + n <= MOST_MARKS) return true; if (!reported.has("marks")) { reported.add("marks"); Console.Log("undertale: too many marks in the world"); } return false; };
const kitPart = (kind, at, face, along, scale, color) => ({ e: kitInk(kind, at, kitAngles(face, along), scale, color), at: [...at] });
function kitLine(a, b, r, color, face) {        // two pieces of the same length cover any line, long lines are cut
    const way = sub(b, a), long = len(way), d = long ? way.map(v => v / long) : [0, 1, 0], most = STEPS.at(-1) * r * 2, n = Math.max(1, Math.ceil(long / most)), out = [];
    for (let i = 0; i < n; i++) { const from = add(a, way.map(v => v * i / n)), to = add(a, way.map(v => v * (i + 1) / n)), l = long / n; let kind = 0; while (kind + 1 < STEPS.length && STEPS[kind + 1] * r <= l) kind++; out.push(kitPart(kind, from, face, d, r, color)); if (kind || l > r * .1) out.push(kitPart(kind, to, face, d.map(v => -v), r, color)); }
    return out;
}
// Every mark belongs to a game (g) and disappears with K.clean(g) and at the start of a round. face: direction that the flat piece looks to, [0,0,1] = lies on the floor (put it 0.5 above the floor)
K.disc = (g, at, r, color, face = UP) => (kitRoom(1) ? kitMark(g, [kitPart(0, at, face, [0, 1, 0], r, color)], { at: [...at] }) : undefined);
K.line = (g, a, b, r, color, face = UP) => (kitRoom(2) ? kitMark(g, kitLine(a, b, r, color, face), { at: [...a] }) : undefined);
K.beam = (g, a, b, r, color) => { if (!kitRoom(4)) return; const d = unit(sub(b, a)), s = unit(cross3(d, Math.abs(d[2]) > .9 ? [1, 0, 0] : UP)); return kitMark(g, [...kitLine(a, b, r, color, s), ...kitLine(a, b, r, color, cross3(d, s))], { at: [...a] }); };     // visible from all sides, like a laser
K.ring = (g, at, r, width, color, face = UP, n = 16) => { if (!kitRoom(n * 2)) return; const f = unit(face), s = unit(cross3(Math.abs(f[2]) > .9 ? [1, 0, 0] : UP, f)), t = cross3(f, s), P = Array.from({ length: n }, (_, i) => add(at, s.map((v, j) => r * (v * Math.cos(2 * Math.PI * i / n) + t[j] * Math.sin(2 * Math.PI * i / n))))); return kitMark(g, P.flatMap((p, i) => kitLine(p, P[(i + 1) % n], width, color, face)), { at: [...at] }); };
K.box = (g, b, r, color) => { if (!kitRoom(8)) return; const z = b[2] + .5, P = [[b[0], b[1], z], [b[3], b[1], z], [b[3], b[4], z], [b[0], b[4], z]]; return kitMark(g, P.flatMap((p, i) => kitLine(p, P[(i + 1) % 4], r, color, UP)), { at: P[0] }); };        // the outline of a box on its floor
K.square = (g, at, size, color, face = UP, along = [0, 1, 0]) => (kitRoom(1) ? kitMark(g, [kitPart(STEPS.length, at, face, along, size / 256, color)], { at: [...at] }) : undefined);
K.arrow = (g, a, b, r, color, face = UP) => { if (!kitRoom(6)) return; const d = unit(sub(a, b)), s = unit(cross3(d, unit(face))), n = r * 5; return kitMark(g, [...kitLine(a, b, r, color, face), ...[1, -1].flatMap(q => kitLine(b, add(b, d.map((v, i) => n * (v + s[i] * q * .8))), r, color, face))], { at: [...a] }); };
K.text = (g, at, face, message, size = 1) => { const e = engine("make_text" + size)?.ForceSpawn(xyz(at), { pitch: 0, yaw: face + 90, roll: 90 })?.[0]; if (!e) return; e.FireInput({ input: "SetMessage", value: message }); return kitMark(g, [{ e, at: [...at] }], { at: [...at], say(t) { if (e.IsValid()) e.FireInput({ input: "SetMessage", value: t }); } }); };      // face: yaw of the reader's side. size 0 small, 1, 2 big yellow. Needs a map build
K.sign = (id, message) => send("sign_" + id, "SetMessage", message);
K.clean = g => { for (const m of [...K.marks]) if (m.g === g) m.remove(); };
// a thing to collect: turns around, take(p) runs once when a player touches it. again: comes back after so many seconds
K.coins = [];
K.coin = (g, at, r, color, take, { again = 0, team = 0, can } = {}) => { const c = { g, at: [...at], r, color, take, again, team, can, back: 0, gone: false, remove() { if (c.gone) return; c.gone = true; c.mark?.remove(); K.coins.splice(K.coins.indexOf(c), 1); } }; c.mark = kitCoin(c); K.coins.push(c); return c; };
const kitCoin = c => { if (!kitRoom(2)) return; const n = [Math.cos(now), Math.sin(now), 0]; return kitMark(c.g, [kitPart(0, c.at, n, UP, c.r, c.color), kitPart(0, c.at, n, UP, c.r * .6, K.color.white)], { at: [...c.at] }); };
function kitCoins() {
    for (const c of [...K.coins]) {
        if (c.back) { if (now < c.back) continue; c.back = 0; c.mark = kitCoin(c); }
        if (c.mark) { const a = (now * 150 + c.at[0]) % 360, s = [Math.cos(a * RAD) * .4, Math.sin(a * RAD) * .4, 0]; c.mark.parts.forEach((q, i) => { if (q.e.IsValid()) q.e.Move({ position: xyz(add(c.at, s.map(v => v * i))), angles: { pitch: 0, yaw: a, roll: 0 } }); }); }
        const box = [...c.at.map(v => v - c.r), ...c.at.map(v => v + c.r)];
        for (const p of people.values()) if (p.alive && (!c.team || p.team === c.team) && meets(p.box, box) && (!c.can || c.can(p))) { c.mark?.remove(); c.mark = undefined; if (c.again) c.back = now + c.again; else c.remove(); noise("coin", c.at); safely(`${c.g.id} coin`, () => c.take(p, c)); break; }
    }
}
K.sound = (kind, at) => noise(kind, at?.person ? add(at.at, [0, 0, 60]) : at);
K.confetti = at => { const n = K.nextConfetti = ((K.nextConfetti ?? -1) + 1) % 4, e = engine("fx_party" + n); if (!e) return; e.FireInput({ input: "Stop" }); e.Teleport({ position: xyz(at) }); later(.05, () => send("fx_party" + n, "Start"), "confetti"); later(4, () => send("fx_party" + n, "Stop"), "confetti"); };

// ---------------------------------------------------------------- players
K.glow = (p, rgb) => { if (!p.pawn?.IsValid()) return; if (rgb) p.pawn.Glow({ r: rgb[0], g: rgb[1], b: rgb[2], a: 255 }); else p.pawn.Unglow(); };
K.pull = (p, amount) => { kitOf(p).pull = amount; };          // gravity: 1 normal, 0.3 like the moon, undefined = back to normal
K.freeze = (p, on) => { if (p.pawn?.IsValid() && p.pawn.IsAlive()) { if (on) p.pawn.Teleport({ velocity: { x: 0, y: 0, z: 0 } }); p.pawn.SetMoveType(on ? CSMoveType.NONE : CSMoveType.WALK); kitOf(p).frozen = on; } };
K.boost = (p, v) => p.pawn.Teleport({ velocity: xyz(v) });
K.normal = p => { const k = kitOf(p); if (k.frozen) K.freeze(p, false); k.pull = undefined; p.speed = 1; K.glow(p); };
K.win = (p, g, points = 1, message = "") => { say(`${playerName(p)} ${message || `wins ${g.title}`}! +${points} G`); K.confetti(add(p.at, [0, 0, 80])); K.sound("win", p); K.banner(p, "YOU WIN", message, 3, "Good"); emit("win", p, g, points); };     // points: also gold for the shop and the marathon
K.countdown = (g, from, then, who = g) => { const ticket = g.counting = {}; for (let i = 0; i < from; i++) later(i, () => { if (g.counting !== ticket) return; K.banner(who, from - i, "", .9, "White"); for (const p of kitList(who).slice(0, 3)) K.sound("beep", p); }, "countdown"); later(from, () => { if (g.counting !== ticket) return; g.counting = undefined; K.banner(who, "GO!", "", 1, "Good"); for (const p of kitList(who).slice(0, 3)) K.sound("go", p); then(); }, "countdown"); };
K.stopCountdown = g => { g.counting = undefined; };

// ---------------------------------------------------------------- races against the clock, with splits and a ghost of the best run of this map
K.race = (g, { ghost = () => true, medals = {} } = {}) => {
    const r = { g, runs: new Map(), ghosts: {}, ghost, medals };       // medals: { key: [gold, silver, bronze] seconds }
    r.begin = (p, key, label = key) => { r.stop(p); const run = { key, label, start: now, path: [], splits: [], next: 0 }; r.runs.set(p.slot, run); const old = r.ghosts[key]; if (old && ghost() && kitRoom(2)) run.mark = kitMark(g, [kitPart(0, old.path[0], UP, [0, 1, 0], 14, K.color.cyan), kitPart(0, add(old.path[0], [0, 0, 40]), [1, 0, 0], UP, 9, K.color.cyan)], { at: [...old.path[0]] }); return run; };
    r.time = p => { const run = r.runs.get(p.slot); return run && now - run.start; }; r.stop = p => { const run = r.runs.get(p.slot); run?.mark?.remove(); r.runs.delete(p.slot); };
    r.split = (p, name) => { const run = r.runs.get(p.slot); if (!run || run.splits.some(s => s[0] === name)) return; const t = now - run.start, old = r.ghosts[run.key]?.splits.find(s => s[0] === name)?.[1]; run.splits.push([name, t]); K.banner(p, K.time(t), old === undefined ? name : `${name}: ${t < old ? "-" : "+"}${Math.abs(t - old).toFixed(2)}`, 1.5, old === undefined ? "White" : t < old ? "Good" : "Bad"); return t; };
    r.finish = p => {
        const run = r.runs.get(p.slot); if (!run) return; const time = now - run.start; run.path.push([...p.at]); r.stop(p); const place = K.record(g, run.key, p, time), m = r.medals[run.key], medal = m ? ["gold", "silver", "bronze"][m.findIndex(s => time <= s)] : undefined;
        if (run.path.length < 2400 && !(r.ghosts[run.key]?.time <= time)) r.ghosts[run.key] = { time, path: run.path, splits: run.splits };
        say(`${playerName(p)} finished ${run.label} in ${K.time(time)}${medal ? `, ${medal} medal` : ""}${place === 1 ? ". NEW RECORD!" : ""}`); K.banner(p, K.time(time), place === 1 ? "NEW RECORD!" : medal ? `${medal} medal` : "", 4, place === 1 ? "Gold" : "Good"); K.sound(place === 1 ? "record" : "win", p); if (place === 1) K.confetti(add(p.at, [0, 0, 80])); return { time, place, medal };
    };
    r.status = p => { const run = r.runs.get(p.slot); if (!run) return; const best = K.top(g, run.key)[0]; return { big: K.time(now - run.start), small: `${run.label}${best ? `   best ${K.time(best[1])} ${best[0]}` : ""}` }; };
    r.tick = () => { for (const [slot, run] of [...r.runs]) { const p = people.get(slot); if (!p?.alive || now - run.start > 900) { run.mark?.remove(); r.runs.delete(slot); continue; } if (now >= run.next) { run.next = now + .1; if (run.path.length < 2400) run.path.push(p.at.map(v => Math.round(v))); }
        if (run.mark && !run.mark.gone) { const path = r.ghosts[run.key]?.path ?? [], t = (now - run.start) / .1, i = Math.floor(t); if (i + 1 >= path.length) run.mark.remove(); else run.mark.to(add(kitMix(path[i], path[i + 1], t - i), [0, 0, 3])); } } };
    K.races.push(r); return r;
};
K.races = [];

// ---------------------------------------------------------------- the engine calls these
on("tick", () => {
    for (const p of people.values()) {
        const k = kitOf(p); if (k.tour) { safely("tour", () => kitTour(p)); continue; } if (!p.alive) continue; if (k.pull !== undefined) p.pull = k.pull;
        if (p.pawn.IsInputPressed(CSInputs.LOOK_AT_WEAPON)) { k.held ??= now; if (k.held > 0 && now - k.held > .35) { k.held = -1; if (k.menu || k.ask) K.close(p); else { const here = K.here(p); if (here.length) K.open(p, here[0]); else K.list(p); } } } else k.held = undefined;
    }
    safely("coins", kitCoins); for (const r of K.races) safely(`${r.g.id} race`, r.tick);
    if (now >= (K.look ?? 0) || now < (K.look ?? 0) - 1) { K.look = now + .1; safely("kit screens", kitScreens); if (K.dirty && now >= K.dirty) safely("save", K.save); }
});
on("reset", () => {
    if (!K.loaded) { K.loaded = true; safely("load", K.load); } for (const m of [...K.marks]) m.remove(); for (const c of [...K.coins]) c.remove(); for (const r of K.races) r.runs.clear(); K.look = 0; if (K.dirty) K.dirty = now;
    for (const p of people.values()) { const k = kitOf(p); K.endTour(p); Object.assign(k, { menu: undefined, ask: undefined, banner: undefined, card: 0, pull: undefined, frozen: false, width: undefined, held: undefined }); k.met.clear(); safely("glow", () => K.glow(p)); }
    for (const g of K.games) { g.counting = undefined; K.fresh(g); safely(`${g.id} reset`, () => g.onReset?.()); }
});
on("death", p => { const k = kitOf(p); if (k.tour) K.endTour(p); K.close(p); k.pull = undefined; });
on("chat", (p, line) => { const [word, ...rest] = line.trim().toLowerCase().split(/\s+/); if (word === "!help" || word === "!menu") { const here = K.here(p); if (p.alive) { if (here.length) K.open(p, here[0]); else K.list(p); } return true; } if (word === "!games") { if (p.alive) K.list(p); return true; }
    if (word === "!mode" && solo) { const g = K.games.find(q => q.id === rest[0]); if (!g) say(`!mode ${K.games.map(q => q.id).join(" ")}`); else if (!g.modes.some(m => m.id === rest[1])) say(`${g.id}: ${g.modes.map(m => m.id).join(" ")}`); else K.setMode(g, rest[1], p); return true; } });

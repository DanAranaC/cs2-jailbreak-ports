// Surf, Strafe jump and Decathlon: clock, splits, ghost, checkpoints, coins, pads and rounds in new modes. One engine (course) runs all three.
// The original triggers stay in charge: this file only listens to them. In the first mode with the first options nobody is moved, pushed or slowed.
const LOOK_ROOM = [0, 0, 36], flatten = v => Math.hypot(v[0], v[1]), swift = p => arr(p.pawn.GetAbsVelocity()), onTouch = (e, action) => (e.outHooks ??= []).push(["onstarttouch", action]);
const inAny = (p, boxes) => boxes.some(b => within(p, b)), COLORS = { Red: [255, 60, 60], Blue: [70, 130, 255] };
const ROUND_ABOUT = {
    trial: "Try again and again. The best time wins", coins: "Collect coins. A coin counts once until you finish. Finish = +5", out: "Every round the last players are out",
    relay: "Two teams, one runner each. Finish = the next one goes",
};

function course(def) {
    const c = { track: new Map(), places: [], marks: [], coins: [], pads: [], round: undefined, look: 0, ...def }, g = c.g = K.game({
        ...def.game, status: p => c.status(p), board: p => c.board(p), onMode: () => { c.stop("the mode was changed"); c.draw(); }, onOption: id => { if (["gravity", "pads", "cp"].includes(id)) { c.restart("The rules changed"); c.draw(); } }, onReset: () => c.reset(),
        actions: [{ id: "start", name: "Start a round", run: p => c.start(p) }, { id: "stop", name: "Stop the round", run: p => c.stop(`${playerName(p)} stopped it`, p) }, { id: "again", name: "Restart my run", any: true, run: p => c.again(p) }],
    });
    const race = c.race = K.race(g, { medals: def.medals ?? {}, ghost: () => g.opt.ghost && c.parts() <= 76 }), stages = c.stages.length;
    c.parts = () => { let n = 0; for (const m of K.marks) if (m.g === g) n += m.parts.length; return n; };
    const trackOf = p => { let t = c.track.get(p.slot); if (!t || t.p !== p) c.track.set(p.slot, t = { p, armed: false, run: false, stage: 0, top: 0, have: new Set(), peek: 0, away: 0 }); return t; };
    // the clock only gets a list of its own when the rules are changed, so that a record of the original stays a fair one
    c.key = () => `${c.diff}${g.mode === "back" ? " back" : ""}${g.opt.gravity !== 1 ? " g" + g.opt.gravity : ""}${g.opt.pads ? " pads" : ""}${g.opt.cp ? " cp" : ""}`;
    c.label = () => `${c.names[c.diff]}${g.mode === "back" ? " backwards" : ""}${g.opt.gravity !== 1 || g.opt.pads || g.opt.cp ? " with extras" : ""}`;
    c.drop = t => { if (t.run) race.stop(t.p); t.run = false; t.stage = 0; t.peek = 0; t.back = undefined; };
    c.home = (p, why) => { const t = trackOf(p), n = p.slot % c.spots.length; c.drop(t); movePlayer(p, c.spots[n], [0, c.yaw]); t.prev = undefined; t.armed = true; if (why) pop(p, why); };
    c.restart = why => { for (const t of c.track.values()) if (t.run && people.get(t.p.slot) === t.p) { if (c.playing(t.p)) c.home(t.p, why); else c.drop(t); } };      // a clock never goes on under other rules
    c.again = p => { const t = c.track.get(p.slot); if (!t?.run) return pop(p, "Your clock is not running"); const j = c.playing(p); if (j) { j.fails++; j.streak = 0; } c.home(p); };      // only for a run that began at the start: nobody leaves a cell with it
    c.reset = () => { c.track.clear(); c.places = []; c.marks = []; c.coins = []; c.pads = []; c.round = undefined; c.look = 0; c.diff = c.level(); };

    // ------------------------------------------------ things on the course
    c.draw = () => {
        for (const m of c.marks) m?.remove(); c.marks = []; c.diff = c.level(); c.coins = g.mode === "coins" ? c.coinList(c.diff) : []; c.pads = g.opt.pads ? c.padList(c.diff) : [];
        for (const q of c.pads) c.marks.push(q.floor ? K.arrow(g, q.from, q.to, 5, K.color.cyan) : K.ring(g, q.at, q.r, 4, K.color.cyan, q.way, 6));
        for (const q of c.coins) { const face = q.way.map(v => -v); c.marks.push(K.disc(g, q.at, 22, q.worth > 1 ? K.color.pink : K.color.yellow, face), K.disc(g, add(q.at, face), 12, K.color.white, face)); }
    };
    const through = (t, p, q) => { if (!t.prev) return false; const a = sub(t.prev, q.at), b = sub(add(p.at, LOOK_ROOM), q.at), m = dot(a, q.way), n = dot(b, q.way); if (m >= 0 || n < 0) return false; const k = m / (m - n); return len(a.map((v, i) => v + (b[i] - v) * k)) <= q.reach; };        // fast players move 50 units per tick: look at the whole way

    // ------------------------------------------------ one player
    c.begin = (t, p) => {
        const r = c.round, j = r?.join.get(p.slot); if (j && !j.out && (r.phase === "count" || j.wait)) return c.home(p, r.phase === "count" ? "Wait for GO!" : "Wait here for your turn");
        if (r?.open && !j) c.join(p); Object.assign(t, { run: true, stage: 0, top: 0, peek: 0, prev: undefined, back: undefined, pad: 0, same: 0, again: 0 }); race.begin(p, c.key(), c.label());
    };
    c.checkpoint = t => { t.again = t.same === t.stage ? t.again + 1 : 1; t.same = t.stage; if (t.again > 3 && t.stage > 1) { t.again = 0; return c.stages[t.stage - 2]; } return c.stages[t.stage - 1]; };       // three falls after the same one: a checkpoint further back, for more speed
    c.fail = p => {          // a trigger of the map sends the player back in this very tick, a checkpoint is set right after it
        const t = c.track.get(p.slot), j = c.playing(p); if (!t?.run) return; if (j) { j.fails++; j.streak = 0; }
        if (g.opt.cp && t.stage > 0) t.back = c.checkpoint(t); else if (!c.lava) pop(p, `Top speed ${Math.round(t.top)}. Try again`);
    };
    c.finished = (p, e) => {
        const t = c.track.get(p.slot), r = c.round, j = c.playing(p); if (!t?.run) { if (j) t.home = t.quiet = true; return !!j; } const top = Math.round(t.top), got = race.finish(p); t.run = false; t.armed = false; t.have.clear(); if (!got) return;
        K.banner(p, K.time(got.time), `${got.place === 1 ? "NEW RECORD!  " : ""}${got.medal ? got.medal + " medal  " : ""}top speed ${top}`, 4, got.place === 1 ? "Gold" : "Good");
        if (!j) { if (r || g.mode !== "normal") return; c.places.push([playerName(p), got.time]); if (c.places.length === 1) K.win(p, g, 1, `is the first in ${g.title}`); return; }
        t.home = t.quiet = true; safely(`${g.id} finish`, () => c.score(p, j, got.time)); return true;      // rounds bring everybody back to the start, the four places stay free
    };
    c.step = (t, p, n) => {  // the player reaches stage n
        const j = c.playing(p); t.stage = n; race.split(p, c.stages[n - 1].name); if (j) { j.far = Math.max(j.far, n); if (g.mode === "events") c.event(p, j, n); }
    };
    c.follow = p => {
        const t = trackOf(p), start = within(p, c.gate); if (t.home) { t.home = false; return c.home(p); }
        if (t.back) { const q = t.back; t.back = undefined; movePlayer(p, q.at, [0, q.yaw]); if (q.go) K.boost(p, q.go); t.prev = undefined; t.stage = c.stages.indexOf(q) + 1; pop(p, q.hint ?? "Checkpoint"); return; }
        if (start) { if (t.run) c.drop(t); t.armed = true; t.prev = undefined; t.away = 0; return c.gravity(t, p, false); }
        const inside = inAny(p, c.boxes); if (!inside) { t.armed = false; if (t.run && (t.away += tickTime) > .5) c.drop(t); t.prev = undefined; return c.gravity(t, p, false); } t.away = 0;
        if (t.armed && !t.run) { t.armed = false; c.begin(t, p); if (!t.run) return; } c.gravity(t, p, t.run); if (!t.run) return;
        const v = swift(p), speed = c.flat ? flatten(v) : len(v); t.speed = speed; t.top = Math.max(t.top, speed); if (t.prev && len(sub(t.prev, p.at)) > 400) t.prev = undefined;
        for (let n = stages; n > t.stage; n--) if (c.stages[n - 1].test(p.at)) { c.step(t, p, n); break; }
        for (const q of c.pads) if (now >= t.pad && (q.floor ? meets(p.box, q.box) : through(t, p, q))) { t.pad = now + .7; K.boost(p, q.push(v)); K.sound("whoosh", p); }
        const j = c.playing(p); if (j && g.mode === "coins") for (const q of c.coins) if (!t.have.has(q) && through(t, p, q)) { t.have.add(q); j.score += q.worth; pop(p, `+${q.worth}   ${j.score} points`); K.sound("coin", p); }
        if (j && g.mode === "back") c.peek(t, p, v); if (c.lava && (g.opt.cp || g.mode === "lava")) c.lava(t, p, j); t.prev = add(p.at, LOOK_ROOM);
    };
    c.gravity = (t, p, on) => { const want = on && g.opt.gravity !== 1 ? g.opt.gravity : undefined; if (t.pull === want) return; t.pull = want; K.pull(p, want); };
    c.peek = (t, p, v) => {  // backwards: the eyes may not look to where the player flies
        const fast = flatten(v); if (fast < 300) { t.peek = 0; return; } const yaw = p.pawn.GetEyeAngles().yaw * RAD, ahead = (Math.cos(yaw) * v[0] + Math.sin(yaw) * v[1]) / fast; if (ahead < .3) { t.peek = Math.max(0, t.peek - tickTime); return; }
        t.peek += tickTime; if (t.peek > .25 && now > (t.told ?? 0)) { t.told = now + 1; K.banner(p, "TURN AROUND", "Look back, not forward", .8, "Bad"); } if (t.peek > .9) { K.sound("wrong", p); c.playing(p).fails++; c.home(p, "You looked forward"); }
    };

    // ------------------------------------------------ rounds
    c.playing = p => { const j = c.round?.join.get(p.slot); return j && j.p === p && !j.out && c.round.phase === "run" ? j : undefined; };
    c.join = p => { const j = { p, name: playerName(p), score: 0, fails: 0, far: 0, streak: 0, best: 0, hearts: 3, away: 0 }; c.round.join.set(p.slot, j); return j; };
    const alive = r => [...r.join.values()].filter(j => !j.out), tellAll = (r, ...a) => K.banner([...r.join.values()].map(j => j.p).filter(p => people.get(p.slot) === p), ...a);
    c.start = by => {
        const list = K.all().filter(p => within(p, c.gate)); if (c.round) return pop(by, "A round is running. Stop it first"); if (c.closed?.()) return pop(by, "Open the cells first"); if (!list.length) return pop(by, "Players must stand at the start first");
        if (g.mode === "normal") { c.places = []; c.recall(); say(`${g.title}: get ready!`); return K.countdown(g, 3, () => c.open()); }
        if (["out", "relay"].includes(g.mode) && list.length < 2 && !solo) return pop(by, "This mode needs 2 players at the start");
        const r = c.round = { mode: g.mode, join: new Map(), phase: "count", open: ["trial", "coins", "back", "streak"].includes(g.mode), heat: 0, done: 0, first: new Map(), alone: list.length < 2, empty: 0, was: c.diff }; for (const p of list) { c.drop(trackOf(p)); trackOf(p).have.clear(); c.join(p); }
        if (g.mode === "relay") c.teams(r); say(`${g.title}, ${K.modeName(g)}: ${list.length} ${list.length === 1 ? "player" : "players"}`); c.draw(); c.heat(r);
    };
    c.heat = r => {          // one countdown and one race. Only "last man out" and the cup have more of them
        r.heat++; r.phase = "count"; r.done = 0; for (const j of alive(r)) { j.done = undefined; j.far = 0; j.wait = !!r.teams; const t = trackOf(j.p); if (t.run || !within(j.p, c.gate) && inAny(j.p, c.boxes)) c.home(j.p); }
        if (r.mode === "cup") { c.setLevel(["easy", "medium", "hard"][r.heat - 1]); tellAll(r, `ROUND ${r.heat} of 3`, c.names[["easy", "medium", "hard"][r.heat - 1]], 2); } if (r.teams) for (const team of r.teams) c.next(r, team, true);
        later(1.5, () => { if (c.round !== r) return; K.countdown(g, 3, () => { if (c.round !== r) return; r.phase = "run"; r.end = now + (["out", "cup"].includes(r.mode) ? c.heatTime : r.teams ? c.heatTime * 2 * r.legs : g.opt.time * 60); c.open(); }, alive(r).map(j => j.p)); }, "round");
    };
    c.score = (p, j, time) => {
        const r = c.round;
        if (r.mode === "trial" || r.mode === "back") { if (!j.time || time < j.time) { j.time = time; pop(p, "Your best time of this round"); } return; }
        if (r.mode === "coins") { j.score += 5; return pop(p, `Finish +5   ${j.score} points`); }
        if (r.mode === "streak") { j.streak++; if (j.streak > j.best) { j.best = j.streak; j.bestAt = now; if (K.record(g, "streak " + c.key(), p, j.best, false) === 1) pop(p, `Record: ${j.best} in a row`); else pop(p, `${j.best} in a row`); } return; }
        if (r.teams) { const team = r.teams.find(q => q.now === j); if (!team) return; team.leg++; if (team.leg >= r.legs) return c.end(r, j, team); c.next(r, team); return; }
        j.done = ++r.done; j.wait = true; if (r.mode === "events") c.event(p, j, stages + 1); if (r.mode === "cup") { const n = [5, 3, 2][j.done - 1] ?? 1; j.score += n; pop(p, `Place ${j.done}: +${n}`); } else pop(p, `Place ${j.done}`);
        if (j.done === 1 && ["events", "lava"].includes(r.mode)) { r.end = Math.min(r.end, now + 60); tellAll(r, `${j.name} is there!`, "60 seconds for the others", 2, "White"); }
    };
    c.event = (p, j, n) => { const r = c.round, last = n > stages; for (let k = (j.event ?? 0) + 1; k <= n; k++) { const place = (r.first.get(k) ?? 0) + 1; r.first.set(k, place); const points = (place > 3 ? 0 : 4 - place) * (last && k === n ? 2 : 1); j.score += points; if (points && k === n) { pop(p, `${last ? "Finish" : c.stages[n - 1].name}: place ${place}, +${points}`); K.sound("coin", p); } } j.event = Math.max(j.event ?? 0, n); };
    c.teams = r => {
        const all = [...r.join.values()], mixed = g.opt.teams === "mixed", guards = all.filter(j => j.p.team === 3), others = all.filter(j => j.p.team !== 3); let A = guards, B = others; if (mixed || !A.length || !B.length) { A = all.filter((_, i) => i % 2 === 0); B = all.filter((_, i) => i % 2); }
        r.teams = [["Red", A], ["Blue", B]].filter(([, list]) => list.length).map(([name, list]) => ({ name, list, leg: 0, turn: -1 })); r.legs = Math.max(A.length, B.length, r.alone ? 2 : 1); for (const team of r.teams) for (const j of team.list) { j.team = team; j.wait = true; K.glow(j.p, COLORS[team.name]); pop(j.p, `You are in team ${team.name}`); }
    };
    c.next = (r, team, quiet) => {   // the next runner of a team. A small team runs more often, so both have the same number of runs
        const list = team.list.filter(j => !j.out); if (!list.length) return; team.turn++; if (team.now) team.now.wait = true; const j = team.now = list[team.turn % list.length]; j.wait = false; K.banner(j.p, quiet ? "YOU START" : "GO!", `Run ${team.leg + 1} of ${r.legs} for team ${team.name}`, 2, "Good"); if (!quiet) K.sound("go", j.p);
    };
    c.leave = (r, j) => { j.out = true; j.left = true; K.glow(j.p); if (j.team?.now === j) c.next(r, j.team); };
    c.watch = () => {        // ten times a second: who is still there, is the round over?
        if (c.level() !== c.diff) { const r = c.round; c.restart("Other ramps now"); c.draw(); if (r && r.mode !== "cup") say(`${g.title}: now ${c.names[c.diff]}`); }
        const r = c.round; if (!r) return; for (const j of alive(r)) { const p = j.p, here = people.get(p.slot) === p && p.alive; j.away = here && (p.kit?.tour || within(p, c.gate) || inAny(p, c.boxes) || c.track.get(p.slot)?.home) ? 0 : j.away + .1; if (!here || j.away > 5 && !r.open) c.leave(r, j); }
        const list = alive(r); r.empty = list.some(j => j.away < 5) ? 0 : r.empty + .1; if (!list.length || r.empty > 3) return c.stop("nobody is left"); if (r.phase !== "run") return; const over = now >= r.end;
        if (r.teams) { const left = r.teams.filter(q => q.list.some(j => !j.out)); if (left.length < r.teams.length) return c.end(r, left[0].now, left[0]); if (over) { const [a, b] = [...r.teams].sort((x, y) => y.leg - x.leg); return !b || a.leg === b.leg ? c.stop(b ? "time is over, both teams are equal" : "time is over") : c.end(r, a.now, a); } return; }
        if (r.mode === "out") return c.cut(r, list, over); const active = list.filter(j => !j.done);
        if (r.mode === "cup") { if (over || !active.length) { if (r.heat < 3) return c.heat(r); c.end(r, c.rank(r)[0]); } return; }
        if (over || ["events", "lava"].includes(r.mode) && !active.length) c.end(r, c.rank(r)[0]);
    };
    c.cut = (r, list, over) => {      // last man out: a quarter of the players, at least one
        if (list.length < 2 && !r.alone) return c.end(r, list[0]); const active = list.filter(j => !j.done), many = Math.max(1, Math.floor(list.length / 4)); if (r.alone) { if (!active.length) c.end(r, list[0]); else if (over) c.stop("time is over"); return; }
        if (!over && active.length > many) return; const back = [...active].sort((a, b) => a.far - b.far || b.fails - a.fails), equal = over && !r.done && back.every(j => j.far === back[0].far); if (equal) { if ((r.again = (r.again ?? 0) + 1) > 2) return c.stop("nobody can win this one"); tellAll(r, "AGAIN", "Nobody was better", 2, "White"); return c.heat(r); }
        for (const j of back.slice(0, many)) { j.out = true; say(`${j.name} is out`); K.banner(j.p, "YOU ARE OUT", `${list.length - many} players go on`, 3, "Bad"); K.sound("lose", j.p); } if (alive(r).length < 2) return c.end(r, alive(r)[0]); c.heat(r);
    };
    const good = { trial: j => (j.time ? 1e4 - j.time : 0), back: j => (j.time ? 1e4 - j.time : 0), lava: j => (j.done ? 1e3 - j.done : 0), streak: j => j.best - (j.bestAt ?? 0) / 1e7 }, value = (r, j) => good[r.mode]?.(j) ?? j.score;
    c.rank = r => [...r.join.values()].filter(j => !j.left).sort((a, b) => value(r, b) - value(r, a) || (a.done ?? 99) - (b.done ?? 99) || a.fails - b.fails);
    const show = (r, j) => (r.mode === "trial" || r.mode === "back" ? (j.time ? K.time(j.time) : "no time") : r.mode === "out" ? (j.out ? "out" : j.done ? `place ${j.done}` : "in") : r.mode === "lava" ? (j.done ? `place ${j.done}` : `${j.hearts} lives`) : r.mode === "streak" ? `${j.best} in a row` : `${j.score} points`);
    c.end = (r, j, team) => {
        if (!j || !team && r.mode !== "out" && !(value(r, j) > 0)) return c.stop("time is over, nobody won"); const p = j.p, how = team ? `wins the relay with team ${team.name}` : r.mode === "out" ? `is the last one left in ${g.title}` : `wins ${g.title}, ${K.modeName(g)}, with ${show(r, j)}`; c.clear();
        tellAll(r, team ? `TEAM ${team.name.toUpperCase()} WINS` : `${j.name} WINS`, r.mode === "out" || team ? "" : show(r, j), 4); if (people.get(p.slot) === p) K.win(p, g, r.alone ? 1 : 3, how); else say(`${j.name} ${how}`);
        if (team) for (const q of team.list) if (q !== j && !q.out) { K.banner(q.p, "YOU WIN", `Team ${team.name}`, 3, "Good"); emit("win", q.p, g, 2); }
    };
    c.clear = () => { const r = c.round; c.round = undefined; K.stopCountdown(g); if (!r) return; for (const j of r.join.values()) if (people.get(j.p.slot) === j.p && r.teams) K.glow(j.p); for (const t of c.track.values()) { t.have.clear(); if (t.run) c.drop(t); } if (r.mode === "cup" && r.was !== c.level()) c.setLevel(r.was); };
    c.stop = (why, by) => { if (!c.round) { if (g.counting) { K.stopCountdown(g); return; } if (by) pop(by, "No round is running"); return; } c.clear(); say(`${g.title}: the round ended, ${why}`); };

    // ------------------------------------------------ screens
    c.left = r => (r.phase === "count" ? "get ready" : `${Math.max(0, Math.ceil(r.end - now))} s left`);
    c.status = p => {
        const t = c.track.get(p.slot), r = c.round, j = r?.join.get(p.slot), more = r ? c.left(r) : ""; if (t?.run) { const s = race.status(p); return s && { big: `${s.big}    ${Math.round(t.speed ?? 0)}`, small: `top ${Math.round(t.top)}   ${j && g.mode === "coins" ? `${j.score} points   ` : ""}${j && g.mode === "lava" ? `${j.hearts} lives   ` : ""}${more || s.small}`, part: t.stage / (stages + 1) }; }
        if (j && !j.out) return { big: r.phase === "count" ? "GET READY" : j.done ? `PLACE ${j.done}` : j.wait ? "WAIT" : "GO!", small: `${K.modeName(g)}   ${more}` }; if (r) return { big: K.modeName(g), small: more };
        if (within(p, c.gate)) { const [best] = K.top(g, c.key()); return { big: c.label(), small: best ? `Record ${K.time(best[1])}  ${best[0]}` : "The clock starts when you go" }; }
    };
    c.board = p => {
        const r = c.round; if (!r) return c.places.length ? { title: "FINISHED", lines: c.places.slice(0, 8).map(([n, s], i) => `${i + 1}  ${K.time(s)}  ${n}`) } : undefined;
        if (r.teams) return { title: `RELAY: ${r.legs} RUNS`, lines: r.teams.flatMap(q => [`${q.name}: ${q.leg} done`, `   now: ${q.now?.name ?? ""}`]) }; return { title: K.modeName(g).toUpperCase(), lines: c.rank(r).slice(0, 8).map(j => `${show(r, j)}  ${j.name}`) };
    };
    // the map tells who finished, who failed and when a guard starts again
    output(c.win, "onstarttouch", (e, p) => (p?.person ? c.finished(p, e) : undefined)); output(c.win, "onendtouch", (e, p) => { const t = c.track.get(p?.slot); if (!t?.quiet) return; t.quiet = false; return true; }); before(c.counter, "setvalue", () => { c.places = []; }); for (const e of c.fails()) onTouch(e, (_, p) => { if (p?.person) c.fail(p); });
    on("tick", () => {
        for (const p of people.values()) { if (!p.alive || p.kit?.tour) continue; const t = c.track.get(p.slot); if (t?.armed || t?.run || t?.back || t?.home || t?.pull !== undefined || within(p, c.gate)) c.follow(p); }
        if (now >= c.look || now < c.look - 1) { c.look = now + .1; safely(`${g.id} round`, c.watch); }
    });
    on("death", p => { const t = c.track.get(p.slot); if (t) { c.drop(t); t.pull = undefined; t.armed = false; t.home = false; } });
    on("chat", (p, line) => { if (line.trim().toLowerCase() !== "!r" || !c.track.get(p.slot)?.run) return; c.again(p); return true; });
    c.diff = "easy"; Object.assign(g, { stages: c.stages, spots: c.spots }); return c;      // for the tests
}
const GRAVITY = { id: "gravity", name: "Gravity", values: [[1, "normal"], [.7, "low"], [.45, "moon"]] }, GHOST = { id: "ghost", name: "Ghost of the best run", values: [[true, "on"], [false, "off"]] }, TIME = { id: "time", name: "Time of a round", values: [[3, "3 minutes"], [5, "5 minutes"], [2, "2 minutes"]] };
const CHECK = { id: "cp", name: "Checkpoints", values: [[false, "off"], [true, "on"]] }, TEAMS = { id: "teams", name: "Relay teams", values: [["mixed", "mixed"], ["sides", "guards against prisoners"]] }, pad = (name, yes) => ({ id: "pads", name, values: [[false, "off"], [true, yes]] });
const BUTTONS_OF_KIT = ["Start a round (menu): 3, 2, 1, GO for all at the start.", "Restart my run, or !r in the chat: back to the start.", "Checkpoints on: a fall costs time, not the whole run.", "Runs with extras have their own records."];

// ================================================================ SURF
// Points on the ridge of the ramps [stage, x, y, z, way x, way y]. Coins hang beside the ridge, where the body of a surfer is. From tests/surf_course/ramps.py
const RIDGE = {
    all: [[0, -608, 3676, -108, 0, 1, 1], [0, -608, 4000, -160, 0, 1, 1], [1, 162, 4832, -647, 1, 0, -1], [1, 420, 4832, -672, 1, 0, -1], [1, 1240, 4832, -684, 1, 0, 1], [2, 2368, 6050, -1223, 0, 1, 1], [2, 2368, 6330, -1248, 0, 1, 1], [5, 200, 4808, -2152, -1, 0, 1], [5, -600, 4808, -2224, -1, 0, -1], [5, -1000, 4808, -2224, -1, 0, -1]],
    easy: [[3, 2368, 7084, -1825, 0, -1, -1], [3, 2368, 6300, -1824, 0, -1, -1], [3, 2368, 5400, -1824, 0, -1, -1], [4, 1800, 4820, -1824, -1, 0, 1], [4, 1200, 4820, -1824, -1, 0, 1], [6, -800, 5632, -2368, 1, 0, 1], [6, 200, 5632, -2368, 1, 0, 1], [7, 1000, 6656, -2592, -1, 0, -1], [7, 500, 6656, -2592, -1, 0, -1], [7, -600, 6656, -2848, -1, 0, 1]],
    hard: [[3, 2368, 7240, -1824, 0, -1, -1], [3, 2368, 6656, -1824, 0, -1, 1], [3, 2368, 5888, -1728, 0, -1, -1], [3, 2368, 5120, -1664, 0, -1, 1], [4, 1427, 4808, -1977, -1, 0, 1], [4, 900, 4808, -1984, -1, 0, 1], [6, -450, 5632, -2288, 1, 0, 1], [6, 700, 5632, -2368, 1, 0, -1], [7, 600, 6656, -3794, -1, 0, 1], [7, -300, 6656, -3794, -1, 0, 1]],
};
const beside = ([, x, y, z, wx, wy], side, away, up) => [x - wy * side * away, y + wx * side * away, z - 1.17 * away + up];
const rampCoins = d => [...RIDGE.all, ...RIDGE[d === "hard" ? "hard" : "easy"]].map((q, i) => { const far = i % 3 === 1; return { at: beside(q, q[6], far ? 125 : 70, 52), way: [q[4], q[5], 0], reach: 62, worth: far ? 3 : 1 }; });
const faster = add2 => v => { const n = len(v) || 1; return n > 3000 ? v : v.map(q => q * (n + add2) / n); };
const rampRings = d => { const own = RIDGE[d === "hard" ? "hard" : "easy"]; return [RIDGE.all[3], own[4], own[6]].map(q => ({ at: [q[1], q[2], q[3] - 20], way: [q[4], q[5], 0], r: 200, reach: 260, push: faster(250) })); };
// A checkpoint puts the player beside the ridge, with a speed that a normal run has at this height (it comes from the fall: sqrt(2 g h), with some loss)
const onRamp = (name, test, easy, hard = easy) => ({
    name, test, hint: "Checkpoint: hold A into the ramp", get at() { return beside([0, ...this.ramp], -1, 40, 26); }, get ramp() { return surf.diff === "hard" ? hard : easy; }, get yaw() { return Math.atan2(this.ramp[4], this.ramp[3]) / RAD; },
    get go() { const [, , z, x, y, down = 0] = this.ramp, speed = Math.min(1600, .85 * Math.sqrt(1600 * (240 - z))); return [x * speed, y * speed, down * speed]; },
});
const surf = course({
    names: { super: "Super easy", easy: "Easy", hard: "Hard" }, level: () => (named("surf_supereasyramp")[0].on ? "super" : named("surf_hardramp").find(e => e.c === "func_brush").on ? "hard" : "easy"), medals: { super: [20, 26, 40], easy: [21, 27, 42], hard: [24, 31, 48] },
    gate: [-960, 2700, 230, -224, 3031, 420], yaw: 90, spots: [-700, -610, -520, -430, -340].flatMap(x => [2840, 2760].map(y => [x, y, 238])), boxes: [[-960, 3031, -840, -192, 5088, 520], [-224, 4352, -1610, 1857, 5088, -384], [1856, 4352, -2150, 2880, 7936, -384], [-1250, 4352, -2660, 1857, 6113, -1600], [-2272, 6080, -4740, 1857, 7170, -2100]],
    stages: [
        onRamp("Ramp 2", ([x, y, z]) => y > 4352 && x > 940 && z < -384 && z > -1600, [980, 4832, -680, 1, 0]), onRamp("The big hall", ([x, y, z]) => x > 1880 && y > 5400 && z < -900 && z > -1600, [2368, 6260, -1248, 0, 1.1], [2368, 5560, -975, 0, 1, -.35]),
        onRamp("The turn", ([x, y, z]) => x > 1880 && z < -1610 && z > -2140, [2368, 6950, -1824, 0, -1], [2368, 7560, -1780, 0, -1, -.2]), onRamp("Ramp 5", ([x, y, z]) => x < 1850 && y < 5120 && z < -1610 && z > -2650, [1427, 4820, -1824, -1, 0], [1180, 4808, -1984, -1, 0]),
        onRamp("The low ramps", ([x, y, z]) => x < 440 && y < 5120 && z < -1700 && z > -2650, [380, 4808, -2152, -1, 0]), onRamp("Way back", ([x, y, z]) => x < 1850 && y > 5400 && y < 6080 && z < -1700 && z > -2650, [-760, 5632, -2368, 1, 0], [-690, 5632, -2288, 1, 0]),
        onRamp("Last hall", ([x, y, z]) => x < 1850 && y > 6112 && z < -2144, [1000, 6656, -2592, -1, 0], [1440, 6656, -3535, -1, 0, -.5]),
    ],
    win: "surf_winner_teleport", counter: "surf_winners", fails: () => [ENTS[2083], ENTS[2080]], coinList: rampCoins, padList: rampRings, heatTime: 75,
    recall: () => { post(now, "surf_recall_relay", "trigger", ""); post(now, "surf_closegate", "trigger", ""); }, open: () => post(now, "surf_opengate", "trigger", ""),
    game: {
        id: "surf", title: "SURF", goal: "Slide down the ramps to the end. Do not touch the lava.", area: [[-960, 2080, 230, 62, 3031, 560], [-960, 3031, -840, -192, 5088, 520], [-224, 4352, -1610, 1857, 5088, -384], [1856, 4352, -2150, 2880, 7936, -384], [-1250, 4352, -2660, 1857, 6113, -1600], [-2272, 6080, -4740, 1857, 7170, -2100]],
        help: [
            ["How to surf", "Jump on the side of a ramp, not on its top.", "Ramp on your left: hold A. Ramp on your right: hold D.", "Never press W or S. Do not jump on the ramp.", "Look along the ramp and turn the mouse slowly.", "At the end of a ramp let go and fly to the next one.", "Turn a little to the ramp = up. Turn away = down, faster.", "Fall in the lava: back to the start."],
            ["Buttons on the wall", "Super easy, Easy, Hard: other ramps, all go to the start.", "Gate: opens and closes the start.", "Recall: all back to the start, places are free again.", "Damage 0, 5, 10: health that the lava takes.", "The first 4 players get the places on the stairs."],
            ["Clock and rounds", ...BUTTONS_OF_KIT, "Speed rings: fly through a blue ring to go faster.", "Coins: yellow 1 point, pink 3 points."],
        ],
        modes: [{ id: "normal", name: "Original", about: "The first 4 at the end get the places" }, { id: "trial", name: "Time trial", about: ROUND_ABOUT.trial }, { id: "coins", name: "Coin run", about: ROUND_ABOUT.coins }, { id: "out", name: "Last man out", about: ROUND_ABOUT.out }, { id: "relay", name: "Team relay", about: ROUND_ABOUT.relay }, { id: "back", name: "Backwards surf", about: "Look back while you surf. Look forward = start again" }],
        options: [GRAVITY, pad("Speed rings", "on"), CHECK, GHOST, TIME, TEAMS], recordLines: () => [K.topLine(surf.g, "super", "Super easy"), K.topLine(surf.g, "easy", "Easy"), K.topLine(surf.g, "hard", "Hard"), K.topLine(surf.g, surf.diff + " back", "Backwards")],
        tour: [{ at: [-608, 2700, 420], look: [-608, 3400, 60], text: "The start. Walk off the edge to the left or right side of the ramp.", time: 5 }, { at: [-608, 3300, 330], look: [-480, 4100, -200], text: "Slide on the side. Hold A or D into the ramp, no W.", time: 5 }, { at: [-120, 4980, -430], look: [1200, 4832, -760], text: "Fly over and land on the side of the next ramp.", time: 5 }, { at: [2700, 4700, -700], look: [2368, 7000, -1300], text: "The big hall: the ramps go down to the far wall.", time: 5 }, { at: [2700, 7300, -1660], look: [2368, 5200, -1900], text: "Turn at the wall and surf the way back.", time: 5 }, { at: [600, 6900, -2300], look: [-2200, 6656, -3250], text: "The last hall. The end is on the far wall.", time: 5 }],
    },
});

// ================================================================ STRAFE JUMP
// A shaft of 512 x 512, 12288 deep. Plates close one or two of its four corners. Corners: 0 = south west, 1 = north west, 2 = north east, 3 = south east
const CORNER = [[-3648, 2464], [-3648, 2720], [-3392, 2720], [-3392, 2464]], MEDIUM = [[-288, 0], [-832, 1], [-1376, 2], [-1920, 3], [-2472, 0], [-3016, 1], [-3560, 2], [-4104, 3], [-5160, 3], [-6728, 0], [-8296, 1], [-9864, 2]];
const PLATES = { easy: [[-328, 0], [-1384, 1], [-2440, 2], [-3496, 3], [-5032, 0], [-7624, 1], [-10216, 2]], medium: MEDIUM, hard: MEDIUM.map(([z, a], i) => (i < 8 ? [z, a] : [z, ...[[3, 1, 2], [0, 2, 3], [1, 3, 0], [2, 0, 1]][i - 8]])) };
const freeAt = ([, ...shut]) => [(shut[0] + 2) % 4, (shut[0] + 3) % 4, (shut[0] + 1) % 4].filter(q => !shut.includes(q)), DOWN = [0, 0, -1];      // the opposite corner first
const shaftStage = (name, deep, i) => ({ name, get at() { const z = strafe.diff === "easy" ? [-2440, -5032, -7624][i] : [-2472, -5160, -8296][i], row = PLATES[strafe.diff].find(q => q[0] === z); return [...CORNER[freeAt(row)[0]], z - 140]; }, yaw: 90, go: [0, 0, -900], hint: "Checkpoint: keep moving", test: ([x, y, z]) => z < deep });
const strafe = course({
    names: { easy: "Easy", medium: "Medium", hard: "Hard" }, level: () => (named("strafe_hardbrushes")[0].on ? "hard" : named("strafe_mediumbrushes")[0].on ? "medium" : "easy"), setLevel: d => post(now, `strafe_${d}_relay`, "trigger", ""), closed: () => !named("strafe_hard_relay")[0].on,
    gate: [-3776, 2849, -4, -3256, 3120, 130], yaw: 270, spots: [-3680, -3600, -3520, -3440, -3360].flatMap(x => [2912, 2990].map(y => [x, y, 2])), boxes: [[-3776, 2336, -12290, -3264, 2849, 140]],
    stages: [shaftStage("Part 2", -2560, 0), shaftStage("Part 3", -5250, 1), shaftStage("Part 4", -8380, 2)],
    win: "strafe_jump_win_teleport", counter: "strafe_winners", fails: () => ["strafe_jump_easy_fail_teleport", "strafe_jump_medium_fail_teleport", "strafe_jump_hard_fail_teleport", "strafe_jump_fail_teleport"].flatMap(named), heatTime: 60,
    coinList: d => PLATES[d].flatMap(row => freeAt(row).slice(0, 2).map((q, i, all) => ({ at: [...CORNER[q], row[0] - 60], way: DOWN, reach: 85, worth: i === 0 && all.length > 1 ? 3 : 1 }))),
    padList: d => PLATES[d].slice(-3, -1).map(row => ({ at: [...CORNER[freeAt(row)[0]], row[0] + 500], way: DOWN, r: 115, reach: 150, push: v => [v[0], v[1], v[2] * .3] })), recall: () => post(now, "strafe_winners", "setvalue", "1"), open: () => { },
    game: {
        id: "strafe", title: "STRAFE JUMP", goal: "Fall to the bottom. Do not land on the plates.", area: [[-3776, 2336, -12290, -3264, 2849, 512], [-3776, 2849, -4, -3256, 3120, 230], [-3776, 2849, 230, -3600, 3120, 512]],
        help: [
            ["How to strafe", "Jump into the shaft and look down.", "Plates close one part of the shaft. Move around them.", "Hold D and move the mouse right, or A and mouse left.", "No W in the air: it makes you slow.", "You fall faster and faster, so move early.", "The end is the hole in the middle of the floor.", "Hit a plate: back to the start."],
            ["Buttons on the wall", "Easy: 7 plates. Medium: 12 plates. Hard: bigger plates.", "Damage 0, 5, 10: health that a plate takes.", "Reset: the 4 places of the winners are free again.", "They only work after the cells are open."],
            ["Clock and rounds", ...BUTTONS_OF_KIT, "Slow rings: a blue ring brakes your fall.", "Coins: yellow 1 point, pink 3 points."],
        ],
        modes: [{ id: "normal", name: "Original", about: "The first 4 at the bottom get the places" }, { id: "streak", name: "Streak", about: "Finish again and again. One fail breaks your streak" }, { id: "coins", name: "Coin run", about: ROUND_ABOUT.coins }, { id: "out", name: "Last man out", about: ROUND_ABOUT.out }, { id: "cup", name: "Cup", about: "3 rounds: easy, medium, hard. Places give 5, 3, 2, 1" }],
        options: [GRAVITY, pad("Slow rings", "on"), CHECK, GHOST, TIME], recordLines: () => [K.topLine(strafe.g, "easy", "Easy"), K.topLine(strafe.g, "medium", "Medium"), K.topLine(strafe.g, "hard", "Hard"), K.topLine(strafe.g, "streak " + strafe.diff, `Streak, ${strafe.names[strafe.diff]}`, String)],
        tour: [{ at: [-3520, 3080, 150], look: [-3520, 2640, -40], text: "The start: jump into the shaft.", time: 4 }, { at: [-3420, 2700, -60], look: [-3640, 2470, -330], text: "Plates close one corner. Move to a free corner.", time: 5 }, { at: [-3420, 2440, -900], look: [-3600, 2700, -1384], text: "The next plate is in another corner. Look down all the time.", time: 5 }, { at: [-3700, 2400, -11300], look: [-3520, 2592, -12280], text: "The end is the hole in the middle of the floor.", time: 5 }],
    },
});

// ================================================================ DECATHLON
const LAVA = named("decathlon_damage").filter(e => e.c === "trigger_hurt"), stop = (name, at, yaw, test) => ({ name, at, yaw, test });
const deca = course({
    names: { easy: "Decathlon" }, level: () => "easy", medals: { easy: [60, 90, 150] }, flat: true, gate: [860, 704, -5, 1144, 960, 140], yaw: 0, spots: [960, 1000, 1040].flatMap(x => [760, 832, 904].map(y => [x, y, 3])), boxes: [[1143, 704, -8, 2592, 960, 740], [2336, 960, -40, 2592, 1728, 740], [1063, 1472, -40, 2592, 1728, 740]],
    stages: [
        stop("Hurdles", [1660, 832, 2], 0, ([x, y, z]) => x > 1632 && y < 960 && z < 200), stop("Ladders", [1915, 832, 642], 0, ([x, y, z]) => x > 1765 && y < 960 && z > 636), stop("Slide wall", [2440, 832, 514], 90, ([x, y, z]) => x > 2336 && y < 965 && z > 508), stop("Two walls", [2544, 1344, 514], 90, ([x, y, z]) => x > 2470 && y > 1312 && y < 1376 && z > 508),
        stop("Small blocks", [2304, 1600, 642], 180, ([x, y, z]) => x < 2338 && x > 2230 && y > 1472 && z > 600), stop("Ski", [1870, 1613, 130], 180, ([x, y, z]) => x < 1910 && x > 1540 && y > 1472 && z > 120 && z < 190), stop("Hops", [1520, 1545, 129], 180, ([x, y, z]) => x < 1537 && y > 1472 && z > 120), stop("Low roof", [1328, 1560, 130], 180, ([x, y, z]) => x < 1361 && y > 1472 && z > 120),
    ],
    win: "decathlon_winner_tp", counter: "decathlon_winners", fails: () => [ENTS[2006], ENTS[2009], ENTS[2011]], coinList: () => [], heatTime: 180,
    padList: () => [[[1220, 832, 1], [1340, 832, 1]], [[1450, 832, 1], [1545, 832, 1]], [[1352, 1600, 129], [1304, 1600, 129]]].map(([a, b]) => { const w = unit(sub(b, a)); return { floor: true, from: a, to: b, box: [Math.min(a[0], b[0]), a[1] - 60, a[2] - 2, Math.max(a[0], b[0]), a[1] + 60, a[2] + 20], push: v => add(v, w.map(q => q * Math.max(0, Math.min(250, 480 - dot(v, w))))) }; }),
    recall: () => { post(now, "decathlon_winners", "setvalue", "1"); post(now, "decathlon_recall_tp", "enable", ""); post(now + .1, "decathlon_recall_tp", "disable", ""); post(now, "decathlon_gate", "enable", ""); }, open: () => post(now, "decathlon_gate", "disable", ""),
    lava(t, p, j) {          // looks by itself: with damage 0 the trigger of the map is off
        if (now < (t.burn ?? 0) || !LAVA.some(e => e.d.h.some(([b]) => meets(p.box, b)))) return; t.burn = now + 1; const lives = j && deca.g.mode === "lava"; if (j) j.fails++; if (lives) { j.hearts--; K.sound("lose", p); }
        if (lives && j.hearts <= 0) { j.out = true; t.home = true; say(`${j.name} burned: no lives left`); K.banner(p, "NO LIVES LEFT", "", 3, "Bad"); return; } if (lives) K.banner(p, `${j.hearts} ${j.hearts === 1 ? "LIFE" : "LIVES"} LEFT`, "Do not touch the lava", 2, "Bad"); if (t.stage) t.back = deca.checkpoint(t); else t.home = true;
    },
    game: {
        id: "decathlon", title: "DECATHLON", goal: "One long course with many small sports. Be the first.", area: [[1056, 704, -40, 2592, 960, 740], [2336, 960, -40, 2592, 1728, 740], [1063, 1472, -40, 2592, 1728, 740], [544, 1370, -5, 783, 1728, 230], [784, 704, -5, 1056, 960, 230]],
        help: [
            ["The course", "Hurdles: jump, and hold crouch in the air.", "Ladders: go under the wall and climb to the top.", "Slide wall: surf it, hold D. The lava is below you.", "Two walls: jump around them over the lava.", "Small blocks: jump from block to block to the top.", "Ski: slide down, go around the walls on it."],
            ["The course, part 2", "Hops: keep jumping. Hold the jump key.", "Stay on a small block too long and you go back.", "Low roof: jump and hold crouch.", "Long jump: run and jump from the edge.", "In the lava? Climb the ladder and go on."],
            ["Buttons and rounds", "Start opens the gate, Stop closes it, Recall: all back.", "Damage 0, 5, 10: health that the lava takes.", ...BUTTONS_OF_KIT, "Speed pads: run over a blue arrow."],
        ],
        modes: [{ id: "normal", name: "Original", about: "The first 4 at the end get the places" }, { id: "events", name: "All events", about: "The first 3 of each part get 3, 2, 1 points. The end: double" }, { id: "lava", name: "Three lives", about: "Every touch of the lava costs a life. First at the end wins" }, { id: "trial", name: "Time trial", about: ROUND_ABOUT.trial }, { id: "relay", name: "Team relay", about: ROUND_ABOUT.relay }],
        options: [GRAVITY, pad("Speed pads", "on"), CHECK, GHOST, { ...TIME, values: [[5, "5 minutes"], [8, "8 minutes"], [3, "3 minutes"]] }, TEAMS], recordLines: () => [K.topLine(deca.g, "easy", "Best run"), K.topLine(deca.g, "easy pads", "With speed pads"), K.topLine(deca.g, "easy cp", "With checkpoints")],
        tour: [{ at: [1100, 832, 180], look: [1500, 832, 20], text: "Hurdles: jump, and hold crouch in the air.", time: 5 }, { at: [1860, 940, 230], look: [1729, 832, 430], text: "Ladders: under the wall, then up and up.", time: 5 }, { at: [2540, 760, 690], look: [2000, 860, 560], text: "Slide wall: surf it. Lava below.", time: 5 }, { at: [2420, 1000, 700], look: [2500, 1400, 520], text: "Jump around the walls, then over the small blocks.", time: 5 }, { at: [2300, 1500, 705], look: [2000, 1620, 300], text: "Ski down. The walls on it send you back.", time: 5 }, { at: [1780, 1500, 240], look: [1400, 1620, 130], text: "Hops, low roof and the long jump to the end.", time: 5 }],
    },
});

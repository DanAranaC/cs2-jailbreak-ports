// Backwards race, the three climbs and the games of the cells: tutorials, clocks, records and new modes. The original logic stays as it is, this file only watches it.
const RED = [255, 60, 60], BLUE = [70, 120, 255], TEAMS = ["RED", "BLUE"], PLACES3 = ["1st", "2nd", "3rd"];
const grounded = p => !!p.pawn.GetGroundEntity(), holds = (p, ...keys) => keys.some(k => p.pawn.IsInputPressed(CSInputs[k]));
const stopRuns = race => { for (const slot of [...race.runs.keys()]) if (people.has(slot)) race.stop(people.get(slot)); };       // other rules in the middle of a run: it would be a wrong record
const isThere = p => people.get(p.slot) === p && p.alive;

// ---------------------------------------------------------------- a game with a start, places, lives, teams and an end. Used by the backwards race and the climbs
// rules: ready() -> text = can not start, spot(p, i) puts everybody at the start, wait(e) before GO, go(), tick(e) for each active player, late() at the end of the time, lines(), clean()
function match(g, rules) {
    const m = { g, on: "", list: new Map(), place: 0, start: 0, score: [0, 0] };
    m.of = p => (m.on ? m.list.get(p.slot) : undefined); m.active = () => [...m.list.values()].filter(e => !e.out && !e.done); m.run = p => { const e = m.of(p); return e && e.p === p && !e.out && !e.done ? e : undefined; };
    m.begin = by => {
        m.stop(); const no = rules.ready?.(); if (no) return pop(by, no); const list = (solo ? K.players(g) : K.players(g, 2)).filter(p => !kitOf(p).tour && rules.joins(p)); if (!list.length) return pop(by, "No prisoner is here");
        Object.assign(m, { on: "count", place: 0, score: [0, 0], start: now, last: undefined }); m.list.clear(); list.forEach((p, i) => { m.list.set(p.slot, { p, n: i, fails: 0, points: 0, team: i % 2, seen: now }); rules.spot(p, i); if (g.mode === "teams") K.glow(p, i % 2 ? BLUE : RED); });
        m.need = Math.max(1, Math.min(3, Math.floor(list.length / 2))); say(`${g.title}: ${K.modeName(g)} with ${list.length} player${list.length > 1 ? "s" : ""}!`);
        K.countdown(g, 3, () => { if (m.on !== "count") return; m.on = "run"; m.start = now; rules.go?.(); }, list);
    };
    m.stop = why => { if (!m.on) return; m.on = ""; K.stopCountdown(g); for (const e of m.list.values()) if (people.get(e.p.slot) === e.p && e.p.pawn?.IsValid()) { K.glow(e.p); rules.free?.(e.p); } m.list.clear(); rules.clean?.(); K.clean(g); if (why) say(`${g.title}: ${why}`); };
    m.out = (p, why) => { const e = m.run(p); if (!e) return; e.out = true; m.last = e; K.glow(p); rules.free?.(p); K.banner(p, "OUT", why, 3, "Bad"); K.sound("lose", p); };
    m.win = (list, text) => { m.stop(); for (const p of list) if (isThere(p)) K.win(p, g, 3, text); if (!list.length) say(`${g.title}: nobody wins`); };
    m.team = t => { const list = [...m.list.values()].filter(e => e.team === t).map(e => e.p).filter(isThere); m.stop(`team ${TEAMS[t]} wins!`); for (const p of list) { K.banner(p, "YOUR TEAM WINS", "", 4, "Good"); K.sound("win", p); emit("win", p, g, 2); } };
    m.finish = p => {
        const e = m.run(p); if (!e || m.on !== "run") return; e.done = ++m.place; K.glow(p); rules.free?.(p);
        if (g.mode === "teams") { say(`${playerName(p)} is there! ${TEAMS[e.team]}: ${++m.score[e.team]} of ${m.need}`); if (m.score[e.team] >= m.need) m.team(e.team); return; }
        if (e.done <= 3) K.win(p, g, 4 - e.done, `is ${PLACES3[e.done - 1]} in ${g.title}`); if (e.done >= 3) m.stop("the first three are there");
    };
    m.late = () => { if (g.mode === "teams" && m.score[0] !== m.score[1]) return m.team(m.score[0] > m.score[1] ? 0 : 1); if (rules.late?.()) return; m.stop("time is up"); };
    m.tick = () => {
        if (!m.on) return;
        for (const [slot, e] of [...m.list]) { if (!isThere(e.p)) { if (!e.done && !e.out) m.last = e; m.list.delete(slot); continue; } if (e.done || e.out) continue; if (K.inside(e.p, g)) e.seen = now; else if (now - e.seen > 3) m.out(e.p, "You left the game"); }
        if (!m.active().length) { if (rules.empty?.()) return; return m.stop(m.place ? "the game is over" : "nobody is left"); }
        for (const e of m.active()) { if (!m.on) return; if (m.on === "count") rules.wait(e); else rules.tick?.(e); } if (m.on !== "run") return;
        rules.all?.(); if (m.on && now - m.start > (g.opt.time || 300)) m.late();
    };
    m.left = () => Math.max(0, (g.opt.time || 300) - (now - m.start));
    m.board = () => { if (!m.on) return; if (g.mode === "teams") return { title: `FIRST TO ${m.need}`, lines: TEAMS.map((t, i) => `${t}: ${m.score[i]}`) };
        const points = rules.points?.(), list = [...m.list.values()].sort((a, b) => (points ? b.points - a.points : (a.done ?? (a.out ? 99 : 50)) - (b.done ?? (b.out ? 99 : 50))) || a.n - b.n); return { title: points ? "POINTS" : "PLAYERS", lines: list.slice(0, 8).map(e => `${points ? Math.floor(e.points) : e.done ? PLACES3[e.done - 1] ?? e.done : e.out ? "out" : "..."}   ${playerName(e.p)}`) }; };
    return m;
}

// ---------------------------------------------------------------- backwards race
{
    const HOME = [-3073, 4329, 2], START = [-3400, 4180, -10, -2744, 4386, 120], LANE = [-3552, 4386, -100, -2592, 6090, 300], facing = () => (g.mode === "crab" ? [0, 0] : [0, -90]);
    const COURSE = [, "Stepping stones", "Backwards surf", "Chess board", "Moving floor"], REST = { 1: [-3072, 4985, 1], 3: [-3232, 5320, 1], 4: [-3072, 5000, 1] }, st = new Map(), S = p => { if (!st.has(p.slot) || st.get(p.slot).p !== p) st.set(p.slot, { p, ready: false, lane: false, hold: 0, free: 0, peeks: 3, saved: false }); return st.get(p.slot); };
    const course = () => [1, 2, 3, 4].find(n => named("backwards_course" + n)[0].on) ?? 1, belt = named("backwards_course4").find(e => e.c === "trigger_push");
    const g = K.game({
        id: "backwards", title: "BACKWARDS RACE", goal: "Run to the other end without looking there.", area: [START, [-3400, 4280, 230, -2744, 4352, 340], LANE],
        help: [["How to play", "Look at the wall behind the start and hold S.", "You run backwards. The finish is behind you.", "If you turn around, you go back to the start.", "If you fall down, you go back to the start too.", "The first four winners stand on the stairs."],
            ["Tricks", "Choose a point on the wall and do not lose it.", "You may turn a little, about 30 degrees to each side.", "Look down: you see the floor that you just left.", "Jump: press space and keep holding S.", "Steer in the air with A or D.", "Remember the course before you go. The tour helps."],
            ["The four courses", "1 Stepping stones: two low bars. Hold crouch under them.", "Then small islands, and a box to jump over at the end.", "2 Backwards surf: jump on a ramp, hold the key that", "pushes you into the ramp, and never press S there.", "3 Chess board: go from corner to corner of the tiles.", "4 Moving floor: it pushes you to the finish.", "Crouch before the bar, jump late at the holes."],
            ["Modes 1", "Original: your own clock starts when you leave.", "Moonwalk: long jumps, but hold SHIFT or crouch", "while your feet are on the floor.", "Crab race: look at a side wall and run with A or D.", "Three peeks: press E to look around for 2 seconds."],
            ["Modes 2", "Red light: on STOP nobody may move or jump.", "The wall: a red wall comes after you. You can see it!", "Teams: red against blue, every finish is a point.", "Start works in every mode: 3, 2, 1, GO."]],
        modes: [{ id: "normal", name: "Original", about: "Look back, run back. Everybody has a clock" }, { id: "moon", name: "Moonwalk", about: "Long jumps, but hold SHIFT or crouch on the floor" }, { id: "crab", name: "Crab race", about: "Look at a side wall, run with A or D" }, { id: "peek", name: "Three peeks", about: "E: look around for 2 seconds, 3 times" },
            { id: "light", name: "Red light", about: "On STOP you must stand still. Press Start" }, { id: "wall", name: "The wall", about: "A red wall hunts you, one try. Press Start" }, { id: "teams", name: "Teams", about: "Red against blue. Press Start" }],
        options: [{ id: "look", name: "You may turn", values: [[30, "normal"], [50, "a lot"], [15, "very little"]] }, { id: "speed", name: "Wall and lights", values: [[1, "normal"], [1.5, "fast"], [.7, "slow"]] }, { id: "lives", name: "Lives", values: [[0, "no limit"], [1, "1"], [3, "3"], [5, "5"]] },
            { id: "time", name: "Time limit", values: [[120, "2 minutes"], [60, "1 minute"], [240, "4 minutes"]] }, { id: "rest", name: "Checkpoint", values: [[0, "off"], [1, "in the middle"]] }, { id: "ghost", name: "Ghost of the best run", values: [[1, "on"], [0, "off"]] }],
        actions: [{ id: "start", name: "Start: 3, 2, 1, GO", run: p => m.begin(p) }, { id: "stop", name: "Stop the game", run: p => (m.on ? m.stop("stopped") : pop(p, "No game is running")) }],
        tour: [{ at: [-3072, 4230, 150], look: [-3072, 4500, 40], text: "This is the start. Stand here and look at the camera", time: 5 }, { at: [-3300, 4450, 230], look: [-3072, 4800, 0], text: "Run this way, but never look this way", time: 5 }, { at: [-3080, 4600, 250], look: [-3072, 5300, 0], text: "Falling down or turning around: back to the start", time: 5 }, { at: [-3072, 5500, 250], look: [-3072, 6000, 20], text: "Reach the end to win", time: 4 }],
        status: p => { const s = S(p), run = race.status(p), e = m.of(p), extra = g.mode === "peek" && s.lane ? `   peeks: ${s.peeks}` : g.opt.lives && e ? `   lives: ${Math.max(0, g.opt.lives - e.fails)}` : "";
            if (m.on === "count") return { big: "GET READY", small: "Stay at the start" }; if (e?.out) return { big: "OUT", small: "Wait for the next game" };
            if (g.mode === "light" && m.on && e && !e.done) return { big: m.red ? "STOP" : "RUN", small: `Course ${course()}${extra}`, part: Math.max(0, (m.turn - now) / m.turnLong) };
            if (run) return { big: run.big, small: run.small + extra }; if (within(p, START)) return { big: `Course ${course()}`, small: `${COURSE[course()]}${g.mode === "normal" ? "" : "   " + K.modeName(g)}` }; },
        board: () => m.board(), recordLines: () => [1, 2, 3, 4].map(n => K.topLine(g, "c" + n, `${n} ${COURSE[n]}`)),
        onMode: () => { m.stop("the mode changed"); for (const s of st.values()) if (isThere(s.p)) free(s.p); stopRuns(race); }, onOption: id => { if (["look", "rest"].includes(id)) stopRuns(race); }, onReset: () => { m.stop(); st.clear(); },
    });
    const race = K.race(g, { ghost: () => !!g.opt.ghost && race.runs.size <= 8, medals: { c1: [10, 15, 25], c2: [9, 13, 20], c3: [10, 15, 25], c4: [7, 10, 16] } });
    const free = p => { K.pull(p, undefined); S(p).hold = 0; }, turnOff = (p, goal) => Math.abs(((p.pawn.GetEyeAngles().yaw - goal + 540) % 360 + 360) % 360 - 180);
    const wrong = p => (g.mode === "crab" ? Math.min(turnOff(p, 0), turnOff(p, 180)) : turnOff(p, -90)) > (g.opt.look === 30 ? 30 : g.opt.look);
    const runKey = () => `c${course()}${["moon", "crab", "peek"].includes(g.mode) ? " " + g.mode : ""}${g.opt.look === 30 && !g.opt.rest ? "" : " easy"}`;       // only runs with the original rules count for the records in the menu
    const sendBack = (p, why) => { const s = S(p); movePlayer(p, HOME, facing()); K.pop(p, why); K.sound("wrong", p); if (s.lane) returned(p, s); };
    // the original asks ten times a second who looks forward. With other rules this file answers, else the original does
    before("scripts", "runscriptcode", (e, param) => {
        if (!/^SetTargetName/.test(text(param)) || g.opt.look === 30 && !g.opt.rest && !["crab", "peek"].includes(g.mode)) return;
        for (const p of people.values()) if (p.alive && p.name === "inbackwardsjumparea" && now > S(p).free && wrong(p)) p.name = "lookedforward"; return true;
    });
    function returned(p, s) {        // somebody who was on the way is at the start again
        s.lane = false; free(p); const e = m.run(p); if (e && m.on === "run") { e.fails++; if (g.mode === "wall") { race.stop(p); return m.out(p, "One try only"); } if (g.opt.lives && e.fails >= g.opt.lives) { race.stop(p); return m.out(p, "No lives left"); } }
        const c = REST[course()]; if (g.opt.rest && s.saved && c && !(m.on === "count" && m.of(p))) { movePlayer(p, c, facing()); p.name = "inbackwardsjumparea"; s.free = now + .6; s.lane = true; K.pop(p, "Checkpoint"); return; }
        race.stop(p); s.ready = true; s.saved = false;
    }
    const m = match(g, {
        joins: p => within(p, START) || within(p, LANE) || solo, ready: () => (g.mode === "light" && course() === 2 ? "Red light needs course 1, 3 or 4" : undefined),
        spot: (p, i) => { const s = S(p); race.stop(p); s.lane = false; s.saved = false; movePlayer(p, [HOME[0] + (i % 2 ? 1 : -1) * Math.ceil((i % 12) / 2) * 40, 4329 - Math.floor(i / 12) * 36, 2], facing()); s.ready = true; },
        wait: e => { if (within(e.p, LANE)) sendBack(e.p, "Wait for GO"); }, free,
        go: () => { m.red = false; m.turnLong = 4; m.turn = now + 4; m.wallY = 4300; m.move = 0; if (g.mode === "wall") m.wall = [10, 70, 130, 190].map(z => K.line(g, [-3360, 4300, z], [-2784, 4300, z], 4, K.color.red, [0, 1, 0])).filter(Boolean); },
        tick: e => { if (g.mode === "light" && m.red) still(e); if (g.mode === "wall" && e.p.at[1] < m.wallY && now - m.start > 3) m.out(e.p, "The wall got you"); },
        all: () => {
            if (g.mode === "light" && now >= m.turn) { m.red = !m.red; m.turnLong = m.red ? 2.5 : (2 + Math.random() * 3) / g.opt.speed; m.turn = now + m.turnLong; m.redAt = now; for (const e of m.active()) { e.spot = undefined; e.fly = !grounded(e.p); e.down = now; K.banner(e.p, m.red ? "STOP" : "RUN", "", 1.2, m.red ? "Bad" : "Good"); K.sound(m.red ? "wrong" : "go", e.p); } moving(!m.red); }
            if (g.mode === "wall" && now - m.start > 3) { m.wallY = 4300 + (now - m.start - 3) * 80 * g.opt.speed; if (now >= m.move) { m.move = now + .06; for (const w of m.wall ?? []) w.to([w.at[0], m.wallY, w.at[2]]); } if (m.wallY > 6000) m.stop("the wall is at the end"); }
        },
        clean: () => { m.wall = undefined; if (m.red) { m.red = false; moving(true); } },
    });
    const moving = on => { if (course() === 4 && belt.on !== on) tell(belt, on ? "enable" : "disable"); };       // the moving floor stops for the red light too, or standing still would be impossible
    function still(e) {              // half a second to stop. Who is in the air may land first, a new jump is a mistake
        const p = e.p, s = S(p); if (!s.lane || now < m.redAt + .5) { if (!grounded(p)) e.fly = true; else if (e.fly) { e.fly = false; e.down = now; } return; }
        if (!grounded(p)) { if (e.fly) return; e.fly = true; return sendBack(p, "You jumped on STOP"); } if (e.fly) { e.fly = false; e.down = now; } if (now < e.down + .35) return;
        e.spot ??= [...p.at]; if (Math.hypot(p.at[0] - e.spot[0], p.at[1] - e.spot[1]) > 14) { e.spot = undefined; e.down = now + .5; sendBack(p, "You moved on STOP"); }
    }
    on("tick", () => {
        for (const p of people.values()) {
            const known = st.get(p.slot); if (!p.alive || p.at[1] < 4180 || p.at[0] > -2592 || p.at[0] < -3552) { if (known?.lane || known?.ready) { race.stop(p); free(p); st.delete(p.slot); } continue; }
            const s = S(p), atStart = within(p, START), inLane = !atStart && within(p, LANE);
            if (s.lane && atStart) returned(p, s); if (within(p, START)) { s.ready = true; s.saved = false; s.peeks = 3; continue; } if (!inLane && !s.lane) continue; if (!within(p, LANE)) { race.stop(p); free(p); s.lane = s.ready = false; continue; }
            if (!s.lane && s.ready && p.at[2] > -20) { s.lane = true; s.ready = false; race.begin(p, runKey(), `course ${course()}${g.mode === "normal" ? "" : " " + K.modeName(g)}`); } if (!s.lane) continue;
            if (p.at[1] > 4870) race.split(p, "first part"); if (p.at[1] > 5400) race.split(p, "second part"); const c = REST[course()]; if (g.opt.rest && c && !s.saved && p.at[1] > c[1] && grounded(p)) { s.saved = true; K.pop(p, "Checkpoint!"); }
            if (g.mode !== "moon") continue; K.pull(p, .4); if (!grounded(p) || holds(p, "WALK", "DUCK")) s.hold = now; else if (now - (s.hold ||= now) > .6) sendBack(p, "Hold SHIFT or crouch on the floor");
        }
        m.tick();
    });
    on("use", p => { if (g.mode !== "peek" || !p.alive || !within(p, LANE)) return; const s = S(p); if (now < s.free) return true; if (s.peeks < 1) { K.pop(p, "No peeks left"); return true; } s.peeks--; s.free = now + 2; K.banner(p, "LOOK!", "Look back again in 2 seconds", 1.6, "White"); K.sound("whoosh", p); return true; });
    output("backwards_win_teleport", "onstarttouch", (e, p) => { if (!p?.person) return; const s = S(p); if (s.lane) { race.finish(p); free(p); } s.lane = s.ready = false; m.finish(p); });
    for (const n of [1, 2, 3, 4]) before(`backwards_course${n}_relay`, "trigger", () => { if (m.on) m.stop("the course changed"); });
}

// ---------------------------------------------------------------- the climbs
{
    const st = new Map(), S = p => { if (!st.has(p.slot) || st.get(p.slot).p !== p) st.set(p.slot, { p, ready: false, up: false }); return st.get(p.slot); };
    // first: the stone where the way begins. line: where players wait for GO. parts: [name, does this place belong to it, where to come back]. hill: the place of the king
    const WAY = {
        supereasy: { name: "Super easy", door: "climb_teleport_supereasy", in: p => p.at[0] > 1712 && p.at[1] > 250 && p.at[1] < 353 && p.at[2] < 470, first: [1744, 336], line: [1640, 180], hill: [2536, 290, 285, 2656, 353, 400], ring: [2596, 328, 295, 34], parts: [["pillars", p => p.at[0] > 1890 && p.at[2] > 100, [1904, 296, 105]], ["bridge", p => p.at[0] > 2230 && p.at[2] > 280, [2264, 328, 295]]] },
        medium: { name: "Medium", door: "climb_teleport", in: p => p.at[1] < -1280 && p.at[0] > 1000, first: [1040, -1424], line: [940, -1300], hill: [2296, -1441, 585, 2408, -1392, 720], ring: [2352, -1424, 601, 15], parts: [["low way", p => p.at[0] > 1760 && p.at[2] > 60 && p.at[2] < 170, [1784, -1400, 73]], ["tower", p => p.at[2] > 330 && p.at[0] < 1730, [1704, -1424, 337]], ["the arc", p => p.at[2] > 545 && p.at[0] > 2090, [2160, -1424, 553]]] },
        hard: { name: "Hard", door: "climb_teleport_hard", in: p => p.at[1] >= 353 && p.at[0] > 1000, first: [1040, 592], line: [960, 480], hill: [1900, 360, 505, 2130, 530, 640], ring: [2015, 440, 513, 70], parts: [["corner", p => p.at[2] > 290 && p.at[0] < 1750, [1690, 575, 305]], ["first roof", p => p.at[2] > 505 && p.at[0] > 1750, [1840, 480, 513]], ["second roof", p => p.at[2] > 1020 && p.at[0] > 2300, [2420, 540, 1025]]] },
    };
    const KEYS = Object.keys(WAY), SMALL = 12, laneOf = p => KEYS.find(k => WAY[k].in(p)), onFloor = p => p.at[2] < SMALL && grounded(p), ROOM = [768, -1440, -10, 2817, 608, 2040];
    const COINS = { supereasy: [[1776, 336, 72], [1904, 296, 104], [2072, 316, 174], [2264, 328, 294], [2596, 328, 294]], medium: [[1120, -1424, 72], [1784, -1360, 72], [1984, -1424, 160], [1704, -1424, 336], [1888, -1424, 504], [2352, -1424, 600]], hard: [[1216, 592, 72], [1452, 460, 104], [1690, 575, 304], [1960, 480, 512], [2676, 460, 704], [2336, 512, 1072], [2534, 598, 1360]] }, worth = z => (z < 200 ? 1 : z < 450 ? 2 : z < 1000 ? 3 : 5);
    const used = () => (g.opt.way === "all" ? KEYS : [g.opt.way]), hill = () => WAY[g.opt.way === "all" ? "medium" : g.opt.way], GOAL_KING = 30, GOAL_COINS = 20;
    const g = K.game({
        id: "climbs", title: "THE CLIMBS", goal: "Climb to the top without falling.", area: [ROOM],
        help: [["How to play", "Three ways up: super easy, medium and hard.", "Start at the turning star, it heals you.", "Jump, then press crouch in the air: you get higher.", "Touch the pad at the top: you go to the winner stairs.", "Falling hurts. Land on something on the way down."],
            ["Tricks", "Crouch jump: space first, crouch right after it.", "Hold crouch until you stand on the next stone.", "Far jump: run, jump at the very edge, crouch at the end.", "Turn in the air with A or D and the mouse, let go of W.", "Small stone: stop, look at the next one, then jump.", "Ladder: look up and hold W. Let go: hold E or jump.", "A knife in the hand is all you need, so take your time."],
            ["The three ways", "Super easy: big steps and a bridge. Middle of the room.", "Medium: stairs, a tower to the left, then an arc.", "Hard: thin poles, a roof, small steps, another roof.", "The stars heal you. Guards can switch them off", "with the heal button on the bridge."],
            ["Modes 1", "Original: your own clock starts at the first stone.", "One life: touch the floor again and you are out.", "Lava: it climbs from below. Be faster!", "King: stand in the ring, a point every second,", "two points if you are alone. First to 30."],
            ["Modes 2", "Coins: more points for coins high up. First to 20.", "Teams: red against blue, every finish is a point.", "Wind: when the wind comes, crouch or hold a ladder.", "Start works in every mode: 3, 2, 1, GO."]],
        modes: [{ id: "normal", name: "Original", about: "Climb. Everybody has a clock" }, { id: "life", name: "One life", about: "Touch the floor and you are out. Press Start" }, { id: "lava", name: "Lava rises", about: "Red lava climbs behind you. Press Start" }, { id: "king", name: "King of the hill", about: "Stand in the ring for points. Press Start" }, { id: "coins", name: "Coins", about: "High coins are worth more. Press Start" }, { id: "teams", name: "Teams", about: "Red against blue. Press Start" }, { id: "wind", name: "Wind", about: "Crouch when the wind comes. Press Start" }],
        options: [{ id: "way", name: "Climb", values: [["all", "all three"], ["supereasy", "super easy"], ["medium", "medium"], ["hard", "hard"]] }, { id: "pull", name: "Gravity", values: [[1, "normal"], [.5, "moon"], [1.15, "heavy"]] }, { id: "speed", name: "Lava speed", values: [[9, "normal"], [15, "fast"], [5, "slow"]] },
            { id: "burn", name: "Lava touch", values: [[0, "out at once"], [5, "5 damage"], [20, "20 damage"]] }, { id: "time", name: "Time limit", values: [[180, "3 minutes"], [60, "1 minute"], [300, "5 minutes"]] }, { id: "rest", name: "Checkpoints", values: [[0, "off"], [1, "on"]] }],
        actions: [{ id: "start", name: "Start: 3, 2, 1, GO", run: p => m.begin(p) }, { id: "stop", name: "Stop the game", run: p => (m.on ? m.stop("stopped") : pop(p, "No game is running")) }, { id: "ghost", name: "Ghosts on or off", run: p => { ghosts = !ghosts; K.pop(p, `Ghosts are ${ghosts ? "on" : "off"}`); } }],
        tour: [{ at: [1000, -400, 420], look: [2000, -400, 200], text: "The climbing room: three ways to the top", time: 4 }, { at: [1560, 40, 190], look: [1900, 330, 110], text: "Super easy: begin at the star, big steps", time: 5 }, { at: [2500, 40, 380], look: [2780, 336, 320], text: "Touch the pad at the end to finish", time: 4 }, { at: [900, -1100, 200], look: [1200, -1424, 70], text: "Medium: jump, then crouch in the air to get higher", time: 5 }, { at: [2000, -900, 640], look: [2300, -1424, 560], text: "The arc is the last part of the medium climb", time: 4 }, { at: [900, 300, 200], look: [1250, 560, 90], text: "Hard: thin poles. Stop on each one, then jump", time: 5 }, { at: [2100, 0, 900], look: [2400, 520, 760], text: "Two roofs later you are at the top. Good luck!", time: 5 }],
        status: p => { const e = m.of(p), run = race.status(p); if (m.on === "count") return { big: "GET READY", small: "Everybody waits on the floor" }; if (e?.out) return { big: "OUT", small: "Wait for the next game" };
            if (e && !e.done) { const t = `${Math.ceil(m.left())} s`; if (g.mode === "lava") { const above = p.at[2] - m.lavaZ; return { big: above < 0 ? "LAVA!" : `${Math.round(above)}`, small: "units above the lava", part: Math.min(1, Math.max(0, above / 300)) }; } if (g.mode === "king") return { big: `${Math.floor(e.points)} of ${GOAL_KING}`, small: `${e.king ? "You are on the hill!" : "Go to the ring: " + hill().name}   ${t}`, part: e.points / GOAL_KING }; if (g.mode === "coins") return { big: `${e.points} of ${GOAL_COINS}`, small: `points   ${t}`, part: e.points / GOAL_COINS };
                if (g.mode === "wind" && m.warn) return { big: "WIND!", small: "Hold crouch" }; } return run; },
        board: () => m.board(), recordLines: () => KEYS.map(k => K.topLine(g, k, WAY[k].name)),
        onMode: () => m.stop("the mode changed"), onOption: id => { if (id === "way") m.stop("the climb changed"); if (id === "pull" || id === "rest") stopRuns(race); if (id === "pull" && g.opt.pull === 1) for (const s of st.values()) if (isThere(s.p)) K.pull(s.p, undefined); }, onReset: () => { m.stop(); st.clear(); ghosts = true; },
    });
    let ghosts = true; const race = K.race(g, { ghost: () => ghosts && race.runs.size <= 8, medals: { supereasy: [16, 25, 40], medium: [45, 70, 110], hard: [100, 160, 260] } });
    const runKey = k => `${k}${g.opt.pull === 1 ? "" : " " + g.opt.pull}${g.opt.rest ? " check" : ""}`;
    const m = match(g, {
        joins: p => p.at[0] > 832 || p.at[2] < 100, points: () => ["king", "coins"].includes(g.mode),
        spot: (p, i) => { const s = S(p); race.stop(p); Object.assign(s, { ready: true, up: false, rest: undefined }); const [x, y] = g.opt.way === "all" ? [960, -400] : WAY[g.opt.way].line, side = g.opt.way === "hard" ? -1 : 1; m.of(p).from = [x - Math.floor(i / 6) * 40, y + side * (i % 6) * 40 - (g.opt.way === "supereasy" ? 200 : 0), 2]; movePlayer(p, m.of(p).from, [0, 0]); },
        wait: e => { if (e.p.at[2] > SMALL && grounded(e.p)) { movePlayer(e.p, e.from); K.pop(e.p, "Wait for GO"); } },
        go: () => {
            m.lavaZ = -20; m.move = 0; m.warn = 0; m.gust = now + 8; m.second = now + 1;
            if (g.mode === "lava") m.lava = [[1280, -928], [2304, -928], [1280, 96], [2304, 96]].map(([x, y]) => K.square(g, [x, y, -20], 1024, K.color.red)).filter(Boolean);
            if (g.mode === "king") { const [x, y, z, r] = hill().ring; K.ring(g, [x, y, z], r, 2, K.color.yellow); K.beam(g, [x, y, z + 90], [x, y, z + 260], 3, K.color.yellow); }
            if (g.mode === "coins") for (const k of used()) for (const [x, y, z] of COINS[k]) K.coin(g, [x, y, z + 30], 11, worth(z) > 2 ? K.color.yellow : K.color.orange, p => { const e = m.run(p); if (!e) return; e.points += worth(z); K.pop(p, `+${worth(z)}`); if (e.points >= GOAL_COINS) m.win([p], `wins the coin climb with ${e.points} points`); }, { again: 10, can: p => !!m.run(p) });
        },
        tick: e => {
            const p = e.p, s = S(p); if (p.at[2] > 20) e.high = true; if (g.mode === "life" && e.high && onFloor(p)) return m.out(p, "You touched the floor");
            if (g.mode === "lava" && p.at[2] < m.lavaZ - 2) { if (!g.opt.burn) return m.out(p, "The lava got you"); if (now >= (e.burn ?? 0)) { e.burn = now + .5; K.sound("zap", p); hurt(p, g.opt.burn); } }
        },
        all: () => {
            if (g.mode === "lava") { m.lavaZ = Math.min(1500, -20 + Math.max(0, now - m.start - 6) * g.opt.speed); if (now >= m.move) { m.move = now + .06; for (const l of m.lava ?? []) l.to([l.at[0], l.at[1], m.lavaZ]); } }
            if (g.mode === "king" && now >= m.second) { m.second = now + 1; const list = m.active().filter(e => (e.king = within(e.p, hill().hill))); for (const e of list) { e.points += list.length === 1 ? 2 : 1; K.sound("tick", e.p); } const best = Math.max(0, ...list.map(e => e.points)); if (best >= GOAL_KING) m.win(list.filter(e => e.points === best).map(e => e.p), "is the king of the hill"); }
            if (g.mode === "wind") { if (!m.warn && now >= m.gust) { m.warn = now + 2; m.way = Math.random() < .5 ? -1 : 1; for (const e of m.active()) { K.banner(e.p, "WIND!", "Hold crouch", 1.8, "Bad"); K.sound("whoosh", e.p); } }
                else if (m.warn && now >= m.warn) { m.warn = 0; m.gust = now + 6 + Math.random() * 6; for (const { p } of m.active()) if (p.at[2] > 20 && !p.pawn.IsDucked() && p.pawn.GetMoveType() === CSMoveType.WALK) { const v = arr(p.pawn.GetAbsVelocity()); K.boost(p, [v[0] + m.way * 260, v[1], Math.max(v[2], 120)]); K.sound("whoosh", p); } } }
        },
        late: () => { if (!["king", "coins"].includes(g.mode)) return; const best = Math.max(...[...m.list.values()].map(e => e.points)); if (best <= 0) return; m.win([...m.list.values()].filter(e => e.points === best).map(e => e.p), `wins with ${best} points`); return true; },
        empty: () => { if (g.mode !== "lava" || m.place || !m.last || m.list.size < 2 || !isThere(m.last.p)) return; m.win([m.last.p], "was the last one above the lava"); return true; },     // nobody came to the top: the last one wins
        clean: () => { m.lava = undefined; for (const c of [...K.coins]) if (c.g === g) c.remove(); },
    });
    on("tick", () => {
        for (const p of people.values()) {
            if (!p.alive || !within(p, ROOM)) { const s = st.get(p.slot); if (s) { race.stop(p); if (g.opt.pull !== 1) K.pull(p, undefined); st.delete(p.slot); } continue; } const s = S(p); if (g.opt.pull !== 1) K.pull(p, g.opt.pull);
            if (onFloor(p)) { if (s.up) { s.up = false; if (g.opt.rest && s.rest && !(m.of(p) && g.mode === "life") && !(g.mode === "lava" && m.run(p))) { movePlayer(p, s.rest); s.up = true; K.pop(p, "Checkpoint"); continue; } race.stop(p); } s.ready = true; s.rest = undefined; continue; }
            const k = laneOf(p); if (!k) continue; const w = WAY[k]; if (s.ready && p.at[2] >= 16 && p.at[2] < 80 && Math.hypot(p.at[0] - w.first[0], p.at[1] - w.first[1]) < 40) { s.ready = false; s.up = true; s.way = k; race.begin(p, runKey(k), `${w.name} climb${g.opt.pull === 1 ? "" : g.opt.pull < 1 ? " (moon)" : " (heavy)"}`); }
            if (!s.up || s.way !== k) continue; for (const [name, there, at] of w.parts) if (there(p) && grounded(p)) { race.split(p, name); if (g.opt.rest && s.rest !== at && !(s.rest && s.rest[2] > at[2])) { s.rest = at; K.pop(p, "Checkpoint!"); } }
        }
        m.tick();
    });
    for (const k of KEYS) output(WAY[k].door, "onstarttouch", (e, p) => { if (!p?.person) return; const s = S(p); if (s.up && s.way === k) race.finish(p); race.stop(p); Object.assign(s, { up: false, ready: false, rest: undefined }); if (["normal", "life", "lava", "teams", "wind"].includes(g.mode) && (g.opt.way === "all" || g.opt.way === k)) m.finish(p); });
}

// ---------------------------------------------------------------- the cells: ten small games, a prisoner plays alone or with the others of the cell. The prizes are the original ones
{
    // x: west wall, z: floor and ceiling, crown: the trigger at the end, coins: places on the way (x from the west wall)
    const CELLS = [
        { name: "BLOCK CLIMB", x: -3520, crown: 632, spot: [-3472,80,345,12], coins: [[40, 232, 168], [176, 520, 272], [40, 252, 344]], goal: "Jump from block to block up to the yellow spot.", how: ["Begin at the low block next to the door.", "Follow the blocks along the walls, all around.", "Jump, then crouch in the air to get higher.", "Stop on every block before you jump again."] },
        { name: "MAZE", x: -3200, tour2: [-3060, 170, 200], z: [0, 216], crown: 637, spot: [-3064,82,1,12], coins: [[18, 360, 0], [256, 120, 0], [56, 200, 0]], goal: "Find the way through the maze.", how: ["The maze is low: hold crouch all the time.", "Keep your left hand on the wall and follow it.", "The glass above lets you see where you are.", "The yellow spot is at the wall far from the door."] },
        { name: "BUNNY HOP", x: -2880, tour2: [-2660, 280, 420], crown: 645, spot: [-2608,80,349,12], coins: [[144, 112, 17], [140, 240, 193], [215, 204, 348]], goal: "Jump over the plates, never stand on them.", how: ["Hold space: you jump again when you land.", "A plate sends you back if you stay on it.", "Look where you want to go and steer with A or D.", "Three floors, each one is a checkpoint."] },
        { name: "LADDER CLIMB", x: -2560, crown: 605, spot: [-2292,280,449,12], coins: [[230, 96, 221], [58, 172, 277], [24, 274, 409]], goal: "Jump from ladder to ladder up to the yellow spot.", how: ["Look up and hold W to climb.", "Look at the next ladder, then jump to it.", "Touch it in the air and you hold on to it.", "Use the small shelves to rest."] },
        { name: "LASERS", x: -2240, crown: 609, spot: [-2096,560,177,12], coins: [[144, 200, 0], [60, 88, 176], [144, 385, 176]], goal: "Go through the lasers without touching one.", how: ["A red laser sends you back to a checkpoint.", "Low lasers: jump. High lasers: crouch.", "Between the standing lasers: move slowly.", "Take the stairs, then come back upstairs."] },
        { name: "STRAFE JUMP", x: -1920, crown: 613, spot: [-1888,82,201,12], coins: [[144, 440, 24], [40, 300, 58], [250, 100, 58]], goal: "Fly around the walls, then finish upstairs.", how: ["Go up the stairs and jump into the black pit.", "In the air let go of W. Hold A and turn left,", "or hold D and turn right. This makes you fly far.", "After the course you come back above this cell."] },
        { name: "STRAFE CLIMB", x: -1600, crown: 617, spot: [-1320,192,201,7], coins: [[48, 72, 144], [8, 240, 192], [280, 500, 200]], goal: "Climb the ledges around the pillars.", how: ["Every ledge is a little higher than the last one.", "A pillar is between them: jump out, not up.", "In the air turn around the pillar with A or D.", "Crouch at the end of the jump."] },
        { name: "HEAVY CLIMB", x: -1280, crown: 621, spot: [-1008,80,327,12], coins: [[12, 200, 128], [80, 270, 156], [157, 400, 326]], goal: "Walk up on the thin edge. You are too heavy to jump.", how: ["Gravity is 20 times stronger here.", "You can not jump, so walk on the thin edges.", "Hold SHIFT and look down at your feet.", "Falling does not hurt. Just begin again."] },
        { name: "PIXEL CLIMB", x: -960, crown: 625, spot: [-688,80,283,12], coins: [[184, 280, 70], [34, 368, 184], [226, 481, 268]], goal: "Jump over the tiny poles up to the yellow spot.", how: ["The poles are only 4 units wide.", "Stop on every pole. Look down to stand in the middle.", "Jump, then crouch in the air to get higher.", "Falling does not hurt. Just begin again."] },
        { name: "UPPER MAZE", x: -3200, tour2: [-3060, 170, 456], z: [250, 512], crown: 641, spot: [-3064,82,257,12], coins: [[18, 160, 256], [256, 360, 256], [96, 200, 256]], goal: "Find the way through the maze.", how: ["The maze is low: hold crouch all the time.", "Keep your left hand on the wall and follow it.", "The glass above lets you see where you are.", "The yellow spot is at the wall far from the door."] },
    ];
    let closed = true, warn = 0, coins = [], place = 0, tally = [0, 0], left = 0; const spots = new Map(); const home = new Map(), done = new Map(), ready = new Map(), got = new Map(), extra = new Map(), quizzed = new Map(), GUARDS = [[-4064, 480, 0, -3552, 1536, 300], [-3000, 1380, 0, -2690, 1536, 200]];
    const base = c => c.z?.[0] ? 256 : 0, cellOf = p => (p.at[1] < 64 || p.at[1] > 608 ? undefined : CELLS.find(c => p.at[0] >= c.x && p.at[0] <= c.x + 288 && p.at[2] >= (c.z?.[0] ?? -5) && p.at[2] <= (c.z?.[1] ?? 512)));
    const inmates = () => K.all().filter(p => home.has(p.slot)), teamOf = c => CELLS.indexOf(c) % 2;
    const full = () => [...new Set(inmates().map(p => home.get(p.slot)))], finished = () => { const seen = new Set([...done.values()].map(d => d.cell)); return full().filter(c => seen.has(c)); };
    const G = K.game({
        id: "cells", title: "CELL GAMES", goal: "Every cell has a small game. Who is ready first?", area: GUARDS,
        help: [["What the cells do", "Every cell has a game. A yellow spot is the finish.", "The prize is a crown. Quick cells get more:", "a secret way out, or a gun. That is the original.", "The games stop when a guard opens the doors.", "Guards see here who is ready."],
            ["The ten games", "Block climb, Maze, Upper maze, Bunny hop, Ladder climb,", "Lasers, Strafe jump, Strafe climb, Heavy climb,", "Pixel climb.", "Prisoners get the rules on their screen.", "A clock runs in every cell. Best times are kept."],
            ["Modes", "Original: only the clock.", "Speedrun: the first three prisoners get gold.", "Coins: three coins in every cell, first with all wins.", "Teams: half of the cells is red, half is blue.", "Most finished prisoners when the doors open wins."],
            ["For guards", "The warning tells all cells that the doors open soon.", "It does not open the doors, you still press the button.", "Prisoners who are ready can play a bonus or a quiz."]],
        modes: [{ id: "normal", name: "Original", about: "Everybody plays the game of the cell" }, { id: "speed", name: "Speedrun", about: "The first three who finish get gold" }, { id: "coins", name: "Coins", about: "Three coins in every cell, first with all wins" }, { id: "teams", name: "Teams", about: "Red cells against blue cells until the doors open" }],
        options: [{ id: "list", name: "Ready list", values: [["guards", "guards only"], ["all", "everybody"], ["off", "off"]] }, { id: "spot", name: "Yellow spot at the finish", values: [[1, "on"], [0, "off"]] }, { id: "bonus", name: "Bonus and quiz", values: [[1, "on"], [0, "off"]] }, { id: "long", name: "Bonus time", values: [[60, "60 seconds"], [40, "40 seconds"], [90, "90 seconds"]] }, { id: "ghost", name: "Ghost of the best run", values: [[1, "on"], [0, "off"]] }],
        actions: [{ id: "warn", name: "Warning: 30 seconds", run: p => { if (!closed) return pop(p, "The doors are open"); warn = now + 30; left = 31; say("The cell doors open in about 30 seconds!"); } }, { id: "who", name: "Say who is ready", run: () => say(closed ? `${finished().length} of ${full().length} cells are ready` : "The doors are open") }],
        board: p => (G.opt.list !== "off" && closed ? list() : undefined), onMode: id => { clearCoins(); got.clear(); place = 0; tally = [0, 0]; if (id === "coins") putCoins(); for (const p of inmates()) K.banner(p, K.modeName(G), id === "teams" ? `Your cell is ${TEAMS[teamOf(home.get(p.slot))]}` : G.modes.find(q => q.id === id).about, 4); },
        recordLines: () => CELLS.map((c, i) => [c, i]).filter(([, i]) => K.top(G, "cell" + i).length).slice(0, 4).map(([c, i]) => K.topLine(G, "cell" + i, c.name)),
        onOption: id => { if (id === "spot") showSpots(); }, onReset: () => { closed = true; warn = 0; spots.clear(); coins = []; place = 0; tally = [0, 0]; for (const map of [home, done, ready, got, extra, quizzed]) map.clear(); },
    });
    const list = () => ({ title: `READY: ${finished().length} of ${full().length}`, lines: G.mode === "teams" ? TEAMS.map((t, i) => `${t}: ${tally[i]}`) : [...done.values()].slice(0, 8).map(d => `${K.time(d.time)}  ${d.who}`) });
    const race = K.race(G, { ghost: () => !!G.opt.ghost && race.runs.size <= 6 });
    const prize = "Prize: a crown. Quick cells also get a way out or a gun.";
    for (const [i, c] of CELLS.entries()) {
        const z = base(c), end = middle(ENTS[c.crown]);
        c.g = K.game({
            id: "cell" + (i + 1), title: c.name, goal: c.goal, hidden: true, area: [c.x, 64, c.z?.[0] ?? -5, c.x + 288, 608, c.z?.[1] ?? 512],
            help: [["Your cell", ...c.how, prize], ["Clock and bonus", "The clock starts when you leave the door.", "Go back to the door to start it again.", "Ready? The button Bonus puts three coins on the way.", "Collect them in time for a little gold.", "The quiz is about the games of this map."], ["What comes next", "A guard opens the doors when he wants.", "Then the games of the cells stop.", "Listen to the guards. They choose the next game.", "Hold F close to a game to read its rules."]],
            actions: [{ id: "bonus", name: "Bonus: three coins", any: true, run: p => startBonus(p, c) }, { id: "quiz", name: "Quiz", any: true, run: p => startQuizCell(p) }],
            tour: c.x === -1920 ? [{ at: [c.x + 40, 540, 110], look: [c.x + 144, 192, 40], text: c.goal, time: 4 }, { at: [c.x + 144, 330, 140], look: [c.x + 144, 192, 5], text: "Jump into the pit in the floor", time: 4 }, { at: [-1740, 260, 400], look: end, text: "You come back up here: go to the yellow spot", time: 4 }] : [{ at: c.tour ?? [c.x + (i === 0 ? 60 : 30), 540, z + (c.z ? 90 : 100)], look: [c.x + 144, 200, z + 40], text: c.goal, time: 4 }, { at: c.tour2 ?? [c.x + 144, 400, z + (c.z ? 110 : 250)], look: end, text: "The yellow spot is the finish", time: 4 }],
            status: p => status(p, c), board: p => (closed && G.opt.list === "all" ? list() : undefined), recordLines: () => [K.topLine(G, "cell" + i, "Best time")],
        });
    }
    function status(p, c) {
        if (!closed) return; if (warn > now) return { big: `${Math.ceil(warn - now)}`, small: "The doors open soon", part: (warn - now) / 30 }; const b = extra.get(p.slot); if (b?.on) return { big: `${b.have.size} of 3 coins`, small: `Bonus: ${Math.ceil(b.end - now)} seconds`, part: (b.end - now) / b.long };
        const run = race.status(p); if (G.mode === "coins") return { big: `${got.get(p.slot)?.size ?? 0} of 3 coins`, small: "First with all coins wins" }; if (run) return run; const d = done.get(p.slot);
        const team = G.mode === "teams" ? `   Your team is ${TEAMS[teamOf(c)]}` : ""; return d ? { big: "READY", small: `Your time: ${K.time(d.time)}${team}` } : { big: c.name, small: `The clock starts when you leave the door${team}` };
    }
    // the original has shining dust at the end of every cell, the port does not: a yellow spot shows the finish. A square, because round pieces are the ink of the painters and are counted as such in the tests
    function showSpots() { const want = closed && G.opt.spot ? full() : []; for (const [c, m] of [...spots]) if (!want.includes(c)) { m?.remove(); spots.delete(c); } for (const c of want) if (!spots.has(c)) spots.set(c, K.square(G, c.spot.slice(0, 3), c.spot[3] * 2, K.color.yellow)); }
    const coinAt = (c, j) => [c.x + c.coins[j][0], c.coins[j][1], c.coins[j][2] + 26];
    // every prisoner takes his own three: the coin comes back at once for the others
    function lay(g, c, mine, take) { return c.coins.map((_, j) => K.coin(g, coinAt(c, j), 9, K.color.yellow, p => take(p, j), { again: .2, can: p => mine(p, j) })); }
    function putCoins() { if (closed) for (const c of full()) coins.push(...lay(G, c, (p, j) => !got.get(p.slot)?.has(j), (p, j) => { if (!got.has(p.slot)) got.set(p.slot, new Set()); const mine = got.get(p.slot).add(j); K.pop(p, `Coin ${mine.size} of 3`); if (mine.size === 3) podium(p, "has all coins of the cell"); })); }
    function clearCoins() { for (const c of coins) if (!c.gone) c.remove(); coins = []; }
    function podium(p, what) { if (++place > 3) return; K.win(p, G, 4 - place, `${what}, place ${place}`); }
    function startBonus(p, c) {
        if (!closed) return pop(p, "The games of the cells are over"); if (!G.opt.bonus) return pop(p, "The guards switched it off"); if (cellOf(p) !== c) return pop(p, "Go into your cell first"); if (!done.has(p.slot) && !solo) return pop(p, "Finish your cell first"); if (G.mode === "coins") return pop(p, "The coins are already a game now"); if (extra.has(p.slot)) return pop(p, "One bonus in a round"); if ([...extra.values()].some(b => b.on && b.cell === c)) return pop(p, "Somebody plays the bonus in this cell");
        const b = { on: true, cell: c, p, have: new Set(), long: G.opt.long, end: now + G.opt.long }; extra.set(p.slot, b); b.coins = lay(c.g, c, (q, j) => q === p && b.on && !b.have.has(j), (q, j) => { b.have.add(j); K.pop(q, `Coin ${b.have.size} of 3`); if (b.have.size === 3) { endBonus(b); K.win(q, c.g, 1, "finished the bonus of the cell"); } }); K.banner(p, "BONUS", `Three coins in ${G.opt.long} seconds`, 2.5);
    }
    function endBonus(b, why) { if (!b.on) return; b.on = false; for (const q of b.coins) if (!q.gone) q.remove(); if (why && isThere(b.p)) { K.banner(b.p, "BONUS OVER", why, 2.5, "Bad"); K.sound("lose", b.p); } }
    const QUIZ = [["Backwards race: which key do you hold?", "S", "W", "R"], ["What sends you back in the backwards race?", "Looking forward", "Jumping", "Crouching"], ["How do you jump higher?", "Crouch in the air", "Press R", "Hold the knife"], ["What does the star at the climbs do?", "It heals you", "It hurts you", "It gives a gun"], ["On a surf ramp, which key do you NOT press?", "W", "A", "D"], ["Simon: what must you repeat?", "The colors", "The jumps", "The words"], ["Strafe jump: what do you let go in the air?", "W", "The mouse", "A and D"], ["Where do you see the rules of a game?", "Hold F", "Press B", "Press M"], ["Who can change the mode of a game?", "The guards", "Everybody", "Nobody"], ["Who made the original map?", "thorgot", "Sans", "Mettaton"], ["Bunny hop: how long do you stand on a plate?", "Not at all", "3 seconds", "10 seconds"], ["Red light: what do you do on STOP?", "Stand still", "Jump", "Run"]];
    function startQuizCell(p) { if (!G.opt.bonus) return pop(p, "The guards switched it off"); const q = { good: 0, n: 0, order: QUIZ.map((_, i) => [Math.random(), i]).sort((a, b) => a[0] - b[0]).slice(0, 5).map(v => v[1]) }; next(p, q); }
    function next(p, q) {
        if (q.n === 5) { const all = q.good === 5; K.banner(p, `${q.good} of 5`, all ? "Perfect!" : "Try it again", 3, all ? "Good" : "White"); K.sound(all ? "win" : "beep", p); if (all && !quizzed.has(p.slot)) { quizzed.set(p.slot, true); K.win(p, G, 1, "knows everything about this map"); } return; }
        const [ask, ...answers] = QUIZ[q.order[q.n]], mix = answers.map((a, i) => [Math.random(), a, i === 0]).sort((a, b) => a[0] - b[0]); K.ask(p, `${q.n + 1} of 5: ${ask}`, mix.map(a => a[1]), (r, j) => { const good = mix[j][2]; if (good) q.good++; q.n++; K.pop(r, good ? "Right!" : `No: ${answers[0]}`); K.sound(good ? "coin" : "wrong", r); next(r, q); });
    }
    on("tick", () => {
        if (!closed) return; for (const p of people.values()) {
            if (!p.alive) { if (home.has(p.slot)) { race.stop(p); home.delete(p.slot); ready.delete(p.slot); } continue; } const c = cellOf(p); if (!c || p.team !== 2 && !solo) continue; if (home.get(p.slot) !== c) { const first = !full().includes(c); home.set(p.slot, c); if (first) { showSpots(); if (G.mode === "coins") { clearCoins(); putCoins(); } } }
            if (p.at[1] >= 520 && p.at[2] < base(c) + 45) { if (race.runs.has(p.slot)) race.stop(p); ready.set(p.slot, true); } else if (ready.get(p.slot) && !done.has(p.slot)) { ready.delete(p.slot); race.begin(p, "cell" + CELLS.indexOf(c), c.name); }
        }
        for (const slot of [...home.keys()]) if (!people.has(slot)) for (const map of [home, done, ready, got, quizzed]) map.delete(slot);
        for (const [slot, b] of [...extra]) if (b.on && (now > b.end || !isThere(b.p) || cellOf(b.p) !== b.cell)) endBonus(b, now > b.end ? "Time is up" : "You left the cell"); else if (!people.has(slot)) extra.delete(slot);
        if (warn) { const n = Math.ceil(warn - now); if (n < left) { left = n; if (n === 30 || n === 10 || n <= 5 && n > 0) for (const p of inmates()) { K.banner(p, n, "The doors open soon", .95, n > 5 ? "White" : "Bad"); K.sound("tick", p); } } if (n <= 0) { warn = 0; for (const p of K.all(3)) K.pop(p, "30 seconds are over: open the doors"); } }
    });
    output("crown_trigger", "ontrigger", (e, p) => {
        const c = CELLS.find(q => q.crown === e.id); if (!p?.person || !c || done.has(p.slot)) return; home.set(p.slot, c); const run = race.runs.get(p.slot), time = run ? now - run.start : 0; if (run) race.finish(p); done.set(p.slot, { cell: c, time, who: playerName(p) }); ready.delete(p.slot);
        for (const q of K.all(3)) K.pop(q, `${c.name} is ready: ${finished().length} of ${full().length}`); if (!run) say(`${playerName(p)} finished ${c.name}`); if (G.mode === "speed") podium(p, "is quick in the cell"); if (G.mode === "teams") tally[teamOf(c)]++;
    });
    output("celldoor", "onbreak", () => {        // the doors are open: all cell games end
        if (!closed) return; closed = false; warn = 0; for (const slot of [...race.runs.keys()]) if (people.has(slot)) race.stop(people.get(slot)); for (const b of extra.values()) endBonus(b, "The doors are open"); clearCoins(); showSpots();
        if (G.mode === "teams") { const t = tally[0] === tally[1] ? -1 : tally[0] > tally[1] ? 0 : 1; say(t < 0 ? `Cell teams: a draw, ${tally[0]} to ${tally[1]}` : `Cell teams: ${TEAMS[t]} wins with ${tally[t]} to ${tally[1 - t]}!`); if (t >= 0) for (const p of inmates()) if (teamOf(home.get(p.slot)) === t) { K.banner(p, "YOUR TEAM WINS", "", 4, "Good"); K.sound("win", p); emit("win", p, G, 1); } }
    });
}

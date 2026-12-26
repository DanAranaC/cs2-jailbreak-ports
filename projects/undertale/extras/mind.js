// SIMON and 9 COLORS: help, modes and options. The mode "Original" with untouched options is run by the entities of the map alone, this file only watches it.
// Everything else runs in two loops of this file (generators: "yield 2" = wait 2 seconds). They use the lamps, pictures, walls, lasers, doors and buttons of the original.
const T = (name, input, value) => { for (const e of named(name)) tell(e, input, value); }, first = name => named(name)[0], still = p => people.get(p.slot) === p && p.alive;
const pick = list => list[Math.floor(Math.random() * list.length)];
function runner(end) {
    const r = { it: undefined, at: 0, begin(it) { r.it = it; r.at = now; }, stop() { const was = r.it; r.it = undefined; if (was) end(); }, tick() {
        if (!r.it || now < r.at - .001) return; const it = r.it; let step;
        try { step = it.next(); } catch (error) { safely("mind loop", () => { throw error; }); step = { done: true }; }
        if (r.it !== it) return; if (step.done) r.stop(); else r.at = now + step.value; } };
    return r;
}

// ================================================================ SIMON
const HUES = ["", "green", "red", "blue", "yellow"], WORD = HUES.map(h => h.toUpperCase()), SEATS = [1, 2, 3, 4], LAST = 15, booth = b => { const x = -2454 + 192 * (b - 1); return [x - 64, 3520, -20, x + 64, 3656, 120]; };
const freshSimon = () => ({ seats: [], row: [], phase: "", open: false, clock: 0, total: 1, losers: 0, lit: {}, word: 0 });
let S = freshSimon(); const watch = { since: -9, seats: [], round: 0 };
const simon = K.game({
    id: "simon", title: "SIMON", goal: "Remember the colors and press them in the same order.", area: [[-2810, 3050, -10, -1640, 4400, 500], [-2810, 2300, -10, -2380, 3050, 500]],
    help: [
        ["How to play", "1. Go into one of the 4 rooms. The door will close.", "2. Watch the 4 lights: they show a row of colors.", "3. After the last color press E on the same colors.", "4. Every round the row gets one color longer.", "Wrong color or too slow: you are out.", "The lamps on the big wall show how much time is left."],
        ["One round, step by step", "The lights play the row. The buttons are closed.", "Last color: the buttons open at once. Start pressing!", "Round 1 gives 3 seconds, each round half a second more.", "Finished early? Wait, nothing can happen to you.", "Then the next round starts: the old row and one new color.", "The original game ends after round 15."],
        ["Tips", "Say the colors in your head: green, red, blue, yellow.", "Every color has its own sound. Listen to it too.", "Long row? Learn it in groups of three colors.", "Press calmly: there is more time than you think."],
        ["Buttons for the guards", "They are on the big wall, up the stairs.", "Left button: closes the doors and starts the game.", "Right button: stops the game and opens the doors.", "Players must be in the rooms before you start.", "Losers land on the steps: the lowest place lost first."],
        ["Modes 1", "Reverse: press the row from the last color to the first.", "Double speed: the lights play twice as fast.", "Blind: no lights, only sounds and words on the screen.", "Careful: the paint of a word is a lie, read the word!", "Copycat: repeat the row and add one color of your own.", "Who fails gives a point to the others. 3 points win."],
        ["Modes 2", "Endless: no last round and faster and faster.", "Three lives: a mistake costs a life.", "Swap: two colors change places, new in every round.", "Every room has its own swap. Read it on your screen."],
        ["Options", "Lights: how fast the row is shown.", "Answer time: more or less time to press.", "First round: start with a longer row.", "Last round: who is still there after it wins.", "Color words: also writes the color on the screen."],
    ],
    modes: [
        { id: "normal", name: "Original", about: "Repeat the row. One more color in every round" }, { id: "reverse", name: "Reverse", about: "Press the row from the LAST color to the FIRST" }, { id: "fast", name: "Double speed", about: "The lights play twice as fast" },
        { id: "blind", name: "Blind", about: "No lights. Read the words, their paint is a lie" }, { id: "copy", name: "Copycat duel", about: "Repeat the row, then add one color. 3 points win" }, { id: "endless", name: "Endless", about: "No last round, faster and faster. For records" },
        { id: "lives", name: "Three lives", about: "A mistake costs one life" }, { id: "swap", name: "Swap", about: "Two colors change places. Read your screen" },
    ],
    options: [
        { id: "speed", name: "Lights", values: [[1, "normal"], [.7, "fast"], [1.5, "slow"]] }, { id: "time", name: "Answer time", values: [[1, "normal"], [1.6, "more"], [.7, "less"]] },
        { id: "from", name: "First round", values: [[1, "1"], [3, "3"], [5, "5"], [8, "8"]] }, { id: "last", name: "Last round", values: [[LAST, "15"], [10, "10"], [5, "5"]] }, { id: "words", name: "Color words", values: [[false, "off"], [true, "on"]] },
    ],
    tour: [
        { at: [-2166, 3300, 130], look: [-2166, 3640, 40], text: "Four rooms, one player in each", time: 4 }, { at: [-2454, 3560, 66], look: [-2454, 3647, 56], text: "Watch the four lights, then press the same colors with E", time: 5 },
        { at: [-2166, 4060, 230], look: [-2166, 4350, 275], text: "These lamps count the time to answer", time: 4 }, { at: [-1934, 4240, 185], look: [-1934, 4352, 156], text: "Guards: left button starts, right button stops", time: 5 }, { at: [-2520, 2640, 240], look: [-2660, 2368, 120], text: "Losers land on these steps", time: 4 },
    ],
    status: p => simonStatus(p), board: () => simonBoard(),
    recordLines: () => [["normal", "Original"], ...(simon.mode === "normal" ? [["endless", "Endless"]] : [[simon.mode, K.modeName(simon)]])].map(([id, name]) => K.topLine(simon, "round_" + id, name, v => (id === "copy" ? `${v} colors` : `round ${v}`))),
    onMode: (id, old, by) => simonStop("The mode was changed"), onReset: () => { simonRun.it = undefined; S = freshSimon(); watch.since = -9; watch.seats = []; watch.round = 0; },
});
const active = () => S.seats.filter(q => !q.out), clocked = () => S.open && now < S.clock, lamps = n => { for (let i = 1; i <= 11; i++) T("simon_countdown_" + i, i <= n ? "enable" : "disable"); };
const lock = (b, how) => { for (const h of HUES.slice(1)) T(`simon_${h}_button_${b}`, how); }, dark = () => { for (const h of HUES.slice(1)) T(`simon_${h}_display_*`, "disable"); };
const original = () => !!first("simon_display_all").on, simonPlain = () => simon.mode === "normal" && simon.opt.speed === 1 && simon.opt.time === 1 && simon.opt.from === 1 && simon.opt.last === LAST;
function flash(b, hue, time, light = true) {     // light and sound of one color. A second flash of the same light must not be put out by the first one
    const key = `${b} ${hue}`, ticket = S.lit[key] = {}, at = S; if (light) T(`simon_${HUES[hue]}_display_${b}`, "enable"); T(`simon_${HUES[hue]}_sound_${b}`, "volume", "10");
    later(time, () => { if (S !== at || S.lit[key] !== ticket) return; T(`simon_${HUES[hue]}_display_${b}`, "disable"); T(`simon_${HUES[hue]}_sound_${b}`, "volume", "0"); }, "simon light");
}
const simonRun = runner(() => { S = freshSimon(); for (const b of SEATS) lock(b, "lock"); lamps(0); dark(); T("simon_door", "open"); T("simon_stop_button", "lock"); later(1, () => { if (!simonRun.it) T("simon_start_button", "unlock"); }, "simon free"); K.clean(simon); });
// The original can leave its clock and buttons on when it is stopped exactly while the last color shows
function quiet() { for (const n of ["simon_timer", "simon_timer_display", "simon_countdown_timer", "simon_teleport_relay_*"]) T(n, "disable"); T("simon_mode_*", "setvalue", "0"); for (const b of SEATS) lock(b, "lock"); lamps(0); dark(); }
function simonStop(why) {
    if (simonRun.it) { say(`Simon: ${why}`); simonRun.stop(); } else if (original()) { const wait = Math.max(0, watch.since + .7 - now); later(wait, () => { if (!original()) return; const e = first("simon_stop_button"); e.locked = false; e.ready = 0; press(e); later(.9, () => { if (!simonRun.it && !original()) quiet(); }, "simon quiet"); say(`Simon: ${why}`); }, "simon stop"); }     // the original still has orders of its start on the way: let them pass
}
pressed("simon_start_button", (e, p) => {
    if (simonRun.it) return true; if (simonPlain()) { watch.since = now; watch.round = 0; watch.seats = []; return; }
    const seats = SEATS.map(b => { const q = K.all().find(o => within(o, booth(b))); return q && { p: q, b, n: 0, done: false, out: false, lives: 3, points: 0, best: 0 }; }).filter(Boolean); if (!seats.length) { pop(p, "Nobody stands in the rooms"); K.sound("wrong", p); return true; }
    S = freshSimon(); S.seats = seats; S.starters = seats.length; T("simon_start_button", "lock"); T("simon_stop_button", "unlock"); T("simon_door", "close"); T("simon_start_sounds", "trigger"); quiet(); say(`Simon, ${K.modeName(simon)}: ${seats.map(q => playerName(q.p)).join(", ")}`); simonRun.begin(simon.mode === "copy" ? copycat() : rounds()); return true;
});
pressed("simon_stop_button", (e, p) => { if (!simonRun.it) return; simonStop(`stopped by ${playerName(p)}`); return true; });
HUES.slice(1).forEach((h, i) => pressed(`simon_${h}_button_*`, (e, p) => {
    if (!simonRun.it) return; later(.1, () => { e.ready = 0; }, "simon button");        // as quick as the original: 0.1 s between two presses
    const q = S.seats.find(o => o.b === Number(e.name.slice(-1)) && !o.out); if (q && q.p === p && S.open && !q.done && (!S.turn || S.turn === q)) answer(q, i + 1); return true;
}));
function expected(q) { const at = simon.mode === "reverse" ? S.row.length - 1 - q.n : q.n, hue = S.row[at]; return !q.swap?.includes(hue) ? hue : q.swap[0] === hue ? q.swap[1] : q.swap[0]; }
function answer(q, hue) {
    for (const b of S.turn ? SEATS : [q.b]) flash(b, hue, .3);
    if (S.turn && q.n === S.row.length) { S.row.push(hue); q.n++; q.done = true; return; }     // copycat: his own new color
    if (hue !== expected(q)) return fail(q, `wrong, it was ${WORD[expected(q)]}`); q.n++; if (!S.turn && q.n === S.row.length) { q.done = true; K.sound("coin", q.p); }
}
function fail(q, why) {
    q.done = true; q.failed = true; q.why = why; lock(q.b, "lock"); K.sound("lose", q.p); if (S.turn) return K.banner(q.p, "WRONG", why, 2, "Bad");
    if (simon.mode === "lives" && --q.lives > 0) return K.banner(q.p, "WRONG", `${why}. Lives left: ${q.lives}`, 2.5, "Bad"); sendOut(q, why);
}
function sendOut(q, why) { if (q.out) return; q.out = true; const to = first("simon_destination" + Math.min(4, ++S.losers)); if (still(q.p)) { movePlayer(q.p, to.o, to.a); K.banner(q.p, "OUT", why, 3, "Bad"); } say(`Simon: ${playerName(q.p)} is out (${why})`); }
function simonLeft() { for (const q of active()) if (!still(q.p) || !within(q.p, booth(q.b))) { q.out = true; q.done = true; lock(q.b, "lock"); say("Simon: a player left the game"); } }
const newHue = () => { const [a, b] = S.row.slice(-2); let h = 1 + Math.floor(Math.random() * 4); if (h === a && h === b) h = h % 4 + 1; return h; };         // never three times the same in a row
function* rounds() {
    const mode = simon.mode, endless = mode === "endless"; K.banner(active().map(q => q.p), "SIMON", simon.modes.find(m => m.id === mode).about, 2); yield 1.2; while (S.row.length < simon.opt.from - 1) S.row.push(newHue());
    while (true) {
        S.row.push(newHue()); const n = S.row.length; for (const q of active()) Object.assign(q, { n: 0, done: false, failed: false, swap: undefined });
        if (mode === "swap") { for (const q of active()) { const a = 1 + Math.floor(Math.random() * 4); q.swap = [a, (a + Math.floor(Math.random() * 3)) % 4 + 1]; K.banner(q.p, `${WORD[q.swap[0]]} = ${WORD[q.swap[1]]}`, "These two change places", 2); } S.phase = "swap"; yield 1.8; }
        S.phase = "show"; const step = .5 * simon.opt.speed * (mode === "fast" ? .5 : endless ? Math.max(.45, .97 ** n) : mode === "blind" ? 1.6 : 1);
        for (let i = 0; i < n; i++) {
            simonLeft(); S.word = S.row[i]; S.shown = i + 1; for (const b of SEATS) flash(b, S.row[i], step * .8, mode !== "blind");
            if (mode === "blind") K.banner(active().map(q => q.p), WORD[S.row[i]], `color ${i + 1} of ${n}`, step * .8, pick(["Gold", "White", "Good", "Bad"])); yield i < n - 1 ? step : .1;        // the buttons open right after the last color
        }
        S.phase = "answer"; S.open = true; S.total = (n / 2 + 2.5) * simon.opt.time * (mode === "blind" || mode === "swap" || mode === "reverse" ? 1.25 : 1); S.clock = now + .5 + S.total; for (const q of active()) lock(q.b, "unlock");
        while (now < S.clock && active().some(q => !q.done)) { simonLeft(); lamps(Math.min(11, Math.ceil(S.clock - now))); yield 0; }
        S.open = false; S.word = 0; S.phase = "wait"; lamps(0); for (const b of SEATS) lock(b, "lock"); for (const q of active()) if (!q.done) fail(q, "too slow");
        for (const q of active()) if (!q.failed) { q.best = n; if (simon.opt.from === 1 && simon.opt.time <= 1 && simon.opt.speed <= 1) K.record(simon, "round_" + mode, q.p, n, false); }
        yield .9; simonLeft(); const left = active();
        if (!left.length) { const top = Math.max(...S.seats.map(q => q.best)), best = S.seats.filter(q => q.best === top); if (S.starters > 1 && best.length === 1 && top) K.win(best[0].p, simon, 3, `got the farthest: round ${top}`); else say(S.starters > 1 ? "Simon: all out in the same round, nobody wins" : `Simon: ${playerName(S.seats[0].p)} finished ${top} rounds`); return; }
        if (S.starters > 1 && left.length === 1 && !endless) return K.win(left[0].p, simon, 3, `is the last one in Simon, round ${n}`);
        if (n >= (endless ? 99 : simon.opt.last)) { T("simon_end_sounds", "trigger"); for (const q of left) K.win(q.p, simon, S.starters > 1 ? 3 : 1, `finished all ${n} rounds of Simon`); return; }
    }
}
function* copycat() {            // no lights to watch: each player shows the others the next color
    K.banner(active().map(q => q.p), "COPYCAT", "Repeat the row, then add one color", 2.5); yield 1.5; let at = 0, longest = 0;
    while (true) {
        simonLeft(); const list = active(); if (!list.length) return say("Simon: nobody is left"); if (S.starters > 1 && list.length === 1) return K.win(list[0].p, simon, 3, "wins the Copycat duel");
        const q = S.turn = list.find(o => o.b > at) ?? list[0]; at = q.b; Object.assign(q, { n: 0, done: false, failed: false }); const n = S.row.length;
        K.banner(q.p, "YOUR TURN", n ? `Repeat ${n}, then add one color` : "Press any color to begin", 2, "Good"); S.phase = "answer"; S.open = true; S.total = (n / 2 + 4) * simon.opt.time; S.clock = now + S.total; lock(q.b, "unlock");
        while (now < S.clock && !q.done && !q.out) { simonLeft(); lamps(Math.min(11, Math.ceil(S.clock - now))); yield 0; }
        S.open = false; S.phase = "wait"; lamps(0); lock(q.b, "lock"); if (!q.done) fail(q, "too slow"); if (q.out) { yield .5; continue; }
        if (!q.failed) { longest = Math.max(longest, S.row.length); K.record(simon, "round_copy", q.p, S.row.length, false); yield .6; continue; }
        say(`Simon: ${playerName(q.p)} failed at ${n} colors`); yield 1.5; if (S.starters < 2) return say(`Simon: ${playerName(q.p)} made a row of ${longest} colors`);
        for (const o of active()) if (o !== q) o.points++; const best = active().sort((a, b) => b.points - a.points); if (best[0]?.points >= 3) { for (const o of best) if (o.points >= 3) K.win(o.p, simon, 3, "wins the Copycat duel"); return; }
        S.row = []; at = q.b - 1;                       // who failed begins the next row
    }
}
// the original: who sat there, how far they came
before("simon_round", "add", e => { if (simonRun.it) return; for (const p of K.all()) if (SEATS.some(b => within(p, booth(b)))) K.record(simon, "round_normal", p, e.value, false); });
before("simon_display_all", "trigger", e => { if (e.on && !simonRun.it) watch.round = first("simon_round").value; });
function simonStatus(p) {
    if (!simonRun.it) {
        if (!original()) return; const n = first("simon_round").value, mine = SEATS.find(b => within(p, booth(b))), clock = first("simon_timer"), open = !first("simon_red_button_1").locked, hue = simon.opt.words && !open ? [1, 2, 3, 4].find(h => first(`simon_${HUES[h]}_display_1`).on) : undefined;
        if (!open) return { big: hue ? WORD[hue] : `ROUND ${n}`, small: `Watch the lights: ${n} color${n > 1 ? "s" : ""}` };
        const done = mine && clock.on && !first("simon_teleport_relay_" + mine).on; return { big: done ? "RIGHT!" : `ROUND ${n}`, small: !mine ? "The players answer now" : done ? "Wait for the next round" : `Your turn: ${first("simon_player_round_" + mine).value} of ${n}`, part: clock.on ? (clock.next - now) / clock.every : 1 };
    }
    const q = active().find(o => o.p === p), n = S.row.length, rule = q?.swap ? `${WORD[q.swap[0]]} = ${WORD[q.swap[1]]}.  ` : simon.mode === "reverse" ? "LAST to FIRST.  " : "", part = clocked() ? (S.clock - now) / S.total : undefined;
    if (S.turn) return { big: S.turn === q ? "YOUR TURN" : playerName(S.turn.p), small: S.turn.n < n ? `Repeat the row: ${S.turn.n} of ${n}` : S.open ? "Now add one new color" : `The row has ${n} colors`, part };
    if (S.phase === "show") return { big: simon.opt.words && simon.mode !== "blind" && S.word ? WORD[S.word] : `ROUND ${n}`, small: `${rule}Watch: ${S.shown} of ${n}` };
    if (S.phase === "answer") return { big: q?.done ? (q.failed ? "WRONG" : "RIGHT!") : `ROUND ${n}`, small: !q ? "The players answer now" : q.done ? "Wait for the others" : `${rule}Your turn: ${q.n} of ${n}`, part };
    return { big: n ? `ROUND ${n}` : "SIMON", small: rule || "Get ready" };
}
function simonBoard() {
    if (!simonRun.it) return; const mode = simon.mode;
    return { title: K.modeName(simon), lines: S.seats.map(q => `Room ${q.b}  ${playerName(q.p)}: ${q.out ? `out, round ${q.best}` : mode === "copy" ? `${q.points} points` : `${q.failed ? "wrong" : `${q.n} of ${S.row.length}`}${mode === "lives" ? `, ${q.lives} lives` : ""}`}`) };
}

// ================================================================ 9 COLORS
// The hurt boxes of the original know where each order is right: touching the box = wrong. Seen when you look at the picture wall: front = close to it.
const RULES = {
    white: ["WHITE", "Tile in the middle of the front row"], orange: ["ORANGE", "Tile in front, left"], blue: ["BLUE", "Tile in front, right"], purple: ["PURPLE", "Tile in the middle row, left"], red: ["RED", "The tile in the middle"], yellow: ["YELLOW", "Tile in the middle row, right"],
    green: ["GREEN", "Tile at the back, left"], black: ["BLACK", "Tile in the middle of the back row"], brown: ["BROWN", "Tile at the back, right"], front: ["FRONT", "The 3 tiles next to the picture wall"], back: ["BACK", "The 3 tiles far from the picture wall"], left: ["LEFT", "The 3 tiles on the left"], right: ["RIGHT", "The 3 tiles on the right"],
    middle: ["MIDDLE", "The tile in the middle of all"], corner: ["CORNER", "One of the 4 corner tiles"], crouch: ["CROUCH", "Any tile, but hold crouch"], ladder: ["LADDER", "Jump on a ladder at the side and hold on"], triplejump: ["TRIPLE JUMP", "Jump again and again, any tile"], lasers: ["LASERS", "Low laser: jump. High laser: crouch"],
};
const TILE = ["white", "orange", "blue", "purple", "red", "yellow", "green", "black", "brown"], AREA = ["front", "back", "left", "right", "middle", "corner"], SPECIAL_ORDERS = ["ladder", "triplejump", "lasers"], ALL = [...TILE, ...AREA, "crouch", ...SPECIAL_ORDERS], TURNED = { left: "right", right: "left", front: "back", back: "front" };
const CENTER = [0, 1, 2].flatMap(i => [0, 1, 2].map(j => [-768 + 128 * i, 2172 + 128 * j, 0])), onField = (p, low = -30) => p.at[0] > -872 && p.at[0] < -408 && p.at[1] > 2068 && p.at[1] < 2532 && p.at[2] > low, WINDOW = .5, TRICK = .4;
const freshColors = () => ({ who: [], n: 0, now: undefined, spec: undefined, walls: [], starters: 0, idle: 0 });
let C = freshColors(); const seen = { key: undefined, at: 0, pace: 3, since: -9, n: 0, count: new Map() };
const colors = K.game({
    id: "colors", title: "9 COLORS", goal: "Do what the picture on the wall says before the time is over.", area: [[-960, 1560, -170, 40, 1990, 240], [-960, 1990, -170, -310, 2640, 240]],
    help: [
        ["How to play", "Stand on the 9 colored tiles over the hole.", "A picture on the wall gives an order. Do it quickly!", "When the time is over, walls fill every wrong place.", "Who is in a wrong place dies. Then the next order comes.", "First 3 seconds, then 2, and at the end 1.5 seconds.", "New here? Ask the guards for the mode Practice."],
        ["Every order: look at the picture wall", "A COLOR: stand on that tile, with your whole body.", "Front row:   ORANGE   WHITE   BLUE", "Middle row:  PURPLE   RED   YELLOW", "Back row:   GREEN   BLACK   BROWN", "FRONT, BACK, LEFT, RIGHT: the 3 tiles on that side.", "MIDDLE: the red tile.   CORNER: one of the 4 corners.", "CROUCH: any tile.   LADDER: hang on one, at 4 sides.", "TRIPLE JUMP: keep jumping.   LASERS: jump or crouch."],
        ["Hard orders", "LADDER: 4 ladders appear at the sides, over the edge.", "Jump at one and stay on it until the picture goes.", "TRIPLE JUMP: jump 3 times. The second one must be done.", "LASERS: the low one comes from the wall. Jump over it.", "The high one comes from the left side. Crouch under it."],
        ["Buttons for the guards", "They are on the wall across from the field.", "Left button: starts the game.", "Right button: stops the game.", "Send the players to the tiles first. The hole kills.", "Hold F for modes and options."],
        ["Modes 1", "Practice: slow, arrows show the place, nobody gets hurt.", "Speed up: every order gives less time. Last one wins.", "Simon says: obey only when it begins with SIMON SAYS.", "If not, stand still. Who moves after 1 second is out.", "Memory: watch the whole row first, then do it alone."],
        ["Modes 2", "Opposite: LEFT is right, FRONT is back. A color, MIDDLE", "or CORNER: be anywhere else. CROUCH: stand up.", "Double: two orders at once, like RED and CROUCH.", "Mystery: tiles get a cross one by one.", "Only the last tile without a cross is safe."],
        ["Options", "Time: seconds for each order.", "Mistake: death, 34 damage, only out, 3 lives or points.", "Points: nobody is out. 15 orders, 1 point for each.", "The first one in the right place gets 1 point more.", "Lasers, ladder, triple jump: take them out of the game.", "Arrows: show the right place, for beginners."],
    ],
    modes: [
        { id: "normal", name: "Original", about: "Follow the picture. 3 seconds, later 2 and 1.5" }, { id: "practice", name: "Practice", about: "Slow, with arrows. Mistakes do not hurt" }, { id: "speed", name: "Speed up", about: "Every order gives less time. The last one wins" }, { id: "simon", name: "Simon says", about: "No SIMON SAYS before the order? Then stand still" },
        { id: "memory", name: "Memory", about: "Watch some orders, then do them from memory" }, { id: "opposite", name: "Opposite", about: "Do the opposite. A color: be anywhere else" }, { id: "double", name: "Double order", about: "Two orders at the same time" }, { id: "mystery", name: "Mystery", about: "Tiles get crosses. Find the last one without" },
    ],
    options: [
        { id: "time", name: "Time", values: [[0, "like the mode"], [5, "5 s"], [4, "4 s"], [3, "3 s"], [2, "2 s"], [1.5, "1.5 s"]] }, { id: "mistake", name: "Mistake", values: [["kill", "death"], ["hit", "34 damage"], ["out", "only out"], ["lives", "3 lives"], ["points", "points, 15 orders"]] },
        { id: "lasers", name: "Lasers", values: [[true, "on"], [false, "off"]] }, { id: "ladder", name: "Ladder", values: [[true, "on"], [false, "off"]] }, { id: "triplejump", name: "Triple jump", values: [[true, "on"], [false, "off"]] }, { id: "helper", name: "Arrows", values: [[false, "off"], [true, "on"]] },
    ],
    tour: [
        { at: [-640, 1800, 190], look: [-640, 2300, 0], text: "The field: 9 tiles over a deep hole", time: 4 }, { at: [-560, 2300, 170], look: [-950, 2300, 159], text: "The order comes on this wall. FRONT is the row next to it", time: 5 }, { at: [-460, 2300, 215], look: [-660, 2300, 0], text: "LEFT and RIGHT: as you see them now", time: 5 },
        { at: [-640, 2300, 190], look: [-640, 2508, 170], text: "On LADDER four ladders appear at the sides, like here", time: 4 }, { at: [-556, 1690, 90], look: [-556, 1569, 66], text: "Guards: start and stop", time: 4 },
    ],
    status: p => colorStatus(p), board: () => colorBoard(),
    recordLines: () => [K.topLine(colors, "orders_normal", "Original", v => `${v} orders`), ...(["normal", "practice"].includes(colors.mode) ? [K.topLine(colors, "orders_speed", "Speed up", v => `${v} orders`)] : [K.topLine(colors, "orders_" + colors.mode, K.modeName(colors), v => `${v} orders`)])],
    onMode: () => colorStop("The mode was changed"), onOption: id => { if (id === "helper") arrows(colorRun.it ? C.now && C.spec : colorsOn() && seen.key && { keys: [seen.key] }); }, onReset: () => { colorRun.it = undefined; C = freshColors(); Object.assign(seen, { key: undefined, since: -9, n: 0 }); seen.count.clear(); },
});
const colorsOn = () => !!first("ninecolorson").locked && !first("ninecolorsoff").locked, colorsPlain = () => { const o = colors.opt; return colors.mode === "normal" && !o.time && o.mistake === "kill" && o.lasers && o.ladder && o.triplejump; }, Z_TIMERS = ["z_time", "z_time2", "z_time3", "z_difficulty_timer", "z_difficulty_timer2"];
const allows = key => !SPECIAL_ORDERS.includes(key) || colors.opt[key], playing = () => C.who.filter(q => !q.out), hurts = (box, key) => { const e = first("hurt_" + key); return !!e && touches(box, e); }, beam = box => ["simonsays_laser_hurt", "simonsays_laser_hurt1"].some(n => { const e = first(n); return e.on && touches(box, e); });
function pictures(keys = []) { for (const k of ALL) T("togglesay_" + k, keys.includes(k) ? "enable" : "disable"); const l = keys.includes("ladder") ? "enable" : "disable"; T("simonsays_ladder", l); T("simonsays_ladder_brush", l); }
function walls(keys) { for (const k of C.walls) if (!keys.includes(k)) T("togglewall_" + k, "disable"); for (const k of keys) T("togglewall_" + k, "enable"); C.walls = keys; }
const colorRun = runner(() => { pictures(); walls([]); C = freshColors(); T("z_music", "stopsound"); T("z_music_timer", "disable"); T("ninecolorsoff", "lock"); later(3, () => { if (!colorRun.it) T("ninecolorson", "unlock"); }, "colors free"); K.clean(colors); });
function colorStop(why) {
    if (colorRun.it) { for (const q of C.who) tally(q); say(`9 Colors: ${why}`); colorRun.stop(); } else if (first("ninecolorson").locked) later(Math.max(0, seen.since + .6 - now), () => { if (!colorsOn()) return; const e = first("ninecolorsoff"); e.ready = 0; press(e); say(`9 Colors: ${why}`); }, "colors stop");
}
pressed("ninecolorson", (e, p) => {
    if (colorRun.it) return true; if (colorsPlain()) { Object.assign(seen, { since: now, n: 0, key: undefined, pace: 3 }); seen.count.clear(); return; }
    C = freshColors(); T("ninecolorson", "lock"); T("ninecolorsoff", "unlock"); for (const z of Z_TIMERS) T(z, "disable"); T("simonsays_laser_hurt", "setdamage", "0"); T("simonsays_laser_hurt1", "setdamage", "0"); T("z_music", "playsound"); T("z_music_timer", "enable"); say(`9 Colors, ${K.modeName(colors)}: ${playerName(p)} started it. Go to the tiles!`); colorRun.begin(orders()); return true;
});
pressed("ninecolorsoff", (e, p) => { if (colorRun.it) { colorStop(`stopped by ${playerName(p)}`); return true; } for (const s of seen.count.keys()) keepOriginal(s); seen.count.clear(); seen.key = undefined; K.clean(colors); });
// orders of the original that are still on the way must not mix with this loop
before("z_start2", "trigger", () => !!colorRun.it); before("z_start3", "trigger", () => !!colorRun.it); before("z_randomizer*", "pickrandom", e => { if (colorRun.it) return true; const m = e.name.match(/^z_randomizer(\d)$/); if (m) seen.pace = [0, 3, 2, 1.5][Number(m[1])]; });
before("togglesay_*", "toggle", e => {         // the original shows or hides a picture
    if (colorRun.it) return true; const key = e.name.slice(10); if (e.on) { if (seen.key === key) { seen.key = undefined; K.clean(colors); } return; } if (!colorsOn()) return; Object.assign(seen, { key, at: now, n: seen.n + 1 });
    const here = K.all().filter(p => onField(p)); for (const [slot, c] of [...seen.count]) if (here.some(p => p.slot === slot)) c.n++; else { keepOriginal(slot); seen.count.delete(slot); } for (const p of here) if (!seen.count.has(p.slot)) seen.count.set(p.slot, { p, n: 0 }); arrows({ keys: [key] });
});
before("togglewall_*", "toggle", () => !!colorRun.it); before("simonsays_ladder*", "toggle", () => !!colorRun.it);
function keepOriginal(slot) { const c = seen.count.get(slot); if (c?.n > 0 && !colors.opt.helper && c.p.pawn?.IsValid()) K.record(colors, "orders_normal", c.p, c.n, false); }

const tall = at => [at[0] - 16, at[1] - 16, 0, at[0] + 16, at[1] + 16, 54];
function wrongPlace(box, spec) {      // only the place, not crouch or jump
    if (spec.tile !== undefined) { const c = CENTER[spec.tile]; return box[0] < c[0] - 64 || box[3] > c[0] + 64 || box[1] < c[1] - 64 || box[4] > c[1] + 64; }
    if (spec.not) return CENTER.some(c => !hurts(tall(c), spec.not) && box[0] < c[0] + 64 && box[3] > c[0] - 64 && box[1] < c[1] + 64 && box[4] > c[1] - 64);
    return spec.keys.some(k => (TILE.includes(k) || AREA.includes(k)) && hurts(box, k));
}
function wrong(q, spec) {
    const p = q.p; if (!onField(p)) return "You left the tiles"; if (spec.trick) return q.moved ? "Simon did not say it" : spec.keys[0] === "crouch" && p.box[5] - p.box[2] < 60 ? "Simon did not say it" : undefined;
    if (spec.stand) return p.box[5] - p.box[2] < 60 ? "Opposite of crouch: stand up" : undefined; if (wrongPlace(p.box, spec)) return "Wrong place";
    for (const k of spec.keys) { if (k === "crouch" && hurts(p.box, k)) return "You did not crouch"; if (k === "ladder" && hurts(p.box, k)) return "You were not on a ladder"; if (k === "triplejump" && q.jumps < 2 && hurts(p.box, k)) return "Not enough jumps"; if (k === "lasers" && q.burned) return "The laser touched you"; }
}
function arrows(spec) {
    K.clean(colors); if (!spec || spec.tile !== undefined || spec.hidden || !(colors.opt.helper || colors.mode === "practice") || spec.trick) return; const down = (at, color) => K.arrow(colors, add(at, [0, 0, 95]), add(at, [0, 0, 45]), 3, color, [1, 0, 0]);
    if (spec.keys.includes("ladder")) return [[-835, 2300], [-445, 2300], [-640, 2496], [-640, 2104]].forEach(([x, y]) => K.arrow(colors, [x, y, 60], [x, y, 100], 3, K.color.yellow, [1, 0, 0])); if (!spec.not && !spec.keys.some(k => TILE.includes(k) || AREA.includes(k))) return;
    for (const c of CENTER) { const bad = wrongPlace(tall(c), spec); if (bad !== !!spec.not) continue; const color = spec.not ? K.color.red : K.color.cyan; K.box(colors, [c[0] - 58, c[1] - 58, 0, c[0] + 58, c[1] + 58, 0], 2.5, color); if (!spec.not) down(c, color); }       // opposite: a red frame around the forbidden place
}
function sweep(ends) {           // one of the two lasers of the original, so that it has passed when the time is over
    const [name, track] = pick([["simonsays_laser_train", "simonsays_laser_track1"], ["simonsays_laser_train1", "simonsays_laser_track6"]]), time = ends - now >= 3 ? 2 : 1, ticket = C.spec; T(name, "setspeedreal", "0"); T(name, "teleporttopathnode", track); T("simonsays_sound_laser", "playsound");
    later(Math.max(.2, ends - now - time), () => { if (colorRun.it && C.spec === ticket) T(name, "setspeedreal", String(512 / time)); }, "laser");
}
const fair = () => !colors.opt.time && SPECIAL_ORDERS.every(allows) && ["kill", "out"].includes(colors.opt.mistake) && !colors.opt.helper && colors.mode !== "practice";
function tally(q) { if (q.kept) return; q.kept = true; if (q.n > 0 && fair() && q.p.pawn?.IsValid()) K.record(colors, "orders_" + colors.mode, q.p, q.n, false); }
function leaveGame(q, why) { if (q.out) return; q.out = true; tally(q); if (still(q.p)) { if (onField(q.p) || q.p.at[2] < -30) movePlayer(q.p, [-860 + 60 * (C.who.indexOf(q) % 8), 1900, 2], [0, 90]); K.banner(q.p, "OUT", why, 3, "Bad"); } }
function backIn(q, spec) { const good = CENTER.filter(c => !wrongPlace(tall(c), spec)), c = pick(good.length ? good : CENTER); movePlayer(q.p, add(c, [0, 0, 2])); }
function mistake(q, spec, why) {
    const how = colors.mode === "practice" ? "practice" : colors.opt.mistake, p = q.p; q.judged = true; q.last = why; if (how !== "practice" && !onField(p) && p.at[2] > -30) return leaveGame(q, why); K.sound("wrong", p);          // walked away: he is out, but nobody gets hurt outside
    if (how === "practice") return K.banner(p, "WRONG", spec.hidden || !RULES[spec.keys?.[0]] ? why : `${why}. ${RULES[spec.keys[0]][1]}`, 2, "Bad"); if (how === "points") { if (!onField(p)) backIn(q, spec); return K.banner(p, "NO POINT", why, 1.5, "Bad"); }
    if (how === "lives" && --q.lives > 0) { backIn(q, spec); return K.banner(p, `${q.lives} LIVES`, why, 1.5, "Bad"); } const mortal = p.team === 2 || solo; if (how === "hit" && mortal) { hurt(p, 34); if (still(p)) { if (!onField(p)) backIn(q, spec); K.banner(p, "WRONG", why, 1.5, "Bad"); } else leaveGame(q, why); return; }
    if (how === "kill" && mortal) { hurt(p, 999); return leaveGame(q, why); } leaveGame(q, why);            // guards who play are only sent out
}
const inHole = p => p.at[2] < -30 && within(p, [-1000, 1960, -200, -300, 2660, 0]);
const enter = p => { const q = { p, n: 0, lives: 3, points: 0, out: false, jumps: 0, last: "" }; C.who.push(q); return q; };
function lookAfter() {           // every tick: who left, who fell, who jumps
    const soft = colors.mode === "practice" || colors.opt.mistake !== "kill";
    if (colors.mode === "practice") { for (const p of K.all()) if (inHole(p)) backIn({ p }, C.spec ?? { keys: [] }); C.who = C.who.filter(q => still(q.p) && onField(q.p)); for (const p of K.all()) if (onField(p) && !C.who.some(q => q.p === p)) enter(p); }
    for (const q of playing()) {
        const p = q.p; if (!still(p)) { leaveGame(q, "dead"); continue; }
        if (p.at[2] < -30) { if (soft && inHole(p)) { if (!C.spec) backIn(q, C.spec ?? { keys: [] }); else if (!q.judged) mistake(q, C.spec, "You fell"); if (!q.out && p.at[2] < -30) backIn(q, C.spec); } continue; }      // the hole would kill, also in the modes without death
        const up = p.box[5] > 97 && p.at[2] < 90; if (up && !q.up) q.jumps++; q.up = up; if (beam(p.box)) q.burned = true;
        const s = C.spec; if (!s || !C.now) continue; if (s.trick && now > C.now.start + 1) { q.spot ??= [...p.at]; if (Math.hypot(p.at[0] - q.spot[0], p.at[1] - q.spot[1]) > 40 || p.at[2] > q.spot[2] + 20) q.moved = true; }
        if (!wrongPlace(p.box, s)) q.right ??= now; else q.right = undefined;
    }
}
function* one(spec, time) {      // shows one order, waits, looks who is wrong
    C.spec = spec; C.n++; for (const q of C.who) Object.assign(q, { judged: false, jumps: 0, up: true, burned: false, moved: false, spot: undefined, right: undefined }); C.now = { start: now, end: now + time, time }; const ends = C.now.end;
    if (!spec.hidden) pictures(spec.show ?? spec.keys); arrows(spec); if (!spec.trick && spec.keys.includes("lasers")) sweep(ends + WINDOW); if (spec.say) K.banner(colors, spec.say, spec.sub ?? "", Math.min(time, 1.6), spec.paint ?? "Gold"); K.sound("tick", [-640, 2300, 60]);
    let crossed = 0; while (now < ends) { lookAfter(); if (spec.cross && crossed < 8 && now >= ends - time + time * .85 * (crossed + 1) / 8) cross(spec.cross[crossed++]); yield 0; }
    const until = now + WINDOW, solid = spec.trick || spec.not || spec.tile !== undefined || spec.stand ? [] : spec.keys.filter(k => first("togglewall_" + k)); let up = false;
    if (spec.hidden) pictures(spec.keys);           // memory: now everybody sees what it was
    while (now < until) {
        lookAfter(); for (const q of playing()) if (!q.judged && !(q.p.at[2] < -30)) { const why = wrong(q, spec); if (why) mistake(q, spec, why); }
        if (!up && solid.length && !K.all().some(p => solid.some(k => touches(p.box, first("togglewall_" + k))))) { walls(solid); up = true; } yield 0;      // no walls while somebody would be stuck in them
    }
    const good = playing().filter(q => !q.judged); for (const q of good) { q.n++; q.points++; q.last = "right"; if (colors.mode === "practice") K.banner(q.p, "RIGHT", "", .8, "Good"); }
    if (colors.opt.mistake === "points" && good.length > 1 && !spec.trick && !spec.stand && spec.keys?.every(k => TILE.includes(k) || AREA.includes(k))) { const [a, b] = good.filter(q => q.right).sort((x, y) => x.right - y.right); if (a && a.right < (b?.right ?? Infinity)) { a.points++; K.pop(a.p, "First! +1 point"); } }
    walls([]); pictures(); K.clean(colors); C.spec = C.now = undefined;
}
function cross(j) { const c = add(CENTER[j], [0, 0, .5]); K.square(colors, c, 118, K.color.black); for (const s of [1, -1]) K.line(colors, add(c, [-45, -45 * s, .5]), add(c, [45, 45 * s, .5]), 5, K.color.red); }
function plan(mode, before) {    // one order for this mode
    const other = list => pick(list.filter(k => allows(k) && k !== before)), plain = k => ({ keys: [k], name: RULES[k][0], how: RULES[k][1] });
    if (mode === "simon") { const k = other([...ALL.filter(q => q !== "lasers")]), trick = Math.random() < TRICK, s = plain(k); return { ...s, trick, name: (trick ? "" : "SIMON SAYS: ") + s.name, say: (trick ? "" : "SIMON SAYS: ") + s.name, how: "Obey only when Simon says it", paint: trick ? "White" : "Gold" }; }
    if (mode === "opposite") { const k = other([...TILE, ...AREA, "crouch"]), s = { show: [k], id: k, name: RULES[k][0], how: "Do the OPPOSITE!" }; return k === "crouch" ? { ...s, keys: [], stand: true } : TURNED[k] ? { ...s, keys: [TURNED[k]] } : { ...s, keys: [], not: k }; }
    if (mode === "double") { const pair = Math.random() < .5 ? [other(TILE), "crouch"] : [pick(["left", "right"]), pick(["front", "back"]), ...(Math.random() < .3 ? ["crouch"] : [])]; return { keys: pair, id: pair[0], name: pair.map(k => RULES[k][0]).join(" + "), how: "Do both at the same time", say: pair.map(k => RULES[k][0]).join(" + ") }; }
    if (mode === "mystery") { const list = CENTER.map((_, j) => j).sort(() => Math.random() - .5), tile = list.pop(); return { keys: [], tile, cross: list, hidden: true, name: "MYSTERY", how: "Find the last tile without a cross" }; }
    return plain(other(ALL));
}
function pace(mode, n, began) {  // seconds for order n
    if (colors.opt.time) return colors.opt.time; if (mode === "normal") return now - began < 38 ? 3 : now - began < 83 ? 2 : 1.5; if (mode === "practice") return 5;
    const [from, least, by] = { speed: [3.5, 1, .93], simon: [3.2, 1.8, .97], memory: [2.8, 1.6, .98], opposite: [3.5, 1.6, .97], double: [3.5, 1.7, .97], mystery: [5, 2.5, .96] }[mode]; return Math.max(least, from * by ** (n - 1));
}
function* orders() {
    const mode = colors.mode, practice = mode === "practice"; K.banner(colors, "9 COLORS", colors.modes.find(m => m.id === mode).about, 2.5); yield 3;
    for (let i = 3; i > 0; i--) { K.banner(colors, i, "Stay on the tiles", .9, "White"); for (const p of K.players(colors).slice(0, 3)) K.sound("beep", p); yield 1; }
    if (!practice) for (const p of K.all()) if (onField(p)) enter(p); C.starters = C.who.length; if (!C.starters && !practice) return say("9 Colors: nobody stands on the tiles"); C.on = true; const began = now; let old, turn = 0, idle = now;
    while (true) {
        turn++; const t = pace(mode, mode === "memory" ? C.n + 1 : turn, began);
        if (mode === "memory") {
            const list = [], many = Math.min(6, 2 + Math.ceil(turn / 2)); while (list.length < many) list.push(plan("list", list.at(-1)?.keys[0])); for (let i = 0; i < list.length; i++) while (SPECIAL_ORDERS.includes(list[i].keys[0]) || list[i].keys[0] === list[i - 1]?.keys[0]) list[i] = plan("list", list[i - 1]?.keys[0]);
            for (const [i, s] of list.entries()) { pictures(s.keys); C.tell = { big: s.name, small: `Remember it: ${i + 1} of ${many}` }; K.sound("tick", [-640, 2300, 60]); const till = now + 1.3; while (now < till) { lookAfter(); yield 0; } pictures(); yield .1; }
            C.tell = undefined; for (const [i, s] of list.entries()) { yield* one({ ...s, hidden: true, name: `NUMBER ${i + 1}`, how: `Do order ${i + 1} of ${many} from memory`, say: `NUMBER ${i + 1}`, paint: "White" }, t); if (over()) return; }
        } else { const s = plan(mode, old); old = s.id ?? s.keys[0]; yield* one(s, t); }
        if (practice) { if (playing().length) idle = now; else if (now > idle + 25) return say("9 Colors: practice ended, nobody is on the tiles"); } else if (over()) return;
    }
}
function over() {
    const left = playing(), points = colors.opt.mistake === "points"; if (points && C.n >= 15 || !left.length && points) { const top = Math.max(...C.who.map(q => q.points)), best = left.filter(q => q.points === top); if (C.starters < 2) say(`9 Colors: ${top} points in ${C.n} orders`); else if (!best.length) say("9 Colors: nobody is left"); for (const q of C.starters < 2 ? [] : best) K.win(q.p, colors, 3, `wins 9 Colors with ${top} points`); return true; }
    if (!left.length) { say(C.starters > 1 ? "9 Colors: nobody is left, no winner" : `9 Colors: the end after ${C.who[0].n} right orders`); return true; }
    if (C.starters > 1 && left.length === 1) { tally(left[0]); K.win(left[0].p, colors, 3, `is the last one on the 9 Colors, ${left[0].n} orders`); return true; } return false;
}
function colorStatus(p) {
    if (!colorRun.it) { if (!colorsOn()) return; const r = RULES[seen.key]; if (!r) return { big: "9 COLORS", small: "Get ready", part: 0 }; return { big: r[0], small: `${colors.opt.helper ? r[1] : `Order ${seen.n}`}   ${K.all().filter(q => onField(q)).length} on the tiles`, part: Math.max(0, 1 - (now - seen.at) / seen.pace) }; }
    const left = playing().length, q = C.who.find(o => o.p === p), count = `${left} left`; if (C.tell) return { ...C.tell, part: undefined }; if (!C.spec) return { big: K.modeName(colors), small: C.on ? count : "Go to the tiles", part: 0 };
    const s = C.spec, simple = ["normal", "speed"].includes(colors.mode) && !colors.opt.helper; return { big: s.name, small: `${simple ? `Order ${C.n}` : s.how}   ${count}${q && colors.opt.mistake === "lives" ? `, ${q.lives} lives` : ""}`, part: Math.max(0, (C.now.end - now) / C.now.time) };
}
function colorBoard() {
    if (!colorRun.it || !C.who.length) return; const how = colors.mode === "practice" ? "practice" : colors.opt.mistake;
    return { title: K.modeName(colors), lines: [...C.who].sort((a, b) => a.out - b.out || (how === "points" ? b.points - a.points : b.n - a.n)).slice(0, 8).map(q => `${how === "points" ? q.points : q.n}  ${playerName(q.p)}${q.out ? "  out" : how === "lives" ? `  ${q.lives} lives` : ""}`) };
}
on("tick", () => { simonRun.tick(); colorRun.tick(); });
on("death", p => { for (const s of [p.slot]) if (seen.count.has(s)) { keepOriginal(s); seen.count.delete(s); } });

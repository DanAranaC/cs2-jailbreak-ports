// SPLEEF and the 3 POINT SHOOTOUT: tutorials, options and new modes. The first mode of both is the original, run by undertale.js
const pick = list => list[Math.floor(Math.random() * list.length)], shuffle = list => { const a = [...list]; for (let i = a.length; i-- > 1;) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const HE = "weapon_hegrenade", names = list => list.map(playerName).join(" and "), prize = players => Math.max(1, Math.min(5, players - 1));
// GiveNamedItem gives nothing back in the engine, so the new weapon is looked up
const give = (p, item, ammo = 0) => { const got = p.pawn.GiveNamedItem(item) ?? p.pawn.FindWeapon(item), gun = got?.IsValid ? got : p.pawn.FindWeaponBySlot(item === HE ? CSGearSlot.GRENADES : /revolver|deagle/.test(item) ? CSGearSlot.PISTOL : CSGearSlot.RIFLE); if (ammo) gun?.SetReserveAmmo?.(ammo); return gun; };
// several winners: one line in the chat, not one for each
const winners = (g, list, points, message) => { if (!list.length) return; if (list.length === 1) return K.win(list[0], g, points, message); say(`${names(list.slice(0, 6))}${list.length > 6 ? " and more" : ""} ${message}! +${points} G`); K.confetti(add(list[0].at, [0, 0, 80])); K.sound("win", list[0]); for (const p of list) { K.banner(p, "YOU WIN", message, 3, "Good"); emit("win", p, g, points); } };

// ================================================================ SPLEEF
{
    const ARENA = [224, 4888, -297, 1504, 6168, 736], TOP = 236, SIZE = 128, LOST = 150;       // below LOST nobody comes back
    const tiles = named("spleef-floor"), grid = new Map(), one = n => named(n)[0], stopRelay = one("spleef_stop_relay"), station = one("spleef_weapon_station_trigger");
    for (const e of tiles) { const b = e.d.b[0]; e.col = Math.round((b[0] - ARENA[0]) / SIZE); e.row = Math.round((b[1] - ARENA[1]) / SIZE); grid.set(e.row * 10 + e.col, e); }
    const tile = (col, row) => (col < 0 || row < 0 || col > 9 || row > 9 ? undefined : grid.get(row * 10 + col)), tileAt = o => tile(Math.floor((o[0] - ARENA[0]) / SIZE), Math.floor((o[1] - ARENA[1]) / SIZE));
    const center = (e, up = 0) => [ARENA[0] + (e.col + .5) * SIZE, ARENA[1] + (e.row + .5) * SIZE, TOP + up], around = e => [-1, 0, 1].flatMap(y => [-1, 0, 1].map(x => tile(e.col + x, e.row + y))).filter(Boolean), ringOf = e => Math.min(e.col, e.row, 9 - e.col, 9 - e.row);
    const GUNS = { weapon_mag7: 35, weapon_ssg08: 90, weapon_revolver: 64, weapon_deagle: 70, weapon_nova: 64, weapon_p90: 200, weapon_negev: 300 }, BUTTON_GUN = ["weapon_mag7", "weapon_ssg08", "weapon_revolver"];
    const PULL = { thin: 1, shrink: 1, bombs: 1, color: 1, knife: .4 }, WITH_GUNS = ["normal", "teams", "power"], TEAMS = [{ name: "PINK", rgb: [255, 60, 220] }, { name: "BLUE", rgb: [60, 160, 255] }];
    const PAINT = [["RED", K.color.red], ["GREEN", K.color.green], ["BLUE", K.color.blue], ["YELLOW", K.color.yellow], ["WHITE", K.color.white]];
    const POWERS = { speed: ["FAST FEET", K.color.green], moon: ["MOON JUMP", K.color.cyan], repair: ["NEW FLOOR", K.color.white], boom: ["BIG SHOTS: 3", K.color.orange], life: ["SECOND LIFE", K.color.yellow] };
    let run, calm = 0, broken = new Map();        // run = the game of this moment. broken: tile -> { by, at }
    const g = K.game({
        id: "spleef", title: "SPLEEF", goal: "Break the floor under the others. Do not fall!", area: [ARENA, [1291, 4080, 230, 1504, 4680, 480], [240, 4461, 230, 1290, 4888, 480]],
        help: [
            ["How to play", "Shoot the FLOOR, not the players.", "One hit breaks one tile. Make holes under the others.", "Never stop moving: your own tile is the next target.", "Gravity is low. A jump is long, so look where you land.", "If you fall you are out. The last one on the floor wins.", "Everybody must be inside before the guard presses START."],
            ["Buttons for guards", "GUN: shotgun, scout or revolver. The model shows it.", "START: closes the door and gives the guns.", "STOP: ends the game, takes the guns, repairs the floor.", "The game also stops when only one player is left.", "Hold F here for modes and options."],
            ["Modes without guns", "Thin ice: a tile breaks after you step on it.", "Shrinking floor: red tiles fall. Go to the safe ones.", "Bombs: a red tile explodes. Run away from it.", "Color floor: run to the color that you read.", "In these modes a knife hit does not hurt.", "It PUSHES the other player. Use it at a hole."],
            ["Modes with weapons", "Knife spleef: cut the floor in front of your feet.", "Teams: pink against blue. The last team wins.", "Power ups: walk into the coins.", "Green speed, blue high jump, white repairs the floor.", "Orange: 3 big shots. Yellow: one second life."],
            ["Options", "Gravity, tile strength and gun: like the names say.", "Tiles come back: broken tiles return after some time.", "Time limit: then the floor falls from the outside.", "Falling: deadly like the original,", "or the player only goes back to the door."],
        ],
        modes: [
            { id: "normal", name: "Original", about: "Shoot the floor. The last one wins" }, { id: "thin", name: "Thin ice", about: "No guns. Tiles break after a step, never stand still" }, { id: "shrink", name: "Shrinking floor", about: "No guns. Red tiles fall, knives push" }, { id: "knife", name: "Knife spleef", about: "Cut the floor with the knife, hits push" },
            { id: "bombs", name: "Bombs", about: "No guns. Red tiles explode, faster and faster" }, { id: "color", name: "Color floor", about: "Run to the color that is called" }, { id: "teams", name: "Teams", about: "Pink against blue, with guns" }, { id: "power", name: "Power ups", about: "Guns, and coins with special powers" },
        ],
        options: [
            { id: "gravity", name: "Gravity", values: [["mode", "best for the mode"], [.2, "low"], [.08, "moon"], [.5, "half"], [1, "normal"]] }, { id: "strong", name: "Tiles", values: [[25, "normal"], [100, "strong"], [200, "very strong"]] },
            { id: "gun", name: "Gun", values: [["button", "from the GUN button"], ["weapon_deagle", "Deagle"], ["weapon_nova", "Nova"], ["weapon_p90", "P90"], ["weapon_negev", "Negev"], ["random", "surprise"]] }, { id: "back", name: "Tiles come back", values: [[0, "never"], [5, "after 5 s"], [10, "after 10 s"], [20, "after 20 s"]] },
            { id: "limit", name: "Time limit", values: [[0, "none"], [60, "1 minute"], [120, "2 minutes"], [180, "3 minutes"]] }, { id: "fall", name: "Falling", values: [["die", "deadly"], ["door", "back to the door"]] },
        ],
        actions: [{ id: "start", name: "Start the game", run: p => { if (!press(one("spleef_start"), p)) K.pop(p, "Wait a moment, or press STOP first"); } }, { id: "stop", name: "Stop the game", run: p => { if (!press(one("spleef_stop"), p)) K.pop(p, "No game is running"); } }, { id: "fix", name: "Repair the floor now", run: () => { for (const e of [...broken.keys()]) restore(e); } }],
        tour: [
            { at: [384, 4500, 340], look: [384, 4888, 270], text: "Prisoners go in through this door", time: 4 }, { at: [330, 5000, 600], look: [900, 5560, 236], text: "The floor has 100 tiles. Every tile can break", time: 5 }, { at: [864, 5400, 330], look: [864, 5700, 236], text: "Shoot the floor under the others and keep moving", time: 5 },
            { at: [864, 5528, 700], look: [900, 5560, 236], text: "Under the floor is a deep hole. Who falls is out", time: 4 }, { at: [1390, 4399, 320], look: [1503, 4399, 305], text: "Guards: GUN, START and STOP. Hold F for more modes", time: 5 },
        ],
        status: () => {
            if (!run) return; const left = inside().filter(p => !run.in.get(p.slot)?.out).length, part = (100 - broken.size) / 100, floor = `floor ${100 - broken.size}%`, limit = g.opt.limit && run.go ? run.start + g.opt.limit - now : undefined, clock = limit === undefined ? "" : limit > 0 ? `   ${K.time(limit).slice(0, -3)}` : "   SUDDEN DEATH";
            if (run.mode === "color" && run.go) return { big: run.phase === "look" ? `GO TO ${PAINT[run.call][0]}` : "HOLD ON", small: `round ${run.round}   ${left} left${clock}`, part: run.phase === "look" ? Math.max(0, (run.next - now) / run.wait) : 0 };
            if (run.mode === "teams" && run.go) { const n = [0, 1].map(t => side(t).length); return { big: `PINK ${n[0]} : ${n[1]} BLUE`, small: floor + clock, part }; } return { big: `${left} LEFT`, small: `${K.modeName(g)}   ${floor}${clock}`, part };
        },
        board: () => { if (!run) return; const list = [...run.in.values()].filter(s => s.tiles || s.kos).sort((a, b) => b.kos - a.kos || b.tiles - a.tiles); return list.length ? { title: "TILES AND FALLS", lines: list.slice(0, 8).map(s => `${s.tiles}   ${s.kos ? `(${s.kos} fell)  ` : ""}${s.name}`) } : undefined; },
        recordLines: () => [K.topLine(g, "tiles", "Most tiles in a game", String), K.topLine(g, "thin", "Longest on thin ice"), K.topLine(g, "bombs", "Longest with bombs"), K.topLine(g, "color", "Most color rounds", String)],
        onMode: () => { if (run) halt("The mode changed"); }, onReset: () => { run = undefined; calm = 0; broken.clear(); },
    });
    const inside = () => [...people.values()].filter(p => p.alive && within(p, ARENA)), playing = () => inside().filter(p => run.in.has(p.slot)), side = t => playing().filter(p => run.in.get(p.slot).team === t && !run.in.get(p.slot).out), usesGuns = () => WITH_GUNS.includes(run?.mode), extra = () => run && run.mode !== "normal";
    const used = () => { let n = 0; for (const m of K.marks) if (m.g === g) n += m.parts.length; return n; }, pullNow = () => (g.opt.gravity === "mode" ? PULL[run?.mode] : g.opt.gravity);
    const tileHp = () => (!run || usesGuns() || run.mode === "knife" ? g.opt.strong : Infinity);       // without weapons only the game itself breaks tiles

    // ---- tiles
    output("spleef-floor", "onbreak", (e, p) => { broken.set(e, { by: p?.person ? p : undefined, at: now }); const s = p?.person && run?.in.get(p.slot); if (s) s.tiles++; });
    before("spleef-floor", "sethealth", e => { if (tileHp() === 25) return; e.hp = tileHp(); return true; });
    function restore(e) {        // never into a player who falls through the hole at this moment
        if (e.exists) { broken.delete(e); return true; } const b = e.d.b[0], hole = [b[0], b[1], 120, b[3], b[4], TOP]; for (const p of people.values()) if (p.alive && meets(p.box, hole)) return false;
        create(e); if (run) e.hp = tileHp(); broken.delete(e); return true;
    }
    function warn(e, wait, color, then) {     // the tile gets a color and falls a moment later
        if (!e?.exists || run.warned.has(e)) return false; run.warned.set(e, { end: now + wait, then, mark: used() < 74 ? K.square(g, center(e, .6), SIZE - 8, color) : undefined }); return true;
    }
    const RINGS = [0, 1, 2, 3, 4].map(r => tiles.filter(e => ringOf(e) === r)), LINES = [...Array(10)].map((_, i) => tiles.filter(e => e.col === i));
    const PLANS = { rings: () => RINGS, wave: () => (Math.random() < .5 ? LINES : [...LINES].reverse()), sides: () => [0, 1, 2, 3, 4].map(i => [...LINES[i], ...LINES[9 - i]]), holes: () => { const a = shuffle(tiles); return [...Array(10)].map((_, i) => a.slice(i * 10, i * 10 + 10)); } };
    function shrink(plan) { run.plan = PLANS[plan](); run.step = 0; run.fallAt = now + 1; }
    function runShrink() {
        if (!run.plan || now < run.fallAt) return; const group = run.plan[run.step++]; if (!group) { run.plan = undefined; return; } const few = run.plan.length === 5, wait = run.step === run.plan.length ? 4 : 2.4;
        for (const e of group) warn(e, wait, K.color.red); K.sound("beep", center(group[0], 40)); run.fallAt = now + (few ? 7 : 4) * Math.max(.6, 1 - run.step * .06);
    }

    // ---- start and end: the original buttons and relays do the door, the guns of the first mode, the strip and the new floor
    pressed("spleef_start", (e, p) => { broken.clear(); run = { mode: g.mode, in: new Map(), warned: new Map(), start: now, go: false, by: p }; const mine = run; later(.15, () => { if (run === mine) begin(); }, "spleef"); });
    for (const n of ["shotgun", "scout", "pistol"]) before(`spleef_${n}_relay`, "trigger", (e, param, p, caller) => {
        if (!e.on || !p?.person || !run || !extra() && g.opt.gun === "button") return; if (!extra()) { arm(p); return true; } if (caller === station && run.go && usesGuns()) arm(p); return true;       // new modes give their weapons themselves, the turning gun in the air gives a new one
    });
    before("spleef_stop_relay", "trigger", (e, param, p, caller) => { if (e.on && now >= e.busy && run) finish(caller?.name === "spleef_player_autostop" ? "last" : "stopped", undefined, true); });
    function arm(p) {
        const n = g.opt.gun === "button" ? BUTTON_GUN[one("spleef_gunchoice").value] ?? BUTTON_GUN[0] : g.opt.gun === "random" ? pick(Object.keys(GUNS)) : g.opt.gun; p.pawn.DestroyWeapons(); p.pawn.GiveNamedItem("weapon_knife"); const gun = give(p, n, GUNS[n]); if (gun) (run.guns ??= []).push(gun); p.name = "hasgun";
    }
    const strip = p => { if (!p.pawn?.IsValid() || !p.pawn.IsAlive()) return; p.pawn.DestroyWeapons(); p.pawn.GiveNamedItem("weapon_knife"); p.name = "default"; };
    function begin() {
        const list = inside(); run.start = now; for (const p of list) run.in.set(p.slot, { p, name: playerName(p), tiles: 0, kos: 0, since: now }); run.players = list.length;
        if (!extra()) { run.go = true; return; } if (!list.length) { if (run.by?.person) K.pop(run.by, solo ? "Go in, hold F and click Start the game" : "Nobody is on the floor"); return halt(); }
        if (!usesGuns()) for (const p of list) strip(p); if (run.mode === "teams") { shuffle(list).forEach((p, i) => { const s = run.in.get(p.slot); s.team = i % 2; K.glow(p, TEAMS[s.team].rgb); K.banner(p, `YOU ARE ${TEAMS[s.team].name}`, "", 3); }); }
        if (usesGuns()) { for (const p of list) arm(p); return go(); } K.banner(list, K.modeName(g), g.modes.find(m => m.id === run.mode).about, 2); const mine = run; K.countdown(g, 3, () => { if (run === mine) go(); });
    }
    function go() { run.go = true; run.start = now; run.next = now + 1; for (const s of run.in.values()) s.since = now; if (run.mode === "shrink") shrink(pick(Object.keys(PLANS))); if (run.mode === "color") newColors(); }
    function halt(why) { if (!run) return; if (why) say(`Spleef: ${why}. The game stops`); finish("stopped"); }
    function openAgain(tries = 0) { if (stopRelay.on) { if (now >= stopRelay.busy) tell(stopRelay, "trigger"); } else if (tries < 5) later(.1, () => { if (!run) openAgain(tries + 1); }, "spleef"); }      // START opens this relay a moment later
    function finish(why, list, stopping = false) {       // stopping: the relay of the map runs already
        const mine = run, alive = inside().filter(p => mine.in.has(p.slot)); if (why === "last") list = mine.players > 1 ? alive.slice(0, 1) : []; run = undefined; calm = now + 4; K.stopCountdown(g); for (const c of K.coins.filter(c => c.g === g)) c.remove(); K.clean(g);
        for (const s of mine.in.values()) { const p = s.p; if (s.tiles) K.record(g, "tiles", p, s.tiles, false); if (why !== "stopped") lived(mine, s); if (mine.mode !== "normal" && people.get(p.slot) === p) { if (s.fast) p.speed = 1; if (s.team !== undefined) K.glow(p); } }
        if (why !== "stopped") { if (list?.length) winners(g, list, prize(mine.players), mine.mode === "teams" ? `win for team ${TEAMS[mine.in.get(list[0].slot).team].name}` : "is the last one on the floor"); else if (mine.players > 1) say("Spleef: nobody is left, nobody wins"); }
        if (mine.mode !== "normal" || mine.guns) later(.4, () => { for (const gun of mine.guns ?? []) if (gun.IsValid?.()) gun.Remove(); }, "guns");       // also guns that somebody dropped or carried out
        later(.1, () => { if (!run) broken.clear(); }, "spleef"); if (!stopping) openAgain();
    }
    function lived(r, s) { if (s.counted || !r.go) return; s.counted = true; if (r.mode === "color") { if (r.round > 1) K.record(g, "color", s.p, r.round - 1, false); } else if (r.mode === "thin" || r.mode === "bombs") K.record(g, r.mode, s.p, now - s.since, false); }

    // ---- color floor: blocks of 4 tiles. Fewer safe blocks and less time every round
    function newColors() {
        for (const e of [...broken.keys()]) restore(e); K.clean(g); run.round = (run.round ?? 0) + 1; run.call = Math.floor(Math.random() * 5); const safe = Math.max(1, 5 - Math.floor(run.round / 2)), others = [0, 1, 2, 3, 4].filter(c => c !== run.call), list = shuffle([...Array(25).keys()]);
        run.blocks = []; list.forEach((n, i) => { run.blocks[n] = i < safe ? run.call : others[i % 4]; }); run.squares = run.blocks.map((c, n) => K.square(g, [ARENA[0] + (n % 5 + .5) * SIZE * 2, ARENA[1] + (Math.floor(n / 5) + .5) * SIZE * 2, TOP + .6], SIZE * 2 - 10, PAINT[c][1]));
        run.wait = g.opt.limit && now > run.start + g.opt.limit ? 1.5 : Math.max(2, 6 - run.round * .4); run.next = now + run.wait; run.phase = "look"; const list2 = playing(); K.banner(list2, PAINT[run.call][0], `Go to ${PAINT[run.call][0].toLowerCase()}!`, Math.min(3, run.wait)); K.sound("beep", center(tile(5, 5), 60));
    }
    const blockOf = e => Math.floor(e.row / 2) * 5 + Math.floor(e.col / 2);
    function runColors() {
        if (now < run.next) return; if (run.phase !== "look") return newColors(); run.phase = "gone"; for (const e of tiles) if (run.blocks[blockOf(e)] !== run.call) smash(e); run.squares.forEach((m, n) => { if (run.blocks[n] !== run.call) m?.remove(); });
        run.next = now + 1.6 + .755 / (pullNow() ?? .2);      // longer than any jump, so nobody can wait in the air
    }

    // ---- power ups
    function dropCoin() {
        const free = tiles.filter(e => e.exists && !K.coins.some(c => c.g === g && Math.hypot(c.at[0] - center(e)[0], c.at[1] - center(e)[1]) < 200)), e = pick(free); if (!e) return; const kind = pick(Object.keys(POWERS)), [title, color] = POWERS[kind];
        const c = K.coin(g, center(e, 40), 18, color, p => { const s = run?.in.get(p.slot); if (!s) return; K.banner(p, title, "", 1.5); K.sound("power", p); if (kind === "speed") s.fast = now + 10; if (kind === "moon") s.moon = now + 10; if (kind === "boom") s.boom = 3; if (kind === "life") s.life = true; if (kind === "repair") for (const q of around(tileAt(p.at) ?? e)) restore(q); }, { can: p => !!run?.in.has(p.slot) }); c.end = now + 25;
    }
    on("bullet", (p, point) => {
        const s = run?.mode === "power" && run.in.get(p.slot); if (!s || !(s.boom > 0) || s.boomAt === now || Math.abs(point[2] - TOP) > 4) return; const e = tileAt(point); if (!e) return; s.boomAt = now; s.boom--; for (const q of around(e)) if (q.exists) smash(q, p); K.sound("smash", point);      // one shell has many bullets: only the first counts
    });

    // ---- knives: they cut the floor in one mode and push in every mode without guns
    on("knife", p => {
        const s = run?.go && extra() && !usesGuns() && run.in.get(p.slot); if (!s) return; const { e, d } = look(p);
        if (run.mode === "knife" && d[2] < -.2) { const k = (TOP - e[2]) / d[2], at = add(e, d.map(v => v * k)), t = k > 0 && k < 150 ? tileAt(at) : undefined; if (t?.exists) damageThing(t, 34, p); }
        if (now < (s.pushAt ?? 0)) return; const flat = Math.hypot(d[0], d[1]) || 1, force = Math.sqrt(pullNow() ?? .2);
        for (const q of playing()) { if (q === p) continue; const v = sub(q.at, p.at), far = Math.hypot(v[0], v[1]); if (far > 95 || Math.abs(v[2]) > 70 || far > 4 && (v[0] * d[0] + v[1] * d[1]) / far / flat < .5) continue; s.pushAt = now + .5; run.in.get(q.slot).hit = { by: p, at: now }; K.boost(q, [d[0] / flat * 400 * force, d[1] / flat * 400 * force, 200 * force]); K.sound("boing", q); break; }
    });
    on("hurt", (p, { by }) => { if (by && by !== p && (extra() ? run.in.has(by.slot) && !run.in.get(by.slot).gone : now < calm && calmMode !== "normal" && within(by, ARENA))) return { abort: true }; });
    let calmMode = "normal";

    on("tick", () => {
        const pull = pullNow(); if (run) calmMode = run.mode; if (pull !== undefined || run?.mode === "power") for (const p of inside()) { const moon = run?.in.get(p.slot)?.moon > now; if (moon) p.pull = .1; else if (pull !== undefined) p.pull = pull; }
        if (g.opt.back && run && run.mode !== "color") for (const [e, b] of broken) if (now > b.at + g.opt.back && !run.dead?.has(e)) restore(e);
        if (!run?.in.size) return; let alive = 0;
        for (const [slot, s] of run.in) {
            const p = people.get(slot); if (s.gone) continue; if (!p?.alive || p !== s.p || !within(p, ARENA)) { s.gone = true; if (s.fast && p) p.speed = 1; lived(run, s); continue; } alive++; if (s.out) continue;
            if (s.fast) { p.speed = now < s.fast ? 1.3 : 1; if (now >= s.fast) s.fast = 0; }
            const under = tileAt(p.at); if (p.at[2] > TOP - 2) s.over = under;
            if (p.at[2] < LOST) {
                if (s.life) { const to = pick(tiles.filter(e => e.exists && !run.warned.has(e))); if (to) { s.life = false; movePlayer(p, center(to, 6)); K.banner(p, "SECOND LIFE", "used", 2, "Good"); K.sound("heal", p); continue; } }
                s.out = true; lived(run, s); const hole = broken.get(under) ?? broken.get(s.over), by = s.hit && now < s.hit.at + 4 ? s.hit.by : hole && now < hole.at + 5 ? hole.by : undefined, killer = by && by !== p && run.in.get(by.slot); if (killer) { killer.kos++; K.pop(by, `You dropped ${s.name}!`); }
                if (extra()) K.sound("lose", p); if (g.opt.fall === "door") { strip(p); movePlayer(p, [300 + slot % 6 * 34, 4500 + Math.floor(slot / 6) % 4 * 34, TOP + 1], [0, 90]); s.gone = true; alive--; K.banner(p, "YOU ARE OUT", "", 2, "Bad"); }
            }
        }
        if (!extra()) return runLimit(); if (!alive) return halt2(); if (run.players > 1 && alive === 1 && run.go) { const last = playing(); return finish("over", last); }
        if (run.mode === "teams") { const left = [0, 1].map(t => playing().filter(p => run.in.get(p.slot).team === t)); if (run.players > 1 && left.some(l => !l.length)) return finish("over", left[0].length ? left[0] : left[1]); }
        if (!run.go) return; runLimit(); runShrink();
        if (run.mode === "thin") for (const p of playing()) {
            if (p.at[2] < TOP - 2 || p.at[2] > TOP + 4 || !p.pawn.GetGroundEntity() || now < run.start + .5) continue; let t = tileAt(p.at); if (!t?.exists) t = tiles.find(e => e.exists && meets([p.box[0], p.box[1], TOP - 2, p.box[3], p.box[4], TOP + 4], e.d.b[0]));      // standing on the edge of the next tile
            if (t) warn(t, { 25: .55, 100: 1, 200: 1.6 }[g.opt.strong], K.color.yellow);
        }
        if (run.mode === "bombs" && now >= run.next) {
            const t = now - run.start, targets = playing().filter(p => !run.in.get(p.slot).out), hunted = Math.random() < .5 && targets.length ? tileAt(pick(targets).at) : undefined, e = hunted?.exists && !run.warned.has(hunted) ? hunted : pick(tiles.filter(q => q.exists && !run.warned.has(q))); run.next = now + Math.max(.3, 1.2 - t / 60);
            warn(e, 1.5, K.color.red, () => { const c = center(e); K.sound("smash", c); if (t > 30) for (const q of around(e)) if ((q.col === e.col || q.row === e.row) && q.exists && Math.random() < .4) smash(q); for (const p of playing()) { const v = sub(p.at, c), far = Math.hypot(v[0], v[1]); if (far < 170 && Math.abs(v[2]) < 90) K.boost(p, [v[0] / (far || 1) * 260, v[1] / (far || 1) * 260, 230]); } });
        }
        if (run.mode === "color") runColors(); if (run.mode === "power") { if (now >= run.next) { run.next = now + 5; if (K.coins.filter(c => c.g === g).length < 6) dropCoin(); } for (const c of K.coins.filter(c => c.g === g && now > c.end)) c.remove(); }
        runWarned();
    });
    const halt2 = () => finish("over", []);
    function runWarned() { for (const [e, w] of run.warned) { if (now < w.end) continue; run.warned.delete(e); w.mark?.remove(); if (e.exists) { if (run.step) (run.dead ??= new Set()).add(e); smash(e); } w.then?.(); } }
    function runLimit() {
        if (g.opt.limit && run.go && !run.sudden && now > run.start + g.opt.limit) { run.sudden = true; K.banner(g, "SUDDEN DEATH", "The floor falls from the outside", 3, "Bad"); K.sound("whoosh", center(tile(5, 5), 60)); if (run.mode !== "color") shrink("rings"); }
        if (!extra() && run.sudden) { runShrink(); runWarned(); }
    }
    Object.assign(g, { now: () => run, tileAt, center });      // for the tests
}

// ================================================================ 3 POINT SHOOTOUT
{
    const COURT = [-641, -2561, -10, 513, -543, 232], HOOPS = [[-64, -568, 165], [-64, -2535, 165]], METER = 1 / 52.5, one = n => named(n)[0], timer = one("atw_grenade_timer"), counters = [one("atw_scorecounter_1"), one("atw_scorecounter_2")], TEAM = ["PINK", "BLUE"], WORD = "HORSE";
    const SPOTS = [["RED", K.color.red, -605, -720], ["ORANGE", K.color.orange, -605, -947], ["YELLOW", K.color.yellow, -394, -1140], ["GREEN", K.color.green, -64, -1228], ["CYAN", K.color.cyan, 266, -1140], ["BLUE", K.color.blue, 477, -947], ["PURPLE", K.color.purple, 477, -720]], mirror = y => -3103 - y;
    const spotAt = (i, h) => [SPOTS[i][2], h ? mirror(SPOTS[i][3]) : SPOTS[i][3], 2], TIMED = ["attack", "long"], colors = new Map(), threw = new Map();
    let run, calm = 0, won = false, flights = [];
    const g = K.game({
        id: "shootout", title: "3 POINT SHOOTOUT", goal: "Throw the grenades into the basket.", area: [[-641, -2561, -10, 513, -543, 512], [384, -543, 230, 513, 30, 480]],
        help: [
            ["How to play", "Your basketball is an HE grenade. Throw it in the hoop.", "Stay outside the blue wall, that is the 3 point line.", "Throw almost straight, only a little above the hoop.", "A very high throw explodes before it arrives.", "You get a new grenade every second.", "Pink team: the hoop at the entrance. Blue: the far one."],
            ["Buttons for guards", "START: prisoners on the court get grenades.", "COLOR: paints the players, pink half and blue half.", "STOP: no more grenades.", "RESET: all points back to zero.", "In the original the first team with 7 points wins.", "The small lamps on the wall show the points."],
            ["Modes for points", "Time attack: most points before the time ends.", "3 hits in a row make you hot: 2 points for each hit.", "Flying ring: a ring moves in the air, it gives 2 points.", "Through the ring AND in the hoop: 5 points.", "Long shot: more points from far away."],
            ["Modes with rules", "Around the world: score from 7 colored spots in order.", "Knockout: score in every round. The last one is out.", "Horse: one player scores from any place he likes.", "All others copy it from the ring. A miss = one letter.", "With all letters of H O R S E you are out."],
            ["Tips", "Aim at the top edge of the board and throw.", "From far away aim higher, and run when you throw.", "Practice: no end. You see your hits and your row.", "Grenades hurt only in the original.", "The option Grenades hurt changes that."],
        ],
        modes: [
            { id: "normal", name: "Original", about: "Two teams, two hoops, first to 7 points" }, { id: "attack", name: "Time attack", about: "Everybody alone, most points win. 3 in a row = hot" }, { id: "ring", name: "Flying ring", about: "Ring 2 points, hoop 1, both with one throw 5" }, { id: "world", name: "Around the world", about: "Score from 7 colored spots, one after the other" },
            { id: "knockout", name: "Knockout", about: "Score in every round, the last one is out" }, { id: "horse", name: "Horse", about: "Copy the shot of the other player" }, { id: "long", name: "Long shot", about: "Far shots give more points" }, { id: "practice", name: "Practice", about: "No end, no winner, only throws" },
        ],
        options: [
            { id: "reload", name: "New grenade", values: [[1, "after 1 s"], [.5, "after half a second"], [2, "after 2 s"]] }, { id: "time", name: "Time of a game", values: [[60, "1 minute"], [30, "30 seconds"], [120, "2 minutes"], [180, "3 minutes"]] }, { id: "goal", name: "Flying ring ends at", values: [[15, "15 points"], [10, "10 points"], [30, "30 points"]] },
            { id: "size", name: "Flying ring", values: [[56, "normal"], [84, "big"], [38, "small"]] }, { id: "harm", name: "Grenades hurt", values: [["first", "only in the original"], ["never", "never"], ["always", "always"]] },
        ],
        actions: [{ id: "start", name: "Start the game", run: p => { if (!press(one("basketball_start"), p)) K.pop(p, "Wait a moment"); } }, { id: "stop", name: "Stop the game", run: p => { if (!press(one("basketball_stop"), p)) K.pop(p, "Wait a moment"); } }, { id: "reset", name: "Points back to zero", run: p => { if (!press(one("basketball_reset"), p)) K.pop(p, "Wait a moment"); } }],
        tour: [
            { at: [-64, -1500, 300], look: [-64, -568, 165], text: "Throw the grenades into this hoop", time: 5 }, { at: [-64, -760, 230], look: [-64, -568, 165], text: "They must fall in from above, like a ball", time: 4 }, { at: [-64, -1300, 80], look: [-64, -568, 200], text: "Stand behind the blue wall and throw flat", time: 5 },
            { at: [-64, -1600, 300], look: [-64, -2535, 165], text: "The blue team has the hoop on the other side", time: 4 }, { at: [-420, -1190, 210], look: [-640, -1190, 215], text: "These lamps count the points, 7 win", time: 4 }, { at: [420, -138, 330], look: [511, -138, 310], text: "Guards: START, STOP, RESET and COLOR. Hold F for more", time: 5 },
        ],
        status: p => {
            if (!run) { const [a, b] = counters.map(c => c.value); return timer.on || a || b ? { big: `PINK ${a} : ${b} BLUE`, small: timer.on ? "first to 7 points" : "stopped", part: Math.max(a, b) / 7 } : undefined; }
            const s = run.in.get(p.slot), left = run.end && run.go ? Math.max(0, run.end - now) : undefined, clock = left === undefined ? K.modeName(g) : `${K.time(left).slice(0, -3)} left`, part = left === undefined ? undefined : left / run.long, best = rank()[0];
            if (!run.go) return { big: "GET READY", small: K.modeName(g) }; if (run.mode === "horse") { const c = playerName(run.setter); return run.phase === "set" ? { big: run.setter === p ? "YOUR SHOT" : `${c} SHOOTS`, small: "score from any place", part: left / 15 } : { big: run.todo.has(p.slot) ? "COPY THE SHOT" : "WAIT", small: `stand in the ring   ${WORD.slice(0, s?.letters ?? 0)}`, part: left / 20 }; }
            if (!s) return { big: best ? `${best.points} POINTS` : "SHOOTOUT", small: `${best ? best.name : ""}   ${clock}`, part }; if (run.mode === "world") return s.points < 7 ? { big: `GO TO ${SPOTS[s.points][0]}`, small: `spot ${s.points + 1} of 7`, part: s.points / 7 } : undefined;
            if (run.mode === "knockout") return { big: s.out ? "YOU ARE OUT" : s.safe ? "SAFE" : "SCORE NOW", small: `round ${run.round}   ${clock}`, part }; if (run.mode === "practice") return { big: `${s.hits} OF ${s.shots}`, small: `${s.row} in a row, best ${s.best}` }; return { big: `${s.points} POINTS${s.row >= 3 && run.mode === "attack" ? "  HOT" : ""}`, small: run.mode === "ring" ? `first to ${g.opt.goal}` : clock, part: run.mode === "ring" ? s.points / g.opt.goal : part };
        },
        board: () => { if (!run) return; const list = rank(); if (run.mode === "horse") return { title: "HORSE", lines: list.slice(0, 8).map(s => `${s.name}   ${s.out ? "out" : WORD.slice(0, s.letters) || "clean"}`) }; if (run.mode === "knockout") return { title: "STILL IN", lines: list.filter(s => !s.out).slice(0, 8).map(s => `${s.name}${s.safe ? "   safe" : ""}`) }; const what = run.mode === "world" ? "SPOTS" : run.mode === "practice" ? "HITS" : "POINTS"; return { title: what, lines: list.slice(0, 8).map(s => `${run.mode === "practice" ? s.hits : s.points}   ${s.name}`) }; },
        recordLines: () => [K.topLine(g, `attack${g.opt.time}`, `Time attack, ${g.opt.time} s`, String), K.topLine(g, "far", "Longest shot", v => `${v.toFixed(1)} m`), K.topLine(g, "world", "Around the world"), K.topLine(g, "row", "Most hits in a row", String)],
        onMode: (id, old) => { if (run) finish("The mode changed"); if (old === "normal") { tell(timer, "disable"); tell(one("atw_grenade_trigger"), "disable"); for (const c of counters) { tell(c, "setvalue", "0"); tell(c, "disable"); } } },      // the game of the original ends too
        onOption: (id, value) => { if (id === "reload") tell(timer, "refiretime", value); }, onReset: () => { run = undefined; calm = 0; won = false; flights = []; colors.clear(); threw.clear(); },
    });
    const canPlay = p => p.alive && (p.team === 2 || solo), crowd = () => [...people.values()].filter(p => canPlay(p) && within(p, COURT)), rank = () => [...run.in.values()].sort((a, b) => (run.mode === "horse" ? a.letters - b.letters : run.mode === "practice" ? b.hits - a.hits : b.points - a.points)), join = p => { const s = { p, name: playerName(p), points: 0, hits: 0, shots: 0, row: 0, best: 0, letters: 0, next: now, has: false }; run.in.set(p.slot, s); return s; };
    const still = () => [...run.in.values()].filter(s => !s.out);
    const takeNade = s => { if (!s.has) return; s.has = false; const p = s.p; if (people.get(p.slot) !== p || !p.pawn?.IsValid() || !p.pawn.IsAlive()) return; const got = p.pawn.FindWeapon(HE), w = got?.IsValid ? got : got ? p.pawn.FindWeaponBySlot(CSGearSlot.GRENADES) : undefined; if (w) p.pawn.DestroyWeapon(w); };

    // ---- the original: only looks at it, for the screen and the winners
    [["atw_color_1", 0], ["atw_color_2", 1]].forEach(([n, t]) => output(n, "onstarttouch", (e, p) => { if (p?.person) colors.set(p.slot, t); }));
    [1, 2].forEach(n => output(`atw_displayscore_${n}`, "oncase07", () => { if (won || run || g.mode !== "normal") return; won = true; say(`Shootout: the ${TEAM[n - 1]} team has 7 points and wins!`); const list = crowd().filter(p => colors.get(p.slot) === n - 1); if (list.length) winners(g, list, 2, `win for the ${TEAM[n - 1]} team`); }));
    pressed("basketball_start", (e, p) => { if (g.mode === "normal") { won = false; return; } if (run) K.pop(p, "The game is already running"); else begin(p); return true; });
    pressed("basketball_stop", (e, p) => { if (g.mode === "normal") return; if (run) finish(`${p?.person ? playerName(p) : "A guard"} stopped the game`); return true; });
    pressed("basketball_reset", (e, p) => { if (g.mode === "normal") { won = false; return; } if (run) { const mode = run.mode; finish(); if (mode === g.mode) begin(p); } return true; });

    // ---- a new game
    function begin(by) {
        const list = crowd(); if (!list.length) return by?.person && K.pop(by, solo ? "Go in, hold F and click Start the game" : "Nobody is on the court"); run = { mode: g.mode, in: new Map(), go: false, players: list.length, empty: 0, tick: 0 }; const mine = run; for (const p of list) join(p);
        if (run.mode === "world") for (const h of [0, 1]) SPOTS.forEach(([, color], i) => { K.disc(g, spotAt(i, h), 34, color); K.text(g, add(spotAt(i, h), [0, 0, 96]), h ? 90 : 270, String(i + 1), 0); }); if (run.mode === "ring") run.rings = [0, 1].map(h => { const at = ringPlace(h); return { h, at, mark: K.ring(g, at, g.opt.size, 4, h ? K.color.cyan : K.color.magenta, [0, 1, 0], 10) }; });
        K.banner(list, K.modeName(g), g.modes.find(m => m.id === run.mode).about, 3); K.countdown(g, 3, () => { if (run === mine) go(); }); say(`Shootout: ${K.modeName(g)} starts in 3 seconds`);
    }
    const clock = seconds => { run.long = seconds; run.end = now + seconds; };
    function go() { run.go = true; run.start = now; for (const s of run.in.values()) s.next = now; if (TIMED.includes(run.mode)) clock(g.opt.time); if (run.mode === "knockout") newRound(); if (run.mode === "horse") { run.order = shuffle(still().map(s => s.p)); run.turn = -1; nextSetter(); } }
    function finish(why, list) {
        const mine = run; run = undefined; calm = now + 4; K.stopCountdown(g); K.clean(g); for (const s of mine.in.values()) takeNade(s); if (why) say(`Shootout: ${why}`);
        if (mine.go) for (const s of mine.in.values()) { if (s.best > 1) K.record(g, "row", s.p, s.best, false); if (mine.mode === "attack" && !why && s.points && g.opt.reload >= 1) K.record(g, `attack${mine.long}`, s.p, s.points, false); }
        if (list?.length) winners(g, list, prize(mine.players), { world: "went around the world", knockout: "is the last one in", horse: "wins at horse" }[mine.mode] ?? `${list.length > 1 ? "win" : "wins"} with ${mine.in.get(list[0].slot).points} points`); else if (!why) say("Shootout: nobody wins");
    }
    const byPoints = () => { const best = Math.max(...[...run.in.values()].map(s => s.points)); return best > 0 ? [...run.in.values()].filter(s => s.points === best && people.get(s.p.slot) === s.p).map(s => s.p) : []; };

    // ---- throws. A hit counts when the grenade falls into the hoop, not when it explodes
    on("grenade", (p, n) => {
        if (!within(p, COURT)) return; threw.set(p.slot, now); n.from = [...p.at]; n.was = [...n.at]; n.start = now; const s = run?.in.get(p.slot); if (!s) { if (g.mode === "normal") flights.push({ n, p }); return; }
        s.has = false; s.next = now + g.opt.reload; if (!run.go || s.out || TIMED.includes(run.mode) && now > run.end) return; const f = { n, p, s, run, rings: 0 }; flights.push(f); s.shots++;
        if (run.mode === "horse") { f.horse = run.phase; if (run.phase === "set") run.shot = f; else if (Math.hypot(p.at[0] - run.spot[0], p.at[1] - run.spot[1]) > 48) { f.horse = undefined; K.pop(p, "Throw from inside the ring"); } else s.tried = true; }
    });
    HOOPS.forEach((_, h) => (ENTS[h ? 2571 : 2584].outHooks ??= []).push(["onstarttouch", (e, n) => { const f = flights.find(q => q.n === n); if (f && !f.hit) { f.hit = true; f.hoop = h; hit(f); } }]));       // these two triggers have no name
    function hit(f) {
        const { n, p, s } = f, far = Math.hypot(n.from[0] - HOOPS[f.hoop][0], n.from[1] - HOOPS[f.hoop][1]), meters = far * METER; if (people.get(p.slot) !== p) return; if (K.record(g, "far", p, meters, false) === 1) say(`${playerName(p)} has the longest shot: ${meters.toFixed(1)} meters!`);
        if (!run || f.run !== run || s.out) return; s.hits++; s.row++; s.best = Math.max(s.best, s.row); K.sound("coin", p); let more = 0, text = `${meters.toFixed(1)} meters`;
        if (run.mode === "attack") { more = s.row > 3 ? 2 : 1; if (s.row === 3) text = "You are hot! 2 points each"; } else if (run.mode === "long") more = 1 + Math.max(0, Math.floor((far - 600) / 75)); else if (run.mode === "ring") { more = f.rings ? 3 : 1; if (f.rings) text = "Ring and hoop!"; }
        else if (run.mode === "world") { const at = spotAt(s.points, f.hoop); if (Math.hypot(n.from[0] - at[0], n.from[1] - at[1]) > 52) return K.pop(p, `Throw from the ${SPOTS[s.points][0]} spot`); s.points++; K.banner(p, `${s.points} OF 7`, s.points < 7 ? `Next: ${SPOTS[s.points][0]}` : "", 2, "Good"); if (s.points === 7) { K.record(g, "world", p, now - run.start); finish(undefined, [p]); } return; }
        else if (run.mode === "knockout") { if (s.safe) return; s.safe = true; takeNade(s); K.banner(p, "SAFE", text, 1.5, "Good"); return; } else if (run.mode === "horse") return copyHit(f); else return K.pop(p, `In! ${text}`);
        s.points += more; K.banner(p, `+${more}`, text, 1.2, "Good"); if (run.mode === "ring" && s.points >= g.opt.goal) finish(undefined, [p]);
    }

    // ---- flying ring: moves left and right between the line and the hoop
    const ringPlace = h => { const t = now * .8 + h * 2; return [-64 + 290 * Math.sin(t), h ? mirror(-820) : -820, 235 + 65 * Math.sin(t * 1.7)]; };
    function runRings() { for (const r of run.rings) { if ((run.tick + r.h) % 3 === 0) { r.at = ringPlace(r.h); if (r.mark && !r.mark.gone) r.mark.to(r.at); } } }       // 20 times per second is smooth enough for 20 pieces
    function throughRing(f) {
        const a = f.n.was, b = f.n.at; if (f.hit || f.rings || len(sub(a, b)) > 80) return; for (const r of run.rings) { const d = b[1] - a[1]; if (!d || (a[1] - r.at[1]) * (b[1] - r.at[1]) > 0) continue; const k = (r.at[1] - a[1]) / d, x = a[0] + (b[0] - a[0]) * k, z = a[2] + (b[2] - a[2]) * k; if (Math.hypot(x - r.at[0], z - r.at[2]) > g.opt.size) continue;
            f.rings = 1; f.s.points += 2; K.sound("power", f.p); K.banner(f.p, "+2", "Through the ring!", 1.2, "Good"); if (f.s.points >= g.opt.goal) return finish(undefined, [f.p]); }
    }

    // ---- knockout: the round ends when only one player has no hit
    function newRound() { run.round = (run.round ?? 0) + 1; clock(Math.max(12, 32 - run.round * 2)); for (const s of still()) { s.safe = false; s.next = now + .5; } K.banner(still().map(s => s.p), `ROUND ${run.round}`, "Score once to be safe", 2, "White"); }
    function out(s, why) { s.out = true; takeNade(s); K.banner(s.p, "YOU ARE OUT", why, 3, "Bad"); K.sound("lose", s.p); say(`Shootout: ${s.name} is out`); }
    function runKnockout() {
        const list = still(), open = list.filter(s => !s.safe), late = now >= run.end; if (run.players > 1 && list.length === 1) return finish(undefined, [list[0].p]); if (open.length === 1 && list.length > 1 && !flights.some(f => f.s === open[0] && !f.hit)) { out(open[0], "last without a hit"); if (still().length > 1) newRound(); return; }
        if (!open.length) { run.again = 0; return newRound(); } if (!late) return; if (open.length === list.length && list.length > 1) { if ((run.again = (run.again ?? 0) + 1) >= 3) return finish(undefined, []); say("Shootout: nobody scored, this round again"); run.round--; return newRound(); }
        for (const s of open) out(s, "no hit in time"); if (!still().length) return finish(undefined, []); if (still().length > 1) newRound();
    }

    // ---- horse: the others copy at the same time, so nobody waits long
    function nextSetter() { if ((run.dry = (run.dry ?? 0) + 1) > run.order.length * 4) return finish("nobody scores"); K.clean(g); run.phase = "set"; run.shot = undefined; for (let i = 0; i < run.order.length; i++) { run.turn = (run.turn + 1) % run.order.length; const s = run.in.get(run.order[run.turn].slot); if (s && !s.out) { run.setter = s.p; break; } } clock(15); run.todo = new Set([run.setter.slot]); for (const s of still()) if (s.p !== run.setter) takeNade(s); K.banner(run.setter, "YOUR SHOT", "Score from any place", 3); run.in.get(run.setter.slot).next = now; }
    function copyHit(f) {
        if (f.horse === "copy") { if (f.hoop !== run.hoop) return K.pop(f.p, "That was the wrong hoop"); run.todo.delete(f.p.slot); return K.banner(f.p, "GOOD COPY", "", 1.5, "Good"); } if (f.horse !== "set" || run.phase !== "set") return;
        const others = still().filter(s => s.p !== run.setter), list = others.length ? others : still(); takeNade(f.s); run.phase = "copy"; run.dry = 0; run.hoop = f.hoop; run.spot = [f.n.from[0], f.n.from[1], 2]; clock(20); run.todo = new Set(list.map(s => s.p.slot)); for (const s of list) { s.tried = false; s.next = now + .5; } K.ring(g, run.spot, 46, 3, K.color.orange, [0, 0, 1], 12); K.arrow(g, add(run.spot, [0, 0, 1]), [HOOPS[f.hoop][0] * .15 + run.spot[0] * .85, HOOPS[f.hoop][1] * .15 + run.spot[1] * .85, 3], 3, K.color.orange); K.banner(list.map(s => s.p), "COPY THE SHOT", "Stand in the orange ring. One try", 3); say(`Shootout: ${f.s.name} scored. Copy the shot from the orange ring!`);
    }
    function letter(s) { run.todo.delete(s.p.slot); s.letters++; if (s.letters >= WORD.length) out(s, WORD); else K.banner(s.p, WORD.slice(0, s.letters), "Missed", 2.5, "Bad"); }
    function runHorse() {
        const list = still(); if (run.players > 1 && list.length === 1) return finish(undefined, [list[0].p]); if (!list.length) return finish(undefined, []); const flying = f => f && flights.includes(f) && !f.hit;
        if (run.phase === "set") { if (!list.some(s => s.p === run.setter) || run.shot && !flying(run.shot) && !run.shot.hit || now >= run.end && !flying(run.shot)) nextSetter(); return; }
        for (const s of list) if (run.todo.has(s.p.slot) && (s.tried && !flights.some(f => f.s === s && f.horse === "copy" && !f.hit) || now >= run.end && !flights.some(f => f.s === s && !f.hit))) letter(s);
        for (const slot of [...run.todo]) if (!list.some(s => s.p.slot === slot)) run.todo.delete(slot); if (!run.todo.size && run) nextSetter();
    }
    const wants = s => !s.out && (run.mode === "knockout" ? !s.safe : run.mode === "horse" ? run.todo.has(s.p.slot) && !(run.phase === "copy" ? s.tried : run.shot) : true);

    on("tick", () => {
        for (const f of [...flights]) { if (run && f.run === run && run.rings && run.go) throughRing(f); f.n.was = [...f.n.at]; if (!nades.includes(f.n) || now > f.n.start + 6) { flights.splice(flights.indexOf(f), 1); if (!f.hit && f.s) { f.s.row = 0; } } }
        if (!run) return; run.tick++; const here = crowd(), late = ["knockout", "horse"].includes(run.mode); if (here.length) run.empty = now; else if (now > (run.empty ||= now) + 5) return finish("nobody is on the court");
        for (const p of here) if (run.in.get(p.slot)?.p !== p && !late) join(p); if (run.rings) runRings(); if (!run.go) return;
        for (const [slot, s] of run.in) {
            const p = people.get(slot), inCourt = p === s.p && here.includes(p); if (!inCourt) { takeNade(s); if (!p || p !== s.p) { if (late) s.out = true; else run.in.delete(slot); } else if (late && !s.out) { s.away ??= now; if (!p.alive || now > s.away + 6) out(s, "you left the court"); } continue; }
            s.away = undefined; if (wants(s) && !s.has && now >= s.next) { s.has = true; give(p, HE); }
        }
        if (TIMED.includes(run.mode) && now >= run.end && !flights.some(f => f.run === run && !f.hit)) return finish(undefined, byPoints()); if (run.mode === "knockout") runKnockout(); else if (run.mode === "horse") runHorse();
    });
    for (const event of ["death", "spawn"]) on(event, p => { const s = run?.in.get(p.slot); if (s) s.has = false; });
    on("hurt", (p, { by }) => { if (!by || g.opt.harm === "always") return; if (run ? run.in.has(by.slot) && (within(by, COURT) || now < (threw.get(by.slot) ?? -9) + 4) : now < (threw.get(by.slot) ?? -9) + 4 && (now < calm || g.opt.harm === "never")) return { abort: true }; });
    Object.assign(g, { now: () => run, spotAt, HOOPS, COURT });      // for the tests
}

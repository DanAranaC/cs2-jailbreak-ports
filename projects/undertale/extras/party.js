// Party: dance games for the disco, themes for the armory, and things for the whole map: shop, marathon and warden tools.
const online = p => people.get(p.slot) === p, everybody = () => [...people.values()], guards = () => everybody().filter(isGuard), inmates = () => K.all(solo ? 0 : 2);      // alone in the server you play too
const pick = list => list[Math.floor(Math.random() * list.length)], shuffled = list => { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const guardOnly = p => { if (isGuard(p)) return true; pop(p, "Only guards can do that"); return false; }, names = list => list.map(playerName).join(", ");

// ---------------------------------------------------------------- one place decides how a player glows: a game first, then a call of the warden, the teams, the shop
const layers = new Map(), kitGlow = K.glow, ORDER = ["game", "call", "team", "shop"];
const layerOf = p => { let l = layers.get(p.slot); if (l?.p !== p) layers.set(p.slot, l = { p }); return l; };
function setGlow(p, layer, rgb) { const l = layerOf(p); l[layer] = rgb; const best = ORDER.map(o => l[o]).find(Boolean); if (rgb || best !== l.now) { l.now = best; kitGlow(p, best); } }
K.glow = (p, rgb) => { const l = layerOf(p); l.game = rgb || undefined; l.now = ORDER.map(o => l[o]).find(Boolean); kitGlow(p, l.now); };        // every game uses K.glow. When it takes its color away, the team or the shop color comes back
on("spawn", p => { const l = layerOf(p); l.game = l.call = undefined; l.now = ORDER.map(o => l[o]).find(Boolean); kitGlow(p, l.now); });
on("death", p => { layerOf(p).now = undefined; kitGlow(p); });       // no light on a dead body
const clearGlows = () => { for (const p of everybody()) kitGlow(p); layers.clear(); };

// ================================================================ DISCO
const ROOM = [-3072, -2048, -10, -2048, -1024, 512], FLOOR = [-2816, -1792, -2304, -1280], MID = [-2560, -1536, 1.6], SONGS = [1, 2, 3, 4, 5, 6].map(n => named("disco_song" + n)), DAMP = 25;
const disco = K.game({
    id: "disco", title: "DISCO", goal: "Music, lights and dance games.", area: ROOM,
    help: [["How to play", "The six small buttons on the balcony play songs.", "The same button again stops the music.", "Guards: hold F, choose a dance game, press Start.", "Prisoners in this room play. Leave it and you are out.", "The last dancer wins gold for the shop: !shop"],
        ["Freeze dance and Color floor", "FREEZE DANCE: walk or jump while the music plays.", "When it stops, stand still. Turning your head is fine.", "Who does not dance is out too.", "COLOR FLOOR: the music stops and a color is called.", "Run to a tile of that color before the time is over."],
        ["Dance orders and Follow the leader", "DANCE ORDERS: jump, crouch, turn around, look up ...", "Careful with DO NOT: then you must not do it.", "FOLLOW THE LEADER: the guard who starts it leads.", "Copy the leader: jump, crouch, look up, look down, knife.", "From round 7 the slowest dancer is out too."],
        ["Spotlight and Musical chairs", "SPOTLIGHT: stay in the moving light to get points.", "Alone in the light you get double points.", "MUSICAL CHAIRS: walk while the music plays.", "When it stops, stand on a free circle. One is missing!", "Your circle turns green and is yours."],
        ["For guards", "Loser: only out, 25 damage or death.", "If all fail at the same time, nobody is out.", "The wall buttons wait until the dance game is over.", "After the game your song starts again.", "The light show also works without a game."]],
    modes: [{ id: "normal", name: "Original", about: "Six songs and a floor full of lights" }, { id: "freeze", name: "Freeze dance", about: "Music stops: do not move" }, { id: "color", name: "Color floor", about: "Run to the called color" }, { id: "orders", name: "Dance orders", about: "Do what the DJ says, quickly" },
        { id: "leader", name: "Follow the leader", about: "Copy every move of the leader" }, { id: "spot", name: "Spotlight", about: "Stay in the light, collect points" }, { id: "chairs", name: "Musical chairs", about: "One circle is always missing" }],
    options: [{ id: "speed", name: "Speed", values: [[1.35, "calm"], [1, "normal"], [.7, "quick"]], start: 1 }, { id: "loser", name: "Loser", values: [["out", "only out"], ["hurt", "25 damage"], ["dead", "death"]] }, { id: "music", name: "Music", values: [["mix", "a new song each time"], ["same", "always the same song"]] },
        { id: "lights", name: "Light show", values: [[false, "off"], [true, "on"]] }, { id: "goal", name: "Spotlight goal", values: [[15, "15 points"], [30, "30 points"], [60, "60 points"]], start: 1 }],
    actions: [{ id: "start", name: "Start the dance game", run: p => startDance(p) }, { id: "stop", name: "Stop the dance game", run: p => (D.on || disco.counting ? stopDance(`${playerName(p)} stopped it`) : pop(p, "No dance game is running")) }, { id: "song", name: "Next song", run: p => nextSong(p) }],
    tour: [{ at: [-2110, -1300, 200], look: MID, text: "The disco: the floor changes its lights when somebody is here", time: 4 }, { at: [-2700, -1536, 345], look: [-3070, -1536, 319], text: "Up on the balcony: six small buttons, six songs", time: 4 }, { at: [-2420, -1150, 150], look: [-2700, -1080, 60], text: "Stairs on both sides go up to the balcony", time: 3 },
        { at: [-2560, -1240, 260], look: [-2560, -1550, 0], text: "Dance games happen on the floor in the middle", time: 4 }],
    status: () => danceStatus(), board: () => danceBoard(), recordLines: () => [["freeze", "Freeze dance"], ["color", "Color floor"], ["orders", "Dance orders"], ["chairs", "Musical chairs"]].map(([k, n]) => K.topLine(disco, k, n, v => `round ${v}`)),
    onMode() { if (D.on || disco.counting) stopDance("a new game was chosen"); }, onReset() { resetDance(); },
});
let D = { on: false, in: new Set() }, lamps = [];
const playing = () => SONGS.findIndex(s => s.some(e => e.playing)), silence = () => { for (const s of SONGS) for (const e of s) if (e.playing) tell(e, "stopsound"); }, playSong = i => { silence(); for (const e of SONGS[i] ?? []) tell(e, "playsound"); };
const dancers = () => K.players(disco, solo ? 0 : 2), onFloor = p => p.at[0] >= FLOOR[0] && p.at[0] < FLOOR[2] && p.at[1] >= FLOOR[1] && p.at[1] < FLOOR[3] && p.at[2] < 90, flat = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const faster = () => disco.opt.speed * Math.max(.4, 1 - .06 * (D.round - 1)), phase = (name, time) => { D.phase = name; D.from = now; D.until = now + time; };
function nextSong(p) { if (D.on || disco.counting) return pop(p, "The dance game plays its own music"); playSong((playing() + 1) % SONGS.length); }
function music() { if (disco.opt.music === "mix" || D.song === undefined) { if (!D.bag?.length) D.bag = shuffled([0, 1, 2, 3, 4, 5].filter(i => i !== D.song)); D.song = disco.opt.music === "same" && D.before >= 0 ? D.before : D.bag.pop(); } playSong(D.song); }
pressed("disco_button*", (e, p) => { if (!D.on && !disco.counting) return; if (p?.person) pop(p, "Wait until the dance game is over"); return true; });       // a song in the middle of a freeze would be unfair

function startDance(p) {
    if (D.on || disco.counting) return pop(p, "A dance game is already running"); if (disco.mode === "normal") return pop(p, "Choose a dance game first (hold F)");
    const lead = disco.mode === "leader" && !(solo && dancers().length < 2) && K.inside(p, disco) ? p : undefined; if (!dancers().some(q => q !== lead)) return pop(p, "No prisoners in the disco");
    say(`DISCO: ${K.modeName(disco)}! Stay in the room. ${disco.modes.find(m => m.id === disco.mode).about}`); K.countdown(disco, 3, () => begin(lead));
}
function begin(lead) {
    if (lead && (!online(lead) || !lead.alive || !K.inside(lead, disco))) lead = undefined; const list = dancers().filter(p => p !== lead); if (!list.length) return say("DISCO: nobody is here to dance");
    D = { on: true, in: new Set(list), first: list.length, alone: list.length === 1, round: 1, lead, before: playing(), points: new Map(), bad: new Map(), marks: [] };
    for (const p of list) K.glow(p, [70, 255, 100]); if (lead) { K.glow(lead, [255, 210, 40]); K.banner(lead, "YOU LEAD", "Jump, crouch, look up or down, or use the knife", 5); } DANCES[disco.mode].begin();
}
function resetDance() { D = { on: false, in: new Set() }; lamps = []; }
function stopDance(why) {
    K.stopCountdown(disco); const was = D; resetDance(); K.clean(disco); if (why) { say(`DISCO: ${why}`); K.banner(disco, "THE DANCE IS OVER", why, 3, "White"); }
    if (!was.on) return; for (const p of [...was.in, was.lead]) if (p && online(p)) K.glow(p); if (was.before >= 0) playSong(was.before); else silence();     // the song of the guard comes back
}
function out(p, why) {
    const fell = D.round - 1; D.in.delete(p); if (!online(p)) return; K.glow(p); K.banner(p, "OUT", why, 3, "Bad"); if (!p.alive) return; K.sound("lose", p); say(`${playerName(p)} is out: ${why}`); if (fell > 0 && disco.mode !== "spot") K.record(disco, disco.mode, p, fell, false);
    if (D.alone || disco.opt.loser === "out" || why === "left the room") return; hurt(p, disco.opt.loser === "dead" ? 9999 : Math.min(DAMP, p.pawn.GetHealth() - 1));      // the last prisoner alive must not die here
}
function judge(bad) {            // Map player -> why. If all fail together nobody is out, so there is always a winner
    const list = [...bad].filter(([p]) => D.in.has(p)); D.bad = new Map(); if (!list.length) { K.banner([...D.in], "GOOD!", "", 1, "Good"); return; }
    if (list.length === D.in.size && !D.alone) { for (const [p] of list) K.glow(p, [70, 255, 100]); K.banner(disco, "ALL FAILED", "Nobody is out. Again!", 2, "White"); return; } for (const [p, why] of list) out(p, why);
}
const fail = (p, why) => { if (D.bad.has(p)) return; D.bad.set(p, why); K.glow(p, [255, 40, 40]); K.pop(p, why); };
function nextRound() { D.round++; if (D.round > 25) { stopDance(`the DJ is tired after 25 rounds. Still dancing: ${names([...D.in])}`); return false; } return true; }
function finish(p) { const points = D.first >= 5 ? 3 : D.first >= 3 ? 2 : 1, n = D.round; if (disco.mode !== "spot" && n > 1) K.record(disco, disco.mode, p, n, false); const mode = K.modeName(disco); stopDance(); K.win(p, disco, points, `wins ${mode}`); }
on("tick", () => {
    if (D.on) safely("dance", () => {
        for (const p of [...D.in]) if (!online(p) || !p.alive) { D.in.delete(p); if (online(p)) K.glow(p); } else if (!K.inside(p, disco)) out(p, "left the room"); if (D.lead && (!online(D.lead) || !D.lead.alive || !K.inside(D.lead, disco))) { if (online(D.lead)) K.glow(D.lead); D.lead = undefined; say("DISCO: the leader left, now the DJ leads"); }
        if (D.in.size > (D.alone ? 0 : 1)) DANCES[disco.mode].tick(); if (!D.on) return;
        if (!D.in.size) stopDance(D.alone ? `the dance ended in round ${D.round}` : "everybody left"); else if (!D.alone && D.in.size === 1) finish([...D.in][0]);
    });
    safely("disco lights", lightShow);
});
// how far everybody walked while the music played: standing still the whole time is no dance
function startWalk() { D.way = new Map(); D.last = new Map(); for (const p of D.in) { D.way.set(p, 0); D.last.set(p, p.at); } }
function countWalk() { for (const p of D.in) { const d = flat(p.at, D.last.get(p) ?? p.at); if (d < 60) D.way.set(p, (D.way.get(p) ?? 0) + d); D.last.set(p, p.at); } }
const lazy = () => [...D.in].filter(p => (D.way.get(p) ?? 0) < 80);
const DOES = {                   // moves that the script can see. start: the view when the order came
    jump: { name: "JUMP", see: p => !p.pawn.GetGroundEntity() && p.pawn.GetAbsVelocity().z > 80 }, crouch: { name: "CROUCH", see: p => p.pawn.IsDucked() }, up: { name: "LOOK UP", see: p => p.pawn.GetEyeAngles().pitch < -55 }, down: { name: "LOOK DOWN", see: p => p.pawn.GetEyeAngles().pitch > 60 },
    knife: { name: "SWING YOUR KNIFE", see: () => false }, turn: { name: "TURN AROUND", see: (p, start) => Math.abs(((p.pawn.GetEyeAngles().yaw - start + 540) % 360 + 360) % 360 - 180) > 140 },
};
function order(what, not = false, who = "") { D.what = what; D.not = not; D.done = new Map(); D.view = new Map([...D.in].map(p => [p, p.pawn.GetEyeAngles().yaw])); K.banner(disco, `${not ? "DO NOT " : ""}${DOES[what].name}!`, who, 2, not ? "Bad" : "Gold"); if (D.in.size) K.sound(not ? "wrong" : "beep", MID); }
const did = (p, what) => { if (D.on && D.what === what && D.phase === "do" && D.in.has(p) && !D.done.has(p) && now >= D.from + (D.not ? .5 : 0)) { D.done.set(p, now); K.pop(p, D.not ? "Oh no!" : "Good!"); } };     // half a second to stop a move that you had begun
on("jump", p => { did(p, "jump"); if (D.on && p === D.lead) D.leadDid = "jump"; }); on("knife", p => { did(p, "knife"); if (D.on && p === D.lead) D.leadDid = "knife"; });
function watchOrder() { for (const p of D.in) if (DOES[D.what].see(p, D.view.get(p))) did(p, D.what); }
function judgeOrder() {
    for (const p of D.in) if (D.done.has(p) === D.not) fail(p, D.not ? "you did it" : "too slow"); if (!D.not && D.round > 6 && !D.bad.size && D.in.size > 1) { const most = Math.max(...D.done.values()), last = [...D.in].filter(p => D.done.get(p) === most); if (last.length === 1) fail(last[0], "you were the slowest"); } judge(D.bad); D.what = undefined;
}
const TILE = 128, HUES = ["red", "green", "blue", "yellow", "white", "orange", "purple", "cyan"], CHAIR = 24;
const DANCES = {
    freeze: {
        begin() { music(); startWalk(); phase("dance", (4 + Math.random() * 5) * disco.opt.speed); K.banner(disco, "DANCE!", "Keep moving", 1.5, "Good"); },
        tick() {
            if (D.phase === "dance") { countWalk(); if (now < D.until) return; silence(); K.banner(disco, "FREEZE!", "Do not move", 2.5, "White"); K.sound("go", MID); for (const p of lazy()) fail(p, "did not dance"); return phase("stop", Math.max(.9, disco.opt.speed)); }      // time to come to a stop. A jump lasts .75 seconds
            if (D.phase === "stop") { if (now < D.until) return; D.spots = new Map([...D.in].map(p => [p, p.at])); return phase("check", Math.min(5, 2 + D.round * .2)); }
            for (const p of D.in) if (len(sub(p.at, D.spots.get(p) ?? p.at)) > 7) fail(p, "you moved"); if (now >= D.until) { judge(D.bad); if (D.in.size > (D.alone ? 0 : 1) && nextRound()) this.begin(); }
        },
    },
    color: {
        begin() { music(); const n = D.round <= 4 ? 4 : 8, hues = shuffled(shuffled(HUES).slice(0, n).flatMap(h => Array(16 / n).fill(h))); D.tiles ??= hues.map((_, i) => ({ x: i % 4, y: Math.floor(i / 4) })); D.tiles.forEach((t, i) => { t.hue = hues[i]; if (t.mark && !t.mark.gone) t.mark.paint(K.color[t.hue]); else t.mark = K.square(disco, [FLOOR[0] + TILE * (t.x + .5), FLOOR[1] + TILE * (t.y + .5), 1.7], TILE - 8, K.color[t.hue]); }); phase("dance", (2.5 + Math.random() * 3) * disco.opt.speed); },
        tick() {
            if (now < D.until) return;
            if (D.phase === "dance") { silence(); D.hue = pick(D.tiles).hue; K.banner(disco, D.hue.toUpperCase(), "Run to this color!", 4 * faster(), "White"); K.sound("beep", MID); return phase("run", Math.max(1.6, 4 * faster())); }
            if (D.phase === "run") { for (const t of D.tiles) if (t.hue !== D.hue) t.mark?.paint(K.color.dark); for (const p of D.in) if (!onFloor(p) || D.tiles.find(t => t.x === Math.floor((p.at[0] - FLOOR[0]) / TILE) && t.y === Math.floor((p.at[1] - FLOOR[1]) / TILE))?.hue !== D.hue) fail(p, `not on ${D.hue}`); judge(D.bad); return phase("show", 1.5); }
            if (nextRound()) this.begin();
        },
    },
    orders: {
        begin() { if (playing() < 0) music(); phase("wait", 1 + Math.random() * 1.5 * disco.opt.speed); },
        tick() {
            if (D.phase === "do") watchOrder(); if (now < D.until) return;
            if (D.phase === "wait") { const not = D.round > 2 && Math.random() < .3; phase("do", Math.max(1.3, 3.2 * faster())); return order(pick((not ? ["jump", "crouch", "knife"] : Object.keys(DOES)).filter(w => w !== D.old)), not, not ? "Careful!" : ""); }
            D.old = D.what; judgeOrder(); if (D.in.size > (D.alone ? 0 : 1) && nextRound()) this.begin();
        },
    },
    leader: {
        begin() { if (playing() < 0) music(); D.leadDid = undefined; D.was = undefined; phase("wait", D.lead ? 25 : 1.5 + Math.random() * 1.5 * disco.opt.speed); D.told = false; },
        tick() {
            if (D.phase === "do") { watchOrder(); if (now < D.until) return; judgeOrder(); if (D.in.size > (D.alone ? 0 : 1) && nextRound()) this.begin(); return; }
            let move; if (D.lead) {     // a move counts when it begins, so a leader who still looks up from before does not start a round
                const seen = Object.fromEntries(["jump", "crouch", "up", "down"].map(w => [w, DOES[w].see(D.lead)])); if (D.was && now > D.from + .7) move = D.leadDid ?? Object.keys(seen).find(w => seen[w] && !D.was[w]); D.was = seen; D.leadDid = undefined;
                if (!move && !D.told && now > D.from + 12) { D.told = true; K.banner(D.lead, "MAKE A MOVE", "Jump, crouch, look up or down, knife", 3); }
            }
            if (!move && now >= D.until) move = pick(["jump", "crouch", "up", "down", "knife"]); if (!move) return; phase("do", Math.max(1.3, 2.8 * faster())); order(move, false, D.lead ? `like ${playerName(D.lead)}` : "says the DJ");
        },
    },
    spot: {
        begin() { music(); phase("light", 180); D.at = [MID[0], MID[1]]; D.goal = [...D.at]; D.marks = [K.disc(disco, [...D.at, 1.6], 62, K.color.white), K.disc(disco, [...D.at, 1.9], 54, K.color.yellow)]; for (const p of D.in) D.points.set(p, 0); K.banner(disco, "GET IN THE LIGHT", `First to ${disco.opt.goal} points wins`, 3); },
        tick() {
            let step = Math.min(230, 90 + (now - D.from) * 1.2) / disco.opt.speed * tickTime; const far = flat(D.at, D.goal); if (far <= step) { D.at = [...D.goal]; D.goal = [FLOOR[0] + 60 + Math.random() * 392, FLOOR[1] + 60 + Math.random() * 392]; } else D.at = D.at.map((v, i) => v + (D.goal[i] - v) / far * step);
            D.skip = !D.skip; if (D.skip) D.marks.forEach((m, i) => m?.to([...D.at, 1.6 + .3 * i])); const inside = [...D.in].filter(p => flat(p.at, D.at) < 66 && p.at[2] < 90); for (const p of inside) D.points.set(p, D.points.get(p) + tickTime * (inside.length === 1 ? 2 : 1));
            const best = [...D.in].sort((a, b) => D.points.get(b) - D.points.get(a))[0]; if (D.points.get(best) >= disco.opt.goal || now >= D.until && D.points.get(best) > 0) return finish(best); if (now >= D.until) stopDance("nobody found the light");
        },
    },
    chairs: {
        begin() { music(); startWalk(); K.clean(disco); D.chairs = []; phase("dance", (3.5 + Math.random() * 5) * disco.opt.speed); K.banner(disco, "WALK!", "Circles come when the music stops", 1.5, "Good"); },
        tick() {
            if (D.phase === "dance") {
                countWalk(); if (now < D.until) return; silence(); for (const p of lazy()) fail(p, "did not walk"); const n = Math.max(1, Math.min(24, D.in.size - 1)), cells = shuffled(Array.from({ length: 25 }, (_, i) => i)).slice(0, n);     // 24 at most: with more dancers several are out at once
                D.chairs = cells.map(i => { const at = [FLOOR[0] + 56 + 100 * (i % 5) + Math.random() * 16 - 8, FLOOR[1] + 56 + 100 * Math.floor(i / 5) + Math.random() * 16 - 8, 1.6]; return { at, marks: [K.disc(disco, at, CHAIR, K.color.yellow), K.disc(disco, add(at, [0, 0, .3]), CHAIR * .6, K.color.dark)] }; });
                K.banner(disco, "SIT DOWN!", `${n} circle${n > 1 ? "s" : ""} for ${D.in.size}`, 3, "White"); K.sound("go", MID); return phase("run", Math.max(2.5, 7 * faster()));
            }
            if (D.phase === "run") {
                for (const c of D.chairs) if (!c.by) { const p = [...D.in].filter(q => !D.bad.has(q) && q.at[2] < 30 && !D.chairs.some(o => o.by === q)).map(q => [flat(q.at, c.at), q]).filter(q => q[0] < CHAIR + 6).sort((a, b) => a[0] - b[0])[0]?.[1]; if (p) { c.by = p; c.marks[0]?.paint(K.color.green); K.sound("click", p); K.pop(p, "Your circle!"); } }
                if (now < D.until && D.chairs.some(c => !c.by) && [...D.in].some(p => !D.bad.has(p) && !D.chairs.some(c => c.by === p))) return; for (const p of D.in) if (!D.chairs.some(c => c.by === p)) fail(p, "no circle left"); judge(D.bad); return phase("show", 1.8);
            }
            if (now >= D.until && nextRound()) this.begin();
        },
    },
};
const TODO = { dance: { freeze: "Dance! Stop when the music stops", color: "Dance! A color comes soon", chairs: "Walk around. Circles come soon" }, stop: "FREEZE!", check: "Do not move!", wait: "Wait for the next move", light: "Stay in the light. Alone: double points", show: "Look who is out" };
function danceStatus() {
    if (!D.on) return; const small = D.phase === "run" ? (disco.mode === "color" ? `Go to ${D.hue}` : "Find a free circle") : D.phase === "do" ? `${D.not ? "DO NOT " : ""}${DOES[D.what]?.name ?? ""}` : TODO[D.phase]?.[disco.mode] ?? TODO[D.phase], timed = ["run", "do", "check", "light"].includes(D.phase);       // no bar while the music plays: the stop is a surprise
    return { big: disco.mode === "spot" ? "SPOTLIGHT" : `ROUND ${D.round}`, small: `${typeof small === "string" ? small : " "}   (${D.in.size} dancing)`, part: timed ? (D.until - now) / (D.until - D.from) : undefined };
}
function danceBoard() { if (!D.on) return; if (disco.mode === "spot") return { title: `FIRST TO ${disco.opt.goal}`, lines: [...D.in].sort((a, b) => D.points.get(b) - D.points.get(a)).slice(0, 8).map(p => `${Math.floor(D.points.get(p))}  ${playerName(p)}`) }; const l = [...D.in].map(playerName); return { title: "STILL DANCING", lines: l.length > 8 ? [...l.slice(0, 7), `and ${l.length - 7} more`] : l }; }
function lightShow() {           // eight spots of light that swim over the floor, only while somebody is here to see them
    const want = disco.opt.lights && !(D.on && ["color", "spot", "chairs"].includes(disco.mode)) && everybody().some(p => p.alive && K.inside(p, disco)); if (!want) { if (lamps.length) { for (const m of lamps) m?.remove(); lamps = []; } return; }
    const at = i => [MID[0] + 225 * Math.sin(now * (.5 + i * .07) + i * 2), MID[1] + 225 * Math.cos(now * (.42 + i * .09) + i), 1.6 + i * .05]; if (lamps.length !== 8 || lamps.some(m => !m || m.gone)) { if (now < (lamps.again ?? 0)) return; for (const m of lamps) m?.remove(); lamps = Array.from({ length: 8 }, (_, i) => K.disc(disco, at(i), 24, K.color[HUES[i]])); lamps.again = now + 5; return; }
    lamps.skip = !lamps.skip; if (lamps.skip) lamps.forEach((m, i) => m.to(at(i))); if (now >= (lamps.next ?? 0)) { lamps.next = now + 1.5; lamps.turn = (lamps.turn ?? 0) + 1; lamps.forEach((m, i) => m.paint(K.color[HUES[(i + lamps.turn) % 8]])); }
}

// ================================================================ ARMORY: the original, and themes for the day
const GUNS = { 1: "Dual Berettas", 2: "P250", 3: "Tec-9", 4: "Five-SeveN", 5: "CZ75", 6: "Desert Eagle", 7: "R8 Revolver", 16: "P90", 17: "AUG", 18: "M4A4", 19: "M4A1-S", 20: "AK-47", 21: "Scout" };
const armory = K.game({
    id: "armory", title: "ARMORY", goal: "Guns and armor for the guards.", area: [-4064, 512, -10, -3488, 1536, 200],
    help: [["For guards", "Press E on the button of a gun. It falls on the floor.", "Pistols are left of the door, big guns on the right.", "Right of the door: armor, helmet and one HE grenade.", "The button at the door opens it for 5 seconds.", "From outside only guards can open the door."],
        ["All guns", "Pistols: Dual Berettas, P250, Tec-9, Five-SeveN,", "CZ75, Desert Eagle, R8 Revolver.", "Big guns: Scout, AK-47, M4A1-S, M4A4, AUG, P90.", "Two drawers can be opened. They close after 10 seconds.", "Never leave the door open behind you."],
        ["Themes for the day", "PISTOL DAY: only the pistol buttons work.", "SCOUT DAY: only the Scout button works.", "LUCKY DAY: a random gun falls, under its own button.", "Guns per player: how many guns one player can take", "in this round. Armor always works."]],
    modes: [{ id: "normal", name: "Original", about: "Every button gives its gun" }, { id: "pistols", name: "Pistol day", about: "Only pistols today" }, { id: "scout", name: "Scout day", about: "Only the Scout today" }, { id: "lucky", name: "Lucky day", about: "Every button gives a random gun" }],
    options: [{ id: "limit", name: "Guns per player", values: [[0, "no limit"], [1, "1 gun"], [2, "2 guns"], [3, "3 guns"]] }], onReset() { taken.clear(); },
});
const taken = new Map();
pressed("gun_button_*", (e, p) => {
    if (!p?.person || armory.mode === "normal" && !armory.opt.limit) return; const n = Number(e.name.slice(11)), no = text => { pop(p, text); noise("wrong", p.at); return true; };
    if (armory.mode === "pistols" && n > 7) return no("Pistol day: this gun sleeps today"); if (armory.mode === "scout" && n !== 21) return no("Scout day: only the Scout works"); const had = taken.get(p) ?? 0; if (armory.opt.limit && had >= armory.opt.limit) return no(`You already took ${had}. That is the limit`);
    if (p.name !== "nomoreweapons") taken.set(p, had + 1);        // the original waits a second between two guns
    if (armory.mode !== "lucky") return; const other = Number(pick(Object.keys(GUNS))); tell(named("filter_gun" + other)[0], "testactivator", "", p); pop(p, `Lucky: ${GUNS[other]}! It lies under its own button`); return true;
});

// ================================================================ SHOP: gold for wins, only looks and fun, everything is for this round
const goldOf = p => Math.max(0, Math.floor(num(K.gold[playerName(p)])));
function setGold(p, n) { K.gold[playerName(p)] = Math.max(0, Math.floor(n)); const all = Object.entries(K.gold); if (all.length > 500) for (const [name] of all.sort((a, b) => a[1] - b[1]).slice(0, 100)) if (!everybody().some(q => playerName(q) === name)) delete K.gold[name]; K.touch(); }      // the file must not grow for ever
const COLORS = { Red: [255, 40, 40], Orange: [255, 140, 20], Yellow: [255, 235, 40], Green: [60, 255, 80], Cyan: [40, 230, 255], Blue: [50, 90, 255], Pink: [255, 90, 200], White: [255, 255, 255] }, SHADES = ["Rainbow", "red", "yellow", "green", "cyan", "blue", "pink", "white"], RAINBOW = ["red", "orange", "yellow", "green", "cyan", "blue", "purple"];
const TITLES = ["Boss of the Broom", "Almost Free", "Lost Sock Hunter", "Door Inspector", "Professional Napper", "Soup Champion", "Nobody Special", "The Quiet Storm"], HEADS = ["Heart", "Star", "Eye"];
const JOKES = ["Gus: Welcome! Nothing here is useful. That is the quality.", "Gus: No refunds. I already ate the paper.", "Gus: I am a dust bunny. I sell what I find under the beds.", "Gus: Weapons? No. I once sold a spoon and we do not talk about it.", "Gus: Everything is new. Some of it twice.", "Gus: Looking is free. Looking twice is also free."];
const ITEMS = [["glow", "Glow color", 1], ["trail", "Trail on the floor", 2], ["head", "Sign over your head", 2], ["ring", "Dance ring, 30 seconds", 1], ["show", "Big show when you win", 2], ["title", "Title in the chat", 1], ["luck", "Surprise from under the bed", 1]];
const shop = K.game({
    id: "shop", title: "GUS THE DUST BUNNY", goal: "A shop for useless and beautiful things. Write !shop", area: [],
    help: [["The shop", "Win any game of the map to get gold (G).", "!shop opens the shop, !gold shows your gold.", "Everything is only for looks and fun.", "What you buy stays until the end of this round.", "Your gold stays, also for the next days."],
        ["What Gus sells", "Glow color: everybody sees you, also behind walls.", "Trail: small dots on the floor behind you.", "Sign over your head: heart, star or eye.", "Dance ring: dots run around your feet for 30 seconds.", "Big show: more confetti when you win.", "Title: shown when you write in the chat.", "Surprise: one of these things for 1 G."],
        ["For guards", "Closed: nothing can be bought, all effects are off.", "Sale: everything costs 1 G.", "Effects off hides them for a serious game.", "In a dance game the effects of the dancers wait."]],
    modes: [{ id: "open", name: "Open", about: "Normal prices" }, { id: "sale", name: "Sale", about: "Everything costs 1 G" }, { id: "closed", name: "Closed", about: "Gus sleeps, no effects" }], options: [{ id: "fx", name: "Effects", values: [[true, "on"], [false, "off"]] }],
    actions: [{ id: "buy", name: "Buy something", any: true, run: p => openShop(p) }, { id: "gold", name: "How much gold do I have?", any: true, run: p => showGold(p) }, { id: "off", name: "Take my things off", any: true, run: p => undress(p) }],
    recordLines: () => Object.entries(K.gold).map(([n, v]) => [n, num(v)]).filter(q => q[1] > 0).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([n, v], i) => `${i + 1}. ${n}: ${v} G`), onMode: () => { if (!shopOn()) hideAll(); for (const p of everybody()) shopGlow(p); }, onOption: () => { if (!shopOn()) hideAll(); for (const p of everybody()) shopGlow(p); }, onReset() { closeShop(); },
});
const wear = new Map(), MOST_SPOTS = 60, SPOTS_EACH = 12, MOST_HEADS = 8, MOST_RINGS = 3; let show, dots = [];      // spots of all trails together
const wearOf = p => { let w = wear.get(p.slot); if (w?.p !== p) { if (w) drop(w); wear.set(p.slot, w = { p }); } return w; }, shopOn = () => shop.mode !== "closed" && shop.opt.fx, shopGlow = p => setGlow(p, "shop", shopOn() ? wear.get(p.slot)?.glow : undefined);
const drop = w => { w.headMark?.remove(); w.ringMark?.remove(); w.headMark = w.ringMark = undefined; for (const d of dots.filter(d => d.w === w)) d.mark.remove(); dots = dots.filter(d => d.w !== w); }, hideAll = () => { for (const w of wear.values()) drop(w); show?.mark?.remove(); show = undefined; };
function closeShop() { hideAll(); wear.clear(); dots = []; clearGlows(); }
function undress(p) { const w = wearOf(p); drop(w); wear.delete(p.slot); shopGlow(p); pop(p, "You look normal again. Almost."); }
function showGold(p) { pop(p, `You have ${goldOf(p)} G. Win games to get more`); }
const price = item => (shop.mode === "sale" ? 1 : item[2]);
function openShop(p) {
    if (!p.alive) return pop(p, "The shop is only for living players"); if (shop.mode === "closed") return pop(p, "Gus sleeps. The shop is closed"); if (now > (p.joke ?? 0)) { p.joke = now + 20; pop(p, pick(JOKES)); }
    K.ask(p, `GUS THE DUST BUNNY   you have ${goldOf(p)} G`, [...ITEMS.map(i => `${i[1]}   ${price(i)} G`), "Take my things off"], (q, i) => (i === ITEMS.length ? undress(q) : choose(q, ITEMS[i])));
}
function canBuy(p, item) {
    if (!p.alive) return false; const w = wearOf(p), no = t => { pop(p, t); noise("wrong", p.at); return false; }, count = key => [...wear.values()].filter(q => q !== w && q[key] && online(q.p)).length; if (shop.mode === "closed") return no("Gus sleeps. The shop is closed"); if (!shop.opt.fx) return no("The guards turned the effects off");
    if (goldOf(p) < price(item)) return no(`You need ${price(item)} G and have ${goldOf(p)} G`); if (item[0] === "head" && count("head") >= MOST_HEADS || item[0] === "ring" && count("ring") >= MOST_RINGS) return no("Sold out! Come back later"); if (item[0] === "show" && w.show) return no("You already have the big show"); return true;
}
function choose(p, item) {
    if (!canBuy(p, item)) return; const list = { glow: Object.keys(COLORS), trail: SHADES, head: HEADS, title: TITLES }[item[0]]; if (item[0] === "luck") { const what = pick(ITEMS.filter(i => i[0] !== "luck" && !(i[0] === "show" && wearOf(p).show) && !(["head", "ring"].includes(i[0]) && [...wear.values()].filter(q => q.p !== p && q[i[0]]).length >= 3))), n = { glow: 8, trail: 8, head: 3, title: 8 }[what[0]]; if (pay(p, item)) { say(`${playerName(p)} pulls something from under the bed: ${what[1]}!`); give(p, what[0], n ? Math.floor(Math.random() * n) : 0); } return; }
    if (!list) { if (pay(p, item)) give(p, item[0], 0); return; } K.ask(p, item[1].toUpperCase(), list.map(v => v[0].toUpperCase() + v.slice(1)), (q, i) => { if (pay(q, item)) give(q, item[0], i); });
}
function pay(p, item) { if (!canBuy(p, item)) return false; setGold(p, goldOf(p) - price(item)); K.sound("coin", p); pop(p, `Thank you! ${goldOf(p)} G left`); return true; }
function give(p, what, i) {
    const w = wearOf(p); if (what === "glow") { w.glow = Object.values(COLORS)[i]; shopGlow(p); } else if (what === "trail") { w.trail = SHADES[i]; w.last = undefined; } else if (what === "head") { w.headMark?.remove(); w.headMark = undefined; w.head = HEADS[i]; } else if (what === "ring") w.ring = now + 30; else if (what === "show") w.show = true; else if (what === "title") w.title = TITLES[i];
}
const DIAG = Math.SQRT1_2;
function headParts(kind, at, n) {   // [piece, place, direction of its top, size, color], flat, seen from both sides
    const s = [-n[1], n[0], 0], mix = (a, b) => s.map((v, i) => v * a + UP[i] * b), sheet = STEPS.length;
    if (kind === "Heart") return [[sheet, at, mix(DIAG, DIAG), 13 / 256, "red"], ...[1, -1].map(q => [0, add(at, mix(q * DIAG * 6.5, DIAG * 6.5)), UP, 6.5, "red"])]; if (kind === "Star") return [[sheet, at, UP, 13 / 256, "yellow"], [sheet, at, mix(DIAG, DIAG), 13 / 256, "yellow"]];
    return [[0, at, UP, 9, "white"], ...[.4, -.4].map(q => [0, add(at, n.map(v => v * q)), UP, 4, "black"])];
}
function moveHead(w) {
    const p = w.p, a = now * 1.5, n = [Math.cos(a), Math.sin(a), 0], parts = headParts(w.head, add(p.at, [0, 0, p.pawn.IsDucked() ? 72 : 92]), n); if (w.headMark && !w.headMark.gone) return parts.forEach(([, at, up], i) => { const q = w.headMark.parts[i]; if (q?.e.IsValid()) q.e.Move({ position: xyz(at), angles: kitAngles(n, up) }); });
    if (now < (w.again ?? 0)) return; w.again = now + 2; if (kitRoom(parts.length)) w.headMark = kitMark(shop, parts.map(([kind, at, up, size, color]) => kitPart(kind, at, n, up, size, K.color[color])));
}
const ringAt = (p, i, r = 36) => { const a = now * 3 + i * Math.PI / 3; return add(p.at, [r * Math.cos(a), r * Math.sin(a), .8]); };
function runShop() {
    for (const [slot, w] of [...wear]) if (!online(w.p)) { drop(w); wear.delete(slot); } if (!shopOn()) return; const list = [...wear.values()], quiet = p => D.on && (D.in.has(p) || p === D.lead); let used = 0;
    for (const w of list) {
        const on = w.p.alive && !quiet(w.p); if (w.head) { if (on) { moveHead(w); used += 3; } else { w.headMark?.remove(); w.headMark = undefined; } }
        if (w.ring && now > w.ring) { w.ring = undefined; w.ringMark?.remove(); w.ringMark = undefined; } if (w.ring) { if (!on) { w.ringMark?.remove(); w.ringMark = undefined; } else { used += 6; if (!w.ringMark || w.ringMark.gone) { if (kitRoom(6)) w.ringMark = kitMark(shop, RAINBOW.slice(0, 6).map((c, i) => kitPart(0, ringAt(w.p, i), UP, [0, 1, 0], 5, K.color[c]))); } else w.ringMark.parts.forEach((q, i) => { if (q.e.IsValid()) q.e.Move({ position: xyz(ringAt(w.p, i)) }); }); } }
    }
    if (show) { const part = (now - show.start) / 1.6; if (part >= 1) { show.mark?.remove(); show = undefined; } else show.mark?.parts.forEach((q, i) => { const a = i * Math.PI / 4, r = 20 + 90 * part; if (q.e.IsValid()) q.e.Move({ position: xyz(add(show.at, [r * Math.cos(a), r * Math.sin(a), 20 + 150 * part - 130 * part * part])) }); }); used += 8; }
    if (now < (dots.next ?? 0)) return; const walkers = list.filter(w => w.trail && w.p.alive && !quiet(w.p)), room = Math.min(MOST_SPOTS, 78 - used), each = Math.max(1, Math.min(SPOTS_EACH, Math.floor(room / Math.max(1, walkers.length))));      // many trails: shorter ones
    for (const w of walkers) { if (!w.p.pawn.GetGroundEntity()) continue; if (w.last && flat(w.last, w.p.at) < 34 && Math.abs(w.last[2] - w.p.at[2]) < 40) continue; w.last = w.p.at; const mine = dots.filter(d => d.w === w); if (mine.length >= each) mine[0].born = -99; if (dots.filter(d => d.born > 0).length >= room) continue; w.step = (w.step ?? 0) + 1; const mark = K.disc(shop, add(w.p.at, [0, 0, .7]), 5, K.color[w.trail === "Rainbow" ? RAINBOW[w.step % 7] : w.trail]); if (mark) dots.push({ w, mark, born: now }); }
    dots = dots.filter(d => { const age = (now - d.born) / 2.5; if (age >= 1 || d.mark.gone) { d.mark.remove(); return false; } const e = d.mark.parts[0]?.e; if (e?.IsValid()) e.SetModelScale(5 * (1 - age * .9)); return true; }); dots.next = now + .1;       // they shrink away
}
on("tick", () => safely("shop", runShop));
on("win", (p, g, points) => {
    if (!p?.person) return; const n = Math.floor(num(points)); if (n > 0) { setGold(p, goldOf(p) + n); later(1.5, () => { if (online(p)) pop(p, `+${n} G, now ${goldOf(p)} G. Write !shop`); }, "gold"); }
    const w = wear.get(p.slot); if (w?.p !== p || !shopOn()) return; if (w.title) say(`Make room for ${playerName(p)}, ${w.title}!`); if (!w.show) return; const at = [...p.at]; for (const s of [.6, 1.2]) later(s, () => K.confetti(add(at, [0, 0, 90])), "big show");
    if (!show && kitRoom(8)) show = { at, start: now, mark: kitMark(shop, Array.from({ length: 8 }, (_, i) => kitPart(0, add(at, [0, 0, 20]), UP, [0, 1, 0], 6, K.color[RAINBOW[i % 7]]))) };
});

// ================================================================ MARATHON: every win of the map counts
const marathon = K.game({
    id: "marathon", title: "MARATHON", goal: "Every win in any game gives points. Who has the most?", area: [],
    help: [["How it works", "A guard starts the marathon.", "Every win in any game of the map gives points.", "The first with enough points wins, or the best one", "when the round ends. Write !marathon for the table.", "The winner gets 3 G for the shop."],
        ["Modes", "ALL WINS: a win gives as many points as gold.", "EQUAL: every win is 1 point, big or small.", "WHEEL: the wheel chooses a game. A win there counts", "double, and then the wheel turns again.", "RED AGAINST BLUE: two teams, points are added up."]],
    modes: [{ id: "all", name: "All wins", about: "Points like the gold of the win" }, { id: "equal", name: "Equal", about: "Every win is 1 point" }, { id: "wheel", name: "Wheel", about: "The game of the wheel counts double" }, { id: "teams", name: "Red against blue", about: "Two teams collect points together" }],
    options: [{ id: "goal", name: "Points to win", values: [[5, "5"], [10, "10"], [20, "20"], [0, "no goal, until the round ends"]], start: 1 }, { id: "news", name: "Show the best", values: [[45, "every 45 seconds"], [120, "every 2 minutes"], [0, "never"]] }],
    actions: [{ id: "go", name: "Start the marathon", run: p => startMarathon(p) }, { id: "end", name: "End it, the best wins", run: p => (M.on ? endMarathon() : pop(p, "No marathon is running")) }, { id: "wheel", name: "Turn the wheel: which game next?", run: () => wheel() }, { id: "table", name: "Show the table", any: true, run: p => showTable(p) }],
    recordLines: () => [K.topLine(marathon, "points", "Most points in one marathon", String)], onMode() { if (M.on) stopMarathon("a new mode was chosen"); }, onReset() { const old = M; M = { on: false, points: new Map() }; spin = {}; if (old.on) { const t = tableOf(old); if (t[0]?.[1]) say(`The marathon ended with the round. Best: ${t[0][0]} with ${t[0][1]} points`); } },
});
let M = { on: false, points: new Map() }, spin = {};
const SIDES = [["Red", COLORS.Red], ["Blue", COLORS.Blue]], tableOf = m => (m.sides ? SIDES.map(([n], i) => [n, m.side[i]]) : [...m.points].map(([, q]) => [q.name, q.n, q.p])).sort((a, b) => b[1] - a[1]);
const sideOf = p => { let s = M.sides.get(p); if (s === undefined) { const n = [0, 1].map(i => [...M.sides].filter(([q, v]) => v === i && online(q)).length); s = n[0] <= n[1] ? 0 : 1; M.sides.set(p, s); setGlow(p, "team", SIDES[s][1]); K.pop(p, `You are in team ${SIDES[s][0]}`); } return s; };
function startMarathon(p) {
    if (M.on) return pop(p, "The marathon is already running"); M = { on: true, points: new Map(), news: now + (marathon.opt.news || 1e9) }; if (marathon.mode === "teams") { clearTeams(); M.sides = new Map(); M.side = [0, 0]; for (const q of shuffled(inmates())) sideOf(q); }
    say(`MARATHON: ${K.modeName(marathon)}! ${marathon.opt.goal ? `First to ${marathon.opt.goal} points` : "Most points when the round ends"}. Write !marathon for the table`); K.banner(undefined, "MARATHON", "Every win gives points", 4); if (marathon.mode === "wheel") wheel();
}
function stopMarathon(why) { const was = M; M = { on: false, points: new Map() }; if (was.sides) for (const p of was.sides.keys()) if (online(p)) setGlow(p, "team"); if (why) say(`MARATHON: ${why}`); }
function endMarathon() {
    const m = M, t = tableOf(m), [best, second] = t; if (!best?.[1]) return stopMarathon("the end. Nobody has points"); if (m.sides) { stopMarathon(); if (best[1] === second[1]) return say("MARATHON: red and blue have the same points!"); const list = [...m.sides].filter(([p, s]) => online(p) && SIDES[s][0] === best[0]).map(q => q[0]); say(`MARATHON: team ${best[0]} wins ${best[1]} to ${second[1]}! 1 G for everybody in it`); K.banner(undefined, `${best[0].toUpperCase()} WINS`, `${best[1]} to ${second[1]}`, 5); for (const p of list) { setGold(p, goldOf(p) + 1); K.sound("win", p); } return; }
    stopMarathon(); say(`MARATHON: ${t.slice(0, 3).map(([n, v], i) => `${i + 1}. ${n} ${v}`).join("   ")}`); K.banner(undefined, `${best[0]} WINS`, `the marathon with ${best[1]} points`, 5); const p = best[2]; if (online(p)) { K.record(marathon, "points", p, best[1], false); if (p.alive) K.win(p, marathon, 3, "wins the marathon"); else setGold(p, goldOf(p) + 3); }
}
function showTable(p) { const t = tableOf(M).filter(q => q[1] > 0); if (!M.on) return pop(p, "No marathon is running"); if (!t.length) return pop(p, "Nobody has points yet"); if (!p.alive) return pop(p, t.slice(0, 3).map(q => `${q[0]} ${q[1]}`).join("   ")); K.ask(p, "MARATHON", t.slice(0, 8).map(([n, v], i) => `${i + 1}.  ${n}   ${v}`), () => { }); }
on("win", (p, g, points) => {
    if (!M.on || g === marathon || !p?.person) return; let n = marathon.mode === "equal" ? 1 : Math.max(1, Math.floor(num(points, 1))); if (marathon.mode === "wheel" && g === M.wheel) { n *= 2; later(4, () => { if (M.on && marathon.mode === "wheel") wheel(); }, "wheel"); }
    const q = M.points.get(p) ?? { n: 0, p, name: playerName(p) }; q.n += n; M.points.set(p, q); if (M.sides) M.side[sideOf(p)] += n; const most = tableOf(M)[0][1]; if (marathon.opt.goal && most >= marathon.opt.goal) { const m = M; later(3.2, () => { if (M === m) endMarathon(); }, "marathon"); }      // after the banner of this win
});
const placeOf = g => {          // easy words for the way: seen from the cells, north is up on the radar
    const b = g.areas[0], x = (b[0] + b[3]) / 2 + 2057, y = (b[1] + b[4]) / 2 - 563, way = ["east", "north east", "north", "north west", "west", "south west", "south", "south east"][Math.round(Math.atan2(y, x) / (Math.PI / 4) + 8) % 8]; return `${b[2] > 150 ? "upper floor, " : ""}${Math.max(10, Math.round(Math.hypot(x, y) / 500) * 10)} steps ${way} of the cells`;
};
function wheel() {
    const list = K.games.filter(g => g.areas.length && !g.hidden && g !== armory && !/^cell/.test(g.id));      // no guns, and nobody goes back to a cell
    if (!list.length || spin.on) return; const other = list.filter(g => g !== M.wheel && g !== spin.last), end = pick(other.length ? other : list), my = spin = { on: true, last: end };
    const steps = [0, .15, .3, .45, .65, .85, 1.1, 1.4, 1.8]; for (const s of steps) later(s, () => { if (spin !== my) return; K.banner(undefined, pick(list).title, "The wheel turns ...", 1, "White"); for (const p of everybody().slice(0, 8)) K.sound("tick", p); }, "wheel");
    later(2.4, () => { if (spin !== my) return; spin.on = false; if (M.on) M.wheel = end; say(`The wheel says: ${end.title}! ${placeOf(end)}`); K.banner(undefined, end.title, placeOf(end), 5); for (const p of everybody().slice(0, 8)) K.sound("go", p); }, "wheel");
}
on("tick", () => {
    if (!M.on) return; const left = safely("round time", () => Instance.GetRoundRemainingTime()); if (left !== undefined && left > 0 && left < 6) return endMarathon();
    if (now < M.news || spin.on) return; M.news = now + (marathon.opt.news || 1e9); const t = tableOf(M).filter(q => q[1] > 0).slice(0, 3); if (t.length) K.banner(undefined, "MARATHON", t.map((q, i) => `${i + 1}. ${q[0]} ${q[1]}`).join("   "), 4, "White");
});

// ================================================================ WARDEN TOOLS
const QUESTIONS = `How many legs does a spider have?=8|eight|oito;What color do you get from blue and yellow?=green|verde;How many days are in a week?=7|seven|sete;What is the capital of France?=paris;What is the capital of Brazil?=brasilia;How many minutes are in one hour?=60|sixty|sessenta;Which planet do we live on?=earth|terra|planet earth;What is 7 x 8?=56|fifty six;Which animal says moo?=cow|vaca;How many months are in a year?=12|twelve|doze;
What is frozen water called?=ice|gelo;Which animal is the king of the jungle?=lion|leao;What is the opposite of hot?=cold|frio;How many sides does a triangle have?=3|three|tres;What is 12 + 15?=27|twenty seven;What color is a banana?=yellow|amarelo|amarela;Which month comes after June?=july|julho;How many wheels does a bicycle have?=2|two|duas;What do bees make?=honey|mel;What is the capital of Italy?=rome|roma;
Which ocean is the biggest?=pacific|pacific ocean|pacifico;How many players of one team are on a football field?=11|eleven|onze;What is 9 x 9?=81|eighty one;Which animal has a very long neck?=giraffe|girafa;What is the opposite of day?=night|noite;How many letters are in the English alphabet?=26|twenty six;What is the capital of Japan?=tokyo|toquio;How many zeros are in one thousand?=3|three|tres;What is the first month of the year?=january|janeiro;Which bird can not fly and lives in the cold south?=penguin|pinguim;
What is half of 50?=25|twenty five;How many arms does an octopus have?=8|eight|oito;What is the capital of Germany?=berlin|berlim;Which star gives us light in the day?=sun|the sun|sol;What is 100 - 37?=63|sixty three;Which fruit keeps the doctor away?=apple|maca;How many seconds are in one minute?=60|sixty|sessenta;What is the capital of Portugal?=lisbon|lisboa;What color is an emerald?=green|verde;What is the biggest animal in the world?=whale|blue whale|baleia|baleia azul;
How many hours are in a day?=24|twenty four;What language do people speak in Brazil?=portuguese|portugues;What is 6 x 7?=42|forty two;Which animal is a baby cat?=kitten|gatinho|filhote;What do you wear on your feet in shoes?=socks|sock|meia|meias;How many cards are in a normal deck without jokers?=52|fifty two;Which metal is yellow and expensive?=gold|ouro;What is the opposite of left?=right|direita;How many continents are there?=7|seven|6|six;How many strings does a normal guitar have?=6|six|seis`.replace(/\n/g, "").split(";").map(q => { const [ask, a] = q.split("="); return { ask, list: a.split("|") }; });
const SAY = ["banana", "socks", "coffee", "potato", "rocket", "pizza", "monkey", "sandwich", "window", "purple"], TEAMS = [["RED", COLORS.Red], ["BLUE", COLORS.Blue], ["GREEN", COLORS.Green], ["YELLOW", COLORS.Yellow]];
const warden = K.game({
    id: "warden", title: "WARDEN TOOLS", goal: "Marks, orders, questions and teams for guards.", area: [],
    help: [["Marks", "Ping a place: everybody sees a mark there.", "ARROW points at the place, also at a wall.", "RING on the floor counts who stands in it.", "LINE: ping twice, a line goes from place to place.", "!clear takes all marks away."],
        ["Games of the warden", "FIRST or LAST: a random wait, then an order comes.", "Jump, crouch, look up, turn around or write a word.", "The script sees who was first and who was last.", "QUESTION: the first right answer in the chat wins 1 G.", "PICK ONE: a random prisoner glows for 10 seconds."],
        ["Count, teams, time", "COUNT: how many live and who is not with the others.", "TEAMS: prisoners glow in 2 to 4 colors, same size.", "COUNTDOWN: big numbers for everybody, then GO."],
        ["Chat commands for guards", "!tools opens the list of tools", "!first   !last   order now, random move", "!quiz   !count   !pick   !clear   !stop", "!teams 2   !teams off   !timer 30"]],
    modes: [{ id: "arrow", name: "Ping: arrow", about: "A big arrow at the place" }, { id: "ring", name: "Ping: ring", about: "A ring that counts who is inside" }, { id: "line", name: "Ping: line", about: "Ping two places for a line" }, { id: "off", name: "Ping: normal", about: "No marks" }],
    options: [{ id: "time", name: "Marks stay", values: [[6, "6 seconds"], [15, "15 seconds"], [40, "40 seconds"]], start: 1 }, { id: "color", name: "Mark color", values: ["yellow", "red", "green", "cyan", "white"] }, { id: "size", name: "Ring size", values: [[60, "small"], [110, "normal"], [180, "big"]], start: 1 }, { id: "loser", name: "Last one", values: [[0, "only shown"], [25, "25 damage"]] }],
    actions: [{ id: "race", name: "First or last ...", run: p => askRace(p) }, { id: "quiz", name: "Question", run: p => askQuestion(p) }, { id: "teams", name: "Teams ...", run: p => askTeams(p) }, { id: "more", name: "Count, countdown, pick, stop ...", run: p => moreTools(p) }],
    recordLines: () => [K.topLine(warden, "react", "Fastest reaction", v => `${v.toFixed(2)} s`)], onMode: () => { for (const m of [...marks]) unmark(m); waiting.clear(); }, onReset() { marks = []; waiting.clear(); race = quizNow = undefined; teams = undefined; asked2 = asked2.slice(-30); },
});
let marks = [], race, quizNow, teams, asked2 = []; const waiting = new Map(), MOST_PINGS = 3;
const unmark = m => { for (const q of m.things) q?.remove(); marks = marks.filter(o => o !== m); };
function ping(p, point) {
    if (!p.alive || !isGuard(p) || warden.mode === "off" || !point.every(Number.isFinite)) return; const eye = look(p).e, back = unit([eye[0] - point[0], eye[1] - point[1], 0]), near = add(point, [back[0] * 6, back[1] * 6, 4]), hit = Instance.TraceLine({ start: xyz(near), end: xyz(add(near, [0, 0, -600])), ignorePlayers: true }), under = hit.didHit ? arr(hit.end) : near, wall = near[2] - under[2] > 24, low = wall ? under : [point[0], point[1], under[2]], color = K.color[warden.opt.color];
    const time = warden.opt.time, start = add(low, [0, 0, 1.2]); let things;
    if (warden.mode === "line") {
        const from = waiting.get(p); if (!from || now > from.end || len(sub(from.at, start)) < 30) { from?.mark?.remove(); waiting.set(p, { at: start, end: now + 10, mark: K.disc(warden, start, 10, color) }); return pop(p, "Now ping the other end"); }
        waiting.delete(p); from.mark?.remove(); if (len(sub(from.at, start)) > 2500) return pop(p, "That line is too long"); things = [K.line(warden, from.at, start, 5, color), K.disc(warden, from.at, 10, color), K.disc(warden, start, 10, color)];
    }
    for (const m of marks.filter(m => m.p === p)) unmark(m); while (marks.length >= MOST_PINGS) unmark(marks[0]);       // one mark for each guard, the oldest goes
    if (warden.mode === "ring") things = [K.ring(warden, start, warden.opt.size, 4, color, UP, 12)]; const cross = [back[1], -back[0], 0], ok = Math.hypot(back[0], back[1]) > .5;
    if (warden.mode === "arrow") { const [a, b] = wall && ok ? [add(point, back.map(v => v * Math.max(40, Math.min(100, .6 * flat(eye, point))))), add(point, back.map(v => v * 5))] : [add(low, [0, 0, 150]), add(low, [0, 0, 14])]; things = [ok && !wall ? back : wall ? UP : [1, 0, 0], ok ? cross : [0, 1, 0]].map(f => K.arrow(warden, a, b, 4, color, f)); if (!wall) things.push(K.disc(warden, start, 12, color)); }
    marks.push({ p, things, at: start, end: now + time, ring: warden.mode === "ring" ? warden.opt.size : 0, inside: -1 }); K.sound("beep", start);
}
on("ping", ping);
function runMarks() {
    for (const [p, w] of [...waiting]) if (now > w.end || !online(p)) { w.mark?.remove(); waiting.delete(p); } for (const m of [...marks]) if (now >= m.end) unmark(m);
    for (const m of marks) if (m.ring) { const all = inmates(), n = all.filter(p => flat(p.at, m.at) <= m.ring + 8 && Math.abs(p.at[2] - m.at[2]) < 80).length; if (n === m.inside) continue; const full = all.length > 0 && n === all.length; m.inside = n; m.things[0]?.paint(K.color[full ? "green" : warden.opt.color]); if (online(m.p)) pop(m.p, `${n} of ${all.length} prisoners in the ring`); if (full && now > (m.rang ?? 0)) { m.rang = now + 3; K.sound("go", m.at); } }
}
// first or last: the order comes after 2 to 6 seconds, and only a move that begins after the order counts
const RACE = { jump: "JUMP", crouch: "CROUCH", up: "LOOK UP", turn: "TURN AROUND", say: "WRITE IN THE CHAT" };
function askRace(p) { K.ask(p, "WHO IS ...", ["FIRST: random move", "LAST: random move", "LAST to jump", "LAST to crouch", "LAST to look up", "LAST to turn around", "LAST to write a word", "FIRST to write a word"], (q, i) => { const w = Object.keys(RACE); startRace(q, i === 0 || i === 7, i < 2 ? undefined : i === 7 ? "say" : w[i - 2]); }); }
function startRace(p, first, what) {
    if (!guardOnly(p)) return; if (race) return pop(p, "Wait until this one is over"); const list = inmates(); if (!list.length) return pop(p, "No prisoners are alive"); const my = race = { first, what: what ?? pick(["jump", "crouch", "up", "turn"]), all: new Set(list), done: new Map(), early: new Map() };
    say(`GET READY! An order comes soon. The ${first ? "FIRST one wins" : "LAST one loses"}`); K.banner(undefined, "GET READY", first ? "The first one wins" : "The last one loses", 6, "White"); later(2 + Math.random() * 4, () => { if (race === my) orderRace(); }, "race");
}
function orderRace() {
    race.start = now; race.end = now + (race.what === "say" ? 15 : 8); race.word = race.what === "say" ? pick(SAY) : undefined; race.base = new Map(); for (const p of race.all) if (online(p) && p.alive) race.base.set(p, { yaw: p.pawn.GetEyeAngles().yaw, held: { crouch: DOES.crouch.see(p), up: DOES.up.see(p) }[race.what] });      // who was already crouched must stand up first
    const text = race.word ? `WRITE: ${race.word}` : `${RACE[race.what]}!`; say(`${race.first ? "FIRST" : "LAST"} one: ${text}`); K.banner(undefined, text, race.first ? "First one wins" : "Last one loses", 4); for (const p of [...race.all].slice(0, 12)) K.sound("go", p);
}
function raced(p) {
    if (!race?.start || !race.all.has(p) || race.done.has(p) || !p.alive) return; const t = now - race.start; if (t < .6 && race.start - (race.early.get(p) ?? -9) < .6) return; race.done.set(p, t);       // no use to jump or crouch all the time while you wait
    K.pop(p, `${t.toFixed(2)} seconds, place ${race.done.size}`); if (race.what !== "say") K.record(warden, "react", p, t);
}
on("jump", p => { if (race && !race.start) race.early.set(p, now); if (race?.what === "jump") raced(p); });
function runRace() {
    if (!race) return; for (const p of [...race.all]) if (!online(p) || !p.alive) race.all.delete(p); if (!race.all.size) { race = undefined; return say("The order is over, nobody is left"); } if (!race.start) { for (const p of race.all) if (p.pawn.IsDucked()) race.early.set(p, now); return; }
    if (race.what !== "say") for (const p of race.all) { const b = race.base.get(p); if (!b || race.done.has(p)) continue; const sees = DOES[race.what].see(p, b.yaw); if (b.held) { if (!sees) b.held = false; } else if (sees) raced(p); }
    const left = [...race.all].filter(p => !race.done.has(p)), times = [...race.all].filter(p => race.done.has(p)).sort((a, b) => race.done.get(a) - race.done.get(b));
    if (race.first) { if (!times.length) { if (now >= race.end) { race = undefined; say("Nobody did it. Everybody is the last one"); } return; } const best = race.done.get(times[0]), tie = times.filter(p => race.done.get(p) === best); race = undefined; if (tie.length > 1) { say(`${names(tie)} were first at the same moment (${best.toFixed(2)} s). Again!`); return K.banner(undefined, "A DRAW", names(tie), 4, "White"); } return K.win(tie[0], warden, 1, `was first (${best.toFixed(2)} s)`); }
    if (left.length > 1 && now < race.end || left.length === 1 && race.all.size === 1 && now < race.end) return; const alone = race.all.size === 1, slow = race.done.get(times.at(-1)); race = undefined;
    if (!left.length) { if (alone) return say(`${playerName(times[0])} needed ${slow.toFixed(2)} seconds`); say("The last ones were equal. Nobody loses!"); return K.banner(undefined, "A DRAW", "Nobody loses", 4, "White"); }
    say(`LAST: ${names(left)}`); K.banner(undefined, "LAST", names(left.slice(0, 5)), 5, "Bad"); for (const p of left) { call(p, COLORS.Red, 8); K.sound("lose", p); if (warden.opt.loser) hurt(p, Math.min(warden.opt.loser, p.pawn.GetHealth() - 1)); }
}
function call(p, rgb, time) { const l = layerOf(p); setGlow(p, "call", rgb); const id = l.callId = {}; later(time, () => { if (l.callId === id && online(p)) setGlow(p, "call"); }, "call"); }
// questions
const right = (line, q) => { const t = plain(line.toLowerCase().replace(/^\s*(it is|it's|its|the answer is|is)\s+/, "").replace(/^\s*(an?|the)\s+/, "")); return q.list.some(a => plain(a) === t || plain(a) === plain(line)); };
function askQuestion(p) {
    if (!guardOnly(p)) return; if (quizNow) return pop(p, "A question is already open"); if (asked2.length > QUESTIONS.length - 8) asked2 = asked2.slice(-10); const i = pick(QUESTIONS.map((_, j) => j).filter(j => !asked2.includes(j))); asked2.push(i);
    quizNow = { q: QUESTIONS[i], end: now + 30 }; say(`QUESTION: ${quizNow.q.ask} Write the answer in the chat!`); K.banner(undefined, "QUESTION", quizNow.q.ask, 12, "White"); for (const q of everybody().slice(0, 12)) K.sound("beep", q);
}
// teams, count, pick
function clearTeams() { if (!teams) return; for (const [p] of teams) if (online(p)) setGlow(p, "team"); teams = undefined; }
function askTeams(p) { K.ask(p, "TEAMS", ["2 teams", "3 teams", "4 teams", "Take the colors off", "Who is in which team?"], (q, i) => { if (i < 3) return makeTeams(q, i + 2); if (i === 3) { clearTeams(); return pop(q, "The team colors are off"); } if (!teams) return pop(q, "There are no teams now"); tellTeams(); }); }
const tellTeams = () => TEAMS.forEach(([n], i) => { const l = [...teams].filter(([p, t]) => t === i && online(p) && p.alive).map(q => q[0]); if (l.length) say(`${n} (${l.length}): ${names(l)}`); });
function makeTeams(p, n) {
    if (!guardOnly(p)) return; if (M.on && M.sides) return pop(p, "The marathon has teams now"); const list = shuffled(inmates()); if (list.length < 2 && !solo) return pop(p, "Teams need 2 prisoners"); clearTeams(); teams = new Map(list.map((q, i) => [q, i % n]));
    for (const [q, t] of teams) { setGlow(q, "team", TEAMS[t][1]); K.banner(q, `TEAM ${TEAMS[t][0]}`, `${[...teams.values()].filter(v => v === t).length} players`, 5); K.sound("power", q); } tellTeams();
}
function count(p) {
    if (!guardOnly(p)) return; const all = inmates(); if (!all.length) return pop(p, "No prisoners are alive"); const near = q => all.filter(o => flat(o.at, q.at) < 450 && Math.abs(o.at[2] - q.at[2]) < 130), group = all.map(near).sort((a, b) => b.length - a.length)[0], gone = all.filter(q => !group.includes(q));     // the place of a missing one stays a secret
    const text = gone.length ? `${group.length} together. Missing: ${names(gone.slice(0, 6))}${gone.length > 6 ? ` and ${gone.length - 6} more` : ""}` : "All of them are together"; K.banner(guards(), `${all.length} ALIVE`, text, 7, gone.length ? "White" : "Good"); return { all, group, gone };
}
function pickOne(p) { if (!guardOnly(p)) return; const list = inmates(); if (!list.length) return pop(p, "No prisoners are alive"); const q = pick(list); say(`The random prisoner is ${playerName(q)}`); K.banner(undefined, playerName(q).toUpperCase(), "is chosen", 4); K.sound("power", q); call(q, COLORS.White, 10); }
function timer(p, n) { if (!guardOnly(p)) return; n = Math.max(1, Math.min(120, Math.floor(n))); say(`${playerName(p)} starts a countdown: ${n} seconds`); K.countdown(warden, n, () => { }, everybody()); }
function stopTools(p) { if (!guardOnly(p)) return; for (const m of [...marks]) unmark(m); for (const w of waiting.values()) w.mark?.remove(); waiting.clear(); K.stopCountdown(warden); if (race || quizNow) say(`${playerName(p)} stopped it`); race = quizNow = undefined; K.banner(undefined, " ", "", 0); }
function moreTools(p) { K.ask(p, "MORE TOOLS", ["Count the prisoners", "Pick a random prisoner", "Countdown 5", "Countdown 10", "Countdown 30", "Countdown 60", "Turn the wheel: next game", "Stop all, clear marks"], (q, i) => [() => count(q), () => pickOne(q), () => timer(q, 5), () => timer(q, 10), () => timer(q, 30), () => timer(q, 60), () => wheel(), () => stopTools(q)][i]()); }
on("tick", () => { safely("marks", runMarks); safely("race", runRace); if (quizNow && now >= quizNow.end) { const a = quizNow.q.list[0]; quizNow = undefined; say(`Time is over. The answer was: ${a}`); K.banner(undefined, a.toUpperCase(), "was the answer", 4, "White"); } });

// ================================================================ chat
const GUARD_WORDS = {
    tools: p => (p.alive ? K.open(p, warden) : pop(p, "Only for living guards")), first: p => startRace(p, true), last: p => startRace(p, false), quiz: p => askQuestion(p), count: p => count(p), pick: p => pickOne(p), wheel: () => wheel(), clear: p => { for (const m of [...marks]) unmark(m); for (const w of waiting.values()) w.mark?.remove(); waiting.clear(); pop(p, "The marks are gone"); }, stop: p => stopTools(p),
    teams: (p, a) => { if (a === "off") { clearTeams(); return pop(p, "The team colors are off"); } makeTeams(p, Math.max(2, Math.min(4, Math.floor(num(a, 2))))); }, timer: (p, a) => timer(p, num(a, 10)),
};
on("chat", (p, line) => {
    const [word, a] = line.trim().toLowerCase().split(/\s+/); if (word === "!shop") { openShop(p); return true; } if (word === "!gold") { showGold(p); return true; } if (word === "!marathon") { if (M.on || !p.alive || !isGuard(p)) showTable(p); else K.open(p, marathon); return true; }
    if (word.startsWith("!") && Object.hasOwn(GUARD_WORDS, word.slice(1))) { if (guardOnly(p)) GUARD_WORDS[word.slice(1)](p, a); return true; } if (word.startsWith("!")) return;
    if (race?.start && race.word && plain(line) === race.word) raced(p); if (quizNow && p.alive && (p.team === 2 || solo) && right(line, quizNow.q)) { const q = quizNow; quizNow = undefined; K.win(p, warden, 1, `knew it: ${q.q.list[0]}`); }
    const w = wear.get(p.slot); if (w?.p === p && w.title && shopOn() && now >= (w.wrote ?? 0)) { w.wrote = now + 20; say(`(${playerName(p)} is known as ${w.title})`); }
});
// for the tests and for other modules
K.party = { get D() { return D; }, get M() { return M; }, get race() { return race; }, get quiz() { return quizNow; }, get teams() { return teams; }, get marks() { return marks; }, get dots() { return dots; }, wear, layers, goldOf, setGold, count, placeOf, QUESTIONS, DANCES, SONGS, right, taken, disco, armory, shop, marathon, warden, get wheelOn() { return !!spin.on; } };

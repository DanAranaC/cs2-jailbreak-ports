// The paint room (draw and guess with more modes, pen tricks, stamps, film) and the piano (learn, repeat, falling notes, duel).
// The first mode of both is the game as it was. The functions of undertale.js that are changed here keep the old one inside.
const LEFT = canvas[0], RIGHT = canvas[1], mix = list => { const l = [...list]; for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; }, any = list => list[Math.floor(Math.random() * list.length)];
const flat = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

// ---------------------------------------------------------------- words: English|Portuguese
const list = t => t.split(",").map(w => w.trim().split("|"));
const HARD = list(`to sleep|dormir,to swim|nadar,to dance|dançar,to cook|cozinhar,to fly|voar,to cry|chorar,to laugh|rir,to run|correr,to jump|pular,to fish|pescar,to sing|cantar,to sneeze|espirrar,to dream|sonhar,to steal|roubar,to climb|escalar,to paint|pintar,to read|ler,to drive|dirigir,to fall|cair,to fight|lutar,to hide|esconder,to kiss|beijar,to shout|gritar,to think|pensar,
wedding|casamento,birthday|aniversário,holiday|férias,school|escola,hospital|hospital,airport|aeroporto,circus|circo,desert|deserto,jungle|selva,farm|fazenda,museum|museu,library|biblioteca,cinema|cinema,stadium|estádio,cave|caverna,earthquake|terremoto,tornado|tornado,eclipse|eclipse,shadow|sombra,echo|eco,winter|inverno,summer|verão,midnight|meia-noite,
doctor|médico,dentist|dentista,teacher|professor,firefighter|bombeiro,astronaut|astronauta,magician|mágico,thief|ladrão,detective|detetive,soldier|soldado,baby|bebê,twins|gêmeos,vampire|vampiro,mermaid|sereia,zombie|zumbi,mummy|múmia,unicorn|unicórnio,
elevator|elevador,submarine|submarino,parachute|paraquedas,roller coaster|montanha-russa,ferris wheel|roda-gigante,fireworks|fogos,telescope|telescópio,compass|bússola,handcuffs|algemas,lighthouse|farol,maze|labirinto,pyramid|pirâmide,puzzle|quebra-cabeça,scarecrow|espantalho,trap|armadilha,
time|tempo,love|amor,fear|medo,music|música,cold|frio,heat|calor,dirty|sujo,heavy|pesado,strong|forte,fast|rápido,rich|rico,sick|doente,tired|cansado,angry|bravo,lucky|sortudo,invisible|invisível,freedom|liberdade,secret|segredo,war|guerra,peace|paz,gravity|gravidade,electricity|eletricidade`);
const UNDER = list(`skeleton|esqueleto,spaghetti|espaguete,goat|cabra,flower|flor,fish|peixe,dinosaur|dinossauro,robot|robô,ghost|fantasma,frog|sapo,spider|aranha,dog|cachorro,rabbit|coelho,king|rei,queen|rainha,child|criança,scientist|cientista,guard|guarda,monster|monstro,human|humano,heart|coração,soul|alma,star|estrela,bone|osso,spear|lança,scarf|cachecol,crown|coroa,trident|tridente,armor|armadura,knife|faca,stick|graveto,bandage|curativo,ribbon|laço,
pie|torta,hot dog|cachorro-quente,ice cream|sorvete,snail|caracol,donut|rosquinha,tea|chá,candy|doce,sock|meia,trash|lixo,piano|piano,umbrella|guarda-chuva,telescope|telescópio,crystal|cristal,mushroom|cogumelo,puzzle|quebra-cabeça,button|botão,trap|armadilha,bridge|ponte,ruins|ruínas,snow|neve,forest|floresta,cave|caverna,waterfall|cachoeira,lava|lava,laboratory|laboratório,castle|castelo,mountain|montanha,hotel|hotel,elevator|elevador,shop|loja,mirror|espelho,phone|telefone,mercy|piedade,fight|lutar,Sans|Sans,Papyrus|Papyrus,Toriel|Toriel,Undyne|Undyne,Alphys|Alphys,Asgore|Asgore,Flowey|Flowey,Mettaton|Mettaton,Temmie|Temmie,Napstablook|Napstablook`);
const piecesOf = (...ranges) => ranges.flatMap(([a, b = a]) => WORDS.slice(WORDS.findIndex(w => w[0] === a), WORDS.findIndex(w => w[0] === b) + 1));
const THEMES = { easy: WORDS, hard: HARD, under: UNDER, animals: piecesOf(["cat", "dog"], ["fish", "bird"], ["snake", "crocodile"]), food: piecesOf(["apple", "coffee"], ["mushroom"]) };
THEMES.all = [...WORDS, ...HARD, ...UNDER.filter(w => ![...WORDS, ...HARD].some(q => q[0] === w[0]))];
function words(n) { const all = THEMES[P.opt.words]; let free = all.filter(w => !quiz.used.has(w[0])); if (free.length < n) { quiz.used.clear(); free = all; } const got = mix(free).slice(0, n); for (const w of got) quiz.used.add(w[0]); return got; }

// ---------------------------------------------------------------- shapes for stamps and for "copy the picture": [color, points], from -1 to 1, y up
const arc = (x, y, rx, ry, from = 0, to = 360, n = 16) => Array.from({ length: n + 1 }, (_, i) => { const a = (from + (to - from) * i / n) * RAD; return [x + rx * Math.cos(a), y + ry * Math.sin(a)]; }), dotAt = (x, y, r = .06) => arc(x, y, r, r, 0, 360, 4);
const C = K.color, SHAPES = {
    Heart: [[C.red, Array.from({ length: 25 }, (_, i) => { const t = i / 24 * 2 * Math.PI; return [Math.sin(t) ** 3 * .95, (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t) + 2) / 16]; })]],
    Star: [[C.orange, Array.from({ length: 11 }, (_, i) => { const a = (90 + i * 36) * RAD, r = i % 2 ? .4 : 1; return [r * Math.cos(a), r * Math.sin(a)]; })]],
    Smile: [[C.orange, arc(0, 0, .95, .95, 0, 360, 22)], [C.black, dotAt(-.35, .3)], [C.black, dotAt(.35, .3)], [C.red, arc(0, -.05, .55, .55, 200, 340, 8)]],
    Tree: [[C.forest, [[-.35, .35], [0, 1], [.35, .35], [.2, .35], [.55, -.15], [.35, -.15], [.75, -.65], [-.75, -.65], [-.35, -.15], [-.55, -.15], [-.2, .35], [-.35, .35]]], [C.brown, [[-.15, -.65], [-.15, -1], [.15, -1], [.15, -.65]]]],
    House: [[C.brown, [[-.75, .15], [-.75, -.95], [.75, -.95], [.75, .15]]], [C.red, [[-.95, .1], [0, .95], [.95, .1], [-.95, .1]]], [C.blue, [[-.5, -.6], [-.5, -.2], [-.1, -.2], [-.1, -.6], [-.5, -.6]]], [C.black, [[.15, -.95], [.15, -.25], [.5, -.25], [.5, -.95]]]],
    Flower: [[C.orange, arc(0, .4, .17, .17, 0, 360, 8)], ...[0, 1, 2, 3, 4].map(i => { const a = 90 + i * 72; return [C.magenta, arc(.38 * Math.cos(a * RAD), .4 + .38 * Math.sin(a * RAD), .22, .22, a - 125, a + 125, 7)]; }), [C.forest, [[0, -.2], [0, -1]]], [C.forest, [[0, -.8], [.45, -.45], [.35, -.75], [0, -.8]]]],
    Cat: [[C.dark, [...arc(0, -.1, .85, .75, 125, 415, 18)]], [C.dark, [[-.49, .51], [-.7, .95], [-.15, .64]]], [C.dark, [[.49, .51], [.7, .95], [.15, .64]]], [C.dark, [[-.49, .51], [-.15, .64], [.15, .64], [.49, .51]]], [C.forest, dotAt(-.32, .1, .08)], [C.forest, dotAt(.32, .1, .08)], [C.pink, [[-.08, -.15], [.08, -.15], [0, -.25], [-.08, -.15]]], [C.dark, arc(-.13, -.28, .13, .13, 180, 360, 4)], [C.dark, arc(.13, -.28, .13, .13, 180, 360, 4)], ...[-1, 1].flatMap(s => [[C.dark, [[s * .35, -.2], [s * 1, -.1]]], [C.dark, [[s * .35, -.3], [s * 1, -.4]]]])],
    Ghost: [[C.purple, [...arc(0, .25, .7, .7, 0, 180, 12), [-.7, -.9], [-.47, -.65], [-.23, -.9], [0, -.65], [.23, -.9], [.47, -.65], [.7, -.9], [.7, .25]]], [C.black, dotAt(-.25, .35, .1)], [C.black, dotAt(.25, .35, .1)], [C.black, arc(0, 0, .13, .16, 0, 360, 6)]],
    Boat: [[C.brown, [[-.9, -.35], [.9, -.35], [.55, -.8], [-.55, -.8], [-.9, -.35]]], [C.black, [[0, -.35], [0, .95]]], [C.red, [[.08, .85], [.75, -.2], [.08, -.2], [.08, .85]]], [C.blue, [[-1, -.9], [-.75, -1], [-.5, -.9], [-.25, -1], [0, -.9], [.25, -1], [.5, -.9], [.75, -1], [1, -.9]]]],
    Fish: [[C.orange, arc(-.2, 0, .7, .45, 25, 335, 16)], [C.orange, [[.43, .19], [.95, .5], [.95, -.5], [.43, -.19]]], [C.black, dotAt(-.6, .12)], [C.red, arc(-.45, 0, .2, .32, -60, 60, 4)]],
    Car: [[C.red, [[-1, -.35], [-1, .05], [-.6, .1], [-.35, .5], [.35, .5], [.6, .1], [1, .05], [1, -.35], [-1, -.35]]], [C.black, arc(-.52, -.42, .24, .24, 0, 360, 10)], [C.black, arc(.52, -.42, .24, .24, 0, 360, 10)], [C.blue, [[0, .5], [0, .1]]], [C.blue, [[-.6, .1], [.6, .1]]]],
    Snowman: [[C.sky, arc(0, -.55, .45, .45, 0, 360, 14)], [C.sky, arc(0, .15, .3, .3, 0, 360, 12)], [C.black, [[-.35, .43], [.35, .43]]], [C.black, [[-.2, .43], [-.2, .85], [.2, .85], [.2, .43]]], [C.orange, [[0, .18], [.35, .12], [0, .1]]], [C.brown, [[-.4, -.35], [-.9, 0]]], [C.brown, [[.4, -.35], [.9, 0]]]],
    Sun: [[C.orange, arc(0, 0, .5, .5, 0, 360, 16)], ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => { const a = i * 45 * RAD; return [C.orange, [[.65 * Math.cos(a), .65 * Math.sin(a)], [Math.cos(a), Math.sin(a)]]]; })],
    Mushroom: [[C.red, [...arc(0, .1, .9, .8, 0, 180, 14), [.9, .1]]], [C.brown, [[-.3, .1], [-.35, -.8], [.35, -.8], [.3, .1]]], [C.red, arc(-.4, .4, .15, .15, 0, 360, 7)], [C.red, arc(.25, .5, .2, .2, 0, 360, 8)]],
}, STAMPS = ["Heart", "Star", "Smile", "Tree", "House", "Flower", "Cat"];
const inkLine = (a, b, color, r) => ({ a, b, via: [], parts: [], color, rubber: false, r });
function shapeLines(name, x, z, size, r, color) {        // who looks at the paper has low x on the right side
    const at = ([u, v]) => [x - u * size, z + v * size]; return SHAPES[name].flatMap(([own, pts]) => pts.slice(1).map((q, i) => inkLine(at(pts[i]), at(q), color ?? own, r)));
}

// ---------------------------------------------------------------- pen tricks: mirror, rainbow, stamps. A trick adds lines to the same stroke, so undo takes all of it
const RAINBOW = [0, 11, 5, 1, 3, 2, 14, 4], FLIPS = [[1, 0], [0, 1], [1, 1]];
const both = () => quiz.on && (quiz.kind === "contest" || quiz.kind === "copy"), inGame = c => quiz.on && (c === LEFT || both()), tricks = c => !inGame(c) || quiz.kind === "contest", plainPen = c => Object.assign(c, { mirror: 0, rainbow: false, stamp: undefined, hue: 0, way: 0 });
const full = p => pop(p, "The paper is full: undo or clear");
const oldLine = drawLine, oldPen = penTo, oldUndo = undo, oldWipe = wipe, oldFill = fill, oldClaim = claim, oldRelease = release, oldStop = stopQuiz, oldWrite = write;
drawLine = (c, l) => {
    oldLine(c, l); l.last = now; if (!c.mirror || !tricks(c)) return;
    for (let i = 0; i < c.mirror; i++) {
        let t = (l.twins ??= [])[i]; if (!t) { if (c.pieces + 2 > MOST_PIECES) return; t = l.twins[i] = { ...inkLine(l.a, l.b, l.color, l.r), rubber: l.rubber, order: c.order++ }; c.strokes.at(-1).push(t); }
        const turn = ([x, z]) => [FLIPS[i][0] ? c.x[0] + c.x[1] - x : x, FLIPS[i][1] ? SHEET[0] + SHEET[1] - z : z]; t.a = turn(l.a); t.b = turn(l.b); oldLine(c, t);
    }
};
penTo = (c, at) => {
    const p = c.artist, kind = inGame(c) ? quiz.kind : ""; if (c.pen?.stamp) return; if (c.job || now < (c.quiet ?? 0) || both() && quiz.state !== "draw") { c.pen = undefined; return; }
    if (kind === "oneline" || kind === "onecolor") c.rubber = false; if (kind === "onecolor") c.color = quiz.ink;
    if (kind === "oneline" && !c.pen && c.strokes.length) { const l = c.strokes.at(-1).at(-1); if (flat(l.b, at) > 14) return pop(p, "Only one line! Go on where it ended"); c.pen = l; }       // a shaking hand may go on where the line ended
    if (c.stamp && !kind && !c.pen) return stamp(c, at);
    if (!c.rainbow || c.rubber || !tricks(c)) return oldPen(c, at);
    const l = c.pen, way = l ? flat(l.b, at) : 0, keep = c.color; if (l && way < .4) return; c.way = l ? c.way + way : 0;
    if (c.way > 14) { c.way = 0; c.hue = (c.hue + 1) % RAINBOW.length; l.via = Array(61).fill(l.b); }      // a line that counts as full: the next one starts with the next color
    c.color = RAINBOW[c.hue]; oldPen(c, at); c.color = keep;
};
function stamp(c, [x, z]) {
    const size = [16, 26, 40, 60][c.size], r = [1, 1.5, 2.5, 4][c.size], m = size + r, X = Math.max(c.x[0] + m, Math.min(c.x[1] - m, x)), Z = Math.max(SHEET[0] + m, Math.min(SHEET[1] - m, z)), lines = shapeLines(c.stamp, X, Z, size, r, c.color);
    c.pen = { stamp: true }; if (c.pieces + lines.length * 2 * (1 + c.mirror) > MOST_PIECES) return full(c.artist); c.strokes.push([]);      // the pen is busy until E is up again: one click, one stamp
    for (const l of lines) { l.order = c.order++; if (c.rainbow) l.color = RAINBOW[c.hue = (c.hue + 1) % RAINBOW.length]; c.strokes.at(-1).push(l); drawLine(c, l); } K.sound("tick", c.artist);
}
claim = (c, p) => {
    if (both() && !(p && quiz.state === "draw" && quiz.seats?.[canvas.indexOf(c)] === p)) { if (p) pop(p, "A game runs on both canvases"); return; }
    const was = c.artist; oldClaim(c, p); if (c.artist !== was && !both()) plainPen(c);
};
release = c => { oldRelease(c); if (!both()) plainPen(c); };
fill = c => { if (inGame(c) && quiz.kind === "onecolor") return c.artist && pop(c.artist, "Not with one color"); oldFill(c); };

// ---------------------------------------------------------------- film and copy: lines that are drawn again, some per tick
const snapshot = c => ({ paper: c.paper, strokes: c.strokes.map(s => s.map(l => ({ a: l.a, b: l.b, color: l.color, rubber: l.rubber, r: l.r }))).filter(s => s.length) });
function setPaper(c, color) { c.paper = color; c.sheet?.FireInput({ input: "Skin", value: color }); }
function step(c, n) { const j = c.job; j.due += n; while (j.due >= 1 && j.i < j.list.length) { j.due--; const [l, first] = j.list[j.i++]; if (first) c.strokes.push([]); const q = { ...l, via: [], parts: [], order: c.order++, last: now }; c.strokes.at(-1).push(q); oldLine(c, q); } if (j.i >= j.list.length) c.job = undefined; }
function film(c, art) { wipe(c); setPaper(c, art.paper); paper(c); const todo = art.strokes.flatMap(s => s.map((l, i) => [l, !i])); if (todo.length) c.job = { list: todo, i: 0, due: 0, rate: todo.length / (Math.min(8, Math.max(3, todo.length * .12)) * 64) }; }      // 3 to 8 seconds
function copyTo(from, to) {      // the whole copy is one stroke. An empty paper also takes the color of the paper
    const art = snapshot(from), dx = to.x[0] - from.x[0], s = []; s.before = to.paper; if (!to.strokes.length) setPaper(to, art.paper); s.after = to.paper; paper(to); to.pen = undefined; to.strokes.push(s);
    c40(to, art.strokes.flat().map(l => [{ ...l, a: [l.a[0] + dx, l.a[1]], b: [l.b[0] + dx, l.b[1]] }, false]));
}
const c40 = (c, todo) => { if (todo.length) c.job = { list: todo, i: 0, due: 0, rate: 40 }; };
undo = c => { if (c.job) step(c, Infinity); const s = c.strokes.at(-1); oldUndo(c); if (s?.before !== undefined && s.after === c.paper) { setPaper(c, s.before); for (const q of c.strokes) for (const l of q) if (l.rubber) for (const e of l.parts) e.e.FireInput({ input: "Skin", value: c.paper }); } };
wipe = c => { c.job = undefined; oldWipe(c); };

const mySheet = (p, contest) => { const c = canvas.find(q => q.artist === p); if (!c) return void pop(p, "Press E on a canvas first"); if (inGame(c) && !(contest && quiz.kind === "contest")) return void pop(p, "Not while the game runs"); return c; };
function penMenu(p) { if (mySheet(p, true)) K.ask(p, "PEN TRICKS", ["Normal pen", "Mirror: left = right", "Kaleidoscope: 4 times", "Rainbow", "Rainbow and mirror", "Rainbow kaleidoscope"], (q, i) => { const c = mySheet(q, true); if (c) Object.assign(c, { mirror: [0, 1, 3, 0, 1, 3][i], rainbow: i > 2, stamp: undefined, rubber: false }), onWall(c); }); }
function stampMenu(p) { if (mySheet(p)) K.ask(p, "STAMPS: one click draws it", [...STAMPS, "Back to the pen"], (q, i) => { const c = mySheet(q); if (!c) return; c.stamp = STAMPS[i]; c.rubber = false; onWall(c); pop(q, c.stamp ? "Press E on the paper. Brush = size" : "Normal pen"); }); }
function toolMenu(p) {
    if (mySheet(p)) K.ask(p, "MY PICTURE", ["Show it again as a film", "Copy it to the other canvas"], (q, i) => {
        const c = mySheet(q), o = c === LEFT ? RIGHT : LEFT; if (!c) return; if (c.job) return pop(q, "Wait a moment"); if (!c.strokes.length) return pop(q, "The paper is empty"); if (!i) return film(c, snapshot(c));
        if (o.artist || inGame(o) || o.job) return pop(q, "The other canvas is in use"); if (c.pieces + o.pieces > MOST_PIECES) return pop(q, "No room on the other paper"); copyTo(c, o);
    });
}

// ---------------------------------------------------------------- draw and guess: the original with more modes
const TEAM = ["RED", "BLUE"], TEAM_GLOW = [[255, 60, 60], [60, 120, 255]], INKS = [0, 2, 4, 9, 10, 11, 14, 15], MOST_PAINTERS = 8;
const P = K.game({
    id: "paint", title: "DRAW AND GUESS", goal: "Draw a word, the others guess it in the chat.", area: PAINT_ROOM,
    help: [["How to play", "Press E on a canvas. Then hold E and draw.", "R: colors, brush, eraser, undo, start the game.", "One player draws a word. Write your guess in the chat.", "Words count in English and in Portuguese.", "Hold F: modes, pen tricks and stamps."],
        ["The guessing game", "Every player draws, one after the other.", "The painter picks 1 of 3 words. No letters, no numbers!", "Guess fast: 5 to 10 points. The painter gets 5.", "Accents do not matter: arvore = árvore.", "Free letters come after half of the time.", "First to the goal wins. The goal is an option."],
        ["Special modes", "Teams: also your own team gets points for a good picture.", "One line: when the line ends, go on at the same place.", "Vanishing ink: every line is gone after 6 seconds.", "Copy the picture: draw what you see on the left canvas.", "Contest: two draw the same word, the room gives stars.", "Ready early? Write done in the chat."],
        ["Pen tricks (hold F)", "First press E on a canvas, then hold F.", "Pen tricks: mirror, kaleidoscope, rainbow.", "Stamps: heart, cat, house. The brush sets the size.", "My picture: see it again as a film, or copy it.", "Undo takes back a whole trick, stamp or copy."]],
    modes: [{ id: "normal", name: "Original", about: "One draws, all guess. 80 seconds." }, { id: "fast", name: "Fast", about: "Only 30 seconds for every picture." }, { id: "teams", name: "Teams", about: "Red against blue. Points count for the team." }, { id: "oneline", name: "One line", about: "The pen goes down only once." },
        { id: "onecolor", name: "One color", about: "The game picks the color. No eraser." }, { id: "vanish", name: "Vanishing ink", about: "Lines are gone after 6 seconds." }, { id: "copy", name: "Copy the picture", about: "Draw the same picture. The game measures it." }, { id: "contest", name: "Drawing contest", about: "Same word for all. The room gives 1 to 5 stars." }],
    options: [{ id: "goal", name: "Goal", values: [[20, "20 points"], [50, "50 points"], [100, "100 points"]], start: 1 }, { id: "time", name: "Time", values: [[0, "normal"], [30, "30 s"], [50, "50 s"], [80, "80 s"], [120, "120 s"]] }, { id: "helps", name: "Free letters", values: [[2, "2"], [4, "4"], [0, "none"]] },
        { id: "words", name: "Words", values: [["easy", "easy"], ["hard", "hard"], ["under", "Undertale"], ["animals", "animals"], ["food", "food"], ["all", "all lists"]] }, { id: "teams", name: "Teams", values: [["half", "two halves"], ["jail", "guards vs prisoners"]] }, { id: "memory", name: "Copy", values: [[0, "picture stays"], [1, "from memory"]] }],
    actions: [{ id: "start", name: "Start / stop the game", run: p => (quiz.on ? stopQuiz(`${playerName(p)} stopped the game`) : startQuiz(p)) }, { id: "pen", name: "Pen tricks", any: true, run: penMenu }, { id: "stamp", name: "Stamps", any: true, run: stampMenu }, { id: "tools", name: "My picture", any: true, run: toolMenu }],
    tour: [{ at: [884, 4430, 390], look: [884, 4090, 376], text: "The paint room has two canvases", time: 4 }, { at: [1064, 4270, 376], look: [1064, 4090, 376], text: "Press E on a canvas, then hold E and draw", time: 4 }, { at: [1224, 4180, 310], look: [1224, 4089, 302], text: "Colors, brush and eraser. The R key opens a bigger menu", time: 4 },
        { at: [1064, 4300, 440], look: [1064, 4090, 470], text: "Draw and guess is played on the left canvas. Guess in the chat!", time: 5 }, { at: [704, 4270, 376], look: [704, 4090, 376], text: "The right canvas is free, also while the game runs", time: 4 }],
    recordLines: () => [K.topLine(P, "points", "Most points in a game", String), K.topLine(P, "guess", "Fastest guess"), K.topLine(P, "copy", "Best copy", v => v + "%")],
    onMode: () => { if (quiz.on) stopQuiz("the mode was changed"); }, onReset: () => { for (const c of canvas) { c.job = undefined; c.quiet = 0; plainPen(c); } quiz.kind = quiz.sides = quiz.seats = undefined; },
});
const turnTime = () => P.opt.time || ({ fast: 30, copy: 45, contest: 60 }[quiz.kind] ?? TURN), addPoints = (q, n) => quiz.points.set(q.slot, (quiz.points.get(q.slot) ?? 0) + n);
const enough = list => list.length > 1 || solo && list.length === 1;
startQuiz = p => {
    if (quiz.on) return pop(p, "The game is already running"); const list = players(); if (!enough(list)) return pop(p, "The game needs 2 players in this room"); const kind = P.mode;
    Object.assign(quiz, { on: true, kind, points: new Map(kind === "copy" || kind === "contest" ? [] : list.map(q => [q.slot, 0])), last: p.slot - 1, artist: undefined, word: undefined, open: new Set(), sides: undefined, seats: undefined, ready: new Set(), result: "" });
    const start = `${playerName(p)} started DRAW AND GUESS in the paint room.`;
    if (kind === "contest" || kind === "copy") { say(`${start} ${P.modes.find(m => m.id === kind).name}: ${kind === "copy" ? "the best copy wins!" : "the most stars win!"}`); quiz.order = mix(list).slice(0, MOST_PAINTERS); if (kind === "copy") { if (list.length < 5) quiz.order.push(...quiz.order); quiz.shapes = mix(Object.keys(SHAPES)); return copyTurn(); } quiz.word = words(1)[0]; quiz.results = []; return contestPair(); }
    if (kind === "teams") makeTeams(list); say(`${start} First ${kind === "teams" ? "team " : ""}to ${P.opt.goal} points wins!`); nextTurn();
};
stopQuiz = why => {
    const two = both(), sides = quiz.sides; if (quiz.state === "vote") for (const q of people.values()) if (q.kit?.ask?.title.startsWith("STARS")) K.close(q);
    if (two) for (const c of canvas) release(c); oldStop(why); if (sides) for (const s of sides.keys()) if (people.has(s)) K.glow(people.get(s)); Object.assign(quiz, { kind: undefined, sides: undefined, seats: undefined }); for (const c of canvas) if (!c.artist) plainPen(c);
};
function take(c, p) { if (p.menu) openMenu(p); K.close(p); K.endTour(p); for (const o of canvas) if (o.artist === p) release(o); if (c.artist) release(c); fresh(c); plainPen(c); c.artist = p; paper(c); }
nextTurn = () => {
    const list = players(); if (!enough(list)) return stopQuiz("not enough players in the room"); let from = list, last = quiz.last;
    if (quiz.sides) {            // the teams paint in turns
        for (const q of list) if (!quiz.sides.has(q.slot)) join(q); quiz.side = 1 - quiz.side; from = list.filter(q => quiz.sides.get(q.slot) === quiz.side); last = quiz.lasts[quiz.side];
        if (list.length > 1 && list.every(q => quiz.sides.get(q.slot) === quiz.sides.get(list[0].slot))) return stopQuiz("one team is empty"); if (!from.length) from = list;
    }
    const p = from.find(q => q.slot > last) ?? from[0], c = LEFT; if (c.artist?.menu) openMenu(c.artist); if (RIGHT.artist === p) release(RIGHT); quiz.choice = words(3); if (quiz.lasts) quiz.lasts[quiz.side] = p.slot; K.close(p); K.endTour(p);
    Object.assign(quiz, { last: p.slot, artist: p, state: "choose", end: now + 15, word: undefined, open: new Set() }); fresh(c); plainPen(c); c.artist = p; paper(c); quiz.choice.forEach((w, j) => write(p, "wordtext" + j, "word" + j, [...new Set(w)].join(" / "))); openMenu(p, "words"); sign(`${playerName(p)} picks a word`);
};
pickWord = j => {
    if (quiz.state !== "choose" || !quiz.choice[j]) return; openMenu(quiz.artist); const time = turnTime(); Object.assign(quiz, { word: quiz.choice[j], state: "draw", start: now, time, end: now + time, helps: 0 }); sign(clue()); pop(quiz.artist, `Draw: ${answers().join(" / ")}`);
    if (quiz.kind === "onecolor") { quiz.ink = LEFT.color = any(INKS); onWall(LEFT); }
};
runQuiz = () => {
    if (!quiz.on) return; if (quiz.kind === "contest") return runContest(); if (quiz.kind === "copy") return runCopy(); if (quiz.sides) teamGlow(); const p = quiz.artist;
    if (quiz.state !== "show" && (!people.has(p.slot) || !p.alive || !within(p, PAINT_ROOM))) { if (quiz.state === "draw") return endTurn("The painter left."); return nextTurn(); }
    if (quiz.state === "choose" && now >= quiz.end) return pickWord(Math.floor(Math.random() * 3)); if (quiz.state === "show") { if (now >= quiz.end && !winner()) nextTurn(); return; }
    if (quiz.state !== "draw") return; if (now >= quiz.end) return endTurn("Nobody guessed it."); if (quiz.kind === "vanish") vanish(LEFT); const most = P.opt.helps;
    if (quiz.helps < most && now > quiz.start + quiz.time * (most === 2 ? .5 + .25 * quiz.helps : .3 + .15 * quiz.helps)) {
        quiz.helps++; answers().forEach((w, j) => { const free = [...w].map((ch, i) => i).filter(i => /[^ -]/.test(w[i]) && !quiz.open.has(`${j} ${i}`)); if (free.length > 2) quiz.open.add(`${j} ${any(free)}`); }); sign(clue());
    }
};
function winner() {
    if (quiz.sides) { const s = quiz.total.findIndex(n => n >= P.opt.goal); if (s < 0) return false; const team = players().filter(q => quiz.sides.get(q.slot) === s), n = quiz.total[s]; stopQuiz(`team ${TEAM[s]} wins with ${n} points!`); cheer(team, `Team ${TEAM[s]}: ${n} points`); return true; }
    const top = [...quiz.points].find(([, n]) => n >= P.opt.goal); if (!top) return false; const p = people.get(top[0]), alone = players().length < 2; stopQuiz(); if (!p) say(`Somebody wins with ${top[1]} points!`); else { K.win(p, P, 3, `wins with ${top[1]} points in Draw and guess`); if (!alone) K.record(P, "points", p, top[1], false); } return true;
}
function cheer(team, text) { for (const q of team) { K.banner(q, "YOU WIN", text, 3, "Good"); emit("win", q, P, 2); } if (team[0]) { K.confetti(add(team[0].at, [0, 0, 80])); K.sound("win", team[0]); } }
guess = (p, line) => {
    if (!quiz.on || both() || quiz.state !== "draw" || !p.alive || !within(p, PAINT_ROOM)) return; const t = plain(line), list = answers().map(plain), a = quiz.artist;
    if (p === a && !(solo && players().length === 1)) { if (list.some(w => t.includes(w))) endTurn(`${playerName(p)} wrote the answer, no points.`); return; }
    if (list.includes(t)) {
        const n = 5 + Math.ceil(5 * (quiz.end - now) / quiz.time), side = quiz.sides?.get(p.slot), mate = !quiz.sides || side === quiz.sides.get(a.slot); addPoints(p, n); if (p !== a && mate) addPoints(a, 5); if (side !== undefined) quiz.total[side] += n + (p !== a && mate ? 5 : 0);
        if (p !== a) K.record(P, "guess", p, now - quiz.start); return endTurn(`${playerName(p)} guessed it, +${n}${side === undefined ? "" : ` for ${TEAM[side]}`}!`);
    }
    if (list.some(w => almost(t, w))) pop(p, "Almost!");
};
function makeTeams(list) {
    let by = P.opt.teams; if (by === "jail" && new Set(list.map(q => q.team)).size < 2) { by = "half"; say("Draw and guess: only one side is here, so two halves play"); }
    Object.assign(quiz, { by, sides: new Map(), total: [0, 0], side: 1, lasts: [-1, -1], lit: new Set() }); for (const q of list) join(q); for (const s of [0, 1]) say(`Team ${TEAM[s]}: ${list.filter(q => quiz.sides.get(q.slot) === s).map(playerName).join(", ") || "nobody"}`);
}
function join(q) { const n = s => [...quiz.sides].filter(([slot, t]) => t === s && people.has(slot)).length, s = quiz.by === "jail" ? (q.team === 3 ? 0 : 1) : n(0) <= n(1) ? 0 : 1; quiz.sides.set(q.slot, s); if (!quiz.points.has(q.slot)) quiz.points.set(q.slot, 0); pop(q, `You are in team ${TEAM[s]}`); }
function teamGlow() { for (const [slot, s] of quiz.sides) { const q = people.get(slot), on = !gone(q); if (!q || on === quiz.lit.has(slot)) continue; if (on) quiz.lit.add(slot); else quiz.lit.delete(slot); K.glow(q, on ? TEAM_GLOW[s] : undefined); } }      // only in the room: a glow is seen through walls
function vanish(c) { for (const s of c.strokes) for (const l of [...s]) if (l !== c.pen && now - l.last > 6) { removeStroke(c, [l]); s.splice(s.indexOf(l), 1); } c.strokes = c.strokes.filter(s => s.length); }

// ---------------------------------------------------------------- contest: two painters at a time, the same word for all, then stars
const gone = p => !p || !people.has(p.slot) || !p.alive || !within(p, PAINT_ROOM), wordNow = () => answers().join(" / ");
const announce = (text, seconds = 5) => { Object.assign(quiz, { state: "show", result: text, end: now + seconds }); say(text); }
function contestPair() {
    const seats = []; while (seats.length < 2 && quiz.order.length) { const q = quiz.order.shift(); if (!gone(q)) seats.push(q); } if (!seats.length) return contestEnd(); for (const c of canvas) { if (c.artist) release(c); fresh(c); }
    const time = turnTime(); Object.assign(quiz, { seats, artist: seats[0], state: "draw", start: now, time, end: now + time, ready: new Set() }); seats.forEach((q, i) => { take(canvas[i], q); pop(q, `Draw on the ${i ? "RIGHT" : "LEFT"} canvas: ${wordNow()}`); }); sign(wordNow());
}
function runContest() {
    const list = players(); if (!enough(list)) return stopQuiz("not enough players in the room");
    if (quiz.state === "draw") { quiz.seats.forEach((q, i) => { if (q && gone(q)) { quiz.seats[i] = undefined; if (canvas[i].artist === q) release(canvas[i]); } }); const left = quiz.seats.filter(Boolean); if (!left.length) return contestPair(); if (now >= quiz.end || left.every(q => quiz.ready.has(q.slot))) startVote(list); }
    else if (quiz.state === "vote") { for (const s of [...quiz.wait]) if (gone(people.get(s)) || !people.get(s).kit?.ask) quiz.wait.delete(s);     // closed the question: no vote
        if (now >= quiz.end || !quiz.wait.size) endVote(); } else if (now >= quiz.end) contestPair();
}
function startVote(list) { for (const c of canvas) release(c); Object.assign(quiz, { state: "vote", end: now + 20, votes: [[], []], wait: new Set(list.map(q => q.slot)), lone: list.length === 1 }); for (const q of list) { if (q.menu) openMenu(q); stars(q, 0, quiz.votes); } }
function stars(q, i, votes) {
    while (i < 2 && (!quiz.seats[i] || quiz.seats[i] === q && !quiz.lone)) i++; if (i > 1) return quiz.wait.delete(q.slot);       // nobody votes for the own picture
    K.ask(q, `STARS for the ${i ? "RIGHT" : "LEFT"} picture`, ["1 star", "2 stars", "3 stars", "4 stars", "5 stars"], (r, j) => { if (!quiz.on || quiz.votes !== votes || quiz.state !== "vote") return; votes[i].push(j + 1); stars(r, i + 1, votes); });
}
function endVote() {
    for (const q of people.values()) if (q.kit?.ask?.title.startsWith("STARS")) K.close(q); const text = [];
    quiz.seats.forEach((q, i) => { if (!q) return; const v = quiz.votes[i], n = v.length ? Math.round(v.reduce((a, b) => a + b, 0) / v.length * 10) / 10 : 0; quiz.results.push({ q, n, art: snapshot(canvas[i]) }); quiz.points.set(q.slot, n); text.push(`${playerName(q)}: ${n} stars`); }); announce(text.join(", "));
}
function contestEnd() {
    const best = Math.max(0, ...quiz.results.map(r => r.n)), top = quiz.results.filter(r => r.n === best && people.has(r.q.slot)); if (!best || !top.length) return stopQuiz("no stars, no winner"); const art = top[0].art; stopQuiz();
    for (const r of top) K.win(r.q, P, 3, `wins the drawing contest with ${best} stars`); film(LEFT, art); pop(top[0].q, "Your picture, again as a film");
}

// ---------------------------------------------------------------- copy the picture: the left canvas shows it, the painter draws on the right one
function showPicture() { wipe(LEFT); paper(LEFT); for (const l of shapeLines(quiz.shape, (LEFT.x[0] + LEFT.x[1]) / 2, (SHEET[0] + SHEET[1]) / 2, 95, 3)) { l.order = LEFT.order++; LEFT.strokes.push([l]); oldLine(LEFT, l); } }
function copyTurn() {
    let q; while (quiz.order.length && gone(q)) q = quiz.order.shift(); if (gone(q)) return copyEnd(); quiz.shape = quiz.shapes[0]; quiz.shapes.push(quiz.shapes.shift()); if (LEFT.artist) release(LEFT); fresh(LEFT); showPicture(); take(RIGHT, q);
    Object.assign(quiz, { artist: q, seats: [undefined, q], state: "look", end: now + 6, ready: new Set() }); sign(`${playerName(q)} copies this picture`); pop(q, "Look well! Your canvas is the RIGHT one");
}
function runCopy() {
    if (!enough(players())) return stopQuiz("not enough players in the room"); const q = quiz.artist; if (quiz.state !== "show" && gone(q)) { if (RIGHT.artist === q) release(RIGHT); return announce("The painter left.", 3); }
    if (quiz.state === "look" && now >= quiz.end) { const time = turnTime(); Object.assign(quiz, { state: "draw", start: now, time, end: now + time }); if (P.opt.memory) wipe(LEFT); K.sound("go", q); }
    else if (quiz.state === "draw" && (now >= quiz.end || quiz.ready.has(q.slot))) { release(RIGHT); if (P.opt.memory) showPicture(); const n = alike(LEFT, RIGHT); quiz.shapeScore = n; addPoints(q, Math.round(n / 10)); K.record(P, "copy", q, n, false); announce(`${playerName(q)}: ${n}% the same, +${Math.round(n / 10)}`, 6); }
    else if (quiz.state === "show" && now >= quiz.end) copyTurn();
}
function copyEnd() { const top = [...quiz.points].filter(([s, n]) => n > 0 && people.has(s)).sort((a, b) => b[1] - a[1]); if (!top.length) return stopQuiz("no points, no winner"); stopQuiz(); for (const [s, n] of top.filter(t => t[1] === top[0][1])) K.win(people.get(s), P, 3, `copies best with ${n} points`); }
function dotsOf(c) {             // points along all lines that can be seen, made as big as the other picture: only the shape counts, not size, place or color
    const pts = [], lines = c.strokes.flat().sort((a, b) => a.order - b.order); lines.forEach((l, i) => { if (l.rubber || l.color === c.paper) return; const n = Math.max(1, Math.ceil(flat(l.a, l.b) / 4)); for (let k = 0; k <= n; k++) { const q = l.a.map((v, j) => v + (l.b[j] - v) * k / n); if (!lines.slice(i + 1).some(r => r.rubber && offLine(q, r.a, r.b) < r.r)) pts.push(q); } });
    const few = pts.filter((_, i) => i % Math.ceil(pts.length / 400) === 0); if (few.length < 5) return []; const lo = [0, 1].map(j => Math.min(...few.map(q => q[j]))), hi = [0, 1].map(j => Math.max(...few.map(q => q[j]))), size = Math.max(hi[0] - lo[0], hi[1] - lo[1]); return size < 8 ? [] : few.map(q => q.map((v, j) => (v - (lo[j] + hi[j]) / 2) / size));
}
function alike(a, b) { const A = dotsOf(a), B = dotsOf(b); if (!A.length || !B.length) return 0; const part = (X, Y) => X.reduce((s, q) => s + Math.max(0, Math.min(1, (.1 - Math.min(...Y.map(r => flat(q, r)))) / .07)), 0) / X.length, r = part(A, B), p = part(B, A); return r + p ? Math.round(200 * r * p / (r + p)) : 0; }

// ---------------------------------------------------------------- the bar and the list of points on the screen tell what the mode needs
const LOOKS = {
    clue: () => (both() ? (quiz.kind === "copy" ? "COPY THE PICTURE" : wordNow()) : undefined),
    info: p => {
        const i = quiz.seats?.indexOf(p) ?? -1, mine = quiz.artist === p, name = q => (q ? playerName(q) : "nobody"); if (quiz.state === "show") return;
        if (quiz.kind === "contest") return quiz.state === "vote" ? (quiz.wait.has(p.slot) ? "Give stars!" : "Waiting for the others") : i >= 0 ? `Draw it on the ${i ? "RIGHT" : "LEFT"} canvas! Ready? Write done` : `Left: ${name(quiz.seats[0])}   Right: ${name(quiz.seats[1])}`;
        if (quiz.kind === "copy") return mine ? (quiz.state === "look" ? "Look well at the left picture" : "Draw it on the RIGHT canvas! Ready? Write done") : `${name(quiz.artist)} copies the picture`;
        if (quiz.state !== "draw") return; if (mine) return { oneline: "One line only! Do not lift the pen", onecolor: "One color, no eraser!", vanish: "Your lines are gone after 6 seconds!" }[quiz.kind];
        if (quiz.sides) return `${playerName(quiz.artist)} draws for ${TEAM[quiz.sides.get(quiz.artist.slot)]}. You are ${TEAM[quiz.sides.get(p.slot)] ?? "not in a team yet"}. Guess in the chat!`;
    },
};
for (let j = 0; j < 6; j++) LOOKS["line" + j] = () => { if (!quiz.sides) return; if (j < 2) return `${quiz.total[j]}   TEAM ${TEAM[j]}`; const q = [...quiz.points].filter(([s]) => people.has(s)).sort((a, b) => b[1] - a[1])[j - 2]; return q ? `${q[1]}   ${playerName(people.get(q[0]))}` : " "; };
write = (p, id, name, value) => oldWrite(p, id, name, quiz.on && LOOKS[id] ? LOOKS[id](p) ?? value : value);

pressed("draw_color_*", (e, p) => (both() && canvas[e.name.endsWith("_2") ? 1 : 0].artist !== p ? true : undefined)); pressed("draw_reset_1", (e, p) => (both() && canvas[e.d.b[0][0] < 884 ? 1 : 0].artist !== p ? true : undefined));     // nobody changes the paper of a painter
on("chat", (p, line) => { if (both() && quiz.state === "draw" && quiz.seats.includes(p) && plain(line) === "done") { quiz.ready.add(p.slot); pop(p, "OK, ready"); return true; } });
on("tick", () => { for (const c of canvas) { const k = c.artist?.kit; if (k && (k.menu || k.ask)) c.quiet = now + .25; if (c.job) safely("film", () => step(c, c.job.rate)); } });      // quiet: the click in a menu must not draw

// ---------------------------------------------------------------- the piano. Key 1 is the lowest, on the left. Players count only the white keys, 1 to 15
const KEYS = []; for (const e of named("piano_button*")) { const n = Number(e.name.slice(12)), b = e.d.b[0], black = b[5] > 36.5, y = (b[1] + b[4]) / 2; KEYS[n] = { n, y, black, at: black ? [2785, y, 37.4] : [2780, y, 36.4], r: black ? .8 : 1.5, voice: named(e.outs.get("onin").find(o => o.target.startsWith("piano_sound")).target)[0] }; }
KEYS.filter(k => !k.black).forEach((k, i) => { k.white = i + 1; }); const keyName = n => (KEYS[n].black ? "black key" : `KEY ${KEYS[n].white}`), ring = n => tell(KEYS[n].voice, "playsound", ""), HUES = [0, 11, 5, 1, 3, 2, 14, 4, 13], hueOf = n => HUES[n % HUES.length];
// old folk songs and songs whose authors died long ago (Ode to Joy: Beethoven 1824, Jingle Bells: Pierpont 1857, Mary: Mason about 1830). Numbers of all 25 keys, ":2" = two beats
const TUNES = [["twinkle", "Twinkle, twinkle", "8 8 15 15 17 17 15:2 13 13 12 12 10 10 8:2 15 15 13 13 12 12 10:2 15 15 13 13 12 12 10:2 8 8 15 15 17 17 15:2 13 13 12 12 10 10 8:2"], ["mary", "Mary had a lamb", "12 10 8 10 12 12 12:2 10 10 10:2 12 15 15:2 12 10 8 10 12 12 12 12 10 10 12 10 8:2"],
    ["ode", "Ode to Joy", "12 12 13 15 15 13 12 10 8 8 10 12 12:1.5 10:.5 10:2 12 12 13 15 15 13 12 10 8 8 10 12 10:1.5 8:.5 8:2"], ["bridge", "London Bridge", "15:1.5 17:.5 15 13 12 13 15:2 10 12 13:2 12 13 15:2 15:1.5 17:.5 15 13 12 13 15:2 10:2 15:2 12 8:2"],
    ["jacques", "Frere Jacques", "8 10 12 8 8 10 12 8 12 13 15:2 12 13 15:2 15:.5 17:.5 15:.5 13:.5 12 8 15:.5 17:.5 15:.5 13:.5 12 8 8 3 8:2 8 3 8:2"], ["jingle", "Jingle Bells", "12 12 12:2 12 12 12:2 12 15 8:1.5 10:.5 12:4 13 13 13:1.5 13:.5 13 12 12 12:.5 12:.5 12 10 10 12 10:2 15:2"],
].map(([id, name, t]) => { let at = 0; return { id, name, notes: t.split(" ").map(q => { const [n, beats = 1] = q.split(":").map(Number), note = { n, at }; at += beats; return note; }) }; });
const BEAT = { slow: .95, normal: .72, fast: .52 }, FALL = 2.4, TOP = 98, LINE = 39, POOL = [8, 10, 12, 13, 15, 17], tune = () => TUNES.find(t => t.id === M.opt.tune), beat = () => BEAT[M.opt.speed];
let song, floats = [], lit = new Map();
const M = K.game({
    id: "piano", title: "PIANO", goal: "Play songs, copy notes, catch falling notes.", area: [2600, -1180, -5, 2800, -890, 120],
    help: [["How to play", "Look at a key and press E. Every key has its sound.", "White keys: 1 is on the left, 15 is on the right.", "Try: 5 5 9 9 10 10 9   8 8 7 7 6 6 5", "Hold F: choose a mode, then click Start."],
        ["Easy tunes (white keys)", "Twinkle, twinkle:", "5 5 9 9 10 10 9   8 8 7 7 6 6 5", "Mary had a little lamb:", "7 6 5 6 7 7 7   6 6 6   7 9 9", "Ode to Joy:", "7 7 8 9 9 8 7 6 5 5 6 7 7 6 6"],
        ["Modes", "Learn: a green mark shows the next key.", "Repeat after me: listen, then play the same notes.", "Falling notes: press the key when the note is on the line.", "Duel: repeat all notes, then add one of your own.", "Alone in a duel? The piano plays against you."]],
    modes: [{ id: "normal", name: "Original", about: "Just a piano." }, { id: "lights", name: "Lights", about: "Every note makes a light." }, { id: "learn", name: "Learn a tune", about: "A mark shows the next key." }, { id: "repeat", name: "Repeat after me", about: "One more note in every round." }, { id: "fall", name: "Falling notes", about: "Press the key when the note is on the line." }, { id: "duel", name: "Duel", about: "Two players copy each other." }],
    options: [{ id: "tune", name: "Tune", values: TUNES.map(t => [t.id, t.name]) }, { id: "speed", name: "Speed", values: ["slow", "normal", "fast"], start: 1 }, { id: "aim", name: "Falling notes", values: [["near", "the next key counts too"], ["exact", "only the right key"]] }],
    actions: [{ id: "start", name: "Start", any: true, run: p => startSong(p) }, { id: "stop", name: "Stop", any: true, run: p => { if (!song) return pop(p, "Nothing is running"); if (song.p !== p && song.q !== p && !isGuard(p)) return pop(p, `${playerName(song.p)} is playing`); endSong(); } },
        { id: "tune", name: "Choose a tune", any: true, run: p => K.ask(p, "TUNES", TUNES.map(t => t.name), (q, i) => { if (busyFor(q)) return; K.setOption(M, "tune", TUNES[i].id, q); }) }, { id: "demo", name: "Play it for me", any: true, run: p => { if (!busyFor(p)) song = { kind: "demo", p, away: new Map(), tune: tune(), i: 0, start: now + .5, beat: beat() }; } }],
    tour: [{ at: [2700, -1036, 84], look: [2790, -1036, 40], text: "A real piano with 25 keys. Look at a key and press E", time: 4 }, { at: [2752, -1012, 66], look: [2782, -1012, 36], text: "White key 1 is here on the left, 15 is on the right", time: 4 }, { at: [2730, -1036, 78], look: [2790, -1036, 62], text: "Falling notes come down here. Press the key when they are on the line", time: 5 }],
    status: p => songStatus(p), recordLines: () => [K.topLine(M, "learn " + M.opt.tune, `${tune().name}, learned in`), K.topLine(M, "fall " + M.opt.tune, `${tune().name}, falling notes`, String), K.topLine(M, "repeat", "Repeat after me", n => `${n} notes`), K.topLine(M, "duel", "Longest duel won", n => `${n} notes`)],
    onMode: () => endSong(), onReset: () => { song = undefined; floats = []; lit = new Map(); },
});
const busyFor = p => (song && song.kind !== "demo" ? (pop(p, `${playerName(song.p)} is playing`), true) : (endSong(), false));
function light(n, color, time = .35) { lit.get(n)?.mark.remove(); const k = KEYS[n], mark = K.disc(M, add(k.at, [0, 0, .15]), k.r, color); if (mark) lit.set(n, { mark, end: now + time }); }
function rise(n, color) { if (floats.length > 24) floats.shift().mark.remove(); const k = KEYS[n], mark = K.disc(M, [2789, k.y, 42], k.black ? 1.1 : 1.7, color, [-1, 0, 0]); if (mark) floats.push({ mark, end: now + 1.6 }); }
function endSong() { K.stopCountdown(M); song = undefined; floats = []; lit = new Map(); K.clean(M); }
function startSong(p) {
    if (busyFor(p)) return; const kind = M.mode; if (kind === "normal" || kind === "lights") return pop(p, "This mode has no game. Just play, or ask for another mode"); if (!K.inside(p, M)) return pop(p, "Go to the piano first"); const s = song = { kind, p, tune: tune(), i: 0, wrong: 0, away: new Map() };
    if (kind === "learn") return nextKey(s); if (kind === "repeat") return Object.assign(s, { seq: [any(POOL)], phase: "show", next: now + 1 });
    if (kind === "duel") { Object.assign(s, { seq: [], phase: "wait", end: now + 10 }); return say(`${playerName(p)} wants a piano duel. Press a piano key to join!`); }
    Object.assign(s, { phase: "ready", score: 0, combo: 0, best: 0, hits: 0, judged: 0, beat: beat(), notes: s.tune.notes.map(q => ({ n: q.n, beat: q.at })), line: K.line(M, [2790, -1007, LINE], [2790, -1069, LINE], .25, C.white, [-1, 0, 0]) });
    K.countdown(M, 3, () => { if (song !== s) return; s.phase = "play"; s.start = now + FALL; for (const q of s.notes) q.t = s.start + q.beat * s.beat; }, [p]);
}
function nextKey(s) { s.mark?.remove(); s.then?.remove(); const a = s.tune.notes[s.i], b = s.tune.notes[s.i + 1], ka = KEYS[a.n]; s.mark = K.disc(M, ka.at, ka.r, C.green); s.then = b && b.n !== a.n ? K.disc(M, KEYS[b.n].at, KEYS[b.n].r * .5, C.yellow) : undefined; }
function heard(p, n) {
    if (M.mode === "lights" && (!song || song.kind === "demo")) { light(n, hueOf(n), .6); rise(n, hueOf(n)); return; } const s = song; if (!s || s.kind === "demo") return;
    if (s.kind === "duel" && s.phase === "wait" && p !== s.p) { s.q = p; return duelGo(s); }
    if (s.kind === "duel" ? s.phase !== "play" || p !== s.turn : p !== s.p) return;       // everybody can press keys, only the player counts
    if (s.kind === "learn") {
        s.first ??= now; if (n !== s.tune.notes[s.i].n) { s.wrong++; return light(n, C.red); } s.i++; light(n, C.white, .2); if (s.i < s.tune.notes.length) return nextKey(s);
        const time = now - s.first, wrong = s.wrong, t = s.tune; endSong(); if (wrong <= 3) K.record(M, "learn " + t.id, p, time); return K.win(p, M, wrong ? 1 : 2, `played ${t.name} with ${wrong || "no"} wrong note${wrong === 1 ? "" : "s"}`);
    }
    if (s.kind === "repeat") { if (s.phase !== "answer") return; if (n !== s.seq[s.i]) return repeatOver(s, n); light(n, C.green, .25); s.end = now + 6; if (++s.i < s.seq.length) return; if (s.seq.length >= 20) return repeatOver(s); s.seq.push(any(POOL)); return Object.assign(s, { phase: "show", i: 0, next: now + 1 }); }
    if (s.kind === "duel") return duelNote(s, n); if (s.phase === "play") hit(s, n);
}
function repeatOver(s, wrong) { const n = wrong === undefined && s.i >= s.seq.length ? s.seq.length : s.seq.length - 1, p = s.p; endSong(); if (wrong) light(wrong, C.red, .8); if (n) K.record(M, "repeat", p, n, false); if (n >= 6) return K.win(p, M, n >= 12 ? 3 : 1, `repeated ${n} notes`); K.banner(p, `${n} NOTES`, wrong ? "Wrong key. 6 notes win!" : "Too slow. 6 notes win!", 3, "Bad"); K.sound("lose", p); }
// falling notes: a small Guitar Hero
const OK_TIME = .35;
function hit(s, n) {
    const open = s.notes.filter(q => !q.done && Math.abs(q.t - now) <= OK_TIME), q = open.find(q => q.n === n) ?? (M.opt.aim === "near" ? open.find(q => Math.abs(KEYS[q.n].y - KEYS[n].y) < 4.1) : undefined); if (!q) { s.combo = 0; return light(n, C.gray); }
    const good = q.n === n && Math.abs(q.t - now) <= .14; judge(s, q, good ? "PERFECT" : "GOOD", (good ? 100 : 60) + Math.min(10, s.combo) * 5); light(q.n, good ? C.yellow : C.green, .3); s.hits++; s.combo++; s.best = Math.max(s.best, s.combo);
}
function judge(s, q, word, points) { q.done = true; q.mark?.remove(); s.score += points; s.judged++; s.word = word; }
function fallOver(s) {
    const p = s.p, part = s.hits / s.notes.length, score = Math.round(s.score * { slow: 1, normal: 1.25, fast: 1.5 }[M.opt.speed]), rank = part >= .95 ? "S" : part >= .85 ? "A" : part >= .7 ? "B" : part >= .5 ? "C" : "D", t = s.tune; endSong(); const place = score ? K.record(M, "fall " + t.id, p, score, false) : 0;
    const text = `${s.hits} of ${s.notes.length} notes, ${score} points, best row ${s.best}`; if (part >= .6) { K.win(p, M, rank === "S" ? 3 : rank === "A" ? 2 : 1, `played ${t.name}: rank ${rank}, ${score} points`); K.banner(p, `RANK ${rank}`, place === 1 ? `NEW RECORD! ${text}` : text, 5, "Good"); } else { K.banner(p, `RANK ${rank}`, text, 5, "Bad"); K.sound("lose", p); }
}
// duel: repeat all notes, then add one. s.q stays empty when the piano itself is the other player
function duelGo(s) { Object.assign(s, { phase: "play", seq: [], i: 0, turn: s.p, end: now + 10 }); K.banner([s.p, s.q].filter(Boolean), "DUEL", `${playerName(s.p)} plays the first note`, 2); }
function duelNote(s, n) { if (s.i < s.seq.length) { if (n !== s.seq[s.i]) { light(n, C.red, .8); return duelOver(s, s.turn, "wrong note"); } light(n, C.green, .25); s.i++; s.end = now + 6; return; } s.seq.push(n); light(n, C.yellow, .6); const other = s.turn === s.p ? s.q : s.p; Object.assign(s, { i: 0, turn: other, end: now + 6 + (other ? 2 : 0), next: now + 1.2 }); if (other) K.sound("beep", other); }
function duelOver(s, loser, why) { const win = loser === s.p ? s.q : s.p, n = s.seq.length; endSong(); if (!win) { K.banner(loser, "THE PIANO WINS", `${why}, ${n} notes`, 3, "Bad"); return K.sound("lose", loser); } if (loser) K.banner(loser, "YOU LOSE", why, 3, "Bad"); if (n > 2) K.record(M, "duel", win, n, false); if (n > 2) K.win(win, M, n >= 6 ? 2 : 1, `wins the piano duel, ${n} notes`); else K.banner(win, "YOU WIN", `${n} notes. From 3 notes it counts`, 3, "Good"); }
const awayFrom = p => !people.has(p.slot) || !p.alive || !K.inside(p, M);
function runSong() {
    for (const [n, l] of lit) if (now >= l.end) { l.mark.remove(); lit.delete(n); } floats = floats.filter(f => { if (now < f.end) { f.mark.move([0, 0, 22 * tickTime]); return true; } f.mark.remove(); return false; });
    const s = song; if (!s) return; for (const p of [s.p, s.q]) { if (!p) continue; if (!awayFrom(p)) { s.away.delete(p); continue; } if (!s.away.has(p)) s.away.set(p, now); if (p.alive && people.has(p.slot) && now < s.away.get(p) + 3) continue; if (s.kind === "duel" && s.q && !awayFrom(p === s.p ? s.q : s.p)) return duelOver(s, p, "left the piano"); return endSong(); }      // three seconds to come back
    if (s.kind === "demo") { const q = s.tune.notes[s.i]; if (!q) return endSong(); if (now >= s.start + q.at * s.beat) { s.i++; ring(q.n); light(q.n, hueOf(q.n), .35); rise(q.n, hueOf(q.n)); } return; }
    if (s.kind === "repeat") {
        if (s.phase === "answer") { if (now > s.end) repeatOver(s); return; } if (now < s.next) return; if (s.i >= s.seq.length) return Object.assign(s, { phase: "answer", i: 0, end: now + 6 });
        const n = s.seq[s.i++]; ring(n); light(n, hueOf(n), beat() * .6); s.next = now + beat(); return;
    }
    if (s.kind === "duel") {
        if (s.phase === "wait") { if (now >= s.end) duelGo(s); return; } if (s.turn) { if (now > s.end) duelOver(s, s.turn, "too slow"); return; } if (now < s.next) return; s.next = now + .55;       // the piano plays: it forgets more when the row gets long
        if (s.i < s.seq.length) { const bad = s.seq.length > 4 && Math.random() < .012 * s.seq.length, n = bad ? POOL.find(k => k !== s.seq[s.i]) : s.seq[s.i]; ring(n); if (bad) { light(n, C.red, .8); return duelOver(s, undefined, "wrong note"); } light(n, hueOf(n), .3); s.i++; return; } const n = any(POOL); ring(n); return duelNote(s, n);
    }
    if (s.kind !== "fall" || s.phase !== "play") return;
    for (const q of s.notes) {
        if (q.done || q.t - now > FALL) continue; const k = KEYS[q.n], z = LINE + (TOP - LINE) * (q.t - now) / FALL; if (now > q.t + OK_TIME) { s.combo = 0; judge(s, q, "MISS", 0); continue; }
        if (!q.mark) q.mark = K.disc(M, [2790, k.y, z], k.black ? 1.1 : 1.8, hueOf(q.n), [-1, 0, 0]); else q.mark.to([2790, k.y, Math.max(36, z)]);
    }
    const next = s.notes.find(q => !q.done); if (!next) return fallOver(s); if (s.shown !== next) { s.shown = next; s.mark?.remove(); s.mark = K.disc(M, KEYS[next.n].at, KEYS[next.n].r, C.green); }       // a green mark on the key that comes next
}
function songStatus(p) {
    const s = song; if (!s) return; const who = p === s.p || p === s.q ? "" : `${playerName(s.p)}: `, t = s.tune.name;
    if (s.kind === "demo") return { big: t, small: "Listen and look at the keys", part: s.i / s.tune.notes.length };
    if (s.kind === "learn") return { big: keyName(s.tune.notes[s.i].n), small: `${who}${t}   note ${s.i + 1} of ${s.tune.notes.length}   wrong ${s.wrong}`, part: s.i / s.tune.notes.length };
    if (s.kind === "repeat") return { big: s.phase === "show" ? "LISTEN" : "PLAY IT", small: `${who}${s.seq.length} notes`, part: s.phase === "show" ? undefined : s.i / s.seq.length };
    if (s.kind === "fall") return s.phase === "ready" ? { big: "GET READY", small: `${who}${t}` } : { big: `${s.score}`, small: `${who}${s.word ?? "Press the green key when the note is on the line"}   row ${s.combo}`, part: s.judged / s.notes.length };
    if (s.phase === "wait") return { big: "PIANO DUEL", small: p === s.p ? `Waiting for a player, ${Math.ceil(s.end - now)} s. Or play against the piano` : "Press a piano key to join!" };
    return { big: s.turn === p ? "YOUR TURN" : `${s.turn ? playerName(s.turn) : "THE PIANO"} plays`, small: s.i < s.seq.length ? `Repeat the notes: ${s.i} of ${s.seq.length}` : "Now add one new note", part: s.turn ? Math.max(0, (s.end - now) / 8) : undefined };
}
pressed("piano_button*", (e, p) => { if (p?.person) heard(p, Number(e.name.slice(12))); });        // no answer: the key sounds and the original logic runs like always
on("tick", () => { if (song || lit.size || floats.length) safely("piano", runSong); });

# extras: tutorials, modes and gimmicks for every game of jb_undertale

Everything here is NEW in the CS2 port. The original game is always the first mode, and must play exactly like before when nobody touches the menu.
`undertale.js` runs the original logic. Files in this folder are joined into it (`kit.js` first, each other file in a block of its own, so names never clash). All helpers of `undertale.js` can be used directly.

## One file set per topic
| File | What |
|---|---|
| `NAME.js` | the module: `const g = K.game({...})` and its listeners |
| `NAME.signs.json` | signs on the walls, made by the map build: `[{ "id": "simon", "at": [x, y, z], "face": 90, "lines": ["SIMON", "Hold F: rules and modes"], "px": 0.1 }]` |
| `NAME.sim.mjs` | its tests: `node extras/NAME.sim.mjs` |

## A game
```js
const g = K.game({
    id: "simon", title: "SIMON", goal: "Repeat the colors.",          // goal: one short line
    area: [x0, y0, z0, x1, y1, z1],                                   // or a list of boxes: where the card, status and points show. The menu opens with F there
    help: [["How to play", "line", "line"], ["Modes", ...]],          // pages: title + up to 8 lines (the card shows the first 5 of page 1). About 55 letters per line
    modes: [{ id: "normal", name: "Original", about: "one line" }],   // up to 8, the first one = the original
    options: [{ id: "speed", name: "Speed", values: [[1, "normal"], [2, "fast"]], start: 0 }],  // up to 6, a click goes to the next. Read with g.opt.speed
    actions: [{ id, name, run: p => {}, any: true }],                 // up to 4 buttons, any: prisoners too
    tour: [{ at: [camera], look: [point], text: "...", time: 4 }],    // flying camera
    status: p => ({ big: "ROUND 3", small: "...", part: .5 }),        // or undefined = nothing. Top of the screen, part = bar
    board: p => ({ title: "POINTS", lines: ["3  Ana"] }),             // right side, up to 8 lines
    recordLines: p => [K.topLine(g, "best", "Best round", String)],   // up to 4 lines in the menu
    onMode(id, old, by) {}, onOption(id, value, by) {}, onReset() {},  // onReset: every round start. Modes and options go back to the first value by themselves
});
```
Read `g.mode`, `g.opt.x`, `K.players(g, team)` (alive, in the area; team 2 = prisoners, 3 = guards).

## Listeners
| Call | When |
|---|---|
| `on("tick", () => {})` | every tick (64 per second), after the triggers |
| `on("hurt", (p, { by, damage, fall }) => ({ abort: true }))` | before damage; or `{ damage: 5 }`, or nothing. The first answer counts, so answer only for your game |
| `on("damage" / "death", (p, by) => {})`, `on("jump" / "land", p => {})`, `on("spawn", p => {})` | |
| `on("bullet", (p, point, entity, weapon) => {})`, `on("shot", (p, weapon) => {})`, `on("knife", (p, end) => {})`, `on("grenade", (p, g) => {})`, `on("ping", (p, point) => {})` | true from "bullet" = it does nothing to the map |
| `on("use", p => true)` | E pressed. true = nothing else happens |
| `on("chat", (p, line) => true)`, `on("win", (p, g, points) => {})` | |
| `pressed("simon_start_button", (e, p) => true)` | a button of the map that is free. true = the original does nothing |
| `before("simon_*", "trigger", (e, param, activator) => true)` | an input of an original entity, true = swallow it. Names and inputs in small letters |
| `output("spleef_floor*", "onbreak", (e, activator) => true)` | an output, true = its connections do not run |

Never call `Instance.On...` in a module: only one listener per event is possible in the engine.

## Tools of the kit
- Screen: `K.banner(who, "BIG", "small", seconds, "Gold|White|Good|Bad")`, `K.pop(who, "text")`, `K.ask(p, "Title", ["a", "b"], (p, i) => {})` (up to 8), `say("chat line")`. who = a player, a list, a game (everybody in its area) or nothing (all).
- Players `p`: `p.at` (feet), `p.box`, `p.team`, `p.alive`, `p.pawn` (engine), `p.slot`, `playerName(p)`, `look(p)` = `{ e: eye, d: direction }`. `movePlayer(p, [x, y, z], [pitch, yaw])`, `hurt(p, damage)` (negative heals), `p.speed = 1.2` (from .1 to about 1.3), `K.pull(p, .3)` gravity, `K.glow(p, [255, 0, 0])`, `K.freeze(p, true)`, `K.boost(p, [vx, vy, vz])` sets the speed, `K.normal(p)` takes all of that back. Weapons: `p.pawn.GiveNamedItem("weapon_...")`, `DestroyWeapons()`.
- World: `K.disc, K.line, K.beam, K.ring, K.box, K.square, K.arrow, K.text, K.coin` (see kit.js). Colors `K.color.red` ... They glow in the dark, have no collision, 700 pieces for the whole map: stay under 80 for one game and take them away when the game ends (`K.clean(g)` or `mark.remove()`). `mark.to(at)`, `mark.paint(color)`.
- Sounds: `K.sound(kind, p or [x, y, z])`: win record lose wrong beep go tick coin power boing party whoosh heal click breaks glass door gate smash zap rock. `K.confetti(at)`.
- Time: `later(seconds, () => {}, "name")` (cleared at round start), `K.countdown(g, 3, () => {})`, `now`.
- Winners: `K.win(p, g, points, "survived the lava")` (chat, sound, confetti, gold for the shop). Records: `K.record(g, "key", p, value, lowIsBetter)`, `K.top(g, "key")`, `K.topLine(...)`. Races: `const r = K.race(g, { medals: { hard: [30, 40, 60] } })`, `r.begin(p, "hard", "Hard surf")`, `r.split(p, "ramp 2")`, `r.finish(p)`, `r.stop(p)`, `r.status(p)`: time on the screen, records, medals and a ghost of the best run.
- Original logic: `named("name")` (list, `*` at the end allowed), `tell(e, "trigger", "", p)`, `post(now, "name", "input", "param", p)`, `press(e, p)`, `boxOf(e)`, `middle(e)`, `touches(p.box, e)`, `within(p, box)`, `fire(e, "ontrigger", p)`, `movePlayer`, `solo` (João tests alone).
- Tests: `import { world, ok } from "../sim_world.mjs"`, `const w = world([3, 2, 2])`, `w.tick(seconds)`, `w.press(p, "button")`, `w.put(p, x, y, z)`, `w.menu(p, "simon")`, `w.pick(p, "text of a button")`, `w.sees(p, "text")`, `w.screen(p)`, `w.shoot(p, x, y, z)`, `w.chat(p, "...")`, `w.dots`, `w.words`, `w.errors`, `w.wall(from, way)`, `w.trace`. No gravity in the simulator: put players where they should be. Set `process.env.ONLY = "NAME"` before the import to load only your file.

## Rules
1. Easy English, short lines: many players are Brazilian. No long dashes, no special symbols.
2. Guards run the games. Modes are for them, prisoners can read and ask. Nothing may help a prisoner to get weapons or kill guards, and nothing may end the round.
3. Every mode must start, end and clean up by itself: winner found, nobody left, everybody leaves, stop button, mode changed in the middle, new round. It must also run with one player alone (`solo`).
4. No surprise damage outside a game. Never move a player who only walks by.
5. Do not use engine functions that are not in `undertale.js` or the kit without checking `point_script.d.ts` first.
6. Work per tick must stay small: 64 ticks, up to 64 players.

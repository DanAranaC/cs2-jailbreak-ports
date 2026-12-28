// Games of the first Game Boy in grey or green need only the back ones (lite, wish of Daniel, 2026-12-28): then the front ones are switched off, once, and everything is as light as in projects/gameboy_console.
// The picture on the pieces: 1440 plain models (back_0 ...), 40 per line, from the top left, and as many with a pattern close in front of them (front_0 ...). They never move, only colors and skins change, and only so many per tick.
const screen = { picture: new Picture(MAP.patterns.patterns, fromBase64(MAP.patterns.first), fromBase64(MAP.patterns.pair)), grey: new GreyPicture(fromBase64(MAP.grey.first), fromBase64(MAP.grey.pair)), lite: false, backs: [], fronts: [], on: new Int8Array(CELLS), backSkin: new Int16Array(CELLS), skin: new Int16Array(CELLS), back: new Int32Array(CELLS), front: new Int32Array(CELLS), at: 0, done: true, valid: false, sent: 0, old: 2, rough: false, since: 0 };
MAP.patterns.first = MAP.patterns.pair = MAP.grey.first = MAP.grey.pair = "";
const OLD_COLORS = ["GREY", "GREEN", "COLORFUL"], COLOR_COST = .25, MOVING = 150, PAPER = [0xe8ece2, 0xcedc88];          // for games of the first Game Boy. A color costs CS2 much less than a skin (measured with the SNES console: 100 colors per tick were free, 100 skins were not)

/** after the start of a round the pieces are new ones: find them again and send everything */
function findPieces() {
  screen.backs = []; screen.fronts = []; for(const e of Entities.FindByClass("prop_dynamic")) { const m = e.GetEntityName().match(/^(back|front)_(\d+)$/); if(m) (m[1] === "back" ? screen.backs : screen.fronts)[+m[2]] = e; } screen.on.fill(-1); screen.backSkin.fill(-1); screen.skin.fill(-1); screen.back.fill(-1); screen.front.fill(-1); screen.valid = screen.backs.length === CELLS && screen.fronts.length === CELLS; screen.done = false;
  if(!screen.valid) Console.Log(`gameboy color: ${screen.backs.length} and ${screen.fronts.length} of ${CELLS} pieces of the screen found`);
}
const colorOf = v => ({ r: v >> 16, g: v >> 8 & 255, b: v & 255 }), near = (a, b, most) => { if(a === b) return true; if(a < 0) return false; let r = (a >> 16) - (b >> 16), g = (a >> 8 & 255) - (b >> 8 & 255), u = (a & 255) - (b & 255); if(r < 0) r = -r; if(g < 0) g = -g; if(u < 0) u = -u; return r + g + u < most; };          // a smaller difference nobody sees, while a lot moves a bigger one too
/** brings the screen closer to the wanted picture. What does not fit into this tick comes in the next one, going on at the same place */
function sendPieces() {
  if(!screen.valid) return; if(screen.lite) return sendGrey(); const p = screen.picture; let quiet = false; if(p.fresh) { p.fresh = false; screen.done = false; screen.rough = true; screen.since = now; } else if(screen.rough && now - screen.since > .25) { quiet = true; if(screen.done) { screen.rough = p.settle() > 0; screen.done = false; } } if(screen.done) return;          // no new picture for a moment: now everything exactly
  const { skin, back, front, fronts, backs, on, backSkin } = screen, skin2 = p.skin, back2 = p.back, front2 = p.front, most = p.moving > MOVING && !quiet ? 28 : 7; const began = Date.now(); let left = pace.budget, c = screen.at, cut = pace.send <= 0;
  for(let n = 0; n < CELLS && left > 0 && !cut; n++) {
    if(skin[c] !== skin2[c]) { fronts[c].FireInput({ input: "Skin", value: skin[c] = skin2[c] }); left--; screen.sent++; }
    if(backSkin[c] !== 0) { backs[c].FireInput({ input: "Skin", value: backSkin[c] = 0 }); left--; screen.sent++; }
    if(back[c] !== back2[c] && !near(back[c], back2[c], most)) { backs[c].SetColor(colorOf(back[c] = back2[c])); left -= COLOR_COST; screen.sent++; }
    if(front[c] !== front2[c] && !near(front[c], front2[c], most)) { fronts[c].SetColor(colorOf(front[c] = front2[c])); left -= COLOR_COST; screen.sent++; }
    if(on[c] !== 1) { fronts[c].FireInput({ input: "Enable" }); on[c] = 1; left--; screen.sent++; } if(++c === CELLS) c = 0; if((n & 31) === 31 && Date.now() - began >= pace.send) cut = true;          // no time left, whatever the budget says
  }
  if(left < pace.budget) pace.busy = true; screen.at = c; pace.send -= Date.now() - began; screen.done = left > 0 && !cut; if(left <= 0) pace.full = true;          // done = the whole picture is there: time for the next one
}
function sendGrey() {
  const p = screen.grey; if(p.fresh) { p.fresh = false; screen.done = false; } if(screen.done) return; const { back, fronts, backs, on, backSkin } = screen, want = p.skin, paper = PAPER[screen.old], began = Date.now(); let left = pace.budget, c = screen.at, cut = pace.send <= 0;
  for(let n = 0; n < CELLS && left > 0 && !cut; n++) {
    if(backSkin[c] !== want[c]) { backs[c].FireInput({ input: "Skin", value: backSkin[c] = want[c] }); left--; screen.sent++; } if(back[c] !== paper) { backs[c].SetColor(colorOf(back[c] = paper)); left -= COLOR_COST; screen.sent++; }
    if(on[c] !== 0) { fronts[c].FireInput({ input: "Disable" }); on[c] = 0; left--; screen.sent++; } if(++c === CELLS) c = 0; if((n & 31) === 31 && Date.now() - began >= pace.send) cut = true;
  }
  if(left < pace.budget) pace.busy = true; screen.at = c; pace.send -= Date.now() - began; screen.done = left > 0 && !cut; if(left <= 0) pace.full = true;
}
/** a new picture of a game, or the idle one. Here is decided which way it is shown */
function showPicture(g) { const lite = g !== idle && !g.head.color && screen.old < PAPER.length, p = lite ? screen.grey : screen.picture; if(lite !== screen.lite) { screen.lite = lite; p.fresh = true; } p.encode(g); }
/** no cartridge: a dark screen with a smile in five colors */
const idle = { pic: new Int32Array(144 * 40), colors: new Int16Array(144 * 64), palettes: new Int32Array(144) }; for(let y = 0; y < 144; y++) [0x2863, 0x3d5f, 0x2f3f, 0x32ec, 0x7ea8, 0x7d74].forEach((v, i) => { idle.colors[y * 64 + i] = v; });
[[60, 56, 5], [92, 56, 1]].forEach(([x, y, c]) => dotsIn(x, y, 8, 14, c)); for(let x = 0; x < 48; x++) dotsIn(56 + x, 88 + Math.round(10 * Math.sin(Math.PI * x / 47)), 1, 5, 1 + (x * 5 / 48 | 0));
function dotsIn(x0, y0, w, h, c) { const b = new Uint8Array(idle.pic.buffer); for(let y = y0; y < y0 + h; y++) for(let x = x0; x < x0 + w; x++) b[y * 160 + x] = c; }

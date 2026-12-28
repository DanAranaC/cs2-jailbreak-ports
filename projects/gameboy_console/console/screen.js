// The picture on the pieces: 1440 flat models (cell_0 ...), 40 per line, from the top left. They never move and are never switched off, only their skin changes, and only so many per tick.
const screen = { picture: new Picture(fromBase64(MAP.patterns.first), fromBase64(MAP.patterns.pair)), cells: [], skin: new Int16Array(CELLS), at: 0, done: true, valid: false, sent: 0, color: 0 };
MAP.patterns.first = MAP.patterns.pair = "";
const COLORS = [["GREEN", { r: 206, g: 220, b: 136 }], ["GREY", { r: 232, g: 236, b: 226 }], ["AMBER", { r: 255, g: 190, b: 90 }]];

/** after the start of a round the pieces are new ones: find them again and send everything */
function findPieces() {
  screen.cells = []; for(const e of Entities.FindByClass("prop_dynamic")) { const m = e.GetEntityName().match(/^cell_(\d+)$/); if(m) screen.cells[+m[1]] = e; } screen.skin.fill(-1); screen.valid = screen.cells.length === CELLS; screen.done = false;
  if(!screen.valid) Console.Log(`gameboy: ${screen.cells.length} of ${CELLS} pieces of the screen found`); else paintColor();
}
function paintColor() { for(const e of screen.cells) e.SetColor(COLORS[screen.color][1]); }
/** brings the screen closer to the wanted picture. What does not fit into this tick comes in the next one, going on at the same place */
function sendPieces(most) {
  if(!screen.valid) return; const p = screen.picture; if(p.fresh) { p.fresh = false; screen.done = false; } if(screen.done) return;
  const want = p.skin, have = screen.skin; let left = Math.min(pace.budget, most), c = screen.at;
  for(let n = 0; n < CELLS && left > 0; n++) { if(have[c] !== want[c]) { screen.cells[c].FireInput({ input: "Skin", value: have[c] = want[c] }); left--; screen.sent++; pace.busy = true; } if(++c === CELLS) c = 0; }
  screen.at = c; screen.done = left > 0; if(!screen.done) pace.full = true;          // done = the whole picture is there: time for the next one
}
/** no cartridge: a plain screen with a smile */
const idle = new Uint8Array(144 * 40); [[60, 56], [92, 56]].forEach(([x, y]) => dotsIn(x, y, 8, 14)); for(let x = 0; x < 48; x++) dotsIn(56 + x, 88 + Math.round(10 * Math.sin(Math.PI * x / 47)), 1, 5);
function dotsIn(x0, y0, w, h) { for(let y = y0; y < y0 + h; y++) for(let x = x0; x < x0 + w; x++) idle[y * 40 + (x >> 2)] |= 2 << 6 - (x & 3) * 2; }

// ------------------------------------------------------------ the sharp screen: the picture as text on the own screen of the player (custom_hud_layout). No models to draw and every point exact, but only who plays sees it. New, never seen in CS2: that is why it is a choice
const sharp = { on: false, text: new TextPicture(), lines: new Map(), sent: 0, slot: -1 };
const hud = () => { const h = Entities.FindByName("gameboy_console_hud")[0]; return h?.IsValid() ? h : undefined; };
function showSharp(slot) { const h = hud(); if(!h) return; if(sharp.slot >= 0 && sharp.slot !== slot) { const old = sharp.slot; sharp.slot = -1; safely("sharp off", () => h.SetHasClassForPlayer(old, "gb", "Off", true)); } if(slot >= 0 && sharp.slot !== slot) { sharp.slot = slot; sharp.text.forget(); sharp.lines.clear(); for(const [i] of COLORS.entries()) h.SetHasClassForPlayer(slot, "gb", "Color" + i, i === screen.color); h.SetHasClassForPlayer(slot, "gb", "Off", false); } }
/** a picture that changes everywhere has 216 lines. What does not fit into this tick waits, a newer text takes its place */
function sendLines() { const h = hud(); if(!h || sharp.slot < 0) return; let left = Math.max(12, pace.budget >> 2); for(const [id, text] of sharp.lines) { if(left <= 0) break; sharp.lines.delete(id); h.SetDialogVariableStringForPlayer(sharp.slot, id, id, text); left--; sharp.sent++; pace.busy = true; } if(sharp.lines.size) pace.full = true; }

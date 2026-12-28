// The picture on the pieces: 3584 flat models (back_0 ...) and as many in front of them (front_0 ...), 64 per line, from the top left. They never move, only color and skin change, and only so many per tick.
// Drawing them is what costs the players most. So there are also 224 wide ones (wide_0 ..., 8 x 2 cells): where 16 cells have shown the same plain color for a second, one wide piece takes their place.
// A piece that is switched on needs some pictures until the players see it. So the old ones stay for a moment (OVERLAP), otherwise there are black holes (seen on 2026-12-28). whole = 0 small pieces, 1 the wide one, 2 and 3 both: on the way to the wide one, and back.
const WIDES = CELLS / 16, CALM = 1, OVERLAP = .3, EMPTY = MAP.patterns.fronts.length, IDLE = .5;         // the last mask shows nothing. After half a second without use a piece in front is switched off
const tv = { picture: new Picture(MAP.patterns), backs: [], fronts: [], color: new Int32Array(CELLS), skin: new Int16Array(CELLS), color2: new Int32Array(CELLS), skin2: new Int16Array(CELLS), used: new Float64Array(CELLS), wides: [], whole: new Uint8Array(WIDES), turnedAt: new Float64Array(WIDES), plainAt: new Float64Array(WIDES).fill(-1), wideColor: new Int32Array(WIDES), look: false, at: 0, most: 900, sent: 0, done: true, valid: false };

/** after the start of a round the pieces are new ones: find them again and send everything */
function findPieces(restarted) {
  tv.backs = []; tv.fronts = []; tv.wides = []; tv.whole.fill(0); tv.plainAt.fill(-1); tv.look = true; for(const e of Entities.FindByClass("prop_dynamic")) { const m = e.GetEntityName().match(/^(back|front|wide)_(\d+)$/); if(m) (m[1] === "back" ? tv.backs : m[1] === "front" ? tv.fronts : tv.wides)[+m[2]] = e; }
  for(const e of tv.fronts) e?.FireInput({ input: "Disable" });          // a restarted script does not know what was on
  for(const e of tv.wides) e?.FireInput({ input: "Disable" }); if(restarted) for(const e of tv.backs) e?.FireInput({ input: "Enable" });
  tv.color.fill(-1); tv.skin.fill(-1); tv.color2.fill(-1); tv.skin2.fill(-1); tv.used.fill(-1); tv.valid = tv.backs.length === CELLS; tv.picture.maxFronts = tv.fronts.length ? tv.most : 0; if(!tv.valid) Console.Log(`snes: ${tv.backs.length} of ${CELLS} pieces of the TV found`);
}
const far = (a, b) => a < 0 || Math.abs((a >> 16) - (b >> 16)) + Math.abs((a >> 8 & 255) - (b >> 8 & 255)) + Math.abs((a & 255) - (b & 255)) > (tv.done ? 5 : 16);          // a smaller difference nobody sees. While there is much to send, the big differences go first
const colorOf = v => ({ r: v >> 16, g: v >> 8 & 255, b: v & 255 });

const cellOf = (w, k) => (w >> 3) * 128 + (k >> 3) * 64 + (w & 7) * 8 + (k & 7);          // cell k (0-15) of wide piece w
/** the 16 small pieces come back, with the picture of now. The wide one goes a moment later */
function split(w) {
  const p = tv.picture; tv.whole[w] = 3; tv.turnedAt[w] = now; tv.plainAt[w] = -1;
  for(let k = 0; k < 16; k++) { const c = cellOf(w, k), e = tv.backs[c]; if(tv.skin[c] !== p.backSkin[c]) e.FireInput({ input: "Skin", value: tv.skin[c] = p.backSkin[c] }); if(tv.color[c] !== p.back[c]) e.SetColor(colorOf(tv.color[c] = p.back[c])); e.FireInput({ input: "Enable" }); }
}
function wideOff(w) { tv.wides[w].FireInput({ input: "Disable" }); tv.whole[w] = 0; tv.plainAt[w] = -1; }
/** after every new picture: which wide pieces fit? Returns how many cells it changed */
function sortWides() {
  if(!tv.look || !tv.wides.length) return 0; const p = tv.picture; let did = 0, waits = false;
  for(let w = 0; w < WIDES; w++) {
    if(tv.whole[w] === 3) { waits = true; if(now - tv.turnedAt[w] >= OVERLAP) { wideOff(w); did++; } continue; }
    const color = p.back[cellOf(w, 0)]; let plain = true; for(let k = 0; k < 16; k++) { const c = cellOf(w, k); if(p.back[c] !== color || p.backSkin[c] !== 0 || p.frontSkin[c] >= 0) { plain = false; break; } }
    if(!plain) { tv.plainAt[w] = -1; if(tv.whole[w] === 1) { split(w); did += 17; waits = true; } else if(tv.whole[w] === 2) { wideOff(w); did++; } continue; }
    if(tv.whole[w]) { if(tv.wideColor[w] !== color) { tv.wides[w].SetColor(colorOf(tv.wideColor[w] = color)); did++; } if(tv.whole[w] === 2) { waits = true; if(now - tv.turnedAt[w] >= OVERLAP) { for(let k = 0; k < 16; k++) tv.backs[cellOf(w, k)].FireInput({ input: "Disable" }); tv.whole[w] = 1; did += 16; } } continue; }
    if(tv.plainAt[w] < 0) tv.plainAt[w] = now; if(now - tv.plainAt[w] < CALM || did > 100) { waits = true; continue; }          // not too many at once
    tv.wides[w].SetColor(colorOf(tv.wideColor[w] = color)); tv.wides[w].FireInput({ input: "Enable" }); tv.whole[w] = 2; tv.turnedAt[w] = now; did += 2; waits = true;
  }
  tv.look = waits; return did;
}

/** brings the TV closer to the wanted picture. What does not fit into this tick comes in the next one, going on at the same place */
function sendPieces() {
  if(!tv.valid) return; const p = tv.picture; if(p.fresh) { p.fresh = false; tv.look = true; } const wide = sortWides(); if(wide) { pace.busy = true; tv.sent += wide; } let left = Math.max(20, pace.budget - wide);
  for(let n = 0; n < CELLS && left > 0; n++) {
    const c = tv.at; tv.at = c + 1 === CELLS ? 0 : c + 1; const back = tv.backs[c], front = tv.fronts[c]; let did = false;
    if(tv.whole[(c >> 7) * 8 + (c >> 3 & 7)] !== 1) {          // not under a wide piece
      if(tv.skin[c] !== p.backSkin[c]) { back.FireInput({ input: "Skin", value: tv.skin[c] = p.backSkin[c] }); did = true; }
      if(far(tv.color[c], p.back[c])) { back.SetColor(colorOf(tv.color[c] = p.back[c])); did = true; }
    }
    if(front !== undefined) {
      const want = p.frontSkin[c];
      if(want >= 0) {
        if(far(tv.color2[c], p.front[c])) { front.SetColor(colorOf(tv.color2[c] = p.front[c])); did = true; }
        if(tv.skin2[c] !== want) { front.FireInput({ input: "Skin", value: tv.skin2[c] = want }); did = true; }
        if(tv.used[c] < 0) { front.FireInput({ input: "Enable" }); did = true; } tv.used[c] = now;
      } else if(tv.used[c] >= 0) {
        if(tv.skin2[c] !== EMPTY) { front.FireInput({ input: "Skin", value: tv.skin2[c] = EMPTY }); did = true; }
        else if(now - tv.used[c] > IDLE) { front.FireInput({ input: "Disable" }); tv.used[c] = -1; did = true; }
      }
    }
    if(did) { left--; tv.sent++; pace.busy = true; }
  }
  tv.done = left > 0; if(!tv.done) pace.full = true;          // the whole picture is on the TV: time for the next one
}
/** no cartridge: a dark blue screen with the letters SNES made of cells */
const LETTERS = ["01111010001011111001111", "10000011001010000010000", "01110010101011110001110", "00001010011010000000001", "11110010001011111011110"];
function idleScreen() {
  const p = tv.picture; p.forget(); p.backSkin.fill(0); for(let y = 0; y < CH; y++) for(let x = 0; x < CW; x++) p.back[y * CW + x] = (12 + (y >> 2)) << 16 | (14 + (y >> 2)) << 8 | (40 + (y & 62)); p.fresh = true;
  LETTERS.forEach((row, y) => [...row].forEach((b, x) => { if(b === "1") for(let k = 0; k < 4; k++) p.back[(22 + y * 2 + (k >> 1)) * CW + 9 + x * 2 + (k & 1)] = [0xe04848, 0x48b0e8, 0x58c858, 0xf0c840][Math.min(3, x / 6 | 0)]; }));
}

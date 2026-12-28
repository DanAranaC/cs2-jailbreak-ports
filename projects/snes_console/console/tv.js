// The picture on the pieces: 3584 flat models (back_0 ...) and as many in front of them (front_0 ...), 64 per line, from the top left. They never move, only color and skin change, and only so many per tick.
const EMPTY = MAP.patterns.fronts.length, IDLE = 2;          // the last mask shows nothing. After two seconds without use a piece in front is switched off
const tv = { picture: new Picture(MAP.patterns), backs: [], fronts: [], color: new Int32Array(CELLS), skin: new Int16Array(CELLS), color2: new Int32Array(CELLS), skin2: new Int16Array(CELLS), used: new Float64Array(CELLS), at: 0, most: 1400, sent: 0, done: true, valid: false };

/** after the start of a round the pieces are new ones: find them again and send everything */
function findPieces() {
  tv.backs = []; tv.fronts = []; for(const e of Entities.FindByClass("prop_dynamic")) { const m = e.GetEntityName().match(/^(back|front)_(\d+)$/); if(m) (m[1] === "back" ? tv.backs : tv.fronts)[+m[2]] = e; }
  for(const e of tv.fronts) e?.FireInput({ input: "Disable" });          // a restarted script does not know what was on
  tv.color.fill(-1); tv.skin.fill(-1); tv.color2.fill(-1); tv.skin2.fill(-1); tv.used.fill(-1); tv.valid = tv.backs.length === CELLS; tv.picture.maxFronts = tv.fronts.length ? tv.most : 0; if(!tv.valid) Console.Log(`snes: ${tv.backs.length} of ${CELLS} pieces of the TV found`);
}
const far = (a, b) => a < 0 || Math.abs((a >> 16) - (b >> 16)) + Math.abs((a >> 8 & 255) - (b >> 8 & 255)) + Math.abs((a & 255) - (b & 255)) > (tv.done ? 5 : 16);          // a smaller difference nobody sees. While there is much to send, the big differences go first
const colorOf = v => ({ r: v >> 16, g: v >> 8 & 255, b: v & 255 });

/** brings the TV closer to the wanted picture. What does not fit into this tick comes in the next one, going on at the same place */
function sendPieces() {
  if(!tv.valid) return; const p = tv.picture; let left = pace.budget;
  for(let n = 0; n < CELLS && left > 0; n++) {
    const c = tv.at; tv.at = c + 1 === CELLS ? 0 : c + 1; const back = tv.backs[c], front = tv.fronts[c]; let did = false;
    if(tv.skin[c] !== p.backSkin[c]) { back.FireInput({ input: "Skin", value: tv.skin[c] = p.backSkin[c] }); did = true; }
    if(far(tv.color[c], p.back[c])) { back.SetColor(colorOf(tv.color[c] = p.back[c])); did = true; }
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
  const p = tv.picture; p.forget(); p.backSkin.fill(0); for(let y = 0; y < CH; y++) for(let x = 0; x < CW; x++) p.back[y * CW + x] = (12 + (y >> 2)) << 16 | (14 + (y >> 2)) << 8 | (40 + y);
  LETTERS.forEach((row, y) => [...row].forEach((b, x) => { if(b === "1") for(let k = 0; k < 4; k++) p.back[(22 + y * 2 + (k >> 1)) * CW + 9 + x * 2 + (k & 1)] = [0xe04848, 0x48b0e8, 0x58c858, 0xf0c840][Math.min(3, x / 6 | 0)]; }));
}

// From the picture of the Game Boy to the pieces of the screen. The screen has 40 x 36 cells of 4 x 4 points, every cell is one flat model, its skin is one of 1024 patterns in four greys (patterns.json).
// So a change costs one message, and the best pattern is found with two looks into a table. Nothing here knows the game: screen.js sends the result, tests/picture.test.mjs paints it into a file.
const CW = 40, CH = 36, CELLS = CW * CH;
function Picture(first, pair) {
  const seen = new Uint8Array(144 * 40), seen4 = new Int32Array(seen.buffer); this.skin = new Int16Array(CELLS); this.fresh = true; const skin = this.skin;
  /** pic: one byte = 4 points. Returns how many cells need another pattern */
  this.encode = function(pic) {
    const p4 = new Int32Array(pic.buffer); let changed = 0;
    for(let r = 0; r < CH; r++) for(let k = 0, w = r * 40; k < 10; k++, w++) {
      if(p4[w] === seen4[w] && p4[w + 10] === seen4[w + 10] && p4[w + 20] === seen4[w + 20] && p4[w + 30] === seen4[w + 30]) continue; seen4[w] = p4[w]; seen4[w + 10] = p4[w + 10]; seen4[w + 20] = p4[w + 20]; seen4[w + 30] = p4[w + 30];
      for(let i = 0, at = w * 4, c = r * CW + k * 4; i < 4; i++, at++, c++) { const q = (first[pic[at] << 8 | pic[at + 40]] << 8 | first[pic[at + 80] << 8 | pic[at + 120]]) * 2, s = pair[q] | pair[q + 1] << 8; if(skin[c] !== s) { skin[c] = s; changed++; } }
    }
    this.fresh = true; return changed;
  };
}
/** the same picture as text, for the sharp screen: 72 lines of 160 letters for each of three greys, two points above each other are one letter. Returns the lines that changed: [grey, line, text] */
function TextPicture() {
  const seen = new Uint8Array(144 * 40), seen4 = new Int32Array(seen.buffer), sent = new Array(216).fill(""), up = [], down = []; let first = true;
  // for each grey: 4 points above and 4 below -> 4 letters. Every letter must be as wide as the empty one
  const LETTER = ["\u00a0", "\u2584", "\u2580", "\u2588"], four = [1, 2, 3].map(g => { const bits = b => { let m = 0; for(let i = 0; i < 4; i++) if((b >> 6 - i * 2 & 3) >= g) m |= 8 >> i; return m; }; return Uint8Array.from({ length: 256 }, (_, b) => bits(b)); });
  const words = Array.from({ length: 256 }, (_, k) => { let s = ""; for(let i = 3; i >= 0; i--) s += LETTER[(k >> 4 + i & 1) << 1 | k >> i & 1]; return s; });
  this.forget = () => { first = true; };
  this.encode = function(pic) {
    const p4 = new Int32Array(pic.buffer), out = [];
    for(let l = 0; l < 72; l++) {
      const w = l * 20; let same = !first; for(let k = 0; k < 20 && same; k++) if(p4[w + k] !== seen4[w + k]) same = false; if(same) continue; for(let k = 0; k < 20; k++) seen4[w + k] = p4[w + k];
      for(let g = 0; g < 3; g++) { const t = four[g]; let s = ""; for(let i = 0, at = l * 80; i < 40; i++, at++) s += words[t[pic[at]] << 4 | t[pic[at + 40]]]; const id = g * 72 + l; if(first || sent[id] !== s) { sent[id] = s; out.push([g, l, s]); } }
    }
    first = false; return out;
  };
}

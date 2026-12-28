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

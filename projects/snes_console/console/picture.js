// From the picture of the console to the pieces of the TV. The TV has 64 x 56 cells of 4 x 4 points. Every cell is one flat model (the back): a color times one of 256 grey patterns.
// Where two different colors meet (letters, figures) that is not enough: there a second piece in front gets the other color and shows only some of the 16 points (512 masks).
// Nothing here knows the game: tv.js gives the result to the models, tests/picture.test.mjs paints it into a file.
const CW = 64, CH = 56, CELLS = CW * CH;

function Picture(patterns) {
  const backs = patterns.backs.map(h => Float32Array.from({ length: 16 }, (_, i) => parseInt(h.slice(i * 2, i * 2 + 2), 16) / 255)), masks = patterns.fronts, power = backs.map(g => g.reduce((s, v) => s + v * v, 0));
  const backOf = new Int16Array(65536 * 8).fill(-1), frontOf = new Int32Array(65536).fill(-1);          // which pattern fits best, looked up once and kept
  this.back = new Int32Array(CELLS); this.backSkin = new Int16Array(CELLS); this.front = new Int32Array(CELLS); this.frontSkin = new Int16Array(CELLS).fill(-1);      // the result: colors as 0xrrggbb, -1 = no piece in front
  const seen = new Int32Array(CELLS * 4), seenId = new Int32Array(224).fill(-2), seenBright = new Int16Array(224).fill(-1), litIn = new Int16Array(CH), P = new Int32Array(16), R = new Float32Array(16), G = new Float32Array(16), B = new Float32Array(16);
  this.maxFronts = 1400; this.fronts = 0; let need = 500, wanted = 0;
  const findBack = (mask, grey) => {
    const at = mask | grey << 16; if(backOf[at] >= 0) return backOf[at]; let best = 1e9, b = 0; const low = grey / 7;
    for(let k = 0; k < backs.length; k++) { const g = backs[k]; let d = 0; for(let i = 0; i < 16 && d < best; i++) { const e = g[i] - (mask >> i & 1 ? 1 : low); d += e * e; } if(d < best) { best = d; b = k; } } return backOf[at] = b;
  };
  const bits = n => { let c = 0; while(n) { n &= n - 1; c++; } return c; };
  const findFront = mask => { if(frontOf[mask] >= 0) return frontOf[mask]; let best = 99, b = 0; for(let k = 0; k < masks.length; k++) { const d = bits(mask ^ masks[k]); if(d < best) { best = d; b = k; } if(16 - d < best) { best = 16 - d; b = k; } } return frontOf[mask] = b; };          // more wrong than right: the colors change places
  const rgb = (r, g, b) => (r > 255 ? 255 : r + .5 | 0) << 16 | (g > 255 ? 255 : g + .5 | 0) << 8 | (b > 255 ? 255 : b + .5 | 0);

  // Working out a cell is slow (some hundred steps, and CS2 is slow at that), but the same tiles come again and again: what was worked out once is kept. byCode = by the numbers of the points, byColor = by their colors
  const byCode = new Map(), byColor = new Map(), keep = (map, key, v) => { if(map.size > 30000) map.clear(); map.set(key, v); return v; }; let h1 = 0, h2 = 0;
  const mix = v => { h1 = Math.imul(h1 ^ v, 0x01000193) + 0x3d | 0; h2 = Math.imul(h2 + v, 0x2545f491) ^ h2 >>> 13; }, key = () => (h1 >>> 0) * 2097152 + (h2 >>> 11);
  /** the 16 colors in P (15 bits, brightness above) -> one piece: back, skin. Two pieces: rest, front, mask, and gain = how much better that is */
  const workOut = function() {
    const first = P[0]; let flat = true; for(let i = 1; i < 16; i++) if(P[i] !== first) { flat = false; break; }
    if(flat) { const k = (first >> 15) * 255 / 465; return { back: rgb((first & 31) * k, (first >> 5 & 31) * k, (first >> 10 & 31) * k), skin: 0, gain: -1, rest: 0, front: 0, mask: 0 }; }
    let low = 1e9, high = -1, far = 0, away = -1;
    for(let i = 0; i < 16; i++) { const v = P[i], k = (v >> 15) * 255 / 465; R[i] = (v & 31) * k; G[i] = (v >> 5 & 31) * k; B[i] = (v >> 10 & 31) * k; const l = R[i] * .3 + G[i] * .59 + B[i] * .11; if(l < low) low = l; if(l > high) high = l; }
    // one piece: grey pattern by brightness, then the color that fits it best
    let mask = 0; const mid = (low + high) / 2; for(let i = 0; i < 16; i++) if(R[i] * .3 + G[i] * .59 + B[i] * .11 > mid) mask |= 1 << i;
    const skin = high > 0 ? findBack(mask, Math.round(low / high * 7)) : 0, g = backs[skin]; let r1 = 0, g1 = 0, b1 = 0; for(let i = 0; i < 16; i++) { r1 += g[i] * R[i]; g1 += g[i] * G[i]; b1 += g[i] * B[i]; } r1 = Math.min(255, r1 / power[skin]); g1 = Math.min(255, g1 / power[skin]); b1 = Math.min(255, b1 / power[skin]);
    let one = 0; for(let i = 0; i < 16; i++) one += (g[i] * r1 - R[i]) ** 2 + (g[i] * g1 - G[i]) ** 2 + (g[i] * b1 - B[i]) ** 2; const back = rgb(r1, g1, b1);
    if(one < 500 * 16 * .3) return { back, skin, gain: -1, rest: 0, front: 0, mask: 0 };
    // two pieces: the two colors that differ most, every point goes to the nearer one
    let a = 0; for(let i = 1; i < 16; i++) { const d = (R[i] - R[0]) ** 2 + (G[i] - G[0]) ** 2 + (B[i] - B[0]) ** 2; if(d > away) { away = d; a = i; } } away = -1; for(let i = 0; i < 16; i++) { const d = (R[i] - R[a]) ** 2 + (G[i] - G[a]) ** 2 + (B[i] - B[a]) ** 2; if(d > away) { away = d; far = i; } }
    let two = 0; for(let i = 0; i < 16; i++) if((R[i] - R[a]) ** 2 + (G[i] - G[a]) ** 2 + (B[i] - B[a]) ** 2 < (R[i] - R[far]) ** 2 + (G[i] - G[far]) ** 2 + (B[i] - B[far]) ** 2) two |= 1 << i;
    const f = findFront(two), m = masks[f]; let n = 0, r2 = 0, g2 = 0, b2 = 0, r3 = 0, g3 = 0, b3 = 0; for(let i = 0; i < 16; i++) if(m >> i & 1) { n++; r2 += R[i]; g2 += G[i]; b2 += B[i]; } else { r3 += R[i]; g3 += G[i]; b3 += B[i]; }
    r2 /= n; g2 /= n; b2 /= n; const o = 16 - n; r3 /= o; g3 /= o; b3 /= o; let e = 0; for(let i = 0; i < 16; i++) e += m >> i & 1 ? (R[i] - r2) ** 2 + (G[i] - g2) ** 2 + (B[i] - b2) ** 2 : (R[i] - r3) ** 2 + (G[i] - g3) ** 2 + (B[i] - b3) ** 2;
    return { back, skin, gain: (one - e) / 16, rest: rgb(r3, g3, b3), front: rgb(r2, g2, b2), mask: f };
  };

  /** p = the picture chip (code: a number per point, colorsOf: 256 colors per line, colorsId: same id = same colors, below 0 = never seen before). Returns how many cells were looked at again */
  this.encode = function(p) {
    this.shown = this.fresh = true;
    const { code, colorsOf, colorsId, bright, dirty } = p, code4 = new Int32Array(code.buffer); let changed = 0, lit = 0; wanted = 0;
    for(let cy = 0; cy < CH; cy++) {
      const y0 = cy * 4; if((dirty[y0] | dirty[y0 + 1] | dirty[y0 + 2] | dirty[y0 + 3]) === 0 && seenBright[y0] >= 0) { lit += litIn[cy]; wanted += litIn[cy]; continue; }
      let still = true, known = true; h1 = 7; h2 = 11; for(let y = y0; y < y0 + 4; y++) { dirty[y] = 0; if(colorsId[y] !== seenId[y] || bright[y] !== seenBright[y]) { still = false; seenId[y] = colorsId[y]; seenBright[y] = bright[y]; } if(colorsId[y] < 0) known = false; mix(colorsId[y]); mix(bright[y]); } const s1 = h1, s2 = h2, before = lit;
      for(let cx = 0; cx < CW; cx++) {
        const c = cy * CW + cx, at = c * 4, from = y0 * 64 + cx, w0 = code4[from], w1 = code4[from + 64], w2 = code4[from + 128], w3 = code4[from + 192];
        if(still && seen[at] === w0 && seen[at + 1] === w1 && seen[at + 2] === w2 && seen[at + 3] === w3) { if(this.frontSkin[c] >= 0) { lit++; wanted++; } continue; }
        seen[at] = w0; seen[at + 1] = w1; seen[at + 2] = w2; seen[at + 3] = w3; let v, name; if(known) { h1 = s1; h2 = s2; mix(w0); mix(w1); mix(w2); mix(w3); name = key(); v = byCode.get(name); }
        if(v === undefined) { h1 = 5; h2 = 3; for(let j = 0, i = 0; j < 4; j++) { const row = (y0 + j) * 256, l = bright[y0 + j] << 15; for(let x = cx * 4, end = x + 4; x < end; x++) { const q = colorsOf[row + code[row + x]] | l; P[i++] = q; mix(q); } } const other = key(); v = byColor.get(other) ?? keep(byColor, other, workOut()); if(known) keep(byCode, name, v); }
        const gain = v.gain; if(gain > 500) wanted++;
        if(gain < need || lit >= this.maxFronts) { if(this.back[c] !== v.back || this.backSkin[c] !== v.skin || this.frontSkin[c] >= 0) { changed++; this.back[c] = v.back; this.backSkin[c] = v.skin; this.frontSkin[c] = -1; } continue; }
        lit++; changed++; this.back[c] = v.rest; this.backSkin[c] = 0; this.front[c] = v.front; this.frontSkin[c] = v.mask;
      }
      litIn[cy] = lit - before;
    }
    this.fronts = lit; if(lit >= this.maxFronts * .98) need = Math.min(20000, need * 1.3); else if(lit < this.maxFronts * .85 && need > 500) need = Math.max(500, need * .9);       // too many wanted: only the cells that win most
    return changed;
  }
  this.forget = function() { this.shown = false; seenId.fill(-2); seenBright.fill(-1); this.frontSkin.fill(-1); }
}

// From the picture of the console to the pieces of the TV. The TV has 64 x 56 cells of 4 x 4 points. Every cell is one flat model (the back): a color times one of 256 grey patterns.
// Where two different colors meet (letters, figures) that is not enough: there a second piece in front gets the other color and shows only some of the 16 points (512 masks).
// Nothing here knows the game: tv.js gives the result to the models, tests/picture.test.mjs paints it into a file.
const CW = 64, CH = 56, CELLS = CW * CH;

function Picture(patterns) {
  const backs = patterns.backs.map(h => Float32Array.from({ length: 16 }, (_, i) => parseInt(h.slice(i * 2, i * 2 + 2), 16) / 255)), masks = patterns.fronts, power = backs.map(g => g.reduce((s, v) => s + v * v, 0));
  const backOf = new Int16Array(65536 * 8).fill(-1), frontOf = new Int32Array(65536).fill(-1);          // which pattern fits best, looked up once and kept
  this.back = new Int32Array(CELLS); this.backSkin = new Int16Array(CELLS); this.front = new Int32Array(CELLS); this.frontSkin = new Int16Array(CELLS).fill(-1);      // the result: colors as 0xrrggbb, -1 = no piece in front
  const seen = new Int32Array(256 * 224).fill(-1), R = new Float32Array(16), G = new Float32Array(16), B = new Float32Array(16);
  this.maxFronts = 1400; this.fronts = 0; let need = 500, wanted = 0;
  const findBack = (mask, grey) => {
    const at = mask | grey << 16; if(backOf[at] >= 0) return backOf[at]; let best = 1e9, b = 0; const low = grey / 7;
    for(let k = 0; k < backs.length; k++) { const g = backs[k]; let d = 0; for(let i = 0; i < 16 && d < best; i++) { const e = g[i] - (mask >> i & 1 ? 1 : low); d += e * e; } if(d < best) { best = d; b = k; } } return backOf[at] = b;
  };
  const bits = n => { let c = 0; while(n) { n &= n - 1; c++; } return c; };
  const findFront = mask => { if(frontOf[mask] >= 0) return frontOf[mask]; let best = 99, b = 0; for(let k = 0; k < masks.length; k++) { const d = bits(mask ^ masks[k]); if(d < best) { best = d; b = k; } if(16 - d < best) { best = 16 - d; b = k; } } return frontOf[mask] = b; };          // more wrong than right: the colors change places
  const rgb = (r, g, b) => (r > 255 ? 255 : r + .5 | 0) << 16 | (g > 255 ? 255 : g + .5 | 0) << 8 | (b > 255 ? 255 : b + .5 | 0);

  /** out = colors with 15 bits, bright = 0-15 per line. Returns how many cells were looked at again */
  this.encode = function(out, bright) {
    let changed = 0; wanted = 0; let lit = 0;
    for(let cy = 0; cy < CH; cy++) for(let cx = 0; cx < CW; cx++) {
      const c = cy * CW + cx; let same = true, flat = true, first = 0;
      for(let j = 0; j < 4; j++) { const y = cy * 4 + j, l = bright[y] << 15; let at = y * 256 + cx * 4; for(let i = 0; i < 4; i++, at++) { const v = out[at] | l; if(seen[at] !== v) { seen[at] = v; same = false; } if(i + j === 0) first = v; else if(v !== first) flat = false; } }
      if(same) { if(this.frontSkin[c] >= 0) { lit++; wanted++; } continue; } changed++;
      if(flat) { const k = (first >> 15) * 255 / 465; this.back[c] = rgb((first & 31) * k, (first >> 5 & 31) * k, (first >> 10 & 31) * k); this.backSkin[c] = 0; this.frontSkin[c] = -1; continue; }
      let low = 1e9, high = -1, far = 0, away = -1;
      for(let i = 0; i < 16; i++) { const v = seen[(cy * 4 + (i >> 2)) * 256 + cx * 4 + (i & 3)], k = (v >> 15) * 255 / 465; R[i] = (v & 31) * k; G[i] = (v >> 5 & 31) * k; B[i] = (v >> 10 & 31) * k; const l = R[i] * .3 + G[i] * .59 + B[i] * .11; if(l < low) low = l; if(l > high) high = l; }
      // one piece: grey pattern by brightness, then the color that fits it best
      let mask = 0; const mid = (low + high) / 2; for(let i = 0; i < 16; i++) if(R[i] * .3 + G[i] * .59 + B[i] * .11 > mid) mask |= 1 << i;
      const skin = high > 0 ? findBack(mask, Math.round(low / high * 7)) : 0, g = backs[skin]; let r1 = 0, g1 = 0, b1 = 0; for(let i = 0; i < 16; i++) { r1 += g[i] * R[i]; g1 += g[i] * G[i]; b1 += g[i] * B[i]; } r1 = Math.min(255, r1 / power[skin]); g1 = Math.min(255, g1 / power[skin]); b1 = Math.min(255, b1 / power[skin]);
      let one = 0; for(let i = 0; i < 16; i++) one += (g[i] * r1 - R[i]) ** 2 + (g[i] * g1 - G[i]) ** 2 + (g[i] * b1 - B[i]) ** 2; this.back[c] = rgb(r1, g1, b1); this.backSkin[c] = skin;
      if(one < 500 * 16 * .3) { this.frontSkin[c] = -1; continue; }
      // two pieces: the two colors that differ most, every point goes to the nearer one
      let a = 0; for(let i = 1; i < 16; i++) { const d = (R[i] - R[0]) ** 2 + (G[i] - G[0]) ** 2 + (B[i] - B[0]) ** 2; if(d > away) { away = d; a = i; } } away = -1; for(let i = 0; i < 16; i++) { const d = (R[i] - R[a]) ** 2 + (G[i] - G[a]) ** 2 + (B[i] - B[a]) ** 2; if(d > away) { away = d; far = i; } }
      let two = 0; for(let i = 0; i < 16; i++) if((R[i] - R[a]) ** 2 + (G[i] - G[a]) ** 2 + (B[i] - B[a]) ** 2 < (R[i] - R[far]) ** 2 + (G[i] - G[far]) ** 2 + (B[i] - B[far]) ** 2) two |= 1 << i;
      const f = findFront(two), m = masks[f]; let n = 0, r2 = 0, g2 = 0, b2 = 0, r3 = 0, g3 = 0, b3 = 0; for(let i = 0; i < 16; i++) if(m >> i & 1) { n++; r2 += R[i]; g2 += G[i]; b2 += B[i]; } else { r3 += R[i]; g3 += G[i]; b3 += B[i]; }
      r2 /= n; g2 /= n; b2 /= n; const o = 16 - n; r3 /= o; g3 /= o; b3 /= o; let e = 0; for(let i = 0; i < 16; i++) e += m >> i & 1 ? (R[i] - r2) ** 2 + (G[i] - g2) ** 2 + (B[i] - b2) ** 2 : (R[i] - r3) ** 2 + (G[i] - g3) ** 2 + (B[i] - b3) ** 2;
      const gain = (one - e) / 16; if(gain < need) { if(gain > 500) wanted++; this.frontSkin[c] = -1; continue; } wanted++; if(lit >= this.maxFronts) { this.frontSkin[c] = -1; continue; }
      lit++; this.back[c] = rgb(r3, g3, b3); this.backSkin[c] = 0; this.front[c] = rgb(r2, g2, b2); this.frontSkin[c] = f;
    }
    this.fronts = lit; if(lit >= this.maxFronts * .98) need = Math.min(20000, need * 1.3); else if(lit < this.maxFronts * .85 && need > 500) need = Math.max(500, need * .9);       // too many wanted: only the cells that win most
    return changed;
  }
  this.forget = function() { seen.fill(-1); this.frontSkin.fill(-1); }
}

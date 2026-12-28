// From the picture of the Game Boy Color to the pieces of the screen. The screen has 40 x 36 cells of 4 x 4 points. Every cell is two flat models: a plain one (the back) and close in front of it one with a pattern (skin). A script can give each one color.
// The pattern says for each point: 0 = see through to the back, 1 = the color of the front, 2 and 3 = the same darker. So a cell can show two free colors and two shades: ground, figure and its dark outline. A color is a cheap message in CS2, another skin an expensive one (measured with the SNES console), so there is only one skin per cell.
// Nothing here knows the game: screen.js sends the result, tests/picture.test.mjs paints it into a file.
const CW = 40, CH = 36, CELLS = CW * CH, SHADE = [0, 1, .55, .2], MANY = 1 << 15, CHOICES = 4, KEEP = 40000, CALM = 60;
/** patterns = 16 numbers per pattern as text. first: 8 points -> the most similar half, pair: two halves -> the 4 best patterns (make_patterns.mjs) */
function Picture(patterns, first, pair) {
  const me = this;
  const K = patterns.length, level = new Uint8Array(K * 16), power = new Float32Array(K), plain = new Uint8Array(K); patterns.forEach((p, k) => { plain[k] = 1; for(let i = 0; i < 16; i++) { const l = +p[i]; level[k * 16 + i] = l; power[k] += SHADE[l] ** 2; if(l > 1) plain[k] = 0; } });
  const skin = this.skin = new Int16Array(CELLS), back = this.back = new Int32Array(CELLS), front = this.front = new Int32Array(CELLS), seen = new Int32Array(CELLS * 4).fill(-1), seenLine = new Int32Array(144).fill(-1); this.fresh = true; this.worked = this.moving = 0;          // moving = changed cells per picture, about the last ten
  const FIVE = Int32Array.from({ length: 32 }, (_, i) => i << 3 | i >> 2), P = new Int32Array(16), L = this.levels = new Uint8Array(16), num = new Int32Array(16), D = new Int32Array(16), N = new Int32Array(16), R = new Float32Array(16), G = new Float32Array(16), B = new Float32Array(16), to = new Uint8Array(16), rank = new Int32Array(16);
  /** the points in p (15 bits) -> how many different colors, and the two best pairs of a background and a figure. Works with the few different colors, not with the 16 points */
  const sort = p => {
    let n = 0; for(let i = 0; i < 16; i++) { const c = p[i]; let k = 0; while(k < n && D[k] !== c) k++; if(k === n) { D[n] = c; N[n++] = 0; R[k] = FIVE[c & 31]; G[k] = FIVE[c >> 5 & 31]; B[k] = FIVE[c >> 10 & 31]; } N[k]++; num[i] = k; } if(n === 1) return 1;
    for(let i = 0; i < n; i++) { let j = i; while(j > 0 && N[rank[j - 1]] < N[i]) { rank[j] = rank[j - 1]; j--; } rank[j] = i; } const top = n > 4 ? 4 : n; let best = 1e12, next = 1e12; b1 = b2 = f1 = f2 = 0;          // the background is the color with the most points, unless another choice is better
    for(let x = 0; x < top; x++) for(let y = 0; y < top; y++) if(x !== y) { const b = rank[x], f = rank[y]; let e = 0; for(let k = 0; k < n && e < next; k++) if(k !== b && k !== f) e += N[k] * near(k, b, f); if(e < best) { next = best; b2 = b1; f2 = f1; best = e; b1 = b; f1 = f; } else if(e < next) { next = e; b2 = b; f2 = f; } } return n;
  };
  /** what each point should be with this pair -> L */
  const level16 = (n, b, f) => { for(let k = 0; k < n; k++) if(k === b) to[k] = 0; else if(k === f) to[k] = 1; else { near(k, b, f); to[k] = which; } for(let i = 0; i < 16; i++) L[i] = to[num[i]]; };
  this.plan = p => { const n = sort(p); if(n > 1) level16(n, b1, f1); return n > 1; };
  let which = 0, b1 = 0, b2 = 0, f1 = 0, f2 = 0; const near = (k, b, f) => {
    const r = R[k], g = G[k], u = B[k]; let a = r - R[b], c = g - G[b], d = u - B[b], best = a * a * 2 + c * c * 4 + d * d; which = 0; for(let l = 1; l < 4; l++) { const s = SHADE[l]; a = r - R[f] * s; c = g - G[f] * s; d = u - B[f] * s; const e = a * a * 2 + c * c * 4 + d * d; if(e < best) { best = e; which = l; } } return best;
  };
  // what was worked out once is kept, the same tiles come again and again. byCode = by the numbers of the points and the colors of their lines, byColor = by their colors
  let byCode = new Map(), byColor = new Map(), used = 1, least = 0; const kSkin = new Int16Array(MANY), kBack = new Int32Array(MANY), kFront = new Int32Array(MANY), kError = new Float32Array(MANY), T = [0, 1, 2, 3].map(() => new Int32Array(16));
  /** pattern s with the two colors that fit it best: better than the one so far? n = number of colors in this cell */
  function tryOne(at, s, n) {
    const [t0, t1, t2, t3] = T; for(let k = 0; k < n; k++) t0[k] = t1[k] = t2[k] = t3[k] = 0; for(let i = 0, l = s * 16; i < 16; i++, l++) T[level[l]][num[i]]++; let n0 = 0, r0 = 0, g0 = 0, u0 = 0, r = 0, g = 0, u = 0, e = 0; const o = 1 / (power[s] || 1);
    for(let k = 0; k < n; k++) { const a = t0[k], w = t1[k] + t2[k] * SHADE[2] + t3[k] * SHADE[3]; if(a) { n0 += a; r0 += R[k] * a; g0 += G[k] * a; u0 += B[k] * a; } if(w) { r += R[k] * w; g += G[k] * w; u += B[k] * w; } } if(n0) { r0 /= n0; g0 /= n0; u0 /= n0; } r *= o; g *= o; u *= o; if(r > 255) r = 255; if(g > 255) g = 255; if(u > 255) u = 255;
    for(let l = 0; l < 4; l++) { const t = T[l], v = SHADE[l], x = l ? r * v : r0, y = l ? g * v : g0, z = l ? u * v : u0; for(let k = 0; k < n; k++) if(t[k]) { const a = R[k] - x, b = G[k] - y, c = B[k] - z; e += t[k] * (a * a * 2 + b * b * 4 + c * c); } }
    if(e < least) { least = e; kSkin[at] = s; kBack[at] = (r0 + .5 | 0) << 16 | (g0 + .5 | 0) << 8 | u0 + .5; kFront[at] = (r + .5 | 0) << 16 | (g + .5 | 0) << 8 | u + .5; }
  }
  /** the 16 points in P -> a new place in the store */
  function workOut() {
    const at = used++, n = sort(P); me.worked++; if(n === 1) { kSkin[at] = kError[at] = 0; kBack[at] = kFront[at] = R[0] << 16 | G[0] << 8 | B[0]; return at; } least = 1e12;
    for(let way = 0; way < 2 && least > 0; way++) { level16(n, way ? b2 : b1, way ? f2 : f1); let a = 0, b = 0; for(let i = 0; i < 8; i++) { a = a << 2 | L[i]; b = b << 2 | L[i + 8]; } const q = (first[a] << 8 | first[b]) * CHOICES * 2; for(let i = 0; i < CHOICES && least > 0; i++) tryOne(at, pair[q + i * 2] | pair[q + i * 2 + 1] << 8, n); }
    kError[at] = least; return at;
  }
  // The skin is what costs CS2. So a cell keeps the one it has when that is nearly as good with other colors: byKeep = place in the store and skin -> place of the same cell with that skin, 0 = not good enough. When the picture is calm again, the best ones come (kept)
  let byKeep = new Map(); const kept = new Uint8Array(CELLS), best = new Int16Array(CELLS), bestBack = new Int32Array(CELLS), bestFront = new Int32Array(CELLS);
  function keepSkin(at, s) { const name = at * 1024 + s; let k = byKeep.get(name); if(k === undefined) { const n = sort(P); k = used; kSkin[k] = -1; least = kError[at] + KEEP; tryOne(k, s, n); if(kSkin[k] === s) used++; else k = 0; byKeep.set(name, k); } return k; }
  const colorsAt = (g, c) => { const y = (c / 40 | 0) * 4, x = y * 40 + c % 40; for(let j = 0, i = 0; j < 4; j++) { const line = (y + j) * 64, v = g.pic[x + j * 40]; for(let z = 0; z < 32; z += 8) P[i++] = g.colors[line + (v >> z & 63)]; } };
  this.cell = p => { P.set(p); const at = workOut(); return [kSkin[at], kBack[at], kFront[at]]; };
  /** g = the Game Boy: pic has 4 points per number, colors the 64 colors of every line. Returns how many cells were looked at again */
  this.encode = function(g) {
    const { pic, colors, palettes } = g; let changed = 0; if(used > MANY - 3000) { byCode = new Map(); byColor = new Map(); byKeep = new Map(); used = 1; }
    for(let r = 0, c = 0; r < CH; r++) {
      const y = r * 4, l0 = palettes[y], l1 = palettes[y + 1], l2 = palettes[y + 2], l3 = palettes[y + 3], still = seenLine[y] === l0 && seenLine[y + 1] === l1 && seenLine[y + 2] === l2 && seenLine[y + 3] === l3, w = y * 40, one = l0 === l1 && l0 === l2 && l0 === l3; if(!still) { seenLine[y] = l0; seenLine[y + 1] = l1; seenLine[y + 2] = l2; seenLine[y + 3] = l3; }
      const u1 = Math.imul(Math.imul(Math.imul(l0, 31) + l1, 31) + l2, 31) + l3 | 0;
      for(let x = w, end = w + 40; x < end; x++, c++) {
        const a = pic[x], b = pic[x + 40], d = pic[x + 80], e = pic[x + 120], q = c * 4; if(still && seen[q] === a && seen[q + 1] === b && seen[q + 2] === d && seen[q + 3] === e) continue; seen[q] = a; seen[q + 1] = b; seen[q + 2] = d; seen[q + 3] = e; let at;
        if(one && a === b && a === d && a === e && (a & 255) * 0x1010101 === a) { const v = colors[y * 64 + (a & 255)], t = FIVE[v & 31] << 16 | FIVE[v >> 5 & 31] << 8 | FIVE[v >> 10 & 31]; kept[c] = 0; if(back[c] !== t || front[c] !== t) changed++; back[c] = front[c] = t; if(plain[skin[c]] === 0) skin[c] = 0; continue; }          // all the same color: every pattern without shades will do
        let h = Math.imul(a ^ u1, 0x9e3779b1), k = Math.imul(a + u1, 0x85ebca6b); h = Math.imul(h ^ h >>> 15 ^ b, 0x9e3779b1); k = Math.imul(k ^ k >>> 13, 0x2545f491) + b | 0; h = Math.imul(h ^ h >>> 15 ^ d, 0x9e3779b1); k = Math.imul(k ^ k >>> 13, 0x2545f491) + d | 0; h = Math.imul(h ^ h >>> 15 ^ e, 0x9e3779b1); k = Math.imul(k ^ k >>> 13, 0x2545f491) + e | 0;
        const name = (h >>> 0) * 1048576 + (k >>> 12); at = byCode.get(name);
        if(at === undefined) {
          h = k = 7; for(let j = 0, i = 0; j < 4; j++) { const line = (y + j) * 64, v = pic[x + j * 40]; for(let z = 0; z < 32; z += 8) { const m = colors[line + (v >> z & 63)]; P[i++] = m; h = Math.imul(h ^ m, 0x9e3779b1); h ^= h >>> 15; k = Math.imul(k + m, 0x2545f491) ^ k >>> 13; } }
          const other = (h >>> 0) * 1048576 + (k >>> 12); at = byColor.get(other); if(at === undefined) { at = workOut(); byColor.set(other, at); } byCode.set(name, at);
          if(byCode.size > MANY * 2) byCode = new Map();
        }
        changed++; kept[c] = 0; if(kBack[at] === kFront[at] && plain[skin[c]] !== 0) { back[c] = front[c] = kBack[at]; continue; }
        if(kSkin[at] !== skin[c]) { const name = at * 1024 + skin[c]; let k = byKeep.get(name); if(k === undefined) { colorsAt(g, c); k = keepSkin(at, skin[c]); } if(k !== 0) { kept[c] = 1; best[c] = kSkin[at]; bestBack[c] = kBack[at]; bestFront[c] = kFront[at]; back[c] = kBack[k]; front[c] = kFront[k]; continue; } }
        back[c] = kBack[at]; front[c] = kFront[at]; skin[c] = kSkin[at];
      }
    }
    this.moving += (changed - this.moving) * .2; if(changed < CALM) this.settle(); this.fresh = true; return changed;
  };
  /** the best skins for some of the cells that kept another one. Returns how many */
  this.settle = function() { let n = 0; for(let c = 0; c < CELLS && n < CALM; c++) if(kept[c] !== 0) { kept[c] = 0; skin[c] = best[c]; back[c] = bestBack[c]; front[c] = bestFront[c]; n++; } return n; };
}
/** Games of the first Game Boy in grey or green: one piece per cell is enough, as in projects/gameboy_console. The back shows one of the 1024 patterns in four greys of that map (skin 0 is all white), the front is switched off. first, pair = the tables of that map */
function GreyPicture(first, pair) {
  const skin = this.skin = new Int16Array(CELLS), seen = new Int32Array(144 * 40).fill(-1); this.fresh = true; this.moving = 0; const four = v => (v & 3) << 6 | (v >> 8 & 3) << 4 | (v >> 16 & 3) << 2 | v >> 24 & 3;
  this.encode = function(g) {
    const pic = g.pic; let changed = 0;
    for(let r = 0, c = 0; r < CH; r++) for(let x = r * 160, end = x + 40; x < end; x++, c++) {
      const a = pic[x], b = pic[x + 40], d = pic[x + 80], e = pic[x + 120]; if(seen[x] === a && seen[x + 40] === b && seen[x + 80] === d && seen[x + 120] === e) continue; seen[x] = a; seen[x + 40] = b; seen[x + 80] = d; seen[x + 120] = e;
      const q = (first[four(a) << 8 | four(b)] << 8 | first[four(d) << 8 | four(e)]) * 2, s = pair[q] | pair[q + 1] << 8; if(skin[c] !== s) { skin[c] = s; changed++; }
    }
    this.moving += (changed - this.moving) * .2; this.fresh = true; return changed;
  };
}

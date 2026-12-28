// Chooses the 4 x 4 patterns that the pieces of the TV can show. Writes patterns.json. Only needed again when the number of patterns changes:   node make_patterns.mjs
// backs: 256 grey pictures (hex per point), the script gives the color. fronts: 512 masks (bit 0 = top left), the piece in front shows only these points.
// They are learned from pictures made here: the own cartridge, its letters at every place, simple shapes. No pictures of games.
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url"; import { build, FONT } from "../cartridge/star_catch.mjs"; import { Snes } from "../tests/load.mjs";
const HERE = path.dirname(fileURLToPath(import.meta.url)), W = 256, H = 224, BACKS = 256, FRONTS = 512;
let seed = 7; const rnd = () => { seed = (seed * 1103515245 + 12345) >>> 0; return (seed >>> 8) / 2 ** 24; };
const greys = new Map(), masks = new Map(), add = (m, k, n) => m.set(k, (m.get(k) ?? 0) + n);
function learn(light) {
  for(let y = 0; y < H; y += 4) for(let x = 0; x < W; x += 4) {
    const v = []; for(let j = 0; j < 4; j++) for(let i = 0; i < 4; i++) v.push(light[(y + j) * W + x + i]); const top = Math.max(...v), low = Math.min(...v); if(top - low < .06) continue;
    const mid = (top + low) / 2, grey = Math.round(low / top * 7); add(greys, v.map(l => l > mid ? 7 : grey).join(""), 1); let m = 0; v.forEach((l, i) => { if(l > mid) m |= 1 << i; }); add(masks, m & 1 ? ~m & 0xffff : m, 1);
  }
}
const s = new Snes(build()); for(let i = 0; i < 30; i++) s.runFrame(true);
for(let k = 0; k < 24; k++) { s.pads[0] = [0x100, 0x400, 0x200, 0x800][k & 3]; for(let i = 0; i < 7; i++) s.runFrame(true); learn(Float32Array.from({ length: W * H }, (_, i) => { const c = s.ppu.out[i]; return ((c & 31) * .3 + (c >> 5 & 31) * .59 + (c >> 10 & 31) * .11) / 31; })); }
const letters = Object.values(FONT).map(t => t.match(/../g).map(h => parseInt(h, 16)));
for(let k = 0; k < 40; k++) {
  const im = new Float32Array(W * H).fill([0, .3, .5, .75][k & 3]), dot = (x, y, v) => { if(x >= 0 && x < W && y >= 0 && y < H) im[y * W + x] = v; };
  if(k % 2) for(let n = 0; n < 700; n++) {
    const g = letters[rnd() * letters.length | 0], x0 = rnd() * 250 | 0, y0 = rnd() * 216 | 0, c = rnd() < .7 ? 1 : .6; for(const shade of k % 4 === 1 ? [1, 0] : [0]) for(let y = 0; y < 7; y++) for(let x = 0; x < 5; x++) if(g[y] >> (4 - x) & 1) dot(x0 + x + shade, y0 + y + shade, shade ? 0 : c);
  } else for(let n = 0; n < 160; n++) {
    const kind = rnd() * 4 | 0, c = rnd(), cx = rnd() * W, cy = rnd() * H, r = 2 + rnd() * 16, a = rnd() * 7, sa = Math.sin(a), ca = Math.cos(a), thick = 1 + rnd() * 6;
    for(let y = Math.floor(cy - r - 2); y < cy + r + 2; y++) for(let x = Math.floor(cx - r - 2); x < cx + r + 2; x++) {
      const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy);
      if(kind === 0) { if(d < r) dot(x, y, d > r - 1.2 ? 0 : c); } else if(kind === 1) { if(Math.abs(dx * ca + dy * sa) < thick / 2 && d < r) dot(x, y, c); } else if(kind === 2) { if(Math.abs(dx) < r && Math.abs(dy) < thick) dot(x, y, Math.abs(dy) > thick - 1 ? 0 : c); } else if(d < r) dot(x, y, x + y & 1 ? c : c * .6);
    }
  }
  learn(im);
}
/** the usual way to find K typical ones: put every one to its nearest, take the middle, again */
function cluster(points, K) {
  const c = points.slice(0, K).map(p => Float64Array.from(p.v));
  for(let round = 0; round < 8; round++) {
    const sum = c.map(() => new Float64Array(17)); for(const p of points) { let b = 0, best = 1e9; for(let k = 0; k < K; k++) { let d = 0; for(let i = 0; i < 16; i++) d += (p.v[i] - c[k][i]) ** 2; if(d < best) { best = d; b = k; } } for(let i = 0; i < 16; i++) sum[b][i] += p.v[i] * p.n; sum[b][16] += p.n; }
    for(let k = 0; k < K; k++) if(sum[k][16]) for(let i = 0; i < 16; i++) c[k][i] = sum[k][i] / sum[k][16];
  }
  return c;
}
const often = m => [...m].sort((a, b) => b[1] - a[1]), backs = cluster(often(greys).map(([k, n]) => ({ v: [...k].map(d => d / 7), n })), BACKS - 1).map(v => { const top = Math.max(...v); return [...v].map(l => Math.round(l / top * 255).toString(16).padStart(2, "0")).join(""); });
const list = often(masks), fronts = [...new Set([...list.slice(0, 200).map(l => l[0]), ...cluster(list.map(([k, n]) => ({ v: Array.from({ length: 16 }, (_, i) => k >> i & 1), n })), FRONTS).map(v => v.reduce((m, l, i) => m | (l > .5 ? 1 << i : 0), 0)), ...list.map(l => l[0])])].filter(m => m && m !== 0xffff).slice(0, FRONTS)
  .map(m => m.toString(2).replaceAll("0", "").length > 8 ? ~m & 0xffff : m);          // the piece in front is always the smaller part: at its edges a hair of the piece behind shows, and that must be the color of the surroundings
fs.writeFileSync(path.join(HERE, "patterns.json"), JSON.stringify({ backs: ["ff".repeat(16), ...backs], fronts }) + "\n"); console.log(`${greys.size} different grey pictures -> ${backs.length + 1}, ${masks.size} masks -> ${fronts.length}`);

// Does vis hide something that a player can see? Random pairs of points with a free line in the original BSP must be visible in the compiled map.
// [WHOLE=1] node tools/vis_check.mjs MAP.bsp MAP.vpk [CAMERAS]     WHOLE=1 for every map but Arcade
import { readFileSync } from "node:fs";
const b = readFileSync(process.argv[2]), lump = (i) => b.subarray(b.readInt32LE(8 + 16 * i), b.readInt32LE(8 + 16 * i) + b.readInt32LE(12 + 16 * i)), LS = b.readInt32LE(16 + 160) === 0 ? 56 : 32;
const pl = lump(1), nd = lump(5), lf = lump(10), P = new Float64Array(pl.length / 5), C = new Int32Array(nd.length / 32 * 3), solid = new Uint8Array(lf.length / LS), head = lump(14).readInt32LE(36);
for (let i = 0; i < pl.length / 20; i++) for (let k = 0; k < 4; k++) P[i * 4 + k] = pl.readFloatLE(i * 20 + k * 4);
for (let i = 0; i < nd.length / 32; i++) for (let k = 0; k < 3; k++) C[i * 3 + k] = nd.readInt32LE(i * 32 + k * 4);
for (let i = 0; i < solid.length; i++) solid[i] = lf.readInt32LE(i * LS) & 1;
const side = (n, p) => { const q = C[n * 3] * 4; return P[q] * p[0] + P[q + 1] * p[1] + P[q + 2] * p[2] - P[q + 3]; };
const isSolid = (p) => { let n = head; while (n >= 0) n = C[n * 3 + (side(n, p) >= 0 ? 1 : 2)]; return solid[-n - 1]; };
function blocked(n, a, c) { while (n >= 0) { const s = side(n, a), t = side(n, c); if (s >= 0 && t >= 0) n = C[n * 3 + 1]; else if (s < 0 && t < 0) n = C[n * 3 + 2]; else { const f = s / (s - t), m = a.map((v, k) => v + (c[k] - v) * f), x = s >= 0 ? 1 : 2; if (blocked(C[n * 3 + x], a, m)) return true; a = m; n = C[n * 3 + 3 - x]; } } return solid[-n - 1] === 1; }
// ---- the vpk and the vis resource
const v = readFileSync(process.argv[3]); let p = v.readUInt32LE(4) === 2 ? 28 : 12; const tree = p + v.readUInt32LE(8); let w; const z = () => { const e = v.indexOf(0, p), s = v.toString("latin1", p, e); p = e + 1; return s; };
for (let x; (x = z());) while (z()) while (z()) { const pre = v.readUInt16LE(p + 4), off = v.readUInt32LE(p + 8), size = v.readUInt32LE(p + 12); if (x === "vvis_c") w = Buffer.concat([v.subarray(p + 18, p + 18 + pre), v.subarray(tree + off, tree + off + size)]); p += 18 + pre; }
const blk = {}; for (let i = 0, o = 8 + w.readUInt32LE(8); i < w.readUInt32LE(12); i++, o += 12) blk[w.toString("latin1", o, o + 4)] = w.subarray(o + 4 + w.readUInt32LE(o + 4), o + 4 + w.readUInt32LE(o + 4) + w.readUInt32LE(o + 8));
function lz4(s, n) { const d = Buffer.alloc(n); let i = 0, o = 0; while (i < s.length) { const t = s[i++]; let l = t >> 4; if (l === 15) { let c; do l += c = s[i++]; while (c === 255); } s.copy(d, o, i, i + l); i += l; o += l; if (i >= s.length) break; const r = s.readUInt16LE(i); i += 2; let m = (t & 15) + 4; if (m === 19) { let c; do m += c = s[i++]; while (c === 255); } while (m--) { d[o] = d[o - r]; o++; } } if (o !== n) throw Error("lz4 " + o + " " + n); return d; }
const D = blk.DATA, h = []; for (let i = 0; i < 120; i += 4) h.push(D.readUInt32LE(i)); const [u1, c1, u2, c2] = h.slice(18, 22); const B2 = lz4(D.subarray(120 + c1, 120 + c1 + c2), u2), B1 = lz4(D.subarray(120, 120 + c1), u1);
const X = blk.VXVS, ints = []; for (const B of [B1, B2]) for (let i = 0; i + 4 <= B.length; i += 4) ints.push(B.readInt32LE(i));
let box; for (let i = B1.length - 24; i >= 0 && !box; i--) { const q = [...Array(6)].map((_, k) => B1.readFloatLE(i + k * 4)); if (q.every((t) => Math.abs(t) > 7 && Math.abs(t) < 1e6 && t % 1 === 0) && q[3] > q[0] && q[4] > q[1] && q[5] > q[2]) box = q; }
console.log("bounds", box);
const cnt = []; for (let i = 0, o = 0; i < ints.length && cnt.length < 5; i++) { const z = [8, 8, 8, 2, 8][cnt.length], t = ints[i]; if (t > 256 && t < 3e6 && t !== 4096 && t !== 512 && ints.includes(o + t * z)) { cnt.push(t); o += t * z; } } // sizes of the blocks
const [nN, nR, nL, nE, nM] = cnt; console.log("blocks", cnt.join(" "));
const oR = nN * 8, oM = oR + nR * 8 + nL * 8 + nE * 2, oV = oM + nM * 8, ROW = 512, rows = (X.length - oV) / ROW; console.log("rows", rows);
const leaf = (q) => { let n = 0, lo = box.slice(0, 3), hi = box.slice(3, 6); if (q.some((t, k) => t < lo[k] || t > hi[k])) return; while (!(X.readUInt32LE(n * 8) & 1)) { let o = 0; for (let k = 0; k < 3; k++) { const m = (lo[k] + hi[k]) / 2; if (q[k] >= m) { o |= 1 << k; lo[k] = m; } else hi[k] = m; } n = (X.readUInt32LE(n * 8) >>> 1) + o; } return { n, lo, hi }; };
function clusters(q) { const l = leaf(q); if (!l) return []; const c = q.map((t, k) => Math.min(3, Math.floor((t - l.lo[k]) / (l.hi[k] - l.lo[k]) * 4))), bit = c[0] + 4 * c[1] + 16 * c[2], out = []; const s = X.readUInt32LE(l.n * 8) >>> 1, n = X[l.n * 8 + 4]; for (let r = s; r < s + n; r++) { const o = oR + r * 8, a = X.readUInt16LE(o) & 0x7fff, m = X[o + 5] | X[o + 6] << 8 | X[o + 7] << 16; if (X[oM + m * 8 + (bit >> 3)] >> (bit & 7) & 1) out.push(a); } return out; }
let seed = 7; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647, open = []; // points inside the rooms, one place in the grid at a time so shafts do not take over
const ALL = process.env.WHOLE, H = lump(14), F = (o) => Math.round(H.readFloatLE(o)); // WHOLE=1: the box of the .bsp itself. Without it: Arcade
const lo = ALL ? [F(0), F(4), F(8)] : [-4554, -6784, -16104], hi = ALL ? [F(12), F(16), F(20)] : [6016, 7200, 16032], reg = new Map(); for (let t = 0; t < 6e6 && open.length < 60000; t++) { const q = lo.map((l, k) => (!ALL && k === 2 && t % 8 ? -2800 + rnd() * 4800 : l + rnd() * (hi[k] - l))); if (!isSolid(q)) open.push(q); }
const N = +process.argv[4] || 3000; let pairs = 0, bad = 0, none = 0, frac = 0, cams = 0, tnone = 0; const worst = new Map(), hid = [];
for (let i = 0; i < N; i++) {
    const a = open[Math.floor(rnd() * open.length)], ca = clusters(a); if (!ca.length) { none++; continue; } const row = new Uint8Array(ROW); for (const c of ca) for (let k = 0; k < ROW; k++) row[k] |= X[oV + c * ROW + k];
    let f = 0; for (let c = 0; c < 4096; c++) f += row[c >> 3] >> (c & 7) & 1; frac += f / 4096; cams++;
    for (let j = 0; j < 400; j++) { const q = open[Math.floor(rnd() * open.length)]; if (blocked(head, a, q)) continue; pairs++; // the game asks for a box: a player is 32 x 32 x 72
        let see = false, any = false; for (const d of [[0, 0, 0], [16, 16, 0], [-16, -16, 0], [16, -16, 0], [-16, 16, 0], [0, 0, 36], [0, 0, -36]]) for (const c of clusters(q.map((t, k) => t + d[k]))) { any = true; if (row[c >> 3] >> (c & 7) & 1) see = true; }
        if (!any) tnone++; else if (!see) { bad++; const k = a.map((t) => Math.round(t / 512) * 512).join(); worst.set(k, (worst.get(k) || 0) + 1); hid.push([a, q].map((r) => r.map(Math.round).join(" ")).join("  ->  ")); } }
}
console.log("points in rooms", open.length, "| cameras", cams, "without vis data (game draws all)", none, "| average part of the map drawn", (frac / cams * 100).toFixed(1) + "%");
console.log("pairs with a free line", pairs, "| wrongly hidden", bad, (bad / pairs * 100).toFixed(3) + "%", "| target without data", tnone); console.log([...worst].sort((x, y) => y[1] - x[1]).slice(0, 8), hid.slice(0, 40));

// Boxes that lie completely inside solid space of the original map, for vis. The solid space comes from the BSP tree of the .bsp itself.
// node tools/bsp_solid_boxes.mjs MAP.bsp OUT.json [CELL]     CELL 32 or 16. The grid is the size of the map (Arcade had LO -5120 -7168 -16640, HI 6656 7680 16640)
import { readFileSync, writeFileSync } from "node:fs";
const b = readFileSync(process.argv[2]), lump = (i) => { const o = b.readInt32LE(8 + 16 * i), n = b.readInt32LE(12 + 16 * i), v = b.readInt32LE(16 + 16 * i); return { d: b.subarray(o, o + n), v }; };
const pl = lump(1).d, nd = lump(5).d, lf = lump(10), mo = lump(14).d, LS = lf.v === 0 ? 56 : 32; console.log("version", b.readInt32LE(4), "planes", pl.length / 20, "nodes", nd.length / 32, "leafs", lf.d.length / LS);
const NP = pl.length / 20, P = new Float64Array(NP * 4); for (let i = 0; i < NP; i++) for (let k = 0; k < 4; k++) P[i * 4 + k] = pl.readFloatLE(i * 20 + k * 4);
const NN = nd.length / 32, C = new Int32Array(NN * 3); for (let i = 0; i < NN; i++) for (let k = 0; k < 3; k++) C[i * 3 + k] = nd.readInt32LE(i * 32 + k * 4);
const NL = lf.d.length / LS, solid = new Uint8Array(NL); for (let i = 0; i < NL; i++) solid[i] = lf.d.readInt32LE(i * LS) & 1; // CONTENTS_SOLID
const head = mo.readInt32LE(36);
// 1 = only solid, 2 = only open, 3 = both
function test(n, x0, y0, z0, x1, y1, z1) {
    while (n >= 0) {
        const p = C[n * 3] * 4, a = P[p], c = P[p + 1], e = P[p + 2], d = P[p + 3], mid = a * (x0 + x1) / 2 + c * (y0 + y1) / 2 + e * (z0 + z1) / 2 - d, r = Math.abs(a) * (x1 - x0) / 2 + Math.abs(c) * (y1 - y0) / 2 + Math.abs(e) * (z1 - z0) / 2;
        if (mid >= r) n = C[n * 3 + 1]; else if (mid <= -r) n = C[n * 3 + 2];
        else { const f = test(C[n * 3 + 1], x0, y0, z0, x1, y1, z1); return f === 3 ? 3 : f | test(C[n * 3 + 2], x0, y0, z0, x1, y1, z1); }
    }
    return solid[-n - 1] ? 1 : 2;
}
const S = Number(process.argv[4]) || 32, box = [0, 1, 2, 3, 4, 5].map((i) => mo.readFloatLE(i * 4)), LO = box.slice(0, 3).map((v) => Math.floor(v / 128) * 128 - 256), HI = box.slice(3).map((v) => Math.ceil(v / 128) * 128 + 256), N = LO.map((l, k) => (HI[k] - l) / S), g = new Uint8Array(N[0] * N[1] * N[2]), at = (x, y, z) => x + N[0] * (y + N[1] * z); console.log("grid", N.join("x"));
let tests = 0; const E = 0.6; // surfaces within 0.6 units do not count
(function split(x, y, z, s) { // cells of S units, s = size in cells
    if (x >= N[0] || y >= N[1] || z >= N[2]) return; tests++;
    const w = (v, k) => LO[k] + v * S, r = test(head, w(x, 0) + E, w(y, 1) + E, w(z, 2) + E, w(x + s, 0) - E, w(y + s, 1) - E, w(z + s, 2) - E);
    if (r === 1) { for (let k = z; k < Math.min(z + s, N[2]); k++) for (let j = y; j < Math.min(y + s, N[1]); j++) g.fill(1, at(x, j, k), at(Math.min(x + s, N[0]), j, k)); }
    else if (r === 3 && s > 1) for (let i = 0; i < 8; i++) split(x + (i & 1) * s / 2, y + (i >> 1 & 1) * s / 2, z + (i >> 2) * s / 2, s / 2);
})(0, 0, 0, 1024 * 2);
let full = 0; for (const v of g) full += v; console.log("tests", tests, "solid cells", (full / g.length * 100).toFixed(1) + "%");
// keep only a closed shell: solid cells that touch (also by a corner) a cell that is not solid. Filling everything gave vis 177 million cells outside the map
{
    let m = new Uint8Array(g.length); for (let i = 0; i < g.length; i++) m[i] = g[i] ? 0 : 1;
    for (const d of [1, N[0], N[0] * N[1]]) { const r = new Uint8Array(m); for (let i = d; i < g.length - d; i++) if (m[i - d] | m[i + d]) r[i] = 1; m = r; }
    let n = 0, edge = 0; for (let k = 0, i = 0; k < N[2]; k++) for (let j = 0; j < N[1]; j++) for (let x = 0; x < N[0]; x++, i++) { if (!g[i] && (!x || !j || !k || x === N[0] - 1 || j === N[1] - 1 || k === N[2] - 1)) edge++; if (g[i] && !m[i]) g[i] = 0; else if (g[i]) n++; }
    console.log("shell cells", n, "open cells at the edge of the grid (must be 0):", edge);
}
// join the cells into large boxes: grow from the biggest steps first
const boxes = [];
for (const min of [64, 16, 4, 1]) for (let z = 0; z < N[2]; z += min) for (let y = 0; y < N[1]; y += min) for (let x = 0; x < N[0]; x += min) {
    const all = (a, c, d, p, q, r) => { if (p > N[0] || q > N[1] || r > N[2]) return false; for (let k = d; k < r; k++) for (let j = c; j < q; j++) for (let i = at(a, j, k), e = at(p, j, k); i < e; i++) if (g[i] !== 1) return false; return true; };
    if (g[at(x, y, z)] !== 1 || !all(x, y, z, x + min, y + min, z + min)) continue;
    let a = x + min, c = y + min, d = z + min, go = true;
    while (go) { go = false; if (all(a, y, z, a + min, c, d)) { a += min; go = true; } if (all(x, c, z, a, c + min, d)) { c += min; go = true; } if (all(x, y, d, a, c, d + min)) { d += min; go = true; } }
    for (let k = z; k < d; k++) for (let j = y; j < c; j++) g.fill(2, at(x, j, k), at(a, j, k));
    boxes.push([x, y, z, a, c, d].map((v, i) => LO[i % 3] + v * S));
}
const vol = (q) => (q[3] - q[0]) * (q[4] - q[1]) * (q[5] - q[2]) / S ** 3; let left = 0; boxes.sort((p, q) => vol(q) - vol(p)); const bad = boxes.filter((q) => test(head, q[0] + E, q[1] + E, q[2] + E, q[3] - E, q[4] - E, q[5] - E) !== 1).length;
console.log("boxes", boxes.length, "not fully solid (must be 0):", bad, "volume in the first 200/500/1000/2000:", [200, 500, 1000, 2000].map((n) => (boxes.slice(0, n).reduce((t, q) => t + vol(q), 0) / full * 100).toFixed(2) + "%").join(" "));
console.log("surface in 8 unit cells, M:", (boxes.reduce((t, q) => t + 2 * ((q[3]-q[0])*(q[4]-q[1]) + (q[4]-q[1])*(q[5]-q[2]) + (q[3]-q[0])*(q[5]-q[2])) / 64, 0) / 1e6).toFixed(1));
writeFileSync(process.argv[3], JSON.stringify(boxes)); // all of them: a missing one is a hole in the shell. Every 32 unit cell was tested as solid, "not fully solid" is only a crack under 1.2 units between two cells

// Core of shadow_owner.py: rays from the picture, then to every lamp. Input on stdin (JSON), output JSON.
import { readFileSync } from "node:fs";
const { tris, own, lamps, views, nx, ny, sun, points } = JSON.parse(readFileSync(0, "utf8")), N = own.length;
// world first inside cells of a grid, so a ray only meets the triangles near its way
const S = 256, grid = new Map(), key = (x, y, z) => (x + 512) * 1048576 + (y + 512) * 1024 + (z + 512);
const V = new Float64Array(N * 9), low = new Float64Array(N * 3), high = new Float64Array(N * 3), seen = new Int32Array(N); let stamp = 0;
for (let i = 0; i < N; i++) { const t = tris[i];
    for (let k = 0; k < 3; k++) { V[i * 9 + k] = t[k]; V[i * 9 + 3 + k] = t[3 + k] - t[k]; V[i * 9 + 6 + k] = t[6 + k] - t[k]; low[i * 3 + k] = Math.min(t[k], t[3 + k], t[6 + k]); high[i * 3 + k] = Math.max(t[k], t[3 + k], t[6 + k]); }
    const a = [0, 1, 2].map((k) => Math.floor((low[i * 3 + k] - 1) / S)), b = [0, 1, 2].map((k) => Math.floor((high[i * 3 + k] + 1) / S));
    for (let x = a[0]; x <= b[0]; x++) for (let y = a[1]; y <= b[1]; y++) for (let z = a[2]; z <= b[2]; z++) { const q = key(x, y, z); let c = grid.get(q); if (!c) grid.set(q, c = []); c.push(i); } }
function hit(i, o, d) { const p = i * 9, ax = V[p + 3], ay = V[p + 4], az = V[p + 5], bx = V[p + 6], by = V[p + 7], bz = V[p + 8];
    const hx = d[1] * bz - d[2] * by, hy = d[2] * bx - d[0] * bz, hz = d[0] * by - d[1] * bx, a = ax * hx + ay * hy + az * hz; if (Math.abs(a) < 1e-7) return -1;
    const f = 1 / a, sx = o[0] - V[p], sy = o[1] - V[p + 1], sz = o[2] - V[p + 2], u = f * (sx * hx + sy * hy + sz * hz); if (u < 0 || u > 1) return -1;
    const qx = sy * az - sz * ay, qy = sz * ax - sx * az, qz = sx * ay - sy * ax, v = f * (d[0] * qx + d[1] * qy + d[2] * qz); if (v < 0 || u + v > 1) return -1; return f * (bx * qx + by * qy + bz * qz); }
function walk(o, d, far, each) { stamp++; const c = o.map((x) => Math.floor(x / S)), st = d.map(Math.sign), dt = d.map((x) => Math.abs(S / x)), nt = d.map((x, k) => x > 0 ? ((c[k] + 1) * S - o[k]) / x : x < 0 ? (c[k] * S - o[k]) / x : Infinity); let at = 0;
    while (at <= far) { const k = nt[0] < nt[1] ? (nt[0] < nt[2] ? 0 : 2) : nt[1] < nt[2] ? 1 : 2, l = grid.get(key(c[0], c[1], c[2]));
        if (l) for (const i of l) if (seen[i] !== stamp) { seen[i] = stamp; const t = hit(i, o, d); if (t > .5 && t < far - .5 && each(i, t)) return; }
        at = nt[k]; if (each(-1, at)) return; c[k] += st[k]; nt[k] += dt[k]; } }
function light(P, n) { let free = 0; const part = {};
    for (const L of lamps) { const w = [L[0] - P[0], L[1] - P[1], L[2] - P[2]], far = Math.hypot(...w), c = (w[0] * n[0] + w[1] * n[1] + w[2] * n[2]) / far; if (c <= 0 || far > L[4]) continue; const e = L[3] * c / far / far; if (e < 1e-4) continue;
        let wall = false; const set = new Set(); walk(P, w.map((q) => q / far), far, (i) => { if (i < 0) return false; if (own[i] <= 0) return wall = true; set.add(own[i]); return false; });
        if (wall) continue; if (!set.size) free += e; for (const s of set) part[s] = (part[s] ?? 0) + e; }
    return [free, part]; }
if (points) { console.log(JSON.stringify(points.map(([x, y, z, a, b, c]) => light([x + a * .6, y + b * .6, z + c * .6], [a, b, c])[0]))); process.exit(); }
const rad = Math.PI / 180;
console.log(JSON.stringify(views.map(([x, y, z, pitch, yaw]) => { const o = [x, y, z], cp = Math.cos(pitch * rad), sp = Math.sin(pitch * rad), cy = Math.cos(yaw * rad), sy = Math.sin(yaw * rad), f = [cp * cy, cp * sy, -sp], r = [sy, -cy, 0], u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]], out = [];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = 1.2 * (2 * (i + .5) / nx - 1), b = .75 * (1 - 2 * (j + .5) / ny); let d = f.map((q, k) => q + r[k] * a + u[k] * b); const l = Math.hypot(...d); d = d.map((q) => q / l);
        let best = 1e5, who = -1; walk(o, d, 1e5, (n, t) => { if (n < 0) return t > best || t > 2e4; if (t < best) { best = t; who = n; } return false; }); if (who < 0) { out.push(null); continue; }
        const p = who * 9, n = [V[p + 4] * V[p + 8] - V[p + 5] * V[p + 7], V[p + 5] * V[p + 6] - V[p + 3] * V[p + 8], V[p + 3] * V[p + 7] - V[p + 4] * V[p + 6]], nl = Math.hypot(...n) * (n[0] * d[0] + n[1] * d[1] + n[2] * d[2] > 0 ? -1 : 1), P = o.map((q, k) => q + d[k] * best + n[k] / nl * .6);
        let free = 0; const part = {};
        for (const L of lamps) { const w = [L[0] - P[0], L[1] - P[1], L[2] - P[2]], far = Math.hypot(...w), c = (w[0] * n[0] + w[1] * n[1] + w[2] * n[2]) / nl / far; if (c <= 0 || far > L[4]) continue; const e = L[3] * c / far / far; if (e < 1e-4) continue;
            let wall = false; const set = new Set(); walk(P, w.map((q) => q / far), far, (i) => { if (i < 0) return false; if (own[i] <= 0) return wall = true; set.add(own[i]); return false; });
            if (wall) continue; if (!set.size) free += e; for (const s of set) part[s] = (part[s] ?? 0) + e; }
        let day = -1; const shade = new Set(); if (sun && n[0] / nl * sun[0] + n[1] / nl * sun[1] + n[2] / nl * sun[2] > .02) { day = 1; let wallAt = Infinity, skyAt = Infinity; const on = []; walk(P, sun, 9000, (i, t) => { if (i < 0) return t > Math.min(wallAt, skyAt); if (own[i] === 0) wallAt = Math.min(wallAt, t); else if (own[i] === -1) skyAt = Math.min(skyAt, t); else on.push([t, own[i]]); return false; });
            if (wallAt < skyAt) day = 0; else for (const [t, w] of on) if (t < skyAt) shade.add(w); }
        out.push([own[who], P.map(Math.round), free, part, day, day === 1 ? [...shade] : [], who]); }
    return out; })));

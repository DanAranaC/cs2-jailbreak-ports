// Are the signs of base.signs.json and extras/*.signs.json flat on a wall, free in front, and not over a button?   node extras/signs.sim.mjs [NAME]
import fs from "node:fs"; import { world, ok, E } from "../sim_world.mjs";
const w = world([3]), here = new URL(".", import.meta.url), WAY = { 0: [1, 0], 90: [0, 1], 180: [-1, 0], 270: [0, -1] }, V = (x, y, z) => ({ x, y, z }), seen = new Set(); w.tick(3.2); let n = 0;
for (const f of ["../base.signs.json", ...fs.readdirSync(here)].filter(f => f.endsWith(".signs.json") && (!process.argv[2] || f.endsWith(process.argv[2] + ".signs.json")))) for (const s of JSON.parse(fs.readFileSync(new URL(f, here), "utf8"))) {
    n++; const say = [], u = WAY[s.face], px = s.px ?? .1, W = Math.max(...s.lines.map(l => l.length)) * 38 * px + 90 * px + 4, H = (s.lines.length * 72 + 60) * px + 4; if (!u) { ok(`${s.id}: face must be 0, 90, 180 or 270`, false); continue; } if (seen.has(s.id)) say.push("id used twice"); seen.add(s.id); if (s.lines.some(l => l.length > 44)) say.push("line too long");
    const at = (d, side, up) => V(s.at[0] + u[0] * d - u[1] * side, s.at[1] + u[1] * d + u[0] * side, s.at[2] + up);
    for (const [name, a, b] of [["middle", 0, 0], ["left top", -.5, .5], ["right top", .5, .5], ["left bottom", -.5, -.5], ["right bottom", .5, -.5]]) {
        const back = w.trace({ start: at(6, a * W, b * H), end: at(-3, a * W, b * H) }), gap = back.didHit ? back.fraction * 9 - 6 : undefined; if (gap === undefined) say.push(`no wall behind ${name}`); else if (Math.abs(gap) > .8) say.push(`${name}: wall is ${(-gap).toFixed(1)} units off (+ = in front of the sign plane)`);
        if (w.trace({ start: at(2, a * W, b * H), end: at(48, a * W * .6, b * H * .6) }).didHit) say.push(`something in front of ${name}`);
    }
    const box = [at(-1, -W / 2, -H / 2), at(4, W / 2, H / 2)], lo = ["x", "y", "z"].map(k => Math.min(box[0][k], box[1][k])), hi = ["x", "y", "z"].map(k => Math.max(box[0][k], box[1][k]));
    for (const [i, e] of Object.entries(E)) if (e.b && !e.c.startsWith("trigger") && e.b.some(q => lo.every((v, k) => v < q[k + 3] && hi[k] > q[k]))) say.push(`covers e${i} ${e.c} ${e.n}`);
    ok(`${f} ${s.id} (${W.toFixed(0)} x ${H.toFixed(0)}) ${say.slice(0, 6).join(", ")}`, !say.length);
}
if (!n) ok("no text signs in the base map (its signs are plates of sign_ui.py)", true); console.log(n, "signs");

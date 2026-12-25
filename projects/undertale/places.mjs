// Are the !go places free, and is there floor under them? Does anything there hurt or move the player?
import { world, ok } from "./sim_world.mjs"; import fs from "node:fs";
const src = fs.readFileSync(new URL("undertale.js", import.meta.url), "utf8"), P = eval("({" + src.match(/const PLACES = \{[^\n]*\n([\s\S]*?)\n\};/)[1] + "})");
for (const [n, [x, y, z]] of Object.entries(P)) {
    const w = world([2]), [t] = w.players; w.tick(3); w.chat(t, "!go " + n); t.hits = 0; t.tp = 0; w.tick(2); const at = t.p, o = { x, y, z: z + 20 }, down = w.trace({ start: o, end: { x, y, z: z - 400 } }, true), up = w.trace({ start: { x, y, z: z + 1 }, end: { x, y, z: z + 72 } }, true); let free = true; for (const [a, b] of [[17, 0], [-17, 0], [0, 17], [0, -17]]) if (w.trace({ start: { x, y, z: z + 30 }, end: { x: x + a, y: y + b, z: z + 30 } }, true).didHit) free = false;
    const gap = z - down.end.z; ok(`${n}: floor ${gap.toFixed(1)} below, ${up.didHit || !free ? "BLOCKED" : "free"}, hits ${t.hits}, moved ${t.tp}`, down.didHit && gap >= 0 && gap < 40 && !up.didHit && free && !t.hits && !t.tp);
}

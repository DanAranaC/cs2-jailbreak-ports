// Both processors, instruction by instruction, against the unchanged SnesJs: registers, flags, memory and cycles.   SNESJS=folder node processors.test.mjs
import fs from "node:fs"; import path from "node:path"; import { EMULATOR } from "./load.mjs"; import { old } from "./snesjs.mjs";
const now = new Function('"use strict";' + ["cpu", "spc"].map(n => fs.readFileSync(path.join(EMULATOR, n + ".js"), "utf8")).join("\n") + "\nreturn { Cpu, Spc };")();
let s = 12345; const r = n => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s % n; };
class Memory { constructor() { this.log = []; this.memOps = 0; } read(a) { this.memOps++; a &= 0xffffff; const v = this.set.get(a) ?? (a * 2654435761 >>> 13 ^ this.salt) & 255; this.log.push("r" + a + ":" + v); return v; } write(a, v) { this.memOps++; a &= 0xffffff; this.set.set(a, v & 255); this.log.push("w" + a + ":" + (v & 255)); } }
let bad = 0, count = 0; const seen = new Map();
for(const [name, A, B, flags, regs, words] of [["65816", old.Cpu, now.Cpu, "nvmxdizc", 2, 6], ["SPC700", old.Spc, now.Spc, "nvpbhizc", 4, 1]]) {
  const ma = new Memory(), mb = new Memory(); ma.set = mb.set = new Map(); ma.salt = mb.salt = 0; const a = new A(ma), b = new B(mb); a.reset(); b.reset();
  for(let op = 0; op < 256; op++) for(let k = 0; k < 400; k++) {
    if(name === "SPC700" && op === 0x9e || name === "65816" && [0xdb, 0xcb, 0xfb].includes(op)) continue;       // DIV and the stack after XCE are corrected here, STP and WAI are states
    const salt = r(256), rr = Array.from({ length: regs }, () => r(256)), ww = Array.from({ length: words }, () => r(65536)), ff = [...flags].map(() => r(2) === 1);
    const out = [[a, ma], [b, mb]].map(([c, m], i) => {
      m.log = []; m.salt = salt; m.set = new Map(); c.r.set(rr); c.br.set(ww); [...flags].forEach((f, j) => { c[f] = ff[j]; }); if(name === "65816") { c.e = false; c.waiting = c.stopped = c.irqWanted = c.nmiWanted = false; if(c.x) { c.br[1] &= 255; c.br[2] &= 255; } m.set.set((c.r[1] << 16) | c.br[4], op); } else m.set.set(c.br[0], op);
      let cycles; m.memOps = 0; if(i === 0) { c.cyclesLeft = 0; try { c.cycle(); } catch { return "global"; } cycles = c.cyclesLeft + 1; } else { cycles = c.step(); if(name === "65816") cycles += m.memOps; }
      return JSON.stringify([cycles, [...c.r], [...c.br], [...flags].map(f => +c[f]), m.log]);
    });
    count++; if(out[0] !== out[1] && out[0] !== "global") { bad++; if(!seen.has(name + op)) { seen.set(name + op, 1); console.log(name, op.toString(16), "\n old", out[0].slice(0, 300), "\n new", out[1].slice(0, 300)); } }
  }
  // DIV: exact when the answer fits
  if(name === "SPC700") for(let ya = 0; ya < 65536; ya += 7) for(const x of [1, 3, 16, 200, 255]) { b.r[0] = ya & 255; b.r[2] = ya >> 8; b.r[1] = x; b.div(); if((ya >> 8) < x && (b.r[0] !== Math.floor(ya / x) || b.r[2] !== ya % x)) { bad++; console.log("DIV", ya, x); } }
}
console.log(bad ? `${bad} of ${count} WRONG` : `processors: ${count} instructions like SnesJs`); process.exit(bad ? 1 : 0);

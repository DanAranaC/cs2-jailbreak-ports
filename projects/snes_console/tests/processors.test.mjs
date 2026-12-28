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
// fast.js against cpu.js: two consoles, the same random memory and registers, one instruction each
{ const { Snes } = await import("./load.mjs"), rom = Uint8Array.from({ length: 0x8000 }, () => r(256)), [p, q] = [new Snes(rom), new Snes(rom)]; let fast = 0; const own = q.cpu.step; q.cpu.step = function() { fast--; return own.call(q.cpu); }; for(let i = 0; i < 0x20000; i++) p.ram[i] = r(256); q.ram.set(p.ram);
  for(let k = 0; k < 120000; k++) {
    const op = k & 255, rr = [r(3) ? 0x7e : r(256), r(4) ? 0 : 0x7e], ww = [r(65536), r(65536), r(65536), r(8) ? 0x100 + r(0x1e00) : r(65536), 0x200 + r(0x1900), r(2) ? r(32) << 8 : r(65536)], ff = [..."nvmxdizc"].map((f, j) => r(j === 4 ? 9 : 2) === (j === 4 ? 3 : 1)), e = r(20) === 0, bytes = [r(256), r(256), r(256)], at = (rr[1] === 0x7e ? 0 : 0) + ww[4], openBus = r(256); if([0xdb, 0xcb].includes(op)) continue;
    const out = [p, q].map((s, i) => { const c = s.cpu; c.r.set(rr); c.br.set(ww); [..."nvmxdizc"].forEach((f, j) => { c[f] = ff[j]; }); c.e = e; if(e) c.m = c.x = true; if(c.x) { c.br[1] &= 255; c.br[2] &= 255; } c.waiting = c.stopped = c.irqWanted = c.nmiWanted = false; s.ram[at] = op; bytes.forEach((v, j) => { s.ram[at + 1 + j] = v; }); s.h = 20; s.at = s.irqAt = 1e9; s.next = 21; s.openBus = openBus; s.quiet = false; s.loopAt = -1; s.nmiOn = s.inNmi = false; s.irqMode = 0; s.hdmaOn = 0; s.dma.forEach(d => { d.size = 1; }); s.apu.left = -1e6; s.apuAt = s.total + s.h; s.setIrq = () => {};
      if(i) { fast++; s.fast(); } else { const n = c.step(); s.h += n * 6; } return JSON.stringify([s.h, [...c.r], [...c.br], [..."nvmxdizc"].map(f => +c[f]), c.e]); });
    let same = out[0] === out[1]; if(same && k % 16 < 1 || !same) for(let i = 0; i < 0x20000; i += 1) if(p.ram[i] !== q.ram[i]) { same = false; break; }
    if(!same) { bad++; if(!seen.has("fast" + op)) { seen.set("fast" + op, 1); console.log("fast", op.toString(16), "\n step", out[0], "\n fast", out[1]); } q.ram.set(p.ram); }
  }
  console.log(`fast.js: 120000 instructions, ${fast} of them without cpu.js`); if(fast < 60000) bad++;
}
console.log(bad ? `${bad} of ${count} WRONG` : `processors: ${count} instructions like SnesJs`); process.exit(bad ? 1 : 0);

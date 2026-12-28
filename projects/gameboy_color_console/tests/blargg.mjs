// The public test programs of blargg (https://github.com/retrio/gb-test-roms, not part of this project):     node tests/blargg.mjs FOLDER
import fs from "node:fs"; import path from "node:path"; import { GameBoy } from "./load.mjs"; const D = process.argv[2]; let bad = 0;
for(const f of ["cpu_instrs/cpu_instrs.gb", "instr_timing/instr_timing.gb", "mem_timing/mem_timing.gb", "mem_timing-2/mem_timing.gb", "halt_bug.gb", "interrupt_time/interrupt_time.gb"]) {
  const g = new GameBoy(new Uint8Array(fs.readFileSync(path.join(D, f)))); let said = ""; g.serial = v => { said += String.fromCharCode(v); }; let n = 0; const t = Date.now();
  const screen = () => { let s = ""; for(let y = 0; y < 18; y++) { for(let x = 0; x < 20; x++) { const c = g.mem[0x9800 + y * 32 + x]; s += c > 31 && c < 127 ? String.fromCharCode(c) : " "; } s = s.trimEnd() + "\n"; } return s; };
  for(; n < 4000; n++) { g.runFrame(n % 30 === 0); if(n % 30 === 0 && /Passed|Failed/.test(said + screen())) break; } g.runFrame(true); g.runFrame(true); const text = said + screen(), ok = /Passed/.test(text) && !/Failed/.test(text); if(!ok) bad++; console.log(ok ? "ok   " : "WRONG", f, n, "pictures", Date.now() - t, "ms", ok ? "" : "\n" + text);
}
process.exit(bad ? 1 : 0);

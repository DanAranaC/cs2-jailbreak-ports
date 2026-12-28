// The whole console with its own cartridge: start, pads, catching stars, line IRQ, HDMA, sound computer, saved memory, and how long one picture takes.      node cartridge.test.mjs [PICTURE.ppm]
import fs from "node:fs"; import { Snes } from "./load.mjs"; import { build } from "../cartridge/star_catch.mjs";
let bad = 0; const check = (name, ok, more = "") => { console.log(ok ? "ok   " : "WRONG", name, more); if(!ok) bad++; };
const rom = build(), s = new Snes(rom), w = a => s.ram[a] | s.ram[a + 1] << 8, run = (n, draw = false) => { for(let i = 0; i < n; i++) s.runFrame(draw); };
check("header", s.cart.title === "STAR CATCH" && s.cart.type === "lo" && s.cart.sram === 2048 && s.cart.battery && !s.cart.chip);
run(30); check("the sound computer answers", w(0x38) === 1); const f = w(0x10); run(60); check("one NMI per picture", w(0x10) - f === 60);
let x = w(0x20); s.pads[0] = 0x0100; run(10); check("pad 1 right", w(0x20) - x === 10); x = w(0x20); s.pads[0] = 0x8200; run(10); check("pad 1 left with B: double", x - w(0x20) === 20); s.pads[0] = 0;
let y = w(0x26); s.pads[1] = 0x0400; run(10); check("pad 2 down", w(0x26) - y === 10); s.pads[1] = 0;
const chase = (pad, at) => { const dx = w(0x28) - w(at), dy = w(0x2a) - w(at + 2); s.pads[pad] = (dx > 1 ? 0x100 : dx < -1 ? 0x200 : 0) | (dy > 1 ? 0x400 : dy < -1 ? 0x800 : 0) | 0x8000; };
for(let i = 0; i < 6000 && w(0x30) < 0x12; i++) { chase(0, 0x20); run(1); } s.pads[0] = 0; check("a player catches 12 stars", w(0x30) === 0x12, "score " + w(0x30).toString(16));
check("the best score is saved", String.fromCharCode(s.sram[0], s.sram[1]) === "SC" && s.sram[2] === 0x12);
const t = new Snes(rom); t.sram.set(s.sram); for(let i = 0; i < 30; i++) t.runFrame(false); check("and is there after switching off", t.ram[0x34] === 0x12);
s.pads[0] = 0x1000; run(3); check("start: new game", w(0x30) === 0 && w(0x34) === 0x12); s.pads[0] = 0x0900; run(2, true); s.ppu.colors();
const at = (px, py) => s.ppu.out[(py) * 256 + px], blue = v => v >> 10; check("HDMA: the sky gets brighter", blue(at(0, 10)) < blue(at(0, 60)) && blue(at(0, 60)) < blue(at(0, 140)), [10, 60, 140].map(l => blue(at(0, l))).join(" "));
{ s.pads[0] = 0; run(1, true); const a = s.ppu.colors().slice(); run(8, true); s.ppu.colors(); const moved = (from, to) => { for(let k = from * 256; k < to * 256; k++) if(a[k] !== s.ppu.out[k]) return true; return false; }; check("line IRQ: the sky moves, the ground below it stands still", moved(120, 150) && !moved(156, 164)); }
s.ppu.colors(); if(process.argv[2]) fs.writeFileSync(process.argv[2], Buffer.concat([Buffer.from("P6 256 224 255\n"), Buffer.from(Array.from({ length: 256 * 224 * 3 }, (_, i) => { const p = i / 3 | 0; return (s.ppu.out[p] >> (i % 3) * 5 & 31) * 255 / 31 * s.ppu.bright[p >> 8] / 15; }))]));
// a cartridge that never rests: the main loop does not wait for the picture
const busy = rom.slice(); const wai = busy.findIndex((b, i) => b === 0xcb && busy[i + 1] === 0xa5 && busy[i + 2] === 0x16); busy[wai] = 0xea; const u = new Snes(busy); for(let i = 0; i < 120; i++) u.runFrame(true);
const time = draw => { const n = 300, a = performance.now(); for(let i = 0; i < n; i++) u.runFrame(draw); return ((performance.now() - a) / n).toFixed(2); };
console.log(`speed in Node, a program that never rests: ${time(true)} ms per picture, ${time(false)} ms without painting (there are 16.7 ms for each at full speed)`);
console.log(bad ? `${bad} WRONG` : "the console works with its cartridge"); process.exit(bad ? 1 : 0);

// The new picture chip against the slow one of SnesJs: random screens, every pixel.   SNESJS=folder node ppu.test.mjs [screens] [kind]
// Left out because SnesJs itself says it is wrong there (bugs.md): offsets in mode 6, mosaic in modes 5-7. Offsets in mode 2 are compared from the second column on: the first one never moves on the real chip.
import { Snes } from "./load.mjs"; import { old } from "./snesjs.mjs";
let s = 99; const r = n => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s % n; };
const KINDS = ["plain", "windows", "sprites", "math", "mosaic", "offsets"], screens = +process.argv[2] || 60, kinds = process.argv[3] ? [process.argv[3]] : KINDS; let bad = 0;
const board = new Snes(new Uint8Array(0x8000)), a = new old.Ppu({ xPos: 0, yPos: 0, openBus: 0, ppuLatch: true }), b = board.ppu;
for(const kind of kinds) for(let mode = 0; mode < 8; mode++) { if(kind === "offsets" && mode !== 2 && mode !== 4 || kind === "mosaic" && mode > 4) continue; let wrong = 0, first = "";
  for(let k = 0; k < screens; k++) {
    a.reset(); b.reset(); const w = (at, ...v) => { for(const x of v) { a.write(at, x); b.write(at, x); } };
    w(0x00, 0x80); w(0x15, 0x80); w(0x16, 0); w(0x17, 0); for(let i = 0; i < 0x8000; i++) { const empty = r(3) === 0 || (i >> 3) % 5 === 0; w(0x18, mode !== 7 && empty ? 0 : r(256)); w(0x19, mode !== 7 && empty ? 0 : r(4) ? r(256) & 0x3f : r(256)); }
    w(0x21, 0); for(let i = 0; i < 512; i++) w(0x22, r(256)); w(0x02, 0); w(0x03, 0); for(let i = 0; i < 544; i++) w(0x04, kind === "sprites" && (i >= 512 || (i >> 2) % 11 === 0) ? r(256) : i < 512 && i % 4 === 1 ? 0xf0 : 0);
    w(0x01, (r(8) % 6) << 5 | r(4) << 3 | r(8)); w(0x05, r(16) << 4 | r(2) << 3 | mode); for(const at of [7, 8, 9, 10]) w(at, r(256)); w(0x0b, r(256)); w(0x0c, r(256)); for(let at = 0x0d; at < 0x15; at++) w(at, r(256), r(256));
     if(kind === "mosaic") w(0x06, r(256)); if(kind !== "offsets" && (mode === 2 || mode === 4 || mode === 6)) { w(0x08 + 1, r(32) << 2); const m = (b.map[2]); w(0x16, m & 255); w(0x17, m >> 8); for(let i = 0; i < 0x800; i++) w(0x18, 0), w(0x19, 0); }          // no offsets
    w(0x1a, r(256)); for(const at of [0x1b, 0x1c, 0x1d, 0x1e]) w(at, r(256), r(2) ? r(3) : 255 - r(3)); w(0x1f, r(256), r(4)); w(0x20, r(256), r(4)); w(0x33, r(3) ? 0 : 0x40);
    if(kind !== "plain") { for(const at of [0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x29, 0x2a, 0x2b]) w(at, r(256)); w(0x2e, r(32)); w(0x2f, r(32)); }
    w(0x2c, r(32) | (kind === "sprites" ? 16 : 0)); w(0x2d, r(32)); w(0x30, kind === "math" ? r(4) << 6 | r(4) << 4 | r(2) << 1 | r(2) : r(2)); w(0x31, kind === "math" ? r(256) : 0); w(0x32, r(256)); w(0x32, r(256)); w(0x00, 0x0f);
    for(let y = 0; y < 225; y++) { a.renderLine(y); if(y) b.renderLine(y); } b.colors();
    let n = 0; const hires = mode === 5 || mode === 6; if(b.over) continue;      // too many sprites on a line: SnesJs drops the wrong ones
    for(let y = 1; y < 225; y++) for(let x = kind === "offsets" ? 8 : 0; x < 256; x++) { const at = (y * 512 + x * 2) * 3, five = i => a.pixelOutput[at + 3 + i] >> 3, two = i => a.pixelOutput[at + i] >> 3, v = b.out[(y - 1) * 256 + x], c = [v & 31, v >> 5 & 31, v >> 10 & 31]; for(let i = 0; i < 3; i++) if(c[i] !== (hires ? (five(i) + two(i)) >> 1 : five(i))) { n++; first ||= `screen ${k} x ${x} y ${y}: new ${c} old ${[0, 1, 2].map(five)} pri ${b.bg3top} ext ${b.setini} over ${b.over}`; break; } }
    if(n) wrong++;
  }
  console.log(kind, "mode", mode, wrong ? `${wrong} of ${screens} screens differ, ${first}` : "same"); if(wrong) bad++;
}
console.log(bad ? `${bad} WRONG` : "picture chip: every pixel like SnesJs"); process.exit(bad ? 1 : 0);

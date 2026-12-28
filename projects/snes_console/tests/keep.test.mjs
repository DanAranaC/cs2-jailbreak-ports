// The picture chip keeps lines and rows that did not change. Is what it keeps always right? Two chips get the same small random changes between pictures, one of them forgets everything before every picture.   node keep.test.mjs [seconds]
import { Snes } from "./load.mjs";
let s = 99; const r = n => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s % n; }, a = new Snes(new Uint8Array(0x8000)).ppu, b = new Snes(new Uint8Array(0x8000)).ppu, w = (at, ...v) => { for(const x of v) { a.write(at, x); b.write(at, x); } }, any = () => [r(256)], two = () => [r(256), r(256)];
const registers = { 0x01: any, 0x05: () => [r(16) << 4 | r(2) << 3 | r(8)], 0x06: () => [r(3) ? 0 : r(256)], 0x0b: any, 0x0c: any, 0x1a: any, 0x33: () => [r(5) ? 0 : r(256) & 0x48], 0x30: any, 0x31: () => [r(4) ? r(256) : 0], 0x32: two, 0x2c: any, 0x2d: any, 0x2e: () => [r(2) ? 0 : r(32)], 0x2f: () => [r(2) ? 0 : r(32)] };
for(let i = 7; i < 11; i++) registers[i] = any; for(let i = 0x0d; i < 0x15; i++) registers[i] = two; for(let i = 0x1b; i < 0x21; i++) registers[i] = () => [r(256), r(4)]; for(let i = 0x23; i < 0x2c; i++) registers[i] = () => [r(2) ? 0 : r(256)]; const names = Object.keys(registers).map(Number), change = () => { const k = names[r(names.length)]; w(k, ...registers[k]()); };
let bad = 0, pictures = 0, painted = 0; const end = Date.now() + (+process.argv[2] || 12) * 1000;
while(Date.now() < end && bad < 3) {
  a.reset(); b.reset(); w(0, 0x80); w(0x15, 0x80); w(0x16, 0); w(0x17, 0); for(let i = 0; i < 0x8000; i++) { const empty = r(3) === 0; w(0x18, empty ? 0 : r(256)); w(0x19, empty ? 0 : r(256) & 0x3f); } w(0x21, 0); for(let i = 0; i < 512; i++) w(0x22, r(256)); w(2, 0); w(3, 0); for(let i = 0; i < 544; i++) w(4, i < 512 && (i >> 2) % 7 ? (i % 4 === 1 ? 0xf0 : 0) : r(256)); for(const k of names) w(k, ...registers[k]()); w(0, 15);
  for(let k = 0; k < 10; k++) {
    b.forget(); a.newFrame(); b.newFrame(); const middle = r(3) ? 0 : r(224); for(let y = 1; y < 225; y++) { if(y === middle) change(); a.renderLine(y); b.renderLine(y); } pictures++; painted += a.painted; a.painted = 0;
    const p = a.colors(), q = b.colors(); let n = a.over === b.over ? 0 : 1; for(let i = 0; i < 256 * 224; i++) if(p[i] !== q[i]) n++; for(let y = 0; y < 224; y++) if(a.bright[y] !== b.bright[y]) n++; if(n) { bad++; console.log(`mode ${a.mode}, picture ${k}: ${n} points differ`); break; }
    for(let n = r(3); n > 0; n--) switch(r(6)) { case 0: { const at = r(0x8000); w(0x16, at & 255); w(0x17, at >> 8); for(let i = r(40); i >= 0; i--) { w(0x18, r(256)); w(0x19, r(256)); } break; } case 1: w(0x21, r(256)); w(0x22, r(256), r(256)); break; case 2: w(2, r(256)); w(3, r(2)); w(4, r(256), r(256), r(256), r(256)); w(2, 0); w(3, 0); break; case 3: w(0, r(16) | (r(8) ? 0 : 0x80)); break; default: change(); }
  }
}
console.log(bad ? `${bad} WRONG` : `kept lines are right: ${pictures} pictures, ${Math.round(painted / pictures)} of 224 lines painted`); process.exit(bad ? 1 : 0);

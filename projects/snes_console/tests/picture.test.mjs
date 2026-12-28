// What the TV will show, as a picture file, and how good and how fast it is.     node picture.test.mjs [OUT.ppm]      left: the console, right: the TV
import fs from "node:fs"; import path from "node:path"; import { HERE, Snes } from "./load.mjs"; import { build } from "../cartridge/star_catch.mjs";
const dir = path.join(HERE, "..", "console"), patterns = JSON.parse(fs.readFileSync(path.join(dir, "patterns.json"), "utf8")); export const Picture = new Function('"use strict";' + fs.readFileSync(path.join(dir, "picture.js"), "utf8") + "\nreturn Picture;")();
export function paint(back, backSkin, front, frontSkin) {
  const rgb = new Uint8Array(256 * 224 * 3); for(let c = 0; c < 3584; c++) for(let i = 0; i < 16; i++) { const at = (((c >> 6) * 4 + (i >> 2)) * 256 + (c & 63) * 4 + (i & 3)) * 3, f = frontSkin[c] >= 0 && patterns.fronts[frontSkin[c]] >> i & 1, v = f ? front[c] : back[c], k = f ? 1 : parseInt(patterns.backs[backSkin[c]].slice(i * 2, i * 2 + 2), 16) / 255; for(let q = 0; q < 3; q++) rgb[at + q] = (v >> (16 - q * 8) & 255) * k; } return rgb;
}
export const straight = s => { s.ppu.colors(); const o = new Uint8Array(256 * 224 * 3); for(let i = 0; i < 256 * 224; i++) for(let q = 0; q < 3; q++) o[i * 3 + q] = (s.ppu.out[i] >> q * 5 & 31) * 255 / 31 * s.ppu.bright[i >> 8] / 15; return o; };
export const save = (file, a, b) => { const t = Buffer.alloc(512 * 224 * 3); for(let y = 0; y < 224; y++) { t.set(a.subarray(y * 768, y * 768 + 768), y * 1536); t.set(b.subarray(y * 768, y * 768 + 768), y * 1536 + 768); } fs.writeFileSync(file, Buffer.concat([Buffer.from("P6 512 224 255\n"), t])); };
if(process.argv[1]?.endsWith("picture.test.mjs")) {
  const s = new Snes(build()), p = new Picture(patterns), show = () => paint(p.back, p.backSkin, p.front, p.frontSkin); for(let i = 0; i < 100; i++) s.runFrame(true); p.encode(s.ppu);
  const off = () => { const a = straight(s), b = show(); let e = 0; for(let i = 0; i < a.length; i++) e += (a[i] - b[i]) ** 2; return Math.sqrt(e / a.length); }, error = off(), fronts = p.fronts; if(process.argv[2]) save(process.argv[2], straight(s), show());
  p.maxFronts = 0; p.forget(); p.encode(s.ppu); const plain = off(); p.maxFronts = 1400; p.forget(); for(let i = 0; i < 30; i++) p.encode(s.ppu);
  let t = 0, cells = 0; for(let i = 0; i < 200; i++) { s.runFrame(true); const a = performance.now(); cells += p.encode(s.ppu); t += performance.now() - a; }
  // the worst that can happen: a picture full of noise
  let q = 3; for(let i = 0; i < 256 * 224; i++) { q = (q * 1103515245 + 12345) >>> 0; s.ppu.code[i] = q >>> 16; s.ppu.colorsOf[i] = q >>> 9 & 0x7fff; } const look = () => { s.ppu.dirty.fill(1); s.ppu.colorsId.fill(-id++); }; let id = 1e6; look(); p.encode(s.ppu); const many = p.fronts, a = performance.now(); for(let k = 0; k < 20; k++) { s.ppu.code.copyWithin(1, 0); look(); p.encode(s.ppu); }
  console.log(`mean error ${error.toFixed(1)} of 255 with ${fronts} pieces in front, ${plain.toFixed(1)} without. ${(t / 200).toFixed(2)} ms per picture, ${cells / 200 | 0} cells change. Noise: ${((performance.now() - a) / 20).toFixed(1)} ms, ${many} in front`);
  const ok = error < 10 && error < plain && many <= 1400; console.log(ok ? "picture ok" : "PICTURE WRONG"); process.exit(ok ? 0 : 1);
}

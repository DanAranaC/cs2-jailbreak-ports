// The emulator as the map script gets it, for tests in Node: everything in one function, strict like a module
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
export const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, "..");
export const { GameBoy, readHeader } = new Function('"use strict";' + fs.readFileSync(path.join(ROOT, "emulator", "gameboy.js"), "utf8") + "\nreturn { GameBoy, readHeader };")();
/** a picture as shades, one number per point */
export const dots = pic => Uint8Array.from({ length: 160 * 144 }, (_, i) => pic[i >> 2] >> 6 - (i & 3) * 2 & 3);
/** pictures next to each other -> PPM file */
export function save(file, ...pics) { const W = 164 * pics.length, b = Buffer.alloc(W * 144 * 3, 40), SH = [[202, 208, 149], [139, 152, 92], [78, 95, 58], [32, 44, 32]]; pics.forEach((p, k) => { for(let i = 0; i < p.length; i++) { const at = ((i / 160 | 0) * W + k * 164 + i % 160) * 3, c = SH[p[i]]; b[at] = c[0]; b[at + 1] = c[1]; b[at + 2] = c[2]; } }); fs.writeFileSync(file, Buffer.concat([Buffer.from(`P6 ${W} 144 255\n`), b])); }

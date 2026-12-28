// The emulator as the map script gets it, for tests in Node: everything in one function, strict like a module
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
export const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, "..");
export const { GameBoy, readHeader } = new Function('"use strict";' + fs.readFileSync(path.join(ROOT, "emulator", "gameboy.js"), "utf8") + "\nreturn { GameBoy, readHeader };")();
/** the picture as numbers of colors, one per point */
export const dots = g => { const b = new Uint8Array(g.pic.buffer); return Uint8Array.from({ length: 160 * 144 }, (_, i) => b[i]); };
/** the picture as colors, 0xrrggbb per point */
export const points = g => { const b = new Uint8Array(g.pic.buffer), five = v => v << 3 | v >> 2; return Int32Array.from({ length: 160 * 144 }, (_, i) => { const c = g.colors[(i / 160 | 0) * 64 + b[i]]; return five(c & 31) << 16 | five(c >> 5 & 31) << 8 | five(c >> 10 & 31); }); };
/** pictures (0xrrggbb per point) next to each other -> PPM file */
export function save(file, ...pics) { const W = 164 * pics.length - 4, b = Buffer.alloc(W * 144 * 3, 40); pics.forEach((p, k) => { for(let i = 0; i < p.length; i++) { const at = ((i / 160 | 0) * W + k * 164 + i % 160) * 3; b[at] = p[i] >> 16; b[at + 1] = p[i] >> 8; b[at + 2] = p[i]; } }); fs.writeFileSync(file, Buffer.concat([Buffer.from(`P6 ${W} 144 255\n`), b])); }

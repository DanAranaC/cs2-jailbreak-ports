// The emulator as the map script gets it, for tests in Node. Everything in one function, strict like a module
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
export const HERE = path.dirname(fileURLToPath(import.meta.url)), EMULATOR = path.join(HERE, "..", "emulator");
const code = ["cart", "cpu", "fast", "spc", "apu", "ppu", "snes"].map(n => fs.readFileSync(path.join(EMULATOR, n + ".js"), "utf8")).join("\n");
export const { Snes, readHeader, mirror, Apu } = new Function('"use strict";' + code + "\nreturn { Snes, readHeader, mirror, Apu };")();

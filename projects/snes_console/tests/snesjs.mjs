// The unchanged SnesJs, to compare with. Not in this repo: git clone https://github.com/angelo-wf/SnesJs, then SNESJS=folder
import fs from "node:fs";
const S = process.env.SNESJS; if(!S) { console.log("SNESJS=folder of SnesJs is not set, comparison left out"); process.exit(0); }
const code = ["cpu", "spc", "dsp", "apu", "pipu", "cart", "snes"].map(n => fs.readFileSync(`${S}/snes/${n}.js`, "utf8")).join("\n") + "\nfunction clearArray(a) { for(let i = 0; i < a.length; i++) a[i] = 0; } function log() {} function getByteRep(v) { return v.toString(16); } var getWordRep = getByteRep, getLongRep = getByteRep;";
// Errors of SnesJs that its README names or the hardware documents (fullsnes, SNESdev wiki) rule out, corrected here so that only new differences show
export const FIXES = [["let bits = this.bitPerMode[this.mode * 4 + l];\n\n    this.tileBufferP1", "tileNum &= 0x3ff; let bits = this.bitPerMode[this.mode * 4 + l];\n\n    this.tileBufferP1"],     // big tiles past number 1023 start again
  ["let count = this.layercountPerMode[this.mode];", "let count = modeIndex === 108 ? 7 : modeIndex === 96 ? 10 : this.layercountPerMode[this.mode];"],     // second layer of mode 7
  ["if(this.halfColors && (", "if(this.halfColors && !(this.colorClip === 3 || (this.colorClip === 2 && this.getWindowState(i, 5)) || (this.colorClip === 1 && !this.getWindowState(i, 5))) && ("],     // no half where the color was cut to black
  ["(x + k * 8) > -7", "(x + k * 8) > -8"],     // a sprite of which only one column is on the screen
  ["return -(8192 - (val & 0xfff));", "return -(4096 - (val & 0xfff));"],     // 13 bit numbers of mode 7
  ["            tileNum &= 0xff;", "            tileNum = (tile + tileRow * 16 & 0xf0) | (tile + tileColumn & 15);"],     // the columns of a sprite stay in their row of tiles
  ["2, 4, 0, 1, 4, 0, 1, 4, 2, 4, 5, 5", "2, 4, 0, 1, 4, 0, 1, 4, 4, 2, 5, 5"],     // mode 1 with BG3 in front: the lowest sprites still lie over the low half of BG3
  ["px &= 0x7;\n          py &= 0x7;", "this.tilemapBuffer[0] = pixelData = this.vram[(py & 7) * 8 + (px & 7)] >> 8; this.lastTileFetchedX[0] = x; this.lastTileFetchedY[0] = y; return l === 1 ? (pixelData >> 7 !== p ? 0 : pixelData & 0x7f) : pixelData;"]];     // outside of the field of mode 7: tile 0, not the tile of the first place
let source = code; for(const [a, b] of FIXES) { if(source.split(a).length !== 2) throw Error("SnesJs changed: " + a); source = source.replace(a, b); }
export const old = new Function(source + "\nreturn { Cpu, Spc, Ppu, Snes };")();

// Which kind of cartridge is this? Finds the header (SnesJs only knew LoROM) and says which chips are missing here.
const CHIPS = [[/^[345]$/, "DSP"], [/^1[3-9a-f]$/, "Super FX"], [/^2[0-9a-f]$/, "OBC1"], [/^3[0-9a-f]$/, "SA-1"], [/^4[0-9a-f]$/, "S-DD1"], [/^5[0-9a-f]$/, "S-RTC"], [/^[ef][0-9a-f]$/, "special chip"]];

function readHeader(rom) {
  const score = (at, map) => {
    if(rom.length < at + 0x40) return -1;
    const w = o => rom[at + o] | (rom[at + o + 1] << 8), start = w(0x3c);
    let s = 0;
    if((w(0x1c) ^ w(0x1e)) === 0xffff && w(0x1c) !== 0) s += 8;
    if((rom[at + 0x15] & 0xef) === map) s += 4;
    if(start < 0x8000) return -1;
    const op = rom[(at & ~0x7fff) | (start & 0x7fff)];                  // the first instruction of a game is nearly always one of these
    if([0x78, 0x18, 0x38, 0x9c, 0x4c, 0x5c, 0xc2, 0xe2, 0xad, 0xa9, 0xa2, 0x20, 0x22].includes(op)) s += 3;
    if([0x00, 0xff, 0x02, 0xdb, 0x42].includes(op)) s -= 6;
    if(rom[at + 0x17] >= 7 && rom[at + 0x17] <= 13) s += 1;
    if(rom[at + 0x18] <= 8) s += 1;
    return s;
  };
  const found = [["lo", 0x7fc0, 0x20], ["hi", 0xffc0, 0x21], ["exhi", 0x40ffc0, 0x25]].map(([type, at, map]) => ({ type, at, score: score(at, map) + (type === "exhi" && rom.length > 0x400000 ? 4 : 0) }));
  const best = found.reduce((a, b) => b.score > a.score ? b : a), at = best.at;
  if(best.score < 0) return { type: "lo", at: 0x7fc0, title: "?", sram: 0, pal: false, battery: false, chip: "no SNES program" };
  const kind = rom[at + 0x16], country = rom[at + 0x19], size = rom[at + 0x18];
  let title = "";
  for(let i = 0; i < 21; i++) { const c = rom[at + i]; title += c >= 32 && c < 127 ? String.fromCharCode(c) : " "; }
  return {
    type: best.type, at, title: title.trim(), sram: size > 0 && size <= 8 && kind !== 0 ? 1024 << size : 0,
    pal: (country >= 2 && country <= 12) || country === 17, battery: [2, 5, 6].includes(kind & 15) || kind === 0x1a,
    chip: CHIPS.find(([test]) => test.test(kind.toString(16)))?.[1]
  };
}

/** without the 512 bytes that old copy machines put in front */
const withoutCopier = rom => rom.length % 1024 === 512 ? rom.subarray(512) : rom;

/** sizes that are no power of two repeat their last part, like the wires of the cartridge do */
function mirror(at, size) {
  let base = 0, mask = 1 << 23;
  while(at >= size) {
    while(!(at & mask)) mask >>= 1;
    at -= mask;
    if(size > mask) { size -= mask; base += mask; }
    mask >>= 1;
  }
  return base + at;
}

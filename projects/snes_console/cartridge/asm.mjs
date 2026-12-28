// A small assembler for the processor of the SNES. Only what star_catch.mjs needs, but easy to extend: one line per instruction.
// a8 / a16 / x8 / x16 say how wide the registers are. "$12" = direct page, "$1234" or a label = absolute, "l:label" = long.
const OPS = {
  imm: { lda: 0xa9, ldx: 0xa2, ldy: 0xa0, cmp: 0xc9, cpx: 0xe0, cpy: 0xc0, adc: 0x69, sbc: 0xe9, and: 0x29, ora: 0x09, eor: 0x49, bit: 0x89, rep: 0xc2, sep: 0xe2 },
  dp: { lda: 0xa5, ldx: 0xa6, ldy: 0xa4, sta: 0x85, stx: 0x86, sty: 0x84, stz: 0x64, cmp: 0xc5, cpx: 0xe4, adc: 0x65, sbc: 0xe5, and: 0x25, ora: 0x05, eor: 0x45, inc: 0xe6, dec: 0xc6, asl: 0x06, lsr: 0x46, rol: 0x26, ror: 0x66, bit: 0x24 },
  dpx: { lda: 0xb5, sta: 0x95, stz: 0x74, adc: 0x75, sbc: 0xf5, cmp: 0xd5, inc: 0xf6, dec: 0xd6, and: 0x35, ora: 0x15 },
  abs: { lda: 0xad, ldx: 0xae, ldy: 0xac, sta: 0x8d, stx: 0x8e, sty: 0x8c, stz: 0x9c, cmp: 0xcd, cpx: 0xec, adc: 0x6d, sbc: 0xed, and: 0x2d, ora: 0x0d, eor: 0x4d, inc: 0xee, dec: 0xce, bit: 0x2c, jmp: 0x4c, jsr: 0x20 },
  absx: { lda: 0xbd, sta: 0x9d, stz: 0x9e, adc: 0x7d, sbc: 0xfd, cmp: 0xdd, and: 0x3d, ora: 0x1d, inc: 0xfe, dec: 0xde },
  absy: { lda: 0xb9, sta: 0x99, adc: 0x79, cmp: 0xd9, ldx: 0xbe, and: 0x39 },
  long: { lda: 0xaf, sta: 0x8f, cmp: 0xcf }, longx: { lda: 0xbf, sta: 0x9f },
  none: { sei: 0x78, cli: 0x58, clc: 0x18, sec: 0x38, xce: 0xfb, txs: 0x9a, tax: 0xaa, tay: 0xa8, txa: 0x8a, tya: 0x98, inx: 0xe8, iny: 0xc8, dex: 0xca, dey: 0x88, pha: 0x48, pla: 0x68, phx: 0xda, plx: 0xfa, phy: 0x5a, ply: 0x7a, phb: 0x8b, plb: 0xab, phk: 0x4b, phd: 0x0b, pld: 0x2b, php: 0x08, plp: 0x28, rti: 0x40, rts: 0x60, xba: 0xeb, asl: 0x0a, lsr: 0x4a, rol: 0x2a, ror: 0x6a, inc: 0x1a, dec: 0x3a, wai: 0xcb, nop: 0xea, tcd: 0x5b },
  rel: { bra: 0x80, beq: 0xf0, bne: 0xd0, bcc: 0x90, bcs: 0xb0, bmi: 0x30, bpl: 0x10 }
};
const INDEX = new Set(["ldx", "ldy", "cpx", "cpy"]);

/** text and { name: bytes } -> { bytes, labels }. origin = address of the first byte */
export function assemble(text, data, origin) {
  const labels = {}; let out;
  const value = (s, late) => { const parts = s.split(/(?=[+-])/).map(p => p.trim()); let v = 0;
    for(const p of parts) { const sign = p[0] === "-" ? -1 : 1, t = p.replace(/^[+-]/, ""), n = t[0] === "$" ? parseInt(t.slice(1), 16) : /^\d+$/.test(t) ? +t : t in labels ? labels[t] : late ? undefined : 0; if(n === undefined) throw Error("unknown: " + t); v += sign * n; }
    return v; };
  for(let pass = 0; pass < 2; pass++) {
    out = []; let a16 = false, x16 = false; const late = pass === 1;
    const word = v => out.push(v & 255, v >> 8 & 255);
    for(const raw of text.split("\n")) {
      let l = raw.replace(/;.*/, "").trim(); if(!l) continue;
      const label = l.match(/^(\w+):/); if(label) { labels[label[1]] = origin + out.length; l = l.slice(label[0].length).trim(); if(!l) continue; }
      const [, op, rest = ""] = l.match(/^(\S+)\s*(.*)$/);
      if(op === "a8" || op === "a16") { a16 = op === "a16"; continue; } if(op === "x8" || op === "x16") { x16 = op === "x16"; continue; }
      if(op === "data") { labels[rest] = origin + out.length; out.push(...data[rest]); continue; }
      const bad = () => Error("can not assemble: " + raw), code = kind => { const c = OPS[kind][op]; if(c === undefined) throw bad(); out.push(c); };
      if(!rest) code("none");
      else if(rest[0] === "#") { code("imm"); const v = value(rest.slice(1), late), two = op !== "rep" && op !== "sep" && (INDEX.has(op) ? x16 : a16); if(two) word(v); else { if(v > 255) throw bad(); out.push(v & 255); } }
      else if(op in OPS.rel) { code("rel"); const d = value(rest, late) - (origin + out.length + 1); if(late && (d < -128 || d > 127)) throw Error("too far: " + raw); out.push(d & 255); }
      else { const [, long, at, index] = rest.match(/^(l:)?(.*?)(?:,\s*([xy]))?$/), v = value(at, late), short = /^\$[0-9a-f]{2}(\+\d+)?$/.test(at) && !long && index !== "y";
        code((long ? "long" : short ? "dp" : "abs") + (index ?? "")); if(short) out.push(v & 255); else { word(v); if(long) out.push(v >> 16 & 255); } }
    }
  }
  return { bytes: out, labels };
}

// The main processor again, but only its most used instructions and all in one loop: no calls, few steps. The script engine of CS2 needs that, a call costs it as much as ten additions.
// Everything else (decimal numbers, stack tricks, block moves, interrupts ...) goes to cpu.js. Both must do exactly the same: tests/processors.test.mjs compares them.
const FAST = (function() {
  const mode = new Int8Array(256).fill(-1), what = new Uint8Array(256), len = new Uint8Array(256), inner = new Uint8Array(256), names = {};
  const MODES = { imp: 1, immM: 2, immX: 2, imm8: 2, rel: 2, dp: 2, dpx: 2, dpy: 2, idp: 2, idy: 2, idl: 2, ily: 2, abs: 3, abx: 3, aby: 3, abl: 4, alx: 4 }, order = Object.keys(MODES);
  // name, kind (r reads with the size of A, x with the size of X, w writes, m reads and writes, i = nothing), opcode, place, clocks as in cpu.js
  const add = (name, kind, list) => { const id = names[name] ??= Object.keys(names).length; for(const [op, place, cycles] of list) { mode[op] = order.indexOf(place); what[op] = id; len[op] = MODES[place]; const pointer = { idp: 2, idy: 2, idl: 3, ily: 3 }[place] ?? 0, data = kind === "m" ? 2 : kind === "i" || place.startsWith("imm") ? 0 : 1; inner[op] = cycles - MODES[place] - pointer - data; } };
  const eight = (b, w) => [[b + 5, "dp", 3], [b + 7, "idl", 6], ...(w ? [] : [[b + 9, "immM", 2]]), [b + 13, "abs", 4], [b + 15, "abl", 5], [b + 17, "idy", w ? 6 : 5], [b + 18, "idp", 5], [b + 21, "dpx", 4], [b + 23, "ily", 6], [b + 25, "aby", w ? 5 : 4], [b + 29, "abx", w ? 5 : 4], [b + 31, "alx", 5]];
  for(const [n, b] of [["lda", 0xa0], ["ora", 0x00], ["and", 0x20], ["eor", 0x40], ["adc", 0x60], ["cmp", 0xc0], ["sbc", 0xe0]]) add(n, "r", eight(b, false)); add("bit", "r", [[0x24, "dp", 3], [0x2c, "abs", 4], [0x34, "dpx", 4], [0x3c, "abx", 4]]);
  add("ldx", "x", [[0xa2, "immX", 2], [0xa6, "dp", 3], [0xae, "abs", 4], [0xb6, "dpy", 4], [0xbe, "aby", 4]]); add("ldy", "x", [[0xa0, "immX", 2], [0xa4, "dp", 3], [0xac, "abs", 4], [0xb4, "dpx", 4], [0xbc, "abx", 4]]); add("cpx", "x", [[0xe0, "immX", 2], [0xe4, "dp", 3], [0xec, "abs", 4]]); add("cpy", "x", [[0xc0, "immX", 2], [0xc4, "dp", 3], [0xcc, "abs", 4]]);
  add("sta", "w", eight(0x80, true)); add("stx", "w", [[0x86, "dp", 3], [0x8e, "abs", 4], [0x96, "dpy", 4]]); add("sty", "w", [[0x84, "dp", 3], [0x8c, "abs", 4], [0x94, "dpx", 4]]); add("stz", "w", [[0x64, "dp", 3], [0x74, "dpx", 4], [0x9c, "abs", 4], [0x9e, "abx", 5]]);
  add("inc", "m", [[0xe6, "dp", 5], [0xf6, "dpx", 6], [0xee, "abs", 6], [0xfe, "abx", 7]]); add("dec", "m", [[0xc6, "dp", 5], [0xd6, "dpx", 6], [0xce, "abs", 6], [0xde, "abx", 7]]); add("asl", "m", [[0x06, "dp", 5], [0x16, "dpx", 6], [0x0e, "abs", 6], [0x1e, "abx", 7]]); add("lsr", "m", [[0x46, "dp", 5], [0x56, "dpx", 6], [0x4e, "abs", 6], [0x5e, "abx", 7]]);
  add("branch", "i", [0x10, 0x30, 0x50, 0x70, 0x80, 0x90, 0xb0, 0xd0, 0xf0].map(op => [op, "rel", op === 0x80 ? 3 : 2]));
  add("one", "i", [[0x18, "imp", 2], [0x38, "imp", 2], [0xca, "imp", 2], [0x88, "imp", 2], [0xe8, "imp", 2], [0xc8, "imp", 2], [0x1a, "imp", 2], [0x3a, "imp", 2], [0xaa, "imp", 2], [0xa8, "imp", 2], [0x8a, "imp", 2], [0x98, "imp", 2], [0x9b, "imp", 2], [0xbb, "imp", 2], [0xeb, "imp", 3], [0x0a, "imp", 2], [0x4a, "imp", 2]]);
  add("rep", "i", [[0xc2, "imm8", 3], [0xe2, "imm8", 3]]); // the clocks of these without the ones for the stack
  add("push", "i", [[0x48, "imp", 2], [0xda, "imp", 2], [0x5a, "imp", 2], [0x8b, "imp", 2], [0x0b, "imp", 2]]); add("pull", "i", [[0x68, "imp", 3], [0xfa, "imp", 3], [0x7a, "imp", 3]]);
  add("jump", "i", [[0x4c, "abs", 3], [0x20, "abs", 4], [0x22, "abl", 5], [0x60, "imp", 4], [0x6b, "imp", 3]]);
  return { mode, what, len, inner, names };
})();

/** runs until the next event, or until something happens that only cpu.js knows */
function fastCpu(snes) {
  const { mode: MODE, what: WHAT, len: LEN, inner: INNER } = FAST, mem = snes.mem, base = snes.base, wbase = snes.wbase, speed = snes.speed, c = snes.cpu, br = c.br, r = c.r;
  return function() {
    while(snes.h < snes.next) {
      const pc = br[4], page = (r[1] << 16 | pc) >> 13, b0 = base[page], o = pc & 0x1fff; let op = 0, mode = -1, at = 0;
      if(b0 >= 0 && o < 0x1ffc) { at = b0 + o; op = mem[at]; mode = MODE[op]; }
      const what = WHAT[op], stack = br[3]; let d = 0;
      if(mode > 4 && mode < 12) { d = br[5] + mem[at + 1]; if(mode === 6) d += br[1]; else if(mode === 7) d += br[2]; if(mode > 7 ? d > 0x1ffc : d > 0xfffe) mode = -1; }          // near the end of a page or a bank: rare, the slow way
      if(mode < 0 || c.d && (what === 4 || what === 6) || what > 21 && (c.e || stack < 4 || stack > 0x1ff8)) { const k = c.step(); snes.h += k * 6; if(c.waiting || c.stopped || c.nmiWanted || c.irqWanted) return; continue; }
      const code = speed[page], len = LEN[op]; let t = len * code + INNER[op] * 6, adr = 0, value = 0; br[4] = pc + len;
      switch(mode) {
        case 0: break;                                                                                       // no address
        case 1: value = mem[at + 1]; if(!c.m) { value |= mem[at + 2] << 8; br[4] = pc + 3; t += code; } break;
        case 2: value = mem[at + 1]; if(!c.x) { value |= mem[at + 2] << 8; br[4] = pc + 3; t += code; } break;
        case 3: case 4: value = mem[at + 1]; break;
        case 5: case 6: case 7: adr = d; if(br[5] & 255) t += 6; break;
        case 8: adr = (r[0] << 16) + (mem[d] | mem[d + 1] << 8); t += 16; if(br[5] & 255) t += 6; break;
        case 9: { const q = mem[d] | mem[d + 1] << 8; adr = (r[0] << 16) + q + br[2]; t += 16; if(br[5] & 255) t += 6; if(what !== 12 && (!c.x || (q & 255) + br[2] > 255)) t += 6; break; }
        case 10: adr = mem[d] | mem[d + 1] << 8 | mem[d + 2] << 16; t += 24; if(br[5] & 255) t += 6; break;
        case 11: adr = (mem[d] | mem[d + 1] << 8 | mem[d + 2] << 16) + br[2]; t += 24; if(br[5] & 255) t += 6; break;
        case 12: adr = (r[0] << 16) + (mem[at + 1] | mem[at + 2] << 8); break;
        case 13: { const q = mem[at + 1]; adr = (r[0] << 16) + (q | mem[at + 2] << 8) + br[1]; if(what < 12 && (!c.x || q + br[1] > 255)) t += 6; break; }
        case 14: { const q = mem[at + 1]; adr = (r[0] << 16) + (q | mem[at + 2] << 8) + br[2]; if(what < 12 && (!c.x || q + br[2] > 255)) t += 6; break; }
        case 15: adr = mem[at + 1] | mem[at + 2] << 8 | mem[at + 3] << 16; break;
        case 16: adr = (mem[at + 1] | mem[at + 2] << 8 | mem[at + 3] << 16) + br[1]; break;
      }
      if(what < 20) {
        const byte = what < 8 || what === 12 || what > 14 ? c.m : c.x; adr &= 0xffffff;
        if(mode > 4 && (what < 12 || what > 15)) {          // read
          const p = adr >> 13, b = base[p], q = adr & 0x1fff;
          if(b >= 0 && q < 0x1fff) { const s = speed[p]; if(byte) { value = mem[b + q]; t += s; } else { value = mem[b + q] | mem[b + q + 1] << 8; t += s + s; } }
          else { snes.h += t - INNER[op] * 6; t = INNER[op] * 6; snes.openBus = mode > 7 && mode < 12 ? mem[d + (mode > 9 ? 2 : 1)] : mem[at + len - 1]; value = snes.read(adr); if(!byte) value |= snes.read(adr + 1) << 8; }
        }
        switch(what) {
          case 0: if(byte) { br[0] = br[0] & 0xff00 | value; c.z = value === 0; c.n = value > 127; } else { br[0] = value; c.z = value === 0; c.n = value > 32767; } break;
          case 1: case 2: case 3: { const a = br[0]; value = what === 1 ? a | value : what === 3 ? a ^ value : byte ? a & (value | 0xff00) : a & value; br[0] = value; if(byte) { c.z = (value & 255) === 0; c.n = (value & 128) !== 0; } else { c.z = value === 0; c.n = value > 32767; } break; }
          case 4: case 6: {
            const a = br[0]; if(byte) { if(what === 6) value ^= 255; const s = (a & 255) + value + (c.c ? 1 : 0); c.v = (~(a ^ value) & (value ^ s) & 128) !== 0; c.c = s > 255; c.z = (s & 255) === 0; c.n = (s & 128) !== 0; br[0] = a & 0xff00 | s & 255; }
            else { if(what === 6) value ^= 65535; const s = a + value + (c.c ? 1 : 0); c.v = (~(a ^ value) & (value ^ s) & 32768) !== 0; c.c = s > 65535; c.z = (s & 65535) === 0; c.n = (s & 32768) !== 0; br[0] = s; } break;
          }
          case 5: case 10: case 11: { const a = br[what === 5 ? 0 : what - 9]; if(byte) { const s = (a & 255) - value; c.c = s >= 0; c.z = s === 0; c.n = (s & 128) !== 0; } else { const s = a - value; c.c = s >= 0; c.z = s === 0; c.n = (s & 32768) !== 0; } break; }
          case 7: { const a = br[0]; if(byte) { c.z = (a & value & 255) === 0; c.n = value > 127; c.v = (value & 64) !== 0; } else { c.z = (a & value) === 0; c.n = value > 32767; c.v = (value & 16384) !== 0; } break; }
          case 8: case 9: br[what - 7] = value; c.z = value === 0; c.n = value > (byte ? 127 : 32767); break;
          case 12: value = br[0]; break; case 13: value = br[1]; break; case 14: value = br[2]; break; case 15: value = 0; break;
          case 16: value = byte ? value + 1 & 255 : value + 1 & 65535; c.z = value === 0; c.n = value > (byte ? 127 : 32767); break;
          case 17: value = byte ? value - 1 & 255 : value - 1 & 65535; c.z = value === 0; c.n = value > (byte ? 127 : 32767); break;
          case 18: if(byte) { c.c = value > 127; value = value << 1 & 255; c.n = value > 127; } else { c.c = value > 32767; value = value << 1 & 65535; c.n = value > 32767; } c.z = value === 0; break;
          case 19: c.c = (value & 1) === 1; value >>= 1; c.z = value === 0; c.n = false; break;
        }
        if(what > 11) {          // write
          const p = adr >> 13, b = wbase[p], q = adr & 0x1fff;
          if(b >= 0 && q < 0x1fff) {
            const w = b + q, s = speed[p], low = value & 255; if(mem[w] !== low) { mem[w] = low; snes.quiet = false; } t += s; if(!byte) { const high = value >> 8; if(mem[w + 1] !== high) { mem[w + 1] = high; snes.quiet = false; } t += s; }
          } else {
            snes.h += t - INNER[op] * 6; t = INNER[op] * 6; if(byte) snes.write(adr, value); else if(what > 15) { snes.write(adr + 1, value >> 8); snes.write(adr, value); } else { snes.write(adr, value); snes.write(adr + 1, value >> 8); }
            snes.h += t; if(c.nmiWanted || c.irqWanted) return; continue;
          }
        }
        snes.h += t;
      } else if(what === 20) {          // branches
        let go = true; switch(op) { case 0x10: go = !c.n; break; case 0x30: go = c.n; break; case 0x50: go = !c.v; break; case 0x70: go = c.v; break; case 0x90: go = !c.c; break; case 0xb0: go = c.c; break; case 0xd0: go = !c.z; break; case 0xf0: go = c.z; break; }
        if(!go) { snes.h += t; continue; } snes.h += t - INNER[op] * 6; const rest = op === 0x80 ? 1 : INNER[op] + 1; br[4] = pc + 2 + (value > 127 ? value - 256 : value); if(value > 127) { c.cyclesLeft = rest; snes.memOps = 0; snes.loop(); } snes.h += rest * 6;
      } else if(what === 21) {          // one byte, only registers
        snes.h += t; let i = -1;
        switch(op) {
          case 0x18: c.c = false; break; case 0x38: c.c = true; break;
          case 0xca: i = 1; value = br[1] - 1; break; case 0x88: i = 2; value = br[2] - 1; break; case 0xe8: i = 1; value = br[1] + 1; break; case 0xc8: i = 2; value = br[2] + 1; break;
          case 0x1a: i = 0; value = br[0] + 1; break; case 0x3a: i = 0; value = br[0] - 1; break; case 0xaa: i = 1; value = br[0]; break; case 0xa8: i = 2; value = br[0]; break; case 0x8a: i = 0; value = br[1]; break; case 0x98: i = 0; value = br[2]; break; case 0x9b: i = 2; value = br[1]; break; case 0xbb: i = 1; value = br[2]; break;
          case 0xeb: value = br[0] >> 8; br[0] = br[0] << 8 | value; c.z = value === 0; c.n = value > 127; break;
          case 0x0a: i = 0; value = br[0]; c.c = (value & (c.m ? 128 : 32768)) !== 0; value <<= 1; if(!c.m) snes.h += 12; break; case 0x4a: i = 0; value = c.m ? br[0] & 255 : br[0]; c.c = (value & 1) === 1; value >>= 1; if(!c.m) snes.h += 12; break;
        }
        if(i === 0) { if(c.m) { br[0] = br[0] & 0xff00 | value & 255; c.z = (value & 255) === 0; c.n = (value & 128) !== 0; } else { br[0] = value; c.z = (value & 65535) === 0; c.n = (value & 32768) !== 0; } }
        else if(i > 0) { if(c.x) { br[i] = value & 255; c.z = (value & 255) === 0; c.n = (value & 128) !== 0; } else { br[i] = value; c.z = (value & 65535) === 0; c.n = (value & 32768) !== 0; } }
      } else if(what === 22) {          // rep, sep
        snes.h += t; const on = op === 0xe2; if(value & 128) c.n = on; if(value & 64) c.v = on; if(value & 32) c.m = on; if(value & 16) { c.x = on; } if(value & 8) c.d = on; if(value & 4) c.i = on; if(value & 2) c.z = on; if(value & 1) c.c = on; if(c.x) { br[1] &= 255; br[2] &= 255; }
      } else {          // the stack, always in the first 8 KB here. push 23, pull 24, jumps 25
        let n = 0, target = pc;
        if(what === 23) { if(op === 0x48) { value = br[0]; n = c.m ? 1 : 2; } else if(op === 0x8b) { value = r[0]; n = 1; } else if(op === 0x0b) { value = br[5]; n = 2; } else { value = br[op === 0xda ? 1 : 2]; n = c.x ? 1 : 2; } }
        else if(what === 25) { const next = pc + len - 1 & 65535; if(op === 0x20) { value = next; n = 2; target = adr & 65535; } else if(op === 0x22) { value = next; n = 3; target = adr & 65535; } else if(op === 0x4c) target = adr & 65535; }
        if(n > 0) {
          let s = stack; if(n === 3) { if(mem[s] !== r[1]) { mem[s] = r[1]; snes.quiet = false; } s--; } if(n > 1) { const v = value >> 8; if(mem[s] !== v) { mem[s] = v; snes.quiet = false; } s--; } const v = value & 255; if(mem[s] !== v) { mem[s] = v; snes.quiet = false; } br[3] = s - 1; t += n * 8;
        } else if(what === 24) {
          const byte = op === 0x68 ? c.m : c.x, i = op === 0x68 ? 0 : op === 0xfa ? 1 : 2; if(byte) { value = mem[stack + 1]; br[3] = stack + 1; t += 8; c.z = value === 0; c.n = value > 127; br[i] = i === 0 ? br[0] & 0xff00 | value : value; } else { value = mem[stack + 1] | mem[stack + 2] << 8; br[3] = stack + 2; t += 16; c.z = value === 0; c.n = value > 32767; br[i] = value; }
        } else if(op === 0x60) { target = (mem[stack + 1] | mem[stack + 2] << 8) + 1; br[3] = stack + 2; t += 16; } else if(op === 0x6b) { target = (mem[stack + 1] | mem[stack + 2] << 8) + 1; r[1] = mem[stack + 3]; br[3] = stack + 3; t += 24; }
        if(what === 25) { br[4] = target; if(op === 0x22) r[1] = adr >> 16; else if(op === 0x4c && target < pc + 3) { snes.h += t - INNER[op] * 6; c.cyclesLeft = INNER[op]; snes.memOps = 0; snes.loop(); snes.h += INNER[op] * 6; continue; } }
        snes.h += t;
      }
    }
  };
}

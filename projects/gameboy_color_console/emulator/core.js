// The Game Boy Color, and in it the first Game Boy, written for a script engine without compiler: CS2 most likely runs map scripts that way, a call costs it as much as ten additions.
// core.js is the source, make.mjs writes the instructions of the processor into it: gameboy.js. Never edit gameboy.js.          node emulator/make.mjs
// What makes it fast: nothing is counted along. The place of the picture beam, the timer and the clock are worked out from the time only when somebody asks. The processor runs without a break until the next moment at which something happens (next).
// Times are machine cycles: 1048576 per second, 114 per line, 17556 per picture. The Color can run twice as fast: then the time T counts twice as fast too (ds = 1), and everything about the picture shifts by ds.
// One number of a picture (pic) = 4 points of one byte each, the left one lowest: palette * 4 + color, sprites + 32, 32 = white (no picture). The colors of every line are in colors, and palettes[line] is a number that says which ones: same number = same colors.
// The hidden banks of the memory lie behind the visible 64 KB and change places with it: a copy of 4 or 8 KB costs a script nothing, a question at every access would.
// This file began as projects/gameboy_console/emulator/core.js.
const GB_FRAME = 17556, GB_FPS = 1048576 / GB_FRAME, NEVER = 0x3fffffff, VBLANK = 144 * 114, DRAWN = 63;

/** what the label of a cartridge says. missing = why it can not run */
function readHeader(rom) {
  const h = { title: "", kind: rom[0x147], battery: false, mbc: -1, rtc: false, ram: 0, color: (rom[0x143] & 128) !== 0, missing: "" }; if(rom.length < 0x8000) { h.missing = "NOT A GAME BOY ROM"; return h; }
  let sum = 0; for(let i = 0x134; i < 0x14d; i++) sum = sum - rom[i] - 1 & 255; for(let i = 0x134; i < 0x144 && rom[i]; i++) h.title += rom[i] > 31 && rom[i] < 127 ? String.fromCharCode(rom[i]) : "";
  const k = h.kind; h.mbc = k === 0 || k === 8 || k === 9 ? 0 : k > 0 && k < 4 ? 1 : k === 5 || k === 6 ? 2 : k >= 0x0f && k <= 0x13 ? 3 : k >= 0x19 && k <= 0x1e ? 5 : -1;
  h.battery = [3, 6, 9, 0x0f, 0x10, 0x13, 0x1b, 0x1e].includes(k); h.rtc = k === 0x0f || k === 0x10; h.ram = h.mbc === 2 ? 512 : [0, 2048, 8192, 32768, 131072, 65536][rom[0x149]] ?? 0;
  if(sum !== rom[0x14d]) h.missing = "NOT A GAME BOY ROM"; else if(h.mbc < 0) h.missing = "SPECIAL CHIP, NOT SUPPORTED"; return h;
}
const FOUR = new Int32Array(16), MIRROR = new Uint8Array(256); for(let i = 0; i < 256; i++) for(let b = 0; b < 8; b++) if(i >> b & 1) MIRROR[i] |= 128 >> b; for(let i = 0; i < 16; i++) for(let b = 0; b < 4; b++) if(i >> b & 1) FOUR[i] |= 1 << (3 - b) * 8;          // 4 bits -> 4 bytes
const WHITE = 0x20202020, BANK = 0x10000, WORK = 0x12000;

/** seconds = the clock for cartridges that have one */
function GameBoy(image, seconds = () => 0) {
  const head = readHeader(image); let size = 0x8000; while(size < image.length) size *= 2; const rom = image.length === size ? image : new Uint8Array(size).fill(0xff); if(rom !== image) rom.set(image);
  const mem = new Uint8Array(0x1a000), sram = new Uint8Array(Math.max(head.ram, 1)), banks = size >> 14, kind = new Uint8Array(size), pic = new Int32Array(144 * 40), R = new Int32Array(9), mbc = head.mbc, cgb = head.color;
  let low = 0, high = 0, ramOn = false, ramAt = 0, bank1 = 1, bank2 = 0, mode = 0, clock = -1, rtcOff = 0, rtcLatch = [0, 0, 0, 0, 0], rtcHalt = -1, latched = 1;
  let T = 0, time = 0, over = 0, next = 0, cut = false, iff = 0, ie = 0, ime = false, eiWait = false, halted = false, haltBug = false;
  let divBase = 0, tima = 0, tma = 0, tac = 0, timaT = 0, timerAt = NEVER, serialAt = NEVER, F = 0, lcdAt = NEVER, lcdc = 0, stat = 0, lyc = 0;
  let want = false, drawing = false, winLine = 0, winSeen = false, oamNew = true, offSince = 0, pads = 0, ds = 0, key1 = 0, until = 0, stall = 0, vbank = 0, wbank = 1, hdma = 0, hLeft = 0, hFrom = 0, hTo = 0, sum = 0; const ended = [0, 0, 0, 0];
  const pal = new Uint8Array(128), rgb = new Int16Array(64), colors = new Int16Array(144 * 64), palettes = new Int32Array(144), swap = new Uint8Array(0x2000);
  const me = { pic, colors, palettes, sram, head, mem, ready: false, fps: GB_FPS };

  // ------------------------------------------------------------ cartridge
  function banking() { if(mbc === 1) { low = mode ? (bank2 << 5) % banks * 0x4000 : 0; high = ((bank2 << 5 | bank1) % banks - 1) * 0x4000; ramAt = mode ? bank2 * 0x2000 : 0; } else high = (bank1 % banks - 1) * 0x4000; }
  function toCart(q, v) {
    if(mbc === 1) { if(q < 0x2000) ramOn = (v & 15) === 10; else if(q < 0x4000) bank1 = v & 31 || 1; else if(q < 0x6000) bank2 = v & 3; else mode = v & 1; }
    else if(mbc === 2) { if(q < 0x4000) { if(q & 0x100) bank1 = v & 15 || 1; else ramOn = (v & 15) === 10; } }
    else if(mbc === 3) { if(q < 0x2000) ramOn = (v & 15) === 10; else if(q < 0x4000) bank1 = v & 127 || 1; else if(q < 0x6000) { if(v < 8) { ramAt = (v & 3) * 0x2000; clock = -1; } else clock = v < 13 ? v - 8 : -1; } else { if(v === 1 && latched === 0) rtcLatch = rtcNow(); latched = v; } }
    else if(mbc === 5) { if(q < 0x2000) ramOn = (v & 15) === 10; else if(q < 0x3000) bank1 = bank1 & 256 | v; else if(q < 0x4000) bank1 = bank1 & 255 | (v & 1) << 8; else if(q < 0x6000) ramAt = (v & 15) * 0x2000; }
    if(mbc) banking();
  }
  function rtcNow() { const s = Math.max(0, (rtcHalt >= 0 ? rtcHalt : Math.floor(seconds())) + rtcOff), d = Math.floor(s / 86400); return [s % 60, Math.floor(s / 60) % 60, Math.floor(s / 3600) % 24, d & 255, d >> 8 & 1 | (rtcHalt >= 0 ? 64 : 0) | (d > 511 ? 128 : 0)]; }
  function setRtc(k, v) { const p = rtcNow(); p[k] = v; const s = Math.floor(seconds()), was = rtcHalt; rtcHalt = p[4] & 64 ? s : -1; rtcOff = p[0] + p[1] * 60 + p[2] * 3600 + (p[3] | (p[4] & 1) << 8) * 86400 - s; if(k < 4 && was >= 0) rtcHalt = s; }
  me.getClock = () => head.rtc ? [rtcOff, rtcHalt] : undefined; me.setClock = c => { if(head.rtc && Array.isArray(c)) { rtcOff = c[0] | 0; rtcHalt = c[1] ?? -1; } };

  // ------------------------------------------------------------ timer, clock, beam: all from the time T
  function syncTimer() {
    const p = tac & 3 ? 1 << (tac & 3) * 2 : 256; if(tac & 4) { let x = tima + Math.floor((T - divBase) / p) - Math.floor((timaT - divBase) / p); if(x > 255) { iff |= 4; x = tma + (x - 256) % (256 - tma); } tima = x; timerAt = (Math.floor((T - divBase) / p) + 256 - tima) * p + divBase; } else timerAt = NEVER;
    timaT = T; soon();
  }
  function soon() { next = timerAt < lcdAt ? timerAt : lcdAt; if(serialAt < next) next = serialAt; }
  function place() { const p = T - F >> ds; return p >= GB_FRAME ? p - GB_FRAME : p; }
  function level(p) {          // is one of the wanted reasons for the LCD interrupt true at this place of the beam?
    const y = p / 114 | 0, x = p - y * 114; if(stat & 64 && (y === 153 && x > 0 ? 0 : y) === lyc) return true;
    return y > 143 ? (stat & 16) !== 0 : x < 20 ? (stat & 32) !== 0 : x >= DRAWN && (stat & 8) !== 0;
  }
  /** the next place after p at which something has to be done */
  function plan(p) {
    let n = p < VBLANK ? VBLANK : GB_FRAME, y;
    if(p < VBLANK) { if(drawing || stat & 8 || hdma) { y = p < DRAWN ? 0 : ((p - DRAWN) / 114 | 0) + 1; if(y < 144 && y * 114 + DRAWN < n) n = y * 114 + DRAWN; } if(stat & 32) { y = ((p / 114 | 0) + 1) * 114; if(y < n) n = y; } }
    if(stat & 64 && lyc < 154) { y = lyc ? lyc * 114 : 153 * 114 + 1; if(y > p && y < n) n = y; } lcdAt = F + (n << ds); soon();
  }
  function beam() {
    let p = lcdAt - F >> ds; const before = (stat & 0x78) !== 0 && level(p - 1); if(p === GB_FRAME) { F += GB_FRAME << ds; p = 0; drawing = want; want = false; winLine = 0; winSeen = false; }
    if(p === VBLANK) { iff |= 1; if(drawing) { drawing = false; me.ready = true; } } else if(p < VBLANK && p % 114 === DRAWN) { if(drawing) paint(p / 114 | 0); if(hdma && !halted) copyBlock(); }
    if((stat & 0x78) !== 0 && !before && level(p)) iff |= 2; plan(p);
  }
  function events() { while(T >= next) { if(T >= lcdAt) beam(); if(T >= timerAt) syncTimer(); if(T >= serialAt) { serialAt = NEVER; mem[0xff01] = 255; mem[0xff02] &= 127; iff |= 8; soon(); } } }
  /** when will LY or STAT say something else, seen from the time q? */
  function changes(q) { if(!(lcdc & 128)) return NEVER; const p = q - F >> ds, w = p >= GB_FRAME ? p - GB_FRAME : p, x = w % 114, y = w / 114 | 0; return F + (p + (y === 153 && x === 0 ? 1 : (y > 143 || x >= DRAWN ? 114 : x < 20 ? 20 : DRAWN) - x) << ds); }

  // ------------------------------------------------------------ only in the Color: banks, copies by the picture chip, palettes, double speed
  function trade(at, store, n) { swap.set(mem.subarray(at, at + n)); mem.copyWithin(at, store, store + n); mem.set(n === 0x2000 ? swap : swap.subarray(0, n), store); }
  /** 16 bytes to the memory of the picture. The processor stands still for 8 cycles */
  function copyBlock() { for(let i = 0; i < 16; i++) mem[0x8000 | hTo + i & 0x1fff] = peek(hFrom + i & 65535); hFrom = hFrom + 16 & 65535; hTo = hTo + 16 & 0x1fff; stall += 8 << ds; if(--hLeft === 0) hdma = 0; }
  const peek = q => q < 0x4000 ? rom[q + low] : q < 0x8000 ? rom[q + high] : q < 0xa000 || q >= 0xc000 && q < 0xe000 ? mem[q] : q < 0xc000 ? rdio(q) : mem[q - 0x2000];
  /** one of 64 colors, 5 bits for red, green, blue. sum stays the same for the same colors, in whatever order they were written */
  function setColor(i, v) { v &= 0x7fff; if(rgb[i] !== v) { sum = sum ^ mixed(i, rgb[i]) ^ mixed(i, v); rgb[i] = v; } }
  const mixed = (i, v) => { const h = Math.imul(v + 1 + (i << 15), 0x9e3779b1); return Math.imul(h ^ h >>> 15, 0x85ebca6b) >> 2; };
  function setPalette(at, v) { const i = mem[at] & 63, k = (at === 0xff6a ? 64 : 0) + i; pal[k] = v; setColor(k >> 1, pal[k & 126] | pal[k | 1] << 8); if(mem[at] & 128) mem[at] = 128 | i + 1 & 63; }
  /** the instruction STOP: how the speed is changed. Returns the new end of this run */
  function changeSpeed(end) {
    syncTimer(); divBase = timaT = T; syncTimer(); const on = lcdc & 128, p = T - F >> ds; ds ^= 1; key1 = ds << 7; if(on) { F = T - (p << ds); plan(p >= GB_FRAME ? p - GB_FRAME : p); if(p >= GB_FRAME) { F += GB_FRAME << ds; plan(p - GB_FRAME); } }
    for(let i = 0; i < 4; i++) if(ended[i] > T && ended[i] !== NEVER) ended[i] = T + (ds ? (ended[i] - T) * 2 : ended[i] - T >> 1); return until = T + (ds ? (end - T) * 2 : end - T >> 1);
  }
  function rdcolor(q) {
    switch(q) { case 0xff4d: return key1 | 0x7e; case 0xff4f: return vbank | 0xfe; case 0xff55: return hdma ? hLeft - 1 : hLeft ? 128 | hLeft - 1 : 255; case 0xff68: case 0xff6a: return mem[q] | 64; case 0xff69: return pal[mem[0xff68] & 63]; case 0xff6b: return pal[64 + (mem[0xff6a] & 63)]; case 0xff56: return mem[q] & 0xc1 | 0x3e; case 0xff6c: return mem[q] | 0xfe; case 0xff70: return mem[q] & 7 | 0xf8; case 0xff72: case 0xff73: case 0xff74: return mem[q]; case 0xff75: return mem[q] | 0x8f; case 0xff76: case 0xff77: return 0; }
    return 255;
  }
  function wrcolor(q, v) {
    switch(q) {
      case 0xff4d: key1 = key1 & 128 | v & 1; return; case 0xff4f: if((v & 1) !== vbank) { vbank = v & 1; trade(0x8000, BANK, 0x2000); } return;
      case 0xff70: { const b = v & 7 || 1; if(b !== wbank) { trade(0xd000, WORK + wbank * 0x1000, 0x1000); wbank = b; trade(0xd000, WORK + b * 0x1000, 0x1000); } return; }
      case 0xff69: setPalette(0xff68, v); return; case 0xff6b: setPalette(0xff6a, v); return;
      case 0xff51: hFrom = hFrom & 0xf0 | v << 8; return; case 0xff52: hFrom = hFrom & 0xff00 | v & 0xf0; return; case 0xff53: hTo = hTo & 0xf0 | (v & 31) << 8; return; case 0xff54: hTo = hTo & 0x1f00 | v & 0xf0; return;
      case 0xff55: if(hdma && !(v & 128)) { hdma = 0; return; } hLeft = (v & 127) + 1; cut = true; if(v & 128) { hdma = 1; if(lcdc & 128) { const p = place(); plan(p); if(p < VBLANK && p % 114 >= DRAWN) copyBlock(); } else copyBlock(); } else { hdma = 0; while(hLeft) copyBlock(); } return;
    }
  }

  // ------------------------------------------------------------ registers
  function rdio(q) {
    if(q < 0xc000) { if(!ramOn) return 255; if(clock >= 0) return rtcLatch[clock]; if(!head.ram) return 255; const v = sram[(q - 0xa000 + ramAt) % head.ram]; return mbc === 2 ? v | 240 : v; }
    if(q < 0xfe00) return mem[q - 0x2000]; if(q < 0xff00) return q < 0xfea0 ? mem[q] : 0;
    switch(q) {
      case 0xff00: { const s = mem[q] & 0x30; let v = 15; if(!(s & 16)) v &= ~pads; if(!(s & 32)) v &= ~(pads >> 4); return 0xc0 | s | v & 15; }
      case 0xff01: return mem[q]; case 0xff02: return mem[q] | 0x7e; case 0xff04: return T - divBase >> 6 & 255; case 0xff05: syncTimer(); return tima; case 0xff06: return tma; case 0xff07: return tac | 0xf8; case 0xff0f: if(T >= next) events(); return iff | 0xe0;
      case 0xff40: return lcdc; case 0xff41: { if(!(lcdc & 128)) return stat | 128; const p = place(), y = p / 114 | 0, x = p - y * 114; return 128 | stat | ((y === 153 && x > 0 ? 0 : y) === lyc ? 4 : 0) | (y > 143 ? 1 : x < 20 ? 2 : x < DRAWN ? 3 : 0); }
      case 0xff44: { if(!(lcdc & 128)) return 0; const p = place(), y = p / 114 | 0; return y === 153 && p > 153 * 114 ? 0 : y; } case 0xff45: return lyc;
      case 0xff26: { let v = mem[q] & 128 | 0x70; for(let i = 0; i < 4; i++) if(ended[i] > T) v |= 1 << i; return v; }
    }
    if(q >= 0xff10 && q < 0xff30) return mem[q] | SOUND[q - 0xff10]; return q >= 0xff30 && q < 0xff4c ? mem[q] : cgb ? rdcolor(q) : 255;
  }
  function wrio(q, v) {
    if(q < 0x8000) return toCart(q, v); if(q < 0xc000) { if(!ramOn) return; if(clock >= 0) setRtc(clock, v); else if(head.ram) sram[(q - 0xa000 + ramAt) % head.ram] = v; return; }
    if(q < 0xfe00) { mem[q - 0x2000] = v; return; } if(q < 0xff00) { if(q < 0xfea0) { mem[q] = v; oamNew = true; } return; }
    if(T >= next) events(); mem[q] = v; if(q > 0xff4c && q !== 0xffff) { if(cgb) wrcolor(q, v); return; }
    switch(q) {
      case 0xffff: ie = v & 31; cut = true; return; case 0xff0f: iff = v & 31; cut = true; return;
      case 0xff02: if((v & 129) === 129) { serialAt = T + 1024; if(me.serial) me.serial(mem[0xff01]); soon(); cut = true; } return;          // no cable: nobody answers
      case 0xff04: syncTimer(); { const half = tac & 3 ? 1 << (tac & 3) * 2 - 1 : 128; if(tac & 4 && T - divBase & half) { if(++tima > 255) { tima = tma; iff |= 4; } } } divBase = timaT = T; syncTimer(); cut = true; return;
      case 0xff05: syncTimer(); tima = v; syncTimer(); cut = true; return; case 0xff06: syncTimer(); tma = v; return; case 0xff07: syncTimer(); tac = v & 7; syncTimer(); cut = true; return;
      case 0xff40: { const was = lcdc; lcdc = v; if((was ^ v) & 4) oamNew = true; if((was ^ v) & 128) { if(v & 128) { F = T; drawing = drawing || want; want = false; winLine = 0; winSeen = false; plan(0); if(stat & 0x78 && level(0)) iff |= 2; } else { lcdAt = NEVER; offSince = T; soon(); } cut = true; } return; }
      case 0xff41: case 0xff45: { const on = lcdc & 128, p = on ? place() : 0, before = on && level(p); if(q === 0xff41) stat = v & 0x78; else lyc = v; if(on) { if(!before && level(p)) iff |= 2; plan(p); cut = true; } return; }
      case 0xff46: { const from = v << 8; for(let i = 0; i < 160; i++) mem[0xfe00 + i] = peek(from + i); oamNew = true; return; }
      case 0xff26: if(!(v & 128)) { for(let i = 0xff10; i < 0xff26; i++) mem[i] = 0; ended.fill(0); } return;
      case 0xff14: case 0xff19: case 0xff1e: case 0xff23: { const i = (q - 0xff14) / 5, dac = i === 2 ? mem[0xff1a] & 128 : mem[q - 2] & 0xf8; if(v & 128 && mem[0xff26] & 128) ended[i] = !dac ? 0 : v & 64 ? T + (i === 2 ? 256 - mem[q - 3] : 64 - (mem[q - 3] & 63)) * (4096 << ds) : NEVER; return; }
    }
  }

  // ------------------------------------------------------------ picture
  const raw = new Int32Array(48), first = new Int32Array(48), taken = new Int32Array(48), lists = Array.from({ length: 144 }, () => []); let ranked = false, old = 0;
  // old games: the four greys of each of their three palettes get colors. Background, sprites, sprites with the second palette
  const OLD = [[0x7fff, 0x56b5, 0x294a, 0, 0x7fff, 0x56b5, 0x294a, 0, 0x7fff, 0x56b5, 0x294a, 0], [0x467a, 0x2e71, 0x1d89, 0x0ca4, 0x467a, 0x2e71, 0x1d89, 0x0ca4, 0x467a, 0x2e71, 0x1d89, 0x0ca4], [0x7fff, 0x5f8f, 0x4ec4, 0x18a3, 0x7fff, 0x3a9f, 0x1d38, 0x0c65, 0x7fff, 0x32bf, 0x7149, 0x18a3]];
  me.paintOld = n => { old = n; for(let i = 0; i < 4; i++) { setColor(i, OLD[n][i]); setColor(32 + i, OLD[n][4 + i]); setColor(36 + i, OLD[n][8 + i]); } for(let y = 0; y < 144; y++) { colors.set(rgb, y * 64); palettes[y] = sum; } }; me.oldColors = OLD.length;
  /** four points through one of the palettes of the first Game Boy */
  const shades = (p, w) => { let o = 0; for(let k = 0; k < 32; k += 8) o |= (p >> (w >> k & 3) * 2 & 3) << k; return o; };
  /** a white picture */
  function blank() { pic.fill(WHITE); for(let y = 0; y < 144; y++) { colors[y * 64 + 32] = 0x7fff; palettes[y] = ~sum; } }
  function sortSprites() {          // which ones are on which line, the front one first: the first in the list, in old games the one that is farther left
    oamNew = false; const tall = lcdc & 4 ? 16 : 8; for(let y = 0; y < 144; y++) if(lists[y].length) lists[y].length = 0;
    for(let a = 0xfe00; a < 0xfea0; a += 4) { const top = mem[a] - 16; for(let y = top < 0 ? 0 : top, end = top + tall > 144 ? 144 : top + tall; y < end; y++) { const l = lists[y]; if(l.length < 10) l.push(a); } }
    if(!cgb || mem[0xff6c] & 1) for(let y = 0; y < 144; y++) { const l = lists[y]; for(let i = 1; i < l.length; i++) { const a = l[i], x = mem[a + 1]; let k = i; while(k > 0 && mem[l[k - 1] + 1] > x) { l[k] = l[k - 1]; k--; } l[k] = a; } }
  }
  /** n tiles of the background from tile tx of a line of the map on -> raw, two numbers each, from place o on. Tiles in front of the sprites are marked in first */
  function tiles(map, tx, n, row, o) {
    const v0 = vbank ? 0x8000 : 0, v1 = vbank ? 0 : 0x8000, unsigned = lcdc & 16; map += v0;
    for(; n > 0; n--, o += 2) {
      const t = mem[map + tx]; let a = (unsigned ? 0x8000 + t * 16 : 0x9000 + (t << 24 >> 20)) + v0 + row, p = 0;
      if(cgb) {
        const at = mem[map + tx - v0 + v1]; if(at !== 0) { if(at & 8) a += v1 - v0; if(at & 64) a += 14 - row * 2; p = (at & 7) * 0x04040404; if(at & 128) { ranked = true; first[o] = first[o + 1] = -1; } else first[o] = first[o + 1] = 0; if(at & 32) { const lo = MIRROR[mem[a]], hi = MIRROR[mem[a + 1]]; raw[o] = FOUR[lo >> 4] | FOUR[hi >> 4] << 1 | p; raw[o + 1] = FOUR[lo & 15] | FOUR[hi & 15] << 1 | p; tx = tx + 1 & 31; continue; } } else first[o] = first[o + 1] = 0;
      }
      const lo = mem[a], hi = mem[a + 1]; raw[o] = FOUR[lo >> 4] | FOUR[hi >> 4] << 1 | p; raw[o + 1] = FOUR[lo & 15] | FOUR[hi & 15] << 1 | p; tx = tx + 1 & 31;
    }
  }
  /** moves the first n numbers of a line to the left by s bits */
  function shift(w, n, half, s) { if(s === 0) { if(half) for(let i = 0; i < n; i++) w[i] = w[i + 1]; } else { const u = 32 - s; for(let i = 0, x = w[half]; i < n; i++) { const y = w[i + half + 1]; w[i] = x >>> s | y << u; x = y; } } }
  function paint(y) {
    const line = y * 40; if(palettes[y] !== sum) { palettes[y] = sum; colors.set(rgb, y * 64); } ranked = false; let back = true;
    if(lcdc & 1 || cgb) {
      const scx = mem[0xff43], v = y + mem[0xff42] & 255, row = (v & 7) * 2; if(mem[0xff4a] === y) winSeen = true; const wx = mem[0xff4b] - 7, win = (lcdc & 32) !== 0 && winSeen && wx < 160 && y >= mem[0xff4a], many = win ? (wx < 0 ? 0 : wx + 3 >> 2) : 40;
      if(many > 0) { tiles((lcdc & 8 ? 0x9c00 : 0x9800) + (v >> 3) * 32, scx >> 3, (many >> 1) + 2, row, 0); if(scx & 7) { shift(raw, many, scx >> 2 & 1, (scx & 3) * 8); if(ranked) shift(first, many, scx >> 2 & 1, (scx & 3) * 8); } } else first.fill(0);
      for(let i = 0; i < many; i++) pic[line + i] = raw[i];
      if(win) {
        const wm = (lcdc & 64 ? 0x9c00 : 0x9800) + (winLine >> 3) * 32, wr = (winLine & 7) * 2; winLine++;
        if(wx < 0) { tiles(wm, 0, 22, wr, 0); shift(raw, 40, -wx >> 2, (-wx & 3) * 8); if(ranked) shift(first, 40, -wx >> 2, (-wx & 3) * 8); for(let i = 0; i < 40; i++) pic[line + i] = raw[i]; }
        else {
          let b = wx >> 2; const s = (wx & 3) * 8; if(s === 0) { tiles(wm, 0, 41 - b >> 1, wr, b); for(; b < 40; b++) pic[line + b] = raw[b]; }
          else { const keep = (1 << s) - 1, u = 32 - s, bg = raw[b] & keep, fg = first[b] & keep; tiles(wm, 0, 42 - b >> 1, wr, b); let x = bg, z = fg; for(; b < 40; b++) { const w = raw[b], f = first[b]; pic[line + b] = raw[b] = x | w << s; first[b] = z | f << s; x = w >>> u; z = f >>> u; } }
        }
      }
      if(!cgb) { const p = mem[0xff47]; if(p !== 0xe4) { let w = -1, o = 0; for(let i = line; i < line + 40; i++) { const x = pic[i]; if(x !== w) { w = x; o = shades(p, x); } pic[i] = o; } } }
    } else { raw.fill(0); back = false; pic.fill(0, line, line + 40); }
    if(!(lcdc & 2)) return; if(oamNew) sortSprites(); const l = lists[y]; if(!l.length) return; const tall = lcdc & 4 ? 15 : 7, v0 = vbank ? 0x8000 : 0; taken.fill(0); if(cgb && !(lcdc & 1)) back = false;
    for(let k = 0; k < l.length; k++) {
      const s = l[k], x = mem[s + 1]; if(x === 0 || x >= 168) continue; const at = mem[s + 3]; let r = y + 16 - mem[s]; if(at & 64) r = tall - r; const a = 0x8000 + (cgb && at & 8 ? 0x8000 - v0 : v0) + (tall === 15 ? mem[s + 2] & 254 : mem[s + 2]) * 16 + r * 2; let lo = mem[a], hi = mem[a + 1]; if((lo | hi) === 0) continue; if(at & 32) { lo = MIRROR[lo]; hi = MIRROR[hi]; }
      const any = lo | hi, sh = (x & 3) * 8, p = cgb ? 0x20202020 + (at & 7) * 0x04040404 : at & 16 ? 0x24242424 : WHITE; let c0 = FOUR[lo >> 4] | FOUR[hi >> 4] << 1, c1 = FOUR[lo & 15] | FOUR[hi & 15] << 1, m0 = FOUR[any >> 4], m1 = FOUR[any & 15]; m0 = (m0 << 8) - m0 | 0; m1 = (m1 << 8) - m1 | 0; if(!cgb) { const g = mem[at & 16 ? 0xff49 : 0xff48]; c0 = shades(g, c0); c1 = shades(g, c1); } c0 |= p; c1 |= p;
      for(let i = 0, b = (x >> 2) - 2; i < 3; i++, b++) {
        let m, c; if(sh === 0) { if(i === 2) break; if(i) { m = m1; c = c1; } else { m = m0; c = c0; } } else if(i === 0) { m = m0 << sh; c = c0 << sh; } else if(i === 1) { m = m0 >>> 32 - sh | m1 << sh; c = c0 >>> 32 - sh | c1 << sh; } else { m = m1 >>> 32 - sh; c = c1 >>> 32 - sh; }
        if(m === 0 || b < 0 || b > 39) continue; let see = m & ~taken[b]; taken[b] |= m; if(back && (at & 128 || ranked)) { let g = raw[b]; g = (g | g >> 1) & 0x01010101; g = (g << 8) - g | 0; see &= ~(at & 128 ? g : g & first[b]); }
        if(see !== 0) { const o = line + b; pic[o] = pic[o] & ~see | c & see; }
      }
    }
  }

  // ------------------------------------------------------------ waiting loops: "read, compare, jump back". They can be left out until something happens
  /** kind of the loop from at to the jump: 1 = no waiting loop, otherwise its length in cycles, + 64 reads LY or STAT, + 128 reads at HL */
  function learn(at, last, jump) {
    let n = 0, more = 0, p = at; const end = at + last;
    while(p < end) {
      const o = rom[p], b = rom[p + 1];
      if(o === 0xf0 || o === 0xfa) { const q = o === 0xf0 ? 0xff00 | b : b | rom[p + 2] << 8; if(q === 0xff41 || q === 0xff44) more |= 64; else if(q === 0xff04 || q === 0xff05 || q === 0xff26 || q >= 0xa000 && q < 0xc000) break; n += o === 0xf0 ? 3 : 4; p += o === 0xf0 ? 2 : 3; }
      else if(o === 0x7e || o === 0xbe) { more |= 128; n += 2; p++; } else if(o === 0xfe || o === 0xe6) { n += 2; p += 2; } else if(o === 0xa7 || o === 0xb7 || o === 0 || o >= 0xb8 && o < 0xbe || o >= 0xa0 && o < 0xa6) { n++; p++; }
      else if(o === 0xcb && b >= 0x40 && b < 0x80 && ((b & 7) === 6 || (b & 7) === 7)) { if((b & 7) === 6) { more |= 128; n++; } n += 2; p += 2; } else if((o & 0xe7) === 0xc0) { n += 2; p++; } else break;
    }
    n += jump; return kind[at] = p === end && n < 64 ? n | more : 1;
  }

  // ------------------------------------------------------------ processor
  function run(end) {
    let a = R[0], f = R[1], b = R[2], c = R[3], d = R[4], e = R[5], h = R[6], l = R[7] & 255, sp = R[8], pc = R[7] >> 8, fz = f & 128 ? 0 : 1, fn = f >> 6 & 1, fh = f >> 5 & 1, fc = f >> 4 & 1, lo = low, hi = high, t = time, stop = 0, begun = 0, q = 0, x = 0, r = 0, k = 0, patch = -1, patched = 0;
    for(;;) {
      if(t >= next) { T = t; events(); if(stall) { t += stall; stall = 0; continue; } } if(t >= end) break;
      if((iff & ie) !== 0) {
        halted = false; if(ime) {
          ime = false; sp = sp - 1 & 65535; T = t; if(sp >= 0xc000 && sp < 0xe000 || sp >= 0xff80 && sp < 0xffff) mem[sp] = pc >> 8; else wrio(sp, pc >> 8); x = iff & ie; k = x & 1 ? 0 : x & 2 ? 1 : x & 4 ? 2 : x & 8 ? 3 : 4; iff &= ~(1 << k);
          sp = sp - 1 & 65535; if(sp >= 0xc000 && sp < 0xe000 || sp >= 0xff80 && sp < 0xffff) mem[sp] = pc & 255; else wrio(sp, pc & 255); pc = 0x40 + k * 8; t += 5; lo = low; hi = high;
        }
      }
      if(halted) { t = next < end ? next : end; continue; } stop = next < end ? next : end; begun = t; cut = false; if(eiWait) { eiWait = false; ime = true; stop = t + 1; } if(haltBug) { pc = pc - 1 & 65535; q = pc < 0x4000 ? pc + lo : pc + hi; x = pc < 0x8000 ? rom[q] : mem[pc]; r = pc + 1 & 65535; r = r < 0x4000 ? rom[r + lo] : r < 0x8000 ? rom[r + hi] : mem[r]; if(pc < 0x8000) rom[q] = r; else mem[pc] = r; haltBug = false; patch = pc < 0x8000 ? q : pc + 0x1000000; patched = x; stop = t + 1; }          // the byte after HALT is read twice: for one instruction it also stands in the place of HALT
      while(t < stop) {
        /*INSTRUCTIONS*/
      }
      if(patch >= 0) { if(patch < 0x1000000) rom[patch] = patched; else mem[patch - 0x1000000] = patched; patch = -1; }
    }
    time = t; R[0] = a; R[1] = (fz === 0 ? 128 : 0) | fn << 6 | fh << 5 | fc << 4; R[2] = b; R[3] = c; R[4] = d; R[5] = e; R[6] = h; R[7] = pc << 8 | l; R[8] = sp;
  }

  // ------------------------------------------------------------ from outside
  me.reset = function() {
    mem.fill(0); ds = key1 = stall = vbank = hdma = hLeft = hFrom = hTo = 0; wbank = 1; low = 0; bank1 = 1; bank2 = mode = ramAt = 0; clock = -1; ramOn = false; high = 0; if(mbc) banking(); R.set(cgb ? [0x11, 0x80, 0, 0, 0xff, 0x56, 0, 0x0100 << 8 | 0x0d, 0xfffe] : [1, 0xb0, 0, 0x13, 0, 0xd8, 1, 0x0100 << 8 | 0x4d, 0xfffe]); T = time = over = 0; iff = 1; ie = 0; ime = eiWait = halted = haltBug = false; pads = 0; ended.fill(0);
    divBase = -0x2af3; tima = tma = tac = timaT = 0; timerAt = serialAt = NEVER; lcdc = 0x91; stat = lyc = 0; F = -VBLANK; drawing = want = me.ready = false; oamNew = true; mem[0xff00] = 0x30; if(cgb) { pal.fill(255); for(let i = 0; i < 64; i++) setColor(i, 0x7fff); } else me.paintOld(old); blank(); mem[0xff47] = 0xfc; mem[0xff48] = mem[0xff49] = 255; mem[0xff26] = 128; mem[0xff25] = 0xf3; mem[0xff24] = 0x77; plan(VBLANK);
  };
  /** one picture of time. draw = it should be painted: pic is new when ready is true */
  me.runFrame = function(draw) {
    if(time > 0x2000000) { const d = time - time % 16384; time -= d; F -= d; timaT -= d; divBase -= d; divBase %= 16384; if(timerAt !== NEVER) timerAt -= d; if(serialAt !== NEVER) serialAt -= d; if(lcdAt !== NEVER) lcdAt -= d; offSince -= d; for(let i = 0; i < 4; i++) if(ended[i] !== NEVER) ended[i] -= d; soon(); }
    if(draw) want = true; until = time + (GB_FRAME << ds) - over; run(until); over = time - until;
    if(!(lcdc & 128) && (want || drawing) && time - offSince > GB_FRAME * 3 << ds) { blank(); want = drawing = false; me.ready = true; }          // the screen is off. Most games do that for a moment when they load, that is not worth a white flash
  };
  /** bits: right, left, up, down, A, B, select, start */
  me.press = function(p) { if(p & ~pads) { iff |= 16; } pads = p; };
  me.reset(); return me;
}
const SOUND = [0x80, 0x3f, 0, 0xff, 0xbf, 0xff, 0x3f, 0, 0xff, 0xbf, 0x7f, 0xff, 0x9f, 0xff, 0xbf, 0xff, 0xff, 0, 0, 0xbf, 0, 0, 0x70, 255, 255, 255, 255, 255, 255, 255, 255, 255];

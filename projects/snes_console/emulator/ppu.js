// The picture chip, one whole line at a time. The script engine of CS2 seems to run without its compiler: every step of a loop over points costs about 20 times more than in a browser. So points are touched as little as possible:
// - A line that would look like last time is not painted again (registers, sprites, tiles and map are compared).
// - Every background keeps its rows as finished points for the whole map: scrolling only copies another part of them.
// - Four points at a time where layers lie over each other. A line is made of numbers 0-255 with its own 256 colors.
// New for this project: the one of SnesJs asked every pixel for every layer, which was its slowest part, and it had known errors in color math, mosaic and offsets.
// Tests: tests/ppu.test.mjs. Not here: changes in the middle of a line, interlace. Hires screens (modes 5, 6) are shown with half the width.
const BITS = [[2, 2, 2, 2], [4, 4, 2, 0], [4, 4, 0, 0], [8, 4, 0, 0], [8, 2, 0, 0], [4, 2, 0, 0], [4, 0, 0, 0], [8, 7, 0, 0]];        // colors of BG1-4 in every mode (7 = the second layer of mode 7)
// who lies over whom, 12 = front: [BG1 low, high], [BG2 low, high] ... and the four levels of the sprites
const ORDER = [
  { bg: [[8, 11], [7, 10], [2, 5], [1, 4]], obj: [3, 6, 9, 12] },
  { bg: [[6, 9], [5, 8], [1, 3]], obj: [2, 4, 7, 10] },
  { bg: [[3, 7], [1, 5]], obj: [2, 4, 6, 8] },
  { bg: [[3, 3], [1, 5]], obj: [2, 4, 6, 7] }           // mode 7
];
const SIZES = [[8, 8, 16, 16], [8, 8, 32, 32], [8, 8, 64, 64], [16, 16, 32, 32], [16, 16, 64, 64], [32, 32, 64, 64], [16, 32, 32, 64], [16, 32, 32, 32]];
const signed = (v, bits) => (v << (32 - bits)) >> (32 - bits);

function Ppu(snes) {
  this.vram = new Uint16Array(0x8000); this.cgram = new Uint16Array(256); this.oam = new Uint8Array(544);
  this.code = new Uint8Array(256 * 239); this.colorsOf = new Uint16Array(256 * 239); this.colorsId = new Int32Array(239).fill(-1);       // the picture: a number per point, 256 colors (15 bits) per line. Same id = same colors, below 0 = colors of this line alone
  this.bright = new Uint8Array(239); this.dirty = new Uint8Array(239).fill(1); this.out = new Uint16Array(256 * 239);       // how bright each line is (0-15), which lines changed, and colors() puts the colors of all points here
  const vram = this.vram, cgram = this.cgram, oam = this.oam;
  const line = { color: new Uint16Array(256), z: new Uint8Array(256) }, line2 = { color: new Uint16Array(256), z: new Uint8Array(256) }, sprites = { color: new Uint16Array(256), z: new Uint8Array(256), math: new Uint8Array(256) };
  const main = { color: new Uint16Array(256), z: new Uint8Array(256), math: new Uint8Array(256) }, sub = { color: new Uint16Array(256), z: new Uint8Array(256), math: new Uint8Array(256) };
  const windows = Array.from({ length: 6 }, () => new Uint8Array(256)), columnX = new Int32Array(33), columnY = new Int32Array(33);

  this.reset = function() {
    this.forget(); vram.fill(0); cgram.fill(0); oam.fill(0); this.code.fill(0); this.colorsOf.fill(0); this.bright.fill(0); this.painted = 0;
    this.blank = true; this.brightness = 0; this.objsel = 0; this.oamAdd = 0; this.oamAdr = 0; this.oamLatch = 0; this.rotate = false;
    this.mode = 0; this.bg3top = false; this.big = [false, false, false, false]; this.mosaic = 1; this.mosaicOn = 0;
    this.map = [0, 0, 0, 0]; this.wide = [0, 0, 0, 0]; this.high = [0, 0, 0, 0]; this.tiles = [0, 0, 0, 0]; this.hofs = [0, 0, 0, 0]; this.vofs = [0, 0, 0, 0]; this.last1 = 0; this.last2 = 0;
    this.vmain = 0; this.vadr = 0; this.vbuffer = 0; this.m7sel = 0; this.m7last = 0; this.m7 = [0, 0, 0, 0, 0, 0, 0, 0];         // a b c d, center x y, scroll x y
    this.cgAdr = 0; this.cgLatch = 0; this.cgHalf = false; this.wsel = [0, 0, 0]; this.wpos = [0, 0, 0, 0]; this.wlog = 0;
    this.screen = [0, 0]; this.wscreen = [0, 0]; this.cgwsel = 0; this.cgadsub = 0; this.fixed = 0; this.setini = 0; this.overscan = false;
    this.latched = false; this.hcount = 0; this.vcount = 0; this.hhalf = false; this.vhalf = false; this.over = 0; this.open1 = 0; this.open2 = 0;
  }
  this.startVblank = function() { if(!this.blank) this.oamAdr = this.oamAdd << 1; }
  this.newFrame = function() { this.overscan = (this.setini & 4) !== 0; if(!this.blank) this.over = 0; }
  this.skipLine = function() {}

  // ------------------------------------------------------------ registers
  this.vramAt = function() {
    const a = this.vadr & 0x7fff;
    switch(this.vmain >> 2 & 3) {
      case 1: return (a & 0x7f00) | ((a & 0xe0) >> 5) | ((a & 0x1f) << 3);
      case 2: return (a & 0x7e00) | ((a & 0x1c0) >> 6) | ((a & 0x3f) << 3);
      case 3: return (a & 0x7c00) | ((a & 0x380) >> 7) | ((a & 0x7f) << 3);
    }
    return a;
  }
  this.vramStep = function() { this.vadr = (this.vadr + [1, 32, 128, 128][this.vmain & 3]) & 0xffff; }
  this.latchCounters = function(h, v) { this.hcount = h; this.vcount = v; this.latched = true; }
  this.write = function(a, v) {
    if(a < 0x04 || a > 0x22 || a > 0x14 && a !== 0x18 && a !== 0x19) this.changed = true; else if(a !== 0x04 && a < 0x15) this.changed = true;
    switch(a) {
      case 0x00: if(this.blank && snes.y === snes.vblank()) this.oamAdr = this.oamAdd << 1; this.blank = v > 0x7f; this.brightness = v & 15; return;
      case 0x01: this.objsel = v; return;
      case 0x02: this.oamAdd = (this.oamAdd & 0x100) | v; this.oamAdr = this.oamAdd << 1; return;
      case 0x03: this.oamAdd = (this.oamAdd & 0xff) | ((v & 1) << 8); this.rotate = v > 0x7f; this.oamAdr = this.oamAdd << 1; return;
      case 0x04: {
        const at = this.oamAdr; this.oamAdr = (at + 1) & 0x3ff;
        if(at & 0x200) { if(oam[at & 0x21f] !== v) { oam[at & 0x21f] = v; this.oamNew = true; } } if(!(at & 1)) this.oamLatch = v; else if(!(at & 0x200) && (oam[at] !== v || oam[at - 1] !== this.oamLatch)) { oam[at - 1] = this.oamLatch; oam[at] = v; this.oamNew = true; }
        return;
      }
      case 0x05: this.mode = v & 7; this.bg3top = (v & 8) !== 0; for(let i = 0; i < 4; i++) this.big[i] = (v >> (4 + i) & 1) === 1; return;
      case 0x06: this.mosaic = (v >> 4) + 1; this.mosaicOn = v & 15; return;
      case 0x07: case 0x08: case 0x09: case 0x0a: { const i = a - 7; this.map[i] = (v & 0x7c) << 8; this.wide[i] = v & 1; this.high[i] = v >> 1 & 1; return; }
      case 0x0b: this.tiles[0] = (v & 7) << 12; this.tiles[1] = (v >> 4 & 7) << 12; return;
      case 0x0c: this.tiles[2] = (v & 7) << 12; this.tiles[3] = (v >> 4 & 7) << 12; return;
      case 0x0d: this.m7[6] = signed((v << 8) | this.m7last, 13); this.m7last = v;       // falls through: the same address scrolls BG1
      case 0x0f: case 0x11: case 0x13: this.hofs[(a - 0x0d) >> 1] = ((v << 8) | (this.last1 & 0xf8) | (this.last2 & 7)) & 0x3ff; this.last1 = this.last2 = v; return;
      case 0x0e: this.m7[7] = signed((v << 8) | this.m7last, 13); this.m7last = v;       // falls through
      case 0x10: case 0x12: case 0x14: this.vofs[(a - 0x0e) >> 1] = ((v << 8) | this.last1) & 0x3ff; this.last1 = v; return;
      case 0x15: this.vmain = v; return;
      case 0x16: this.vadr = (this.vadr & 0xff00) | v; this.vbuffer = vram[this.vramAt()]; return;
      case 0x17: this.vadr = (this.vadr & 0xff) | (v << 8); this.vbuffer = vram[this.vramAt()]; return;
      case 0x18: { const at = this.vramAt(); this.poke(at, (vram[at] & 0xff00) | v); if(this.vmain < 0x80) this.vramStep(); return; }
      case 0x19: { const at = this.vramAt(); this.poke(at, (vram[at] & 0xff) | (v << 8)); if(this.vmain > 0x7f) this.vramStep(); return; }
      case 0x1a: this.m7sel = v; return;
      case 0x1b: case 0x1c: case 0x1d: case 0x1e: this.m7[a - 0x1b] = signed((v << 8) | this.m7last, 16); this.m7last = v; return;
      case 0x1f: case 0x20: this.m7[a - 0x1b] = signed((v << 8) | this.m7last, 13); this.m7last = v; return;
      case 0x21: this.cgAdr = v; this.cgHalf = false; return;
      case 0x22: if(this.cgHalf) { const c = ((v & 0x7f) << 8) | this.cgLatch; if(cgram[this.cgAdr] !== c) { cgram[this.cgAdr] = c; this.colorsTime++; } this.cgAdr = (this.cgAdr + 1) & 0xff; } else this.cgLatch = v; this.cgHalf = !this.cgHalf; return;
      case 0x23: case 0x24: case 0x25: this.wsel[a - 0x23] = v; return;
      case 0x26: case 0x27: case 0x28: case 0x29: this.wpos[a - 0x26] = v; return;
      case 0x2a: this.wlog = (this.wlog & 0xf00) | v; return;
      case 0x2b: this.wlog = (this.wlog & 0xff) | ((v & 15) << 8); return;
      case 0x2c: case 0x2d: this.screen[a - 0x2c] = v & 31; return;
      case 0x2e: case 0x2f: this.wscreen[a - 0x2e] = v & 31; return;
      case 0x30: this.cgwsel = v; return;
      case 0x31: this.cgadsub = v; return;
      case 0x32: for(let i = 0; i < 3; i++) if(v >> (5 + i) & 1) this.fixed = (this.fixed & ~(31 << (i * 5))) | ((v & 31) << (i * 5)); return;
      case 0x33: this.setini = v; return;
    }
  }
  this.read = function(a) {
    switch(a) {
      case 0x34: case 0x35: case 0x36: return this.open1 = (this.m7[0] * signed(this.m7[1] >> 8, 8)) >> ((a - 0x34) * 8) & 0xff;
      case 0x37: if(snes.ioPort & 0x80) snes.latch(); return snes.openBus;
      case 0x38: { const at = this.oamAdr; this.oamAdr = (at + 1) & 0x3ff; return this.open1 = oam[at & 0x200 ? at & 0x21f : at]; }
      case 0x39: { const v = this.vbuffer & 0xff; if(this.vmain < 0x80) { this.vbuffer = vram[this.vramAt()]; this.vramStep(); } return this.open1 = v; }
      case 0x3a: { const v = this.vbuffer >> 8; if(this.vmain > 0x7f) { this.vbuffer = vram[this.vramAt()]; this.vramStep(); } return this.open1 = v; }
      case 0x3b: { const c = cgram[this.cgAdr]; if(this.cgHalf) { this.cgAdr = (this.cgAdr + 1) & 0xff; this.open2 = (this.open2 & 0x80) | (c >> 8); } else this.open2 = c & 0xff; this.cgHalf = !this.cgHalf; return this.open2; }
      case 0x3c: this.open2 = this.hhalf ? (this.open2 & 0xfe) | (this.hcount >> 8) : this.hcount & 0xff; this.hhalf = !this.hhalf; return this.open2;
      case 0x3d: this.open2 = this.vhalf ? (this.open2 & 0xfe) | (this.vcount >> 8) : this.vcount & 0xff; this.vhalf = !this.vhalf; return this.open2;
      case 0x3e: return this.open1 = this.over | (this.open1 & 0x10) | 1;
      case 0x3f: this.open2 = (snes.frame & 1 ? 0x80 : 0) | (this.latched ? 0x40 : 0) | (this.open2 & 0x20) | (snes.cart.pal ? 0x10 : 0) | 3; this.latched = this.hhalf = this.vhalf = false; return this.open2;
      case 0x04: case 0x05: case 0x06: case 0x08: case 0x09: case 0x0a: case 0x14: case 0x15: case 0x16: case 0x18: case 0x19: case 0x1a: case 0x24: case 0x25: case 0x26: case 0x28: case 0x29: case 0x2a: return this.open1;
    }
    return snes.openBus;
  }

  // ------------------------------------------------------------ what changed since a line or a row was painted
  // clock counts the painted lines. A place in the video memory remembers when it was written: in steps of 32 words (one line of a map) and of 1024 words (tiles)
  const small = new Int32Array(1024), large = new Int32Array(32), lineAt = new Int32Array(239), key1 = new Int32Array(239), key2 = new Int32Array(239), key3 = new Int32Array(239), overAt = new Uint8Array(239), tooMany = new Uint8Array(239);
  let clock = 1, vramAt = 0, last1 = 0, last2 = 0, nextId = 1;
  this.changed = true; this.oamNew = true; this.colorsTime = 0;
  this.poke = function(at, v) { if(vram[at] !== v) { vram[at] = v; small[at >> 5] = large[at >> 10] = vramAt = clock; } }
  /** everything is painted again */
  this.forget = function() { clock++; vramAt = clock; small.fill(clock); large.fill(clock); clock++; lineAt.fill(0); caches.clear(); tables.clear(); this.changed = this.oamNew = true; this.colorsTime++; this.dirty.fill(1); this.colorsId.fill(-1); }
  const written = (used, since) => { for(let k = used; k !== 0; k &= k - 1) if(large[31 - Math.clz32(k & -k)] >= since) return true; return false; };
  /** all registers that a line depends on, as two numbers */
  const sum = function(p) {
    let a = 7, b = 11; const add = v => { a = Math.imul(a ^ v, 0x01000193) + 0x3d; b = Math.imul(b + v, 0x2545f491) ^ (b >>> 13); };
    add(p.mode | p.bg3top << 3 | p.mosaicOn << 4 | p.mosaic << 8 | p.cgwsel << 16 | p.cgadsub << 24); add(p.objsel | p.setini << 8 | p.screen[0] << 16 | p.screen[1] << 24); add(p.wscreen[0] | p.wscreen[1] << 8 | p.wlog << 16);
    for(let i = 0; i < 4; i++) { add(p.map[i] | p.wide[i] << 16 | p.high[i] << 17 | (p.big[i] ? 1 << 18 : 0) | p.tiles[i] << 15); add(p.hofs[i] | p.vofs[i] << 10); }
    if(p.wsel[0] | p.wsel[1] | p.wsel[2]) { add(p.wsel[0] | p.wsel[1] << 8 | p.wsel[2] << 16); add(p.wpos[0] | p.wpos[1] << 8 | p.wpos[2] << 16 | p.wpos[3] << 24); }
    if(p.mode === 7) { add(p.m7sel); for(let i = 0; i < 8; i++) add(p.m7[i]); }
    last1 = a | 0; last2 = b | 0;
  };

  // ------------------------------------------------------------ backgrounds as finished rows
  // Every number below is four points. Tables: one byte of a tile -> its left and right four points, straight and mirrored
  const LEFT = new Int32Array(256), RIGHT = new Int32Array(256), LEFTX = new Int32Array(256), RIGHTX = new Int32Array(256), FOUR = new Int32Array(256);
  for(let v = 0; v < 256; v++) { FOUR[v] = Math.imul(v, 0x01010101); for(let k = 0; k < 4; k++) { LEFT[v] |= (v >> (7 - k) & 1) << k * 8; RIGHT[v] |= (v >> (3 - k) & 1) << k * 8; LEFTX[v] |= (v >> k & 1) << k * 8; RIGHTX[v] |= (v >> (4 + k) & 1) << k * 8; } }
  const caches = new Map(), layers = Array.from({ length: 4 }, () => { const code = new Uint8Array(256), low = new Uint8Array(256), high = new Uint8Array(256); return { code, low, high, code4: new Int32Array(code.buffer), low4: new Int32Array(low.buffer), high4: new Int32Array(high.buffer), hasLow: false, hasHigh: false, cache: undefined, row: undefined }; });
  /** the rows of background i with its map and tiles of now */
  const cacheOf = function(p, i, bits) {
    const first0 = p.mode === 0 ? i * 32 : 0, name = p.map[i] >> 10 | p.wide[i] << 5 | p.high[i] << 6 | (p.big[i] ? 128 : 0) | (p.tiles[i] >> 12) << 8 | bits << 12 | first0 << 16; let c = caches.get(name);
    if(!c) { if(caches.size > 11) caches.clear(); const size = p.big[i] ? 16 : 8; c = { map: p.map[i], wide: p.wide[i], high: p.high[i], big: p.big[i], tiles: p.tiles[i], bits, first0, w: (p.wide[i] ? 64 : 32) * size, h: (p.high[i] ? 64 : 32) * size, rows: [] }; caches.set(name, c); } return c;
  };
  /** row by of the whole map. Made again only when its line of the map or its tiles were written */
  const rowOf = function(c, by) {
    by &= c.h - 1; let row = c.rows[by];
    if(row === undefined) { const code = new Uint8Array(c.w), low = new Uint8Array(c.w), high = new Uint8Array(c.w); row = c.rows[by] = { code, low, high, code4: new Int32Array(code.buffer), low4: new Int32Array(low.buffer), high4: new Int32Array(high.buffer), hasLow: false, hasHigh: false, made: 0, seen: 0, used: 0 }; }
    else if(vramAt < row.seen) return row;
    const big = c.big, ty = by >> (big ? 4 : 3), map = c.map + ((ty & 31) << 5) + (ty & 32 ? (c.wide ? 0x800 : 0x400) : 0) & 0x7fff, map2 = map + 0x400 & 0x7fff;
    if(row.made && small[map >> 5] < row.seen && (!c.wide || small[map2 >> 5] < row.seen) && !written(row.used, row.seen)) { row.seen = clock; return row; }
    const { code4, low4, high4 } = row, bits = c.bits, words = bits * 4, tiles = c.tiles, first0 = c.first0, n = c.w >> 3; let used = 0, lows = 0, highs = 0;
    for(let t = 0; t < n; t++) {
      const tx = big ? t >> 1 : t, e = vram[(tx & 32 ? map2 : map) + (tx & 31)], flipX = e & 0x4000; let tile = e & 0x3ff, fy = by & 7; if(e & 0x8000) fy = 7 - fy;
      if(big) { if((t & 1) !== (flipX ? 1 : 0)) tile++; if((by >> 3 & 1) !== (e & 0x8000 ? 1 : 0)) tile += 16; tile &= 0x3ff; }
      const at = tiles + tile * words + fy & 0x7fff, k = t * 2, w0 = vram[at], w1 = bits > 2 ? vram[at + 8 & 0x7fff] : 0; used |= 1 << (at >> 10); let a, b;
      if(bits < 8) {
        if((w0 | w1) === 0) { code4[k] = code4[k + 1] = low4[k] = low4[k + 1] = high4[k] = high4[k + 1] = 0; continue; }
        const L = flipX ? LEFTX : LEFT, R = flipX ? RIGHTX : RIGHT; a = L[w0 & 255] | L[w0 >> 8] << 1; b = R[w0 & 255] | R[w0 >> 8] << 1; if(w1) { a |= L[w1 & 255] << 2 | L[w1 >> 8] << 3; b |= R[w1 & 255] << 2 | R[w1 >> 8] << 3; }
      } else {
        const w2 = vram[at + 16 & 0x7fff], w3 = vram[at + 24 & 0x7fff], L = flipX ? LEFTX : LEFT, R = flipX ? RIGHTX : RIGHT;
        a = L[w0 & 255] | L[w0 >> 8] << 1 | L[w1 & 255] << 2 | L[w1 >> 8] << 3 | L[w2 & 255] << 4 | L[w2 >> 8] << 5 | L[w3 & 255] << 6 | L[w3 >> 8] << 7; b = R[w0 & 255] | R[w0 >> 8] << 1 | R[w1 & 255] << 2 | R[w1 >> 8] << 3 | R[w2 & 255] << 4 | R[w2 >> 8] << 5 | R[w3 & 255] << 6 | R[w3 >> 8] << 7;
      }
      const ma = seen4(a), mb = seen4(b), first = FOUR[(bits === 2 ? (e >> 10 & 7) * 4 : bits === 4 ? (e >> 10 & 7) * 16 : 0) + first0]; code4[k] = a | first & ma; code4[k + 1] = b | first & mb;
      if(e & 0x2000) { high4[k] = ma; high4[k + 1] = mb; low4[k] = low4[k + 1] = 0; highs |= ma | mb; } else { low4[k] = ma; low4[k + 1] = mb; high4[k] = high4[k + 1] = 0; lows |= ma | mb; }
    }
    row.used = used; row.hasLow = lows !== 0; row.hasHigh = highs !== 0; row.made = row.seen = clock; return row;
  };
  /** 255 for every point that is not 0 */
  const seen4 = function(a) { if(a === 0) return 0; a |= a >>> 4 & 0x0f0f0f0f; a |= a >>> 2; a = (a | a >>> 1) & 0x01010101; return (a << 8) - a | 0; };
  const copy = function(from, to, x, w) { if(x + 256 <= w) to.set(from.subarray(x, x + 256)); else { to.set(from.subarray(x, w)); to.set(from.subarray(0, x + 256 - w), w - x); } };
  /** which rows does background i need on line y, and are they newer than the line? */
  const lookUp = function(p, i, y, bits) { const l = layers[i], my = p.mosaicOn >> i & 1 ? y - (y - 1) % p.mosaic : y; l.cache = cacheOf(p, i, bits); l.row = rowOf(l.cache, p.vofs[i] + my); return l.row.made; };
  const mosaic = function(l, size) { if(size < 2) return; for(let x = 0; x < 256; x++) { const m = x - x % size; l.code[x] = l.code[m]; l.low[x] = l.low[m]; l.high[x] = l.high[m]; } };
  const fetch = function(p, i, y) {
    const l = layers[i], c = l.cache, r = l.row, size = p.mosaicOn >> i & 1 ? p.mosaic : 1;
    if(p.mode === 2 || p.mode === 4) {          // every column of tiles has its own place
      const fine = p.hofs[i] & 7, my = y - (y - 1) % size; for(let k = 0; k < 33; k++) { columnX[k] = p.hofs[i] - fine + k * 8; columnY[k] = p.vofs[i] + my; } p.offsets(i, my, fine); l.hasLow = l.hasHigh = false;
      for(let k = 0; k < 33; k++) { const q = rowOf(c, columnY[k]), from = columnX[k] & c.w - 1, to = k * 8 - fine; if(q.hasLow) l.hasLow = true; if(q.hasHigh) l.hasHigh = true; for(let n = to < 0 ? -to : 0; n < 8 && to + n < 256; n++) { l.code[to + n] = q.code[from + n]; l.low[to + n] = q.low[from + n]; l.high[to + n] = q.high[from + n]; } }
    } else { const x = p.hofs[i] & c.w - 1; l.hasLow = r.hasLow; l.hasHigh = r.hasHigh; if(r.hasLow || r.hasHigh) copy(r.code, l.code, x, c.w); if(r.hasLow || size > 1) copy(r.low, l.low, x, c.w); if(r.hasHigh || size > 1) copy(r.high, l.high, x, c.w); }
    mosaic(l, size);
  };
  const fetch7 = function(p, i, y) {
    const l = layers[i], code = l.code, [a, b, c, d, cx, cy, hs, vs] = p.m7, clip = n => n & 0x2000 ? n | ~1023 : n & 1023, over = p.m7sel >> 6, size = p.mosaicOn >> i & 1 || (i === 1 && p.mosaicOn & 1) ? p.mosaic : 1; let my = p.mosaicOn & 1 ? y - (y - 1) % size : y; if(p.m7sel & 2) my = 255 - my;
    let px = ((a * clip(hs - cx)) & ~63) + ((b * clip(vs - cy)) & ~63) + ((b * my) & ~63) + cx * 256, py = ((c * clip(hs - cx)) & ~63) + ((d * clip(vs - cy)) & ~63) + ((d * my) & ~63) + cy * 256, dx = a, dy = c; if(p.m7sel & 1) { px += a * 255; py += c * 255; dx = -a; dy = -c; }
    for(let x = 0; x < 256; x++) {
      const u = px >> 8, v = py >> 8; px += dx; py += dy; if(((u | v) & ~1023) !== 0) { if(over === 2) { code[x] = 0; continue; } if(over === 3) { code[x] = vram[(v & 7) << 3 | u & 7] >> 8; continue; } }
      code[x] = vram[(vram[(v & 1016) << 4 | u >> 3 & 127] & 255) << 6 | (v & 7) << 3 | u & 7] >> 8;
    }
    const c4 = l.code4, low = l.low4, high = l.high4; let lows = 0, highs = 0;
    for(let k = 0; k < 64; k++) { const v = c4[k]; if(i === 0) { lows |= low[k] = seen4(v); high[k] = 0; } else { const h = v >>> 7 & 0x01010101, hm = (h << 8) - h | 0, w = v & 0x7f7f7f7f, m = seen4(w); c4[k] = w; highs |= high[k] = m & hm; lows |= low[k] = m & ~hm; } }
    l.hasLow = lows !== 0; l.hasHigh = highs !== 0; mosaic(l, p.mosaicOn >> i & 1 ? p.mosaic : 1);
  };

  // ------------------------------------------------------------ sprites
  const NONE = 255, objCode = new Uint8Array(256), objZ = new Uint8Array(256), objCount = new Uint8Array(239), objList = new Uint8Array(239 * 32), objSum = new Int32Array(239), objUsed = new Int32Array(239), listX = new Int16Array(34), listAt = new Int32Array(34), listInfo = new Uint8Array(34); let objFirst = -1, objHas = 0, objLeft = 0, objRight = 0;
  /** which sprites lie on which line: asked once when they changed, not on every line */
  this.sortSprites = function() {
    const first = this.rotate ? this.oamAdr >> 2 & 127 : 0, sizes = SIZES[this.objsel >> 5], head = first | this.objsel << 8; if(!this.oamNew && head === objFirst) return; this.oamNew = false; objFirst = head; objCount.fill(0); objSum.fill(0); overAt.fill(0);
    for(let k = 0; k < 128; k++) {
      const s = (first + k) & 127, y = oam[s * 4 + 1], more = oam[512 + (s >> 2)] >> ((s & 3) * 2) & 3, h = sizes[more & 2 | 1], w = sizes[more & 2], x = oam[s * 4] | (more & 1) << 8; if(x > 256 && x + w - 1 < 512 || y > 238 && y + h <= 256) continue;
      const v = Math.imul(oam[s * 4] | y << 8 | oam[s * 4 + 2] << 16 | oam[s * 4 + 3] << 24, 0x2545f491) ^ more + 5;
      for(let q = 0; q < h; q++) { const l = y + q & 255; if(l > 238) continue; const n = objCount[l]; if(n === 32) { overAt[l] = 0x40; continue; } objList[l * 32 + n] = s; objCount[l] = n + 1; objSum[l] = Math.imul(objSum[l], 31) + v | 0; }
    }
  }
  /** the sprites of a line (0 = the first): a number and a level (0-3) per point */
  this.objects = function(l) {
    const n0 = objCount[l], sizes = SIZES[this.objsel >> 5], base = (this.objsel & 7) << 13, gap = ((this.objsel >> 3 & 3) + 1) << 12; objHas = 0; objUsed[l] = tooMany[l] = 0; objZ.fill(NONE); if(n0 === 0) return; let t = 0, used = 0; objLeft = 256; objRight = 0;
    for(let k = n0 - 1; k >= 0; k--) {
      const s = objList[l * 32 + k], more = oam[512 + (s >> 2)] >> ((s & 3) * 2) & 3, w = sizes[more & 2], h = sizes[more & 2 | 1], sx = oam[s * 4] | (more & 1) << 8, flags = oam[s * 4 + 3]; let row = (l - oam[s * 4 + 1]) & 0xff;
      if(flags & 0x80) row = w === h ? h - 1 - row : row < w ? w - 1 - row : w + w - 1 - (row - w);
      const tile = oam[s * 4 + 2], from = base + (flags & 1 ? gap : 0), cy = ((tile >> 4) + (row >> 3) & 15) << 4;
      for(let c = 0; c < w >> 3; c++) {
        const x = (sx + c * 8) & 511; if(sx !== 256 && x >= 256 && x + 7 < 512) continue;
        if(t === 34) { tooMany[l] = 0x80; break; }
        const cc = flags & 0x40 ? (w >> 3) - 1 - c : c, at = from + ((cy | (tile + cc & 15)) << 4) + (row & 7) & 0x7fff; used |= 1 << (at >> 10); listX[t] = x > 255 ? x - 512 : x; listAt[t] = at; listInfo[t++] = flags;
      }
    }
    objUsed[l] = used;
    for(let k = 0; k < t; k++) {
      const f = listInfo[k], w0 = vram[listAt[k]], w1 = vram[(listAt[k] + 8) & 0x7fff], z = f >> 4 & 3, pal = 128 + (f >> 1 & 7) * 16, x0 = listX[k]; if((w0 | w1) === 0) continue; objHas |= 1 << z; if(x0 < objLeft) objLeft = x0 < 0 ? 0 : x0; if(x0 + 8 > objRight) objRight = x0 + 8 > 256 ? 256 : x0 + 8;
      const L = f & 0x40 ? LEFTX : LEFT, R = f & 0x40 ? RIGHTX : RIGHT; let a = L[w0 & 255] | L[w0 >> 8] << 1 | L[w1 & 255] << 2 | L[w1 >> 8] << 3, b = R[w0 & 255] | R[w0 >> 8] << 1 | R[w1 & 255] << 2 | R[w1 >> 8] << 3;
      for(let x = x0; a !== 0; x++, a >>>= 8) if((a & 15) !== 0 && x >= 0 && x < 256) { objCode[x] = pal + (a & 15); objZ[x] = z; }
      for(let x = x0 + 4; b !== 0; x++, b >>>= 8) if((b & 15) !== 0 && x >= 0 && x < 256) { objCode[x] = pal + (b & 15); objZ[x] = z; }
    }
  }

  // ------------------------------------------------------------ one line
  const screens = Array.from({ length: 2 }, () => { const code = new Uint8Array(256), math = new Uint8Array(256); return { code, math, code4: new Int32Array(code.buffer), math4: new Int32Array(math.buffer) }; }), windows4 = windows.map(w => new Int32Array(w.buffer)), rare = new Uint16Array(256);
  // from the back to the front: background * 2 + level, or 8 + level of the sprites
  const steps = o => [...o.bg.flatMap((b, i) => [[b[0], i * 2], [b[1], i * 2 + 1]]), ...o.obj.map((z, i) => [z, 8 + i])].sort((a, b) => a[0] - b[0]).map(v => v[1]), STEPS = ORDER.map(steps); STEPS.push(steps({ bg: [[6, 9], [5, 8], [1, 11]], obj: [2, 4, 7, 10] }));
  /** lays the backgrounds and sprites of one screen (0 main, 1 sub) over each other. mark = also note where color math is on */
  const paint = function(p, which, list, mark) {
    const s = screens[which], d = s.code4, md = s.math4, on = p.screen[which], ws = p.wscreen[which]; let empty = true; s.code.fill(0); if(mark) s.math.fill(p.cgadsub & 32 ? 255 : 0);
    for(const step of list) {
      const i = step >> 1;
      if(i < 4) {
        if(!(on >> i & 1)) continue; const l = layers[i], high = step & 1; if(high ? !l.hasHigh : !l.hasLow) continue; const w = ws >> i & 1 && hasWindow(p, i) ? windows4[i] : undefined, c = l.code4, m4 = high ? l.high4 : l.low4;
        if(empty && w === undefined && !mark && !(high ? l.hasLow : l.hasHigh)) { s.code.set(l.code); empty = false; continue; } empty = false;
        const math = p.cgadsub >> i & 1;
        for(let k = 0; k < 64; k++) { let m = m4[k]; if(m === 0) continue; if(w !== undefined) m &= ~w[k]; if(m === -1) d[k] = c[k]; else d[k] = d[k] & ~m | c[k] & m; if(mark) md[k] = math ? md[k] | m : md[k] & ~m; }
      } else if(on & 16 && objHas >> (step - 8) & 1) {
        const z = step - 8, w = ws & 16 && hasWindow(p, 4) ? windows[4] : undefined, math = p.cgadsub & 16; empty = false;
        for(let x = objLeft; x < objRight; x++) if(objZ[x] === z && !(w !== undefined && w[x])) { s.code[x] = objCode[x]; if(mark) s.math[x] = math && objCode[x] > 191 ? 255 : 0; }
      }
    }
  };
  const hasWindow = (p, i) => (p.wsel[i >> 1] >> (i & 1 ? 4 : 0) & 10) !== 0;
  /** one color plus or minus another */
  const blend = function(c, o, minus, half) {
    let r = c & 31, g = c >> 5 & 31, b = c >> 10 & 31;
    if(minus) { r -= o & 31; g -= o >> 5 & 31; b -= o >> 10 & 31; r = r < 0 ? 0 : r; g = g < 0 ? 0 : g; b = b < 0 ? 0 : b; if(half) { r >>= 1; g >>= 1; b >>= 1; } }
    else { r += o & 31; g += o >> 5 & 31; b += o >> 10 & 31; if(half) { r >>= 1; g >>= 1; b >>= 1; } r = r > 31 ? 31 : r; g = g > 31 ? 31 : g; b = b > 31 ? 31 : b; } return r | g << 5 | b << 10;
  };
  // lines without a second screen: math only changes the 256 colors. kinds = 1 the empty background, 2 the backgrounds, 4 the sprites with the last four palettes
  const tables = new Map(); let tablesTime = -1;
  const colorTable = function(p, kinds, wide) {
    if(tablesTime !== p.colorsTime || tables.size > 300) { tables.clear(); tablesTime = p.colorsTime; } if(p.fixed === 0 && !(p.cgadsub & 0x40)) kinds = 0; const name = kinds === 0 ? -1 : p.fixed | kinds << 15 | (p.cgadsub >> 6) << 18 | (wide ? 1 << 20 : 0); let t = tables.get(name); if(t) return t;
    t = { colors: cgram.slice(), id: nextId++ }; const c = t.colors, minus = p.cgadsub & 0x80, half = p.cgadsub & 0x40, f = p.fixed; if(kinds & 1) c[0] = blend(c[0], f, minus, half); if(kinds & 2) for(let k = wide ? 255 : 127; k > 0; k--) c[k] = blend(c[k], f, minus, half); if(kinds & 4) for(let k = 192; k < 256; k++) c[k] = blend(cgram[k], f, minus, half);
    tables.set(name, t); return t;
  };
  // lines with colors of their own: every color gets a number
  const numberOf = new Uint8Array(32768), numberAt = new Int32Array(32768); let numberTime = 0, numbers = 0;
  this.number = function(from, l) {
    numberTime++; numbers = 0; const row = l * 256, code = this.code, colors = this.colorsOf; for(let x = 0; x < 256; x++) { const v = from[x]; if(numberAt[v] !== numberTime) { numberAt[v] = numberTime; numberOf[v] = numbers; colors[row + numbers++] = v; } code[row + x] = numberOf[v]; } this.colorsId[l] = -(nextId++) - 2;
  }
  // two screens: main | sub << 8 -> color, kept as long as the colors and the math stay the same
  const mixed = new Int32Array(65536).fill(-1), mixedAt = new Int32Array(65536); let mixTime = 0, mixName = "";
  const blendScreens = function(p, l, mark) {
    const clip = p.cgwsel >> 6, stop = p.cgwsel >> 4 & 3, useSub = p.cgwsel & 2, minus = p.cgadsub & 0x80, halve = p.cgadsub & 0x40, fixed = p.fixed, w = windows[5], a = screens[0].code, b = screens[1].code, math = screens[0].math, a4 = screens[0].code4, b4 = screens[1].code4, m4 = screens[0].math4, w4 = windows4[5];
    const name = `${p.colorsTime} ${fixed} ${p.cgadsub} ${useSub}`; if(name !== mixName) { mixName = name; mixTime++; } const row = l * 256, code = p.code, colors = p.colorsOf; numberTime++; numbers = 0; if(!mark) screens[0].math.fill(0); const windowed = (clip === 1 || clip === 2 || stop === 1 || stop === 2) ? 1 : 0;
    let pa = 0, pb = 0, pm = 0, pw = 0, first = true;
    for(let k = 0; k < 64; k++) {
      const x0 = k * 4, va = a4[k], vb = useSub ? b4[k] : 0, vm = m4[k], vw = windowed ? w4[k] : 0; if(!first && va === pa && vb === pb && vm === pm && vw === pw) { const at = row + x0; code[at] = code[at - 4]; code[at + 1] = code[at - 3]; code[at + 2] = code[at - 2]; code[at + 3] = code[at - 1]; continue; } first = false; pa = va; pb = vb; pm = vm; pw = vw;
      for(let x = x0; x < x0 + 4; x++) {
        const dark = clip === 3 || clip === 1 && !w[x] || clip === 2 && w[x] !== 0, no = stop === 3 || stop === 1 && !w[x] || stop === 2 && w[x] !== 0, c = a[x]; let v;
        if(math[x] === 0 || no) v = dark ? 0 : cgram[c];
        else { const o = useSub ? b[x] : 0; if(dark) v = blend(0, o ? cgram[o] : fixed, minus, false); else { const both = c | o << 8; if(mixedAt[both] === mixTime) v = mixed[both]; else { mixedAt[both] = mixTime; v = mixed[both] = blend(cgram[c], o ? cgram[o] : fixed, minus, halve && (o !== 0 || !useSub)); } } }
        if(numberAt[v] !== numberTime) { numberAt[v] = numberTime; numberOf[v] = numbers; colors[row + numbers++] = v; } code[row + x] = numberOf[v];
      }
    }
    p.colorsId[l] = -(nextId++) - 2;
  };

  /** y = 1 for the first line that is seen */
  this.renderLine = function(y) {
    const l = y - 1, row = l * 256, bright = this.blank ? 0 : this.brightness; clock++; if(this.bright[l] !== bright) { this.bright[l] = bright; this.dirty[l] = 1; }
    if(this.blank) { if(this.colorsId[l] !== 0) { this.code.fill(0, row, row + 256); this.colorsOf.fill(0, row, row + 256); this.colorsId[l] = 0; this.dirty[l] = 1; } lineAt[l] = 0; return; }
    if(this.changed) { this.changed = false; sum(this); } const mode = this.mode, on = this.screen[0], used = on | this.screen[1], bits = BITS[mode], hires = mode === 5 || mode === 6, second = mode === 7 && this.setini & 0x40; if(used & 16) this.sortSprites();
    // does the line need the slow way: a second screen, a window for colors, or math that differs between backgrounds with the same colors?
    const math = this.cgadsub & 63, clip = this.cgwsel >> 6, stop = this.cgwsel >> 4 & 3, rare_ = hires || this.setini & 8 || this.cgwsel & 1 && (mode === 3 || mode === 4 || mode === 7); let mark = false, blended = clip !== 0, kinds = 0, wide = false;
    if(math && stop !== 3) {
      let bg = 0, all = 0; for(let i = 0; i < 4; i++) if(on >> i & 1 && (mode === 7 ? i === 0 || i === 1 && second : bits[i])) { all++; bg += math >> i & 1; if(bits[i] > 4) wide = true; } const objOn = on & 16, objMath = objOn && math & 16;
      mark = bg > 0 && bg < all || wide && objOn !== 0; kinds = (math & 32 ? 1 : 0) | (bg ? 2 : 0) | (objMath ? 4 : 0); blended ||= kinds !== 0 && (mark || stop !== 0 || (this.cgwsel & 2) !== 0); if(kinds === 0) mark = false;
    }
    // is everything as it was?
    let old = lineAt[l] > 0 && key1[l] === last1 && key2[l] === last2, newest = 0; if(rare_ || mode === 7 || mode === 2 || mode === 4) { if(vramAt >= lineAt[l]) old = false; }
    if(!rare_ && mode !== 7) for(let i = 0; i < 4; i++) if(bits[i] && used >> i & 1) { const made = lookUp(this, i, y, bits[i]); if(made > newest) newest = made; }
    if(old && newest >= lineAt[l] && newest !== 0) old = false; if(old && used & 16 && (key3[l] !== objSum[l] || vramAt >= lineAt[l] && written(objUsed[l], lineAt[l]))) old = false;
    const colorsKey = rare_ || blended ? this.colorsTime * 32768 + this.fixed : -1; if(old && lineColors[l] !== colorsKey) old = false;
    if(!old) {
      this.painted++; this.dirty[l] = 1; lineAt[l] = clock; key1[l] = last1; key2[l] = last2; key3[l] = objSum[l]; lineColors[l] = colorsKey;
      if(rare_) this.rareLine(y);
      else {
        if(this.wsel[0] | this.wsel[1] | this.wsel[2]) for(let i = 0; i < 6; i++) this.window(i); else if(blended) windows[5].fill(0);
        if(mode === 7) { if(used & 1) fetch7(this, 0, y); if(second && used & 2) fetch7(this, 1, y); else layers[1].hasLow = layers[1].hasHigh = false; layers[2].hasLow = layers[2].hasHigh = layers[3].hasLow = layers[3].hasHigh = false; }
        else for(let i = 0; i < 4; i++) if(bits[i] && used >> i & 1) fetch(this, i, y); else layers[i].hasLow = layers[i].hasHigh = false;
        objHas = 0; if(used & 16) this.objects(l); const list = STEPS[mode === 7 ? 3 : mode === 0 ? 0 : mode === 1 ? this.bg3top ? 4 : 1 : 2];
        if(!blended) { paint(this, 0, list, false); this.code.set(screens[0].code, row); }
        else { paint(this, 0, list, kinds !== 0); if(this.cgwsel & 2) paint(this, 1, list, false); blendScreens(this, l, kinds !== 0); }
      }
    }
    if(used & 16) this.over |= overAt[l] | tooMany[l];
    if(!rare_ && !blended) { const t = colorTable(this, kinds, wide); if(this.colorsId[l] !== t.id) { this.colorsId[l] = t.id; this.colorsOf.set(t.colors, row); this.dirty[l] = 1; } }
  }
  const lineColors = new Float64Array(239).fill(-2);
  /** all points as colors, for tests and pictures */
  this.colors = function() { const { code, colorsOf, out } = this; for(let i = 0; i < out.length; i++) out[i] = colorsOf[(i & ~255) + code[i]]; return out; }

  // ------------------------------------------------------------ the rare kinds of lines, point by point: hires (modes 5 and 6, half points) and direct colors
  this.rareLine = function(y) {
    const mode = this.mode, used = this.screen[0] | this.screen[1], hires = mode === 5 || mode === 6, order = ORDER[mode === 7 ? 3 : mode < 2 ? mode : 2], back = cgram[0];
    main.color.fill(back); main.z.fill(0); main.math.fill(this.cgadsub >> 5 & 1); sub.color.fill(hires || this.setini & 8 ? back : this.fixed); sub.z.fill(0);
    for(let i = 0; i < 6; i++) this.window(i);
    if(mode === 7) { if(used & 3) this.mode7(y, order); }
    else for(let i = 0; i < 4; i++) if(BITS[mode][i] && used >> i & 1) {
      const z = i === 2 && mode === 1 && this.bg3top ? 11 : order.bg[i][1];
      this.layer(i, y, BITS[mode][i], order.bg[i][0], z, hires); if(hires) { if(this.screen[0] >> i & 1) this.put(line, i, main, 0); if(this.screen[1] >> i & 1) this.put(line2, i, sub, 1); } else this.show(line, i);
    }
    if(used & 16) { this.objects(y - 1); sprites.z.fill(0); for(let x = 0; x < 256; x++) if(objZ[x] !== NONE) { sprites.z[x] = order.obj[objZ[x]]; sprites.color[x] = cgram[objCode[x]]; sprites.math[x] = objCode[x] > 191 ? 1 : 0; } if(this.screen[0] & 16) this.put(sprites, 4, main, 0); if(this.screen[1] & 16) this.put(sprites, 4, sub, 1); }
    this.mix(rare, 0, hires); this.number(rare, y - 1);
  }
  this.show = function(from, i) { if(this.screen[0] >> i & 1) this.put(from, i, main, 0); if(this.screen[1] >> i & 1) this.put(from, i, sub, 1); }
  this.put = function(from, i, to, which) {
    const c = from.color, z = from.z, tc = to.color, tz = to.z, tm = to.math, w = this.wscreen[which] >> i & 1 ? windows[i] : undefined, math = this.cgadsub >> i & 1, some = i === 4 ? sprites.math : undefined;
    for(let x = 0; x < 256; x++) if(z[x] > tz[x] && !(w !== undefined && w[x])) { tz[x] = z[x]; tc[x] = c[x]; tm[x] = some !== undefined ? math & some[x] : math; }
  }
  this.window = function(i) {
    const w = windows[i], sel = this.wsel[i >> 1] >> (i & 1 ? 4 : 0) & 15, [l1, r1, l2, r2] = this.wpos, inv1 = sel & 1, inv2 = sel >> 2 & 1;
    if(!(sel & 10)) { w.fill(0); return; }
    const op = this.wlog >> (i * 2) & 3, both = (sel & 10) === 10;
    for(let x = 0; x < 256; x++) {
      const a = (x >= l1 && x <= r1 ? 1 : 0) ^ inv1, b = (x >= l2 && x <= r2 ? 1 : 0) ^ inv2;
      w[x] = -(!both ? (sel & 2 ? a : b) : op === 0 ? a | b : op === 1 ? a & b : op === 2 ? a ^ b : a ^ b ^ 1);          // 255 = inside
    }
  }

  this.layer = function(i, y, bits, low, high, hires) {
    const color = line.color, z = line.z, color2 = line2.color, z2 = line2.z, mode = this.mode, big = this.big[i], size = this.mosaicOn >> i & 1 ? this.mosaic : 1; z.fill(0); if(hires) z2.fill(0);
    const my = y - (y - 1) % size, fine = this.hofs[i] & 7, wide = this.wide[i], high2 = this.high[i], map = this.map[i], tiles = this.tiles[i], words = bits * 4, tileBig = big && !hires, start = this.hofs[i] - fine, direct = bits === 8 && this.cgwsel & 1;
    for(let c = 0; c < 33; c++) { columnX[c] = start + c * 8; columnY[c] = this.vofs[i] + my; }
    if(mode === 2 || mode === 4 || mode === 6) this.offsets(i, my, fine);
    for(let c = 0; c < 33; c++) {
      const bx = columnX[c], by = columnY[c], tx = tileBig ? bx >> 4 : bx >> 3, ty = big ? by >> 4 : by >> 3;
      const e = vram[(map + ((ty & 31) << 5) + (tx & 31) + (tx & 32 && wide ? 0x400 : 0) + (ty & 32 && high2 ? (wide ? 0x800 : 0x400) : 0)) & 0x7fff];
      const flipX = e & 0x4000, flipY = e & 0x8000, z0 = e & 0x2000 ? high : low, pal = e >> 10 & 7; let tile = e & 0x3ff;
      if(tileBig && (bx >> 3 & 1) !== (flipX ? 1 : 0)) tile++;
      if(big && (by >> 3 & 1) !== (flipY ? 1 : 0)) tile += 16;
      const fy = flipY ? 7 - (by & 7) : by & 7, first = bits === 2 ? pal * 4 + (mode === 0 ? i * 32 : 0) : bits === 4 ? pal * 16 : 0, x0 = c * 8 - fine;
      if(!hires) {
        const at = tiles + (tile & 0x3ff) * words + fy, w0 = vram[at & 0x7fff], w1 = bits > 2 ? vram[(at + 8) & 0x7fff] : 0, w2 = bits > 4 ? vram[(at + 16) & 0x7fff] : 0, w3 = bits > 4 ? vram[(at + 24) & 0x7fff] : 0;
        if((w0 | w1 | w2 | w3) === 0) continue;
        for(let k = 0; k < 8; k++) {
          const x = x0 + k; if(x < 0 || x > 255) continue; const b = flipX ? k : 7 - k;
          const p = (w0 >> b & 1) | (w0 >> (b + 7) & 2) | (w1 >> b & 1) << 2 | (w1 >> (b + 8) & 1) << 3 | (w2 >> b & 1) << 4 | (w2 >> (b + 8) & 1) << 5 | (w3 >> b & 1) << 6 | (w3 >> (b + 8) & 1) << 7;
          if(p === 0) continue; z[x] = z0;
          color[x] = direct ? ((p & 7) << 2) | ((pal & 1) << 1) | ((p & 0x38) << 4) | ((pal & 2) << 5) | ((p & 0xc0) << 7) | ((pal & 4) << 10) : cgram[(first + p) & 0xff];
        }
      } else for(let half = 0; half < 2; half++) {
        const at = tiles + ((tile + (half ^ (flipX ? 1 : 0))) & 0x3ff) * words + fy, w0 = vram[at & 0x7fff], w1 = bits > 2 ? vram[(at + 8) & 0x7fff] : 0;
        for(let k = 0; k < 8; k++) {
          const x = x0 + half * 4 + (k >> 1); if(x < 0 || x > 255) continue; const b = flipX ? k : 7 - k, p = (w0 >> b & 1) | (w0 >> (b + 7) & 2) | (w1 >> b & 1) << 2 | (w1 >> (b + 8) & 1) << 3;
          if(p) { if(k & 1) { z[x] = z0; color[x] = cgram[first + p]; } else { z2[x] = z0; color2[x] = cgram[first + p]; } }
        }
      }
    }
    if(size > 1) for(const l of hires ? [line, line2] : [line]) for(let x = 0; x < 256; x++) { const m = x - x % size; l.color[x] = l.color[m]; l.z[x] = l.z[m]; }
  }
  /** modes 2, 4, 6: BG3 says for every column of tiles where it scrolls to */
  this.offsets = function(i, my, fine) {
    const map = this.map[2], big = this.big[2] ? 4 : 3, wide = this.wide[2], high = this.high[2], valid = i ? 0x4000 : 0x2000;
    const look = (bx, by) => { const tx = bx >> big, ty = by >> big; return vram[(map + ((ty & 31) << 5) + (tx & 31) + (tx & 32 && wide ? 0x400 : 0) + (ty & 32 && high ? (wide ? 0x800 : 0x400) : 0)) & 0x7fff]; };
    for(let c = 1; c < 33; c++) {
      const bx = (this.hofs[2] & ~7) + (c - 1) * 8, h = look(bx, this.vofs[2]);
      if(this.mode === 4) { if(h & valid) { if(h & 0x8000) columnY[c] = my + (h & 0x3ff); else columnX[c] = c * 8 + (h & 0x3f8); } continue; }
      if(h & valid) columnX[c] = c * 8 + (h & 0x3f8);
      const v = look(bx, this.vofs[2] + 8); if(v & valid) columnY[c] = my + (v & 0x3ff);
    }
  }

  this.mode7 = function(y, order) {
    const [a, b, c, d, cx, cy, hs, vs] = this.m7, clip = n => n & 0x2000 ? n | ~1023 : n & 1023, over = this.m7sel >> 6, second = (this.setini & 0x40) !== 0, direct = this.cgwsel & 1;
    for(let i = 0; i < (second ? 2 : 1); i++) {
      if(!((this.screen[0] | this.screen[1]) >> i & 1)) continue; const l = line; l.z.fill(0); const size = this.mosaicOn >> i & 1 || (i === 1 && this.mosaicOn & 1) ? this.mosaic : 1, xsize = this.mosaicOn >> i & 1 ? this.mosaic : 1;
      let my = this.mosaicOn & 1 ? y - (y - 1) % size : y; if(this.m7sel & 2) my = 255 - my;
      const ox = ((a * clip(hs - cx)) & ~63) + ((b * clip(vs - cy)) & ~63) + ((b * my) & ~63) + cx * 256, oy = ((c * clip(hs - cx)) & ~63) + ((d * clip(vs - cy)) & ~63) + ((d * my) & ~63) + cy * 256;
      for(let x = 0; x < 256; x++) {
        const mx = x - x % xsize, sx = this.m7sel & 1 ? 255 - mx : mx, px = (ox + a * sx) >> 8, py = (oy + c * sx) >> 8, out = ((px | py) & ~1023) !== 0;
        if(out && over === 2) continue;
        const tile = out && over === 3 ? 0 : vram[(py >> 3 & 127) << 7 | (px >> 3 & 127)] & 0xff; let p = vram[tile << 6 | (py & 7) << 3 | (px & 7)] >> 8, z = 3;
        if(i === 1) { z = p & 0x80 ? 5 : 1; p &= 0x7f; }
        if(p === 0) continue; l.z[x] = z; l.color[x] = direct && i === 0 ? ((p & 7) << 2) | ((p & 0x38) << 4) | ((p & 0xc0) << 7) : cgram[p];
      }
      this.show(l, i);
    }
  }

  this.mix = function(out, row, hires) {
    const clip = this.cgwsel >> 6, stop = this.cgwsel >> 4 & 3, useSub = this.cgwsel & 2, minus = this.cgadsub & 0x80, halve = this.cgadsub & 0x40, w = windows[5], fixed = this.fixed, soft = hires || this.setini & 8;
    const mc = main.color, mm = main.math, sc = sub.color, sz = sub.z, when = (k, x) => k === 0 ? false : k === 3 ? true : k === 1 ? !w[x] : !!w[x];
    if(clip === 0 && !soft && !(this.cgadsub & 0x3f)) { out.set(mc, row); return; }
    for(let x = 0; x < 256; x++) {
      const dark = when(clip, x); let c = dark ? 0 : mc[x];
      if(mm[x] && !when(stop, x)) {
        const empty = useSub && sz[x] === 0, o = useSub && !empty ? sc[x] : fixed, half = halve && !dark && !empty;
        let r = c & 31, g = c >> 5 & 31, b = c >> 10 & 31;
        if(minus) { r -= o & 31; g -= o >> 5 & 31; b -= o >> 10 & 31; r = r < 0 ? 0 : r; g = g < 0 ? 0 : g; b = b < 0 ? 0 : b; if(half) { r >>= 1; g >>= 1; b >>= 1; } }
        else { r += o & 31; g += o >> 5 & 31; b += o >> 10 & 31; if(half) { r >>= 1; g >>= 1; b >>= 1; } r = r > 31 ? 31 : r; g = g > 31 ? 31 : g; b = b > 31 ? 31 : b; }
        c = r | g << 5 | b << 10;
      }
      if(soft) { const o = sc[x]; c = ((c + o - ((c ^ o) & 0x421)) >> 1) & 0x7fff; }
      out[row + x] = c;
    }
  }
}

// The picture chip, one whole line at a time. New for this project: the one of SnesJs asked every pixel for every layer, which was its slowest part, and it had known errors in color math, mosaic and offsets.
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
  this.out = new Uint16Array(256 * 239); this.bright = new Uint8Array(239);       // the picture: 15 bit colors, and how bright each line is (0-15)
  const vram = this.vram, cgram = this.cgram, oam = this.oam;
  const line = { color: new Uint16Array(256), z: new Uint8Array(256) }, line2 = { color: new Uint16Array(256), z: new Uint8Array(256) }, sprites = { color: new Uint16Array(256), z: new Uint8Array(256), math: new Uint8Array(256) };
  const main = { color: new Uint16Array(256), z: new Uint8Array(256), math: new Uint8Array(256) }, sub = { color: new Uint16Array(256), z: new Uint8Array(256), math: new Uint8Array(256) };
  const windows = Array.from({ length: 6 }, () => new Uint8Array(256)), columnX = new Int32Array(33), columnY = new Int32Array(33);

  this.reset = function() {
    vram.fill(0); cgram.fill(0); oam.fill(0); this.out.fill(0); this.bright.fill(0);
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
    switch(a) {
      case 0x00: if(this.blank && snes.y === snes.vblank()) this.oamAdr = this.oamAdd << 1; this.blank = v > 0x7f; this.brightness = v & 15; return;
      case 0x01: this.objsel = v; return;
      case 0x02: this.oamAdd = (this.oamAdd & 0x100) | v; this.oamAdr = this.oamAdd << 1; return;
      case 0x03: this.oamAdd = (this.oamAdd & 0xff) | ((v & 1) << 8); this.rotate = v > 0x7f; this.oamAdr = this.oamAdd << 1; return;
      case 0x04: {
        const at = this.oamAdr; this.oamAdr = (at + 1) & 0x3ff;
        if(at & 0x200) oam[at & 0x21f] = v; if(!(at & 1)) this.oamLatch = v; else if(!(at & 0x200)) { oam[at - 1] = this.oamLatch; oam[at] = v; }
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
      case 0x18: { const at = this.vramAt(); vram[at] = (vram[at] & 0xff00) | v; if(this.vmain < 0x80) this.vramStep(); return; }
      case 0x19: { const at = this.vramAt(); vram[at] = (vram[at] & 0xff) | (v << 8); if(this.vmain > 0x7f) this.vramStep(); return; }
      case 0x1a: this.m7sel = v; return;
      case 0x1b: case 0x1c: case 0x1d: case 0x1e: this.m7[a - 0x1b] = signed((v << 8) | this.m7last, 16); this.m7last = v; return;
      case 0x1f: case 0x20: this.m7[a - 0x1b] = signed((v << 8) | this.m7last, 13); this.m7last = v; return;
      case 0x21: this.cgAdr = v; this.cgHalf = false; return;
      case 0x22: if(this.cgHalf) { cgram[this.cgAdr] = ((v & 0x7f) << 8) | this.cgLatch; this.cgAdr = (this.cgAdr + 1) & 0xff; } else this.cgLatch = v; this.cgHalf = !this.cgHalf; return;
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

  // ------------------------------------------------------------ one line
  /** y = 1 for the first line that is seen */
  this.renderLine = function(y) {
    const row = (y - 1) * 256, out = this.out; this.bright[y - 1] = this.blank ? 0 : this.brightness;
    if(this.blank) { out.fill(0, row, row + 256); return; }
    const mode = this.mode, used = this.screen[0] | this.screen[1], hires = mode === 5 || mode === 6, order = ORDER[mode === 7 ? 3 : mode < 2 ? mode : 2], back = cgram[0];
    main.color.fill(back); main.z.fill(0); main.math.fill(this.cgadsub >> 5 & 1); sub.color.fill(hires || this.setini & 8 ? back : this.fixed); sub.z.fill(0);
    for(let i = 0; i < 6; i++) this.window(i);
    if(mode === 7) { if(used & 3) this.mode7(y, order); }
    else for(let i = 0; i < 4; i++) if(BITS[mode][i] && used >> i & 1) {
      const z = i === 2 && mode === 1 && this.bg3top ? 11 : order.bg[i][1];
      this.layer(i, y, BITS[mode][i], order.bg[i][0], z, hires); if(hires) { if(this.screen[0] >> i & 1) this.put(line, i, main, 0); if(this.screen[1] >> i & 1) this.put(line2, i, sub, 1); } else this.show(line, i);
    }
    if(used & 16) { this.objects(y, order.obj); if(this.screen[0] & 16) this.put(sprites, 4, main, 0); if(this.screen[1] & 16) this.put(sprites, 4, sub, 1); }
    this.mix(out, row, hires);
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
      w[x] = !both ? (sel & 2 ? a : b) : op === 0 ? a | b : op === 1 ? a & b : op === 2 ? a ^ b : a ^ b ^ 1;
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

  const range = new Int16Array(32), listX = new Int16Array(34), listAt = new Int32Array(34), listInfo = new Uint8Array(34);
  this.objects = function(y, order) {
    const sizes = SIZES[this.objsel >> 5], base = (this.objsel & 7) << 13, gap = ((this.objsel >> 3 & 3) + 1) << 12, first = this.rotate ? this.oamAdr >> 2 & 127 : 0; sprites.z.fill(0); let n = 0;
    for(let k = 0; k < 128; k++) {
      const s = (first + k) & 127, more = oam[512 + (s >> 2)] >> ((s & 3) * 2), large = more >> 1 & 1, w = sizes[large * 2], h = sizes[large * 2 + 1], x = oam[s * 4] | (more & 1) << 8, row = (y - 1 - oam[s * 4 + 1]) & 0xff;
      if(row >= h || (x > 256 && x + w - 1 < 512)) continue; if(n === 32) { this.over |= 0x40; break; } range[n++] = s;
    }
    let t = 0;
    for(let k = n - 1; k >= 0; k--) {
      const s = range[k], more = oam[512 + (s >> 2)] >> ((s & 3) * 2), large = more >> 1 & 1, w = sizes[large * 2], h = sizes[large * 2 + 1], sx = oam[s * 4] | (more & 1) << 8, flags = oam[s * 4 + 3]; let row = (y - 1 - oam[s * 4 + 1]) & 0xff;
      if(flags & 0x80) row = w === h ? h - 1 - row : row < w ? w - 1 - row : w + w - 1 - (row - w);
      const tile = oam[s * 4 + 2], from = base + (flags & 1 ? gap : 0), cy = ((tile >> 4) + (row >> 3) & 15) << 4;
      for(let c = 0; c < w >> 3; c++) {
        const x = (sx + c * 8) & 511; if(sx !== 256 && x >= 256 && x + 7 < 512) continue;
        if(t === 34) { this.over |= 0x80; break; }
        const cc = flags & 0x40 ? (w >> 3) - 1 - c : c; listX[t] = x > 255 ? x - 512 : x; listAt[t] = from + ((cy | (tile + cc & 15)) << 4) + (row & 7); listInfo[t++] = flags;
      }
    }
    for(let k = 0; k < t; k++) {
      const f = listInfo[k], w0 = vram[listAt[k] & 0x7fff], w1 = vram[(listAt[k] + 8) & 0x7fff], z = order[f >> 4 & 3], pal = 128 + (f >> 1 & 7) * 16, math = pal > 191 ? 1 : 0;
      for(let i = 0; i < 8; i++) {
        const x = listX[k] + i; if(x < 0 || x > 255) continue; const b = f & 0x40 ? i : 7 - i, p = (w0 >> b & 1) | (w0 >> (b + 7) & 2) | (w1 >> b & 1) << 2 | (w1 >> (b + 8) & 1) << 3;
        if(p) { sprites.z[x] = z; sprites.color[x] = cgram[pal + p]; sprites.math[x] = math; }
      }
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

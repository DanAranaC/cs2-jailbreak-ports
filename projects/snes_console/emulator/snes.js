// The main board: memory, DMA, timers, controllers. Rules from SnesJs (c) 2019 angelo_wf, MIT license, but the clock is new:
// SnesJs asked everything every second clock (180 000 times per picture), here the CPU runs until the next thing happens (about 5 per line).
const LINE = 1364, DRAW = 512, REFRESH = 538, HDMA = 1104, NEVER = 1e9, APU_SPEED = 1025280 / 21477272;
const DMA_OFFSETS = [[0], [0, 1], [0, 0], [0, 0, 1, 1], [0, 1, 2, 3], [0, 1, 0, 1], [0, 0], [0, 0, 1, 1]];

function Snes(rom) {
  rom = withoutCopier(rom);
  const cart = this.cart = readHeader(rom), RAM = 0x20000, SRAM = RAM + rom.length, sramSize = cart.sram, small = sramSize > 0 && sramSize < 0x2000;
  this.mem = new Uint8Array(SRAM + sramSize); this.mem.set(rom, RAM);                         // everything in one piece: work memory, cartridge, saved memory
  this.sram = this.mem.subarray(SRAM); this.ram = this.mem.subarray(0, RAM);
  this.base = new Int32Array(2048).fill(-1); this.wbase = new Int32Array(2048).fill(-1); this.speed = new Uint8Array(2048);       // pages of 8 KB: where they lie in mem (-1 = registers or nothing), and clocks per byte
  for(let p = 0; p < 2048; p++) {
    const bank = p >> 3, part = p & 7, b = bank & 0x7f; this.speed[p] = (b < 0x40 && (part === 1 || part === 2)) ? 6 : 8;
    let at = -1, ram = -1;
    if(bank === 0x7e || bank === 0x7f) ram = ((bank & 1) << 16) | (part << 13);
    else if(b < 0x40 && part === 0) ram = 0;
    else if(cart.type === "lo") {
      if(part >= 4) at = (b << 15) | ((part & 3) << 13);
      else if(b >= 0x70 && sramSize) { if(!small) ram = SRAM + ((((b & 15) << 15) | (part << 13)) & (sramSize - 1)); }
      else if(b >= 0x40) at = (b << 15) | (part << 13);
    } else {
      const far = cart.type === "exhi" && bank < 0x80 ? 0x400000 : 0;
      if(part >= 4 || b >= 0x40) at = far + (((bank & 0x3f) << 16) | (part << 13));
      else if(part === 3 && sramSize && !small) ram = SRAM + (((b & 0x1f) << 13) & (sramSize - 1));
    }
    if(ram >= 0) this.base[p] = this.wbase[p] = ram; else if(at >= 0) this.base[p] = RAM + mirror(at, rom.length);
  }
  const smallSram = adr => {        // less than 8 KB: repeats inside a page
    if(!small) return -1; const b = adr >> 16 & 0x7f, a = adr & 0xffff;
    return cart.type === "lo" ? (b >= 0x70 && a < 0x8000 ? SRAM + (a & (sramSize - 1)) : -1) : (b < 0x40 && a >= 0x6000 && a < 0x8000 ? SRAM + (a & (sramSize - 1)) : -1);
  };

  this.lines = cart.pal ? 312 : 262; this.fps = cart.pal ? 50.007 : 60.0988;
  this.cpu = new Cpu(this); this.ppu = new Ppu(this); this.apu = new Apu(); this.fast = fastCpu(this);
  this.pads = new Uint16Array(2);          // what the players hold: B Y select start up down left right A X L R, B is the highest bit
  this.dma = Array.from({ length: 8 }, () => ({ mode: 0xff, b: 0xff, a: 0xffff, bank: 0xff, size: 0xffff, indirect: 0xff, table: 0xffff, count: 0xff, unused: 0xff, go: false, done: true }));

  this.reset = function() {
    this.h = 0; this.y = 0; this.total = 0; this.apuAt = 0; this.phase = 0; this.at = DRAW; this.quiet = false; this.loopAt = -1; this.loopH = 0; this.loopState = [0, 0, 0, 0, 0, 0, 0]; this.irqAt = NEVER; this.next = DRAW; this.memOps = 0; this.frame = 0;
    this.openBus = 0; this.ramAdr = 0; this.irqMode = 0; this.nmiOn = false; this.autoJoy = false; this.hTimer = 0x1ff; this.vTimer = 0x1ff; this.inNmi = false; this.inIrq = false; this.inVblank = false;
    this.ioPort = 0xff; this.strobe = false; this.shift = [0, 0]; this.auto = [0, 0]; this.mulA = 0xff; this.divA = 0xffff; this.quotient = 0; this.product = 0; this.hdmaOn = 0; this.setFast(false);
    this.ppu.reset(); this.apu.reset(); this.cpu.reset(); this.h = 0;
  }
  this.setFast = function(on) { for(let p = 1024; p < 2048; p++) if((p & 7) >= 4 || p >= 1536) this.speed[p] = on ? 6 : 8; }

  // ------------------------------------------------------------ time
  /** one picture of the console. draw = false: the game goes on, nothing is painted */
  this.runFrame = function(draw) {
    this.draw = draw; this.frameDone = false; const cpu = this.cpu;
    while(!this.frameDone) {
      if((cpu.waiting && !cpu.irqWanted && !cpu.nmiWanted) || cpu.stopped) this.h = Math.max(this.h, this.next); else if(!cpu.nmiWanted && !cpu.irqWanted) this.fast(); else { const c = cpu.step(); this.h += c * 6; }          // not in one go: "h += step()" would forget the time that the memory adds to h meanwhile
      if(this.h >= this.next) this.events();
    }
    this.catchUp();
  }
  this.events = function() {
    while(this.h >= this.next) {
      if(this.next === this.irqAt) { this.irqAt = NEVER; this.inIrq = this.cpu.irqWanted = true; }
      else if(this.phase === 0) { this.phase = 1; this.at = REFRESH; if(this.y > 0 && this.y < this.vblank()) { if(this.draw) this.ppu.renderLine(this.y); else this.ppu.skipLine(); } }
      else if(this.phase === 1) { if(this.hdmaOn && !this.inVblank) { this.phase = 2; this.at = HDMA; } else { this.phase = 3; this.at = LINE; } this.h += 40; this.loopH += 40; }
      else if(this.phase === 2) { this.phase = 3; this.at = LINE; if(this.hdmaOn && !this.inVblank) { this.quiet = false; this.runHdma(); } }
      else { if(this.draw) { this.phase = 0; this.at = DRAW; } else { this.phase = 1; this.at = REFRESH; } this.h -= LINE; this.loopH -= LINE; this.total += LINE; this.newLine(); }
      this.next = this.irqAt < this.at ? this.irqAt : this.at;
    }
  }
  /** The program jumped back. When nothing changed since the last time it was here (same registers, nothing written, no register of the console read), it waits for the next picture: all rounds until the next event are skipped. Games do that for half of their time. */
  this.loop = function() {
    const c = this.cpu, b = c.br, at = c.r[1] << 16 | b[4], o = this.loopState;
    if(at === this.loopAt && this.quiet && b[0] === o[0] && b[1] === o[1] && b[2] === o[2] && b[3] === o[3] && b[5] === o[4] && c.r[0] === o[5] && c.getP() === o[6]) {
      const long = this.h - this.loopH, n = Math.floor((this.next - 1 - this.h - (c.cyclesLeft - this.memOps) * 6) / long); if(n > 0) this.h += n * long;
    } else { this.loopAt = at; o[0] = b[0]; o[1] = b[1]; o[2] = b[2]; o[3] = b[3]; o[4] = b[5]; o[5] = c.r[0]; o[6] = c.getP(); }
    this.loopH = this.h; this.quiet = true;
  }
  this.vblank = function() { return this.ppu.overscan ? 240 : 225; }
  this.newLine = function() {
    this.y++;
    if(this.y === this.lines) { this.y = 0; this.inNmi = this.inVblank = false; this.frame++; this.frameDone = true; this.ppu.newFrame(); if(this.hdmaOn) this.startHdma(); }
    else if(this.y === this.vblank()) {
      this.inVblank = this.inNmi = true; this.ppu.startVblank(); if(this.nmiOn) this.cpu.nmiWanted = true;
      if(this.autoJoy) { this.auto[0] = this.pads[0]; this.auto[1] = this.pads[1]; }
    }
    this.setIrq();
  }
  this.setIrq = function() {
    const m = this.irqMode, at = m & 1 ? (this.hTimer < 340 ? this.hTimer * 4 + 14 : NEVER) : 10;
    this.irqAt = m && (!(m & 2) || this.y === this.vTimer) && at > this.h && at < LINE ? at : NEVER; this.next = Math.min(this.irqAt, this.at);
  }
  this.catchUp = function() { const t = this.total + this.h; this.apu.run((t - this.apuAt) * APU_SPEED); this.apuAt = t; }

  // ------------------------------------------------------------ memory
  this.read = function(adr) {
    adr &= 0xffffff; const p = adr >> 13, b = this.base[p]; this.memOps++; this.h += this.speed[p];
    return this.openBus = b >= 0 ? this.mem[b + (adr & 0x1fff)] : this.readIo(adr);
  }
  this.write = function(adr, value) {
    adr &= 0xffffff; value &= 0xff; const p = adr >> 13, b = this.wbase[p]; this.memOps++; this.h += this.speed[p]; this.openBus = value;
    if(b >= 0) { const at = b + (adr & 0x1fff); if(this.mem[at] !== value) { this.mem[at] = value; this.quiet = false; } } else { this.quiet = false; if(this.base[p] < 0) this.writeIo(adr, value); }
  }
  this.readIo = function(adr) {
    this.quiet = false;
    const a = adr & 0xffff;
    if((adr & 0x408000) === 0) {
      if(a >= 0x2100 && a < 0x2200) return this.readB(a & 0xff);
      if(a >= 0x4000 && a < 0x4200) {
        this.h += 6;
        if(a !== 0x4016 && a !== 0x4017) return this.openBus;
        const i = a & 1, bit = (this.strobe ? this.pads[i] : this.shift[i]) >> 15 & 1; if(!this.strobe) this.shift[i] = (this.shift[i] << 1 | 1) & 0xffff;
        return i ? (this.openBus & 0xe0) | 0x1c | bit : (this.openBus & 0xfc) | bit;
      }
      if(a >= 0x4200 && a < 0x4380) return this.readReg(a);
    }
    const s = smallSram(adr); return s >= 0 ? this.mem[s] : this.openBus;
  }
  this.writeIo = function(adr, value) {
    const a = adr & 0xffff;
    if((adr & 0x408000) === 0) {
      if(a >= 0x2100 && a < 0x2200) return this.writeB(a & 0xff, value);
      if(a >= 0x4000 && a < 0x4200) { this.h += 6; if(a === 0x4016) { if(this.strobe || value & 1) { this.shift[0] = this.pads[0]; this.shift[1] = this.pads[1]; } this.strobe = (value & 1) === 1; } return; }
      if(a >= 0x4200 && a < 0x4380) return this.writeReg(a, value);
    }
    const s = smallSram(adr); if(s >= 0) this.mem[s] = value;
  }
  this.readB = function(a) {
    if(a < 0x40) return this.ppu.read(a);
    if(a < 0x80) { this.catchUp(); return this.apu.toCpu[a & 3]; }
    if(a === 0x80) { const v = this.mem[this.ramAdr]; this.ramAdr = (this.ramAdr + 1) & 0x1ffff; return v; }
    return this.openBus;
  }
  this.writeB = function(a, value) {
    if(a < 0x34) return this.ppu.write(a, value);
    if(a >= 0x40 && a < 0x80) { this.catchUp(); this.apu.fromCpu[a & 3] = value; return; }
    if(a === 0x80) { this.mem[this.ramAdr] = value; this.ramAdr = (this.ramAdr + 1) & 0x1ffff; }
    else if(a === 0x81) this.ramAdr = (this.ramAdr & 0x1ff00) | value;
    else if(a === 0x82) this.ramAdr = (this.ramAdr & 0x100ff) | (value << 8);
    else if(a === 0x83) this.ramAdr = (this.ramAdr & 0x0ffff) | ((value & 1) << 16);
  }
  this.latch = function() { this.ppu.latchCounters(this.h >> 2, this.y); }

  this.readReg = function(a) {
    if(a >= 0x4300) return this.readDma(a);
    switch(a) {
      case 0x4210: { const v = (this.inNmi ? 0x80 : 0) | (this.openBus & 0x70) | 2; this.inNmi = false; return v; }
      case 0x4211: { const v = (this.inIrq ? 0x80 : 0) | (this.openBus & 0x7f); this.inIrq = this.cpu.irqWanted = false; return v; }
      case 0x4212: { const since = (this.y - this.vblank()) * LINE + this.h; return (this.inVblank ? 0x80 : 0) | (this.h < 4 || this.h >= 1096 ? 0x40 : 0) | (this.openBus & 0x3e) | (this.autoJoy && since > 130 && since < 4354 ? 1 : 0); }
      case 0x4213: return this.ioPort;
      case 0x4214: return this.quotient & 0xff;
      case 0x4215: return this.quotient >> 8;
      case 0x4216: return this.product & 0xff;
      case 0x4217: return this.product >> 8;
      case 0x4218: return this.auto[0] & 0xff;
      case 0x4219: return this.auto[0] >> 8;
      case 0x421a: return this.auto[1] & 0xff;
      case 0x421b: return this.auto[1] >> 8;
      case 0x421c: case 0x421d: case 0x421e: case 0x421f: return 0;
    }
    return this.openBus;
  }
  this.writeReg = function(a, value) {
    if(a >= 0x4300) return this.writeDma(a, value);
    switch(a) {
      case 0x4200: {
        const nmi = value > 0x7f; if(nmi && !this.nmiOn && this.inNmi) this.cpu.nmiWanted = true;
        this.nmiOn = nmi; this.autoJoy = (value & 1) === 1; this.irqMode = value >> 4 & 3; if(!this.irqMode) this.inIrq = this.cpu.irqWanted = false; this.setIrq(); return;
      }
      case 0x4201: if(this.ioPort & ~value & 0x80) this.latch(); this.ioPort = value; return;
      case 0x4202: this.mulA = value; return;
      case 0x4203: this.product = this.mulA * value; this.quotient = value; return;
      case 0x4204: this.divA = (this.divA & 0xff00) | value; return;
      case 0x4205: this.divA = (this.divA & 0xff) | (value << 8); return;
      case 0x4206: if(value) { this.quotient = (this.divA / value) | 0; this.product = this.divA % value; } else { this.quotient = 0xffff; this.product = this.divA; } return;
      case 0x4207: this.hTimer = (this.hTimer & 0x100) | value; this.setIrq(); return;
      case 0x4208: this.hTimer = (this.hTimer & 0xff) | ((value & 1) << 8); this.setIrq(); return;
      case 0x4209: this.vTimer = (this.vTimer & 0x100) | value; this.setIrq(); return;
      case 0x420a: this.vTimer = (this.vTimer & 0xff) | ((value & 1) << 8); this.setIrq(); return;
      case 0x420b: if(value) this.runDma(value); return;
      case 0x420c: this.hdmaOn = value; if(value && !this.inVblank && this.phase === 3 && this.h < HDMA) { this.phase = 2; this.at = HDMA; this.next = Math.min(this.irqAt, HDMA); } return;
      case 0x420d: this.setFast((value & 1) === 1); return;
    }
  }

  // ------------------------------------------------------------ DMA
  this.readDma = function(a) {
    const d = this.dma[a >> 4 & 7];
    switch(a & 15) {
      case 0: return d.mode; case 1: return d.b; case 2: return d.a & 0xff; case 3: return d.a >> 8; case 4: return d.bank; case 5: return d.size & 0xff; case 6: return d.size >> 8;
      case 7: return d.indirect; case 8: return d.table & 0xff; case 9: return d.table >> 8; case 10: return d.count; case 11: case 15: return d.unused;
    }
    return this.openBus;
  }
  this.writeDma = function(a, v) {
    const d = this.dma[a >> 4 & 7];
    switch(a & 15) {
      case 0: d.mode = v; return; case 1: d.b = v; return; case 2: d.a = (d.a & 0xff00) | v; return; case 3: d.a = (d.a & 0xff) | (v << 8); return; case 4: d.bank = v; return;
      case 5: d.size = (d.size & 0xff00) | v; return; case 6: d.size = (d.size & 0xff) | (v << 8); return; case 7: d.indirect = v; return;
      case 8: d.table = (d.table & 0xff00) | v; return; case 9: d.table = (d.table & 0xff) | (v << 8); return; case 10: d.count = v; return; case 11: case 15: d.unused = v; return;
    }
  }
  this.readA = function(adr) {           // DMA can not reach the registers on this side
    const b = this.base[adr >> 13]; if(b >= 0) return this.openBus = this.mem[b + (adr & 0x1fff)];
    const s = smallSram(adr); return s >= 0 ? this.openBus = this.mem[s] : this.openBus;
  }
  this.writeA = function(adr, value) { const b = this.wbase[adr >> 13], s = b >= 0 ? b + (adr & 0x1fff) : smallSram(adr); if(s >= 0) this.mem[s] = value; }
  this.runDma = function(which) {
    this.h += 12;
    for(let i = 0; i < 8; i++) if(which >> i & 1) {
      const d = this.dma[i], offsets = DMA_OFFSETS[d.mode & 7], step = d.mode & 8 ? 0 : d.mode & 16 ? -1 : 1, back = d.mode > 0x7f, bank = d.bank << 16; let k = 0; this.h += 8;
      const ppu = this.ppu, vram = ppu.vram, mem = this.mem, words = (d.mode & 0x9f) === 1 && d.b === 0x18 && (ppu.vmain & 0x8f) === 0x80;
      do {
        if(words && k === 0 && d.size > 1 && this.h + 16 < this.next) {          // the usual case, words from normal memory to the video memory: as many as fit before the next event, in one short loop
          const at = this.base[(bank | d.a) >> 13], from = d.a & 0x1fff, n = Math.min(d.size >> 1, (0x2000 - from) >> 1, Math.ceil((this.next - this.h) / 16) - 1);
          if(at >= 0 && n > 0) {
            let v = ppu.vadr, p = at + from; for(let j = 0; j < n; j++, p += 2, v++) { const w = mem[p] | mem[p + 1] << 8; if(vram[v & 0x7fff] !== w) ppu.poke(v & 0x7fff, w); }
            ppu.vadr = v & 0xffff; d.a = (d.a + n * 2) & 0xffff; d.size -= n * 2; this.h += n * 16; this.openBus = mem[p - 1]; continue;
          }
        }
        const b = (d.b + offsets[k]) & 0xff; if(++k === offsets.length) k = 0;
        if(back) this.writeA(bank | d.a, this.readB(b)); else this.writeB(b, this.readA(bank | d.a));
        d.a = (d.a + step) & 0xffff; d.size = (d.size - 1) & 0xffff; this.h += 8; if(this.h >= this.next) this.events();
      } while(d.size !== 0);
    }
  }
  this.startHdma = function() {
    this.h += 18;
    for(let i = 0; i < 8; i++) if(this.hdmaOn >> i & 1) { const d = this.dma[i]; d.table = d.a; d.done = false; this.nextHdma(d); }
  }
  this.nextHdma = function(d) {
    const bank = d.bank << 16; d.count = this.readA(bank | d.table); d.table = (d.table + 1) & 0xffff; this.h += 8;
    if(d.mode & 0x40) { d.size = this.readA(bank | d.table) | (this.readA(bank | ((d.table + 1) & 0xffff)) << 8); d.table = (d.table + 2) & 0xffff; this.h += 16; }
    d.done = d.count === 0; d.go = !d.done;
  }
  this.runHdma = function() {
    this.h += 18;
    for(let i = 0; i < 8; i++) if(this.hdmaOn >> i & 1) {
      const d = this.dma[i]; if(d.done) continue; this.h += 8;
      if(d.go) for(const o of DMA_OFFSETS[d.mode & 7]) {
        const b = (d.b + o) & 0xff; let adr;
        if(d.mode & 0x40) { adr = (d.indirect << 16) | d.size; d.size = (d.size + 1) & 0xffff; } else { adr = (d.bank << 16) | d.table; d.table = (d.table + 1) & 0xffff; }
        if(d.mode > 0x7f) this.writeA(adr, this.readB(b)); else this.writeB(b, this.readA(adr)); this.h += 8;
      }
      d.count = (d.count - 1) & 0xff; d.go = d.count > 0x7f; if((d.count & 0x7f) === 0) this.nextHdma(d);
    }
  }
  this.reset();
}

// The sound computer. A map script can not play sound data, so no sound is mixed. But the games talk to this computer and wait for its answers, so it has to run.
// Rebuilt from SnesJs (c) 2019 angelo_wf, MIT license. New: runs in blocks, and the start program is a small state machine instead of Nintendo's 64 byte boot ROM.
function Apu() {
  this.ram = new Uint8Array(0x10000);
  this.spc = new Spc(this);
  this.dsp = new Dsp(this);
  this.toCpu = new Uint8Array(4);          // what the main CPU reads at 2140-2143
  this.fromCpu = new Uint8Array(6);        // and what it wrote there (2 more bytes are plain memory)

  this.reset = function() {
    this.ram.fill(0); this.toCpu.fill(0); this.fromCpu.fill(0);
    this.dspAdr = 0; this.romOn = true; this.left = 0; this.slow = 0; this.fast = 0; this.samples = 0; this.asked = false;
    this.quiet = false; this.loopAt = -1; this.loopLeft = 0; this.loopState = [0, 0, 0, 0, 0];
    this.on = [false, false, false]; this.div = [0, 0, 0]; this.target = [0, 0, 0]; this.count = [0, 0, 0];
    this.spc.reset(); this.dsp.reset(); this.boot = 1;
  }

  /** runs so many cycles of 1.024 MHz */
  this.run = function(cycles) {
    this.left += cycles; this.loopLeft += cycles;
    while(this.left > 0) {
      let c; if(this.boot) { this.waits = false; c = this.bootStep(); if(this.waits && this.left > c) c *= Math.ceil(this.left / c); } else c = this.spc.step();          // nothing can come from the CPU before this block is over
      this.left -= c;
      if(!this.boot && this.romOn && this.spc.br[0] >= 0xffc0) this.boot = 1;
      this.slow += c;
      while(this.slow >= 128) { this.slow -= 128; this.timer(0); this.timer(1); }
      this.fast += c;
      while(this.fast >= 16) { this.fast -= 16; this.timer(2); }
      this.samples += c;
    }
  }

  /** The program jumped back. When nothing changed since the last time it was here (same registers, nothing written, no timer read that was not 0), it waits: then as many rounds are skipped as nothing can happen in. */
  this.loop = function() {
    const s = this.spc, r = s.r, at = s.br[0], o = this.loopState, p = s.getP();
    if(at === this.loopAt && this.quiet && r[0] === o[0] && r[1] === o[1] && r[2] === o[2] && r[3] === o[3] && p === o[4]) {
      const long = this.loopLeft - this.left; let free = this.left - s.cyclesLeft;
      for(let i = 0; i < 3; i++) if(this.on[i]) { const ticks = ((this.target[i] - this.div[i] - 1) & 0xff) + 1, t = i < 2 ? ticks * 128 - this.slow : ticks * 16 - this.fast; if(t < free) free = t; }
      const n = Math.ceil(free / long) - 1;
      if(n > 0) {
        const c = n * long; this.left -= c; this.samples += c; this.slow += c; let t = this.slow >> 7; this.slow &= 127; if(this.on[0]) this.div[0] = (this.div[0] + t) & 0xff; if(this.on[1]) this.div[1] = (this.div[1] + t) & 0xff;
        this.fast += c; t = this.fast >> 4; this.fast &= 15; if(this.on[2]) this.div[2] = (this.div[2] + t) & 0xff;
      }
    } else { this.loopAt = at; o[0] = r[0]; o[1] = r[1]; o[2] = r[2]; o[3] = r[3]; o[4] = p; }
    this.loopLeft = this.left; this.quiet = true;
  }
  /** the sound chip only runs when somebody looks at it. Before a program asks for the first time how a voice is doing (most never do), its voices are not followed in detail */
  this.sound = function() { let n = this.samples >> 5; this.samples &= 31; if(!this.asked && n > 8) n = 8; while(n-- > 0) this.dsp.sample(); }

  this.timer = function(i) {
    if(!this.on[i]) return;
    this.div[i] = (this.div[i] + 1) & 0xff;
    if(this.div[i] === this.target[i]) { this.div[i] = 0; this.count[i] = (this.count[i] + 1) & 15; }
  }

  // The upload protocol, as the public documents describe it: say AA BB, wait for CC, then blocks of bytes, each one confirmed with its number
  this.bootStep = function() {
    const p = this.fromCpu, out = this.toCpu;
    if(this.boot === 1) {
      this.ram.fill(0, 0, 0xf0); this.spc.r[3] = 0xef; out[0] = 0xaa; out[1] = 0xbb; this.boot = 2;
      return 1500;
    }
    if(this.boot === 2) { if(p[0] === 0xcc) this.bootBlock(); else this.waits = true; return 8; }
    if(this.boot === 3) { if(p[0] === 0) { this.boot = 4; this.bootAt = 0; } else { this.waits = true; return 8; } }
    const number = p[0];
    if(number === this.bootAt) {
      this.ram[this.bootTo] = p[1]; this.bootTo = (this.bootTo + 1) & 0xffff; out[0] = number; this.bootAt = (number + 1) & 0xff;
      return 28;
    }
    if((this.bootAt - number) & 0x80) this.bootBlock(); else this.waits = true;
    return 10;
  }
  this.bootBlock = function() {
    const p = this.fromCpu; this.bootTo = p[2] | (p[3] << 8); this.toCpu[0] = p[0];
    this.ram[0] = p[2]; this.ram[1] = p[3];                                  // programs find their address there
    if(p[1]) { this.boot = 3; return; }
    this.boot = 0; this.spc.br[0] = this.bootTo; this.spc.r[0] = this.spc.r[1] = this.spc.r[2] = 0; this.spc.setP(2);
  }

  this.read = function(adr) {
    adr &= 0xffff;
    if(adr >= 0xf0 && adr <= 0xff) {
      switch(adr) {
        case 0xf2: return this.dspAdr;
        case 0xf3: { const a = this.dspAdr & 0x7f; this.quiet = false; if(a === 0x7c || (a & 0x0e) === 8) this.asked = true; this.sound(); return this.dsp.ram[a]; }
        case 0xf4: case 0xf5: case 0xf6: case 0xf7: case 0xf8: case 0xf9: return this.fromCpu[adr - 0xf4];
        case 0xfd: case 0xfe: case 0xff: { const v = this.count[adr - 0xfd]; if(v) { this.count[adr - 0xfd] = 0; this.quiet = false; } return v; }
        default: return 0;
      }
    }
    if(adr >= 0xffc0 && this.romOn) return 0;
    return this.ram[adr];
  }

  this.write = function(adr, value) {
    adr &= 0xffff; if(this.ram[adr] !== value) { this.ram[adr] = value; this.quiet = false; }
    if(adr < 0xf0 || adr > 0xff) return; if(adr < 0xf4 || adr > 0xf7 || this.toCpu[adr - 0xf4] !== value) this.quiet = false;
    switch(adr) {
      case 0xf1:
        for(let i = 0; i < 3; i++) {
          const on = (value >> i & 1) === 1;
          if(on && !this.on[i]) { this.div[i] = 0; this.count[i] = 0; }
          this.on[i] = on;
        }
        this.romOn = value > 0x7f;
        if(value & 0x10) this.fromCpu[0] = this.fromCpu[1] = 0;
        if(value & 0x20) this.fromCpu[2] = this.fromCpu[3] = 0;
        break;
      case 0xf2: this.dspAdr = value; break;
      case 0xf3: if(this.dspAdr < 0x80) { this.sound(); this.dsp.write(this.dspAdr, value); } break;
      case 0xf4: case 0xf5: case 0xf6: case 0xf7: this.toCpu[adr - 0xf4] = value; break;
      case 0xf8: case 0xf9: this.fromCpu[adr - 0xf4] = value; break;
      case 0xfa: case 0xfb: case 0xfc: this.target[adr - 0xfa] = value; break;
    }
  }
}

// The sound chip without its sound: only what a program can read back. Which sample ended (ENDX) and how loud a voice is (ENVX). Rules from the Dsp of SnesJs.
const RATES = [0, 2048, 1536, 1280, 1024, 768, 640, 512, 384, 320, 256, 192, 160, 128, 96, 80, 64, 48, 40, 32, 24, 20, 16, 12, 10, 8, 6, 5, 4, 3, 2, 1];
function Dsp(apu) {
  this.ram = new Uint8Array(0x80);
  const voices = Array.from({ length: 8 }, () => ({ at: 0, place: 0, flags: 0, gain: 0, mode: 3, wait: 0 }));
  this.reset = function() { this.ram.fill(0); this.ram[0x6c] = 0xe0; for(const v of voices) { v.at = v.place = v.flags = v.gain = v.wait = 0; v.mode = 3; } }

  this.sample = function() {
    const r = this.ram, off = r[0x5c], quiet = r[0x6c] > 0x7f;
    for(let i = 0; i < 8; i++) {
      const v = voices[i], b = i << 4;
      if(quiet) { v.mode = 3; v.gain = 0; } else if(off >> i & 1) v.mode = 3;
      if(v.mode === 3 && v.gain === 0) { if(r[b | 8]) r[b | 8] = 0; continue; }
      v.place += (r[b | 2] | (r[b | 3] << 8)) & 0x3fff;
      if(v.place > 0xffff) { v.place &= 0xffff; this.block(i, v); }
      let rate = 1, step = 0;
      if(v.mode === 3) step = -8;
      else if(r[b | 5] & 0x80) {
        const exp = -(((v.gain - 1) >> 8) + 1);
        if(v.mode === 0) { rate = RATES[(r[b | 5] & 15) * 2 + 1]; step = rate === 1 ? 1024 : 32; }
        else if(v.mode === 1) { rate = RATES[(r[b | 5] >> 4 & 7) * 2 + 16]; step = exp; }
        else { rate = RATES[r[b | 6] & 31]; step = exp; }
      } else {
        const g = r[b | 7];
        if(g < 0x80) { v.gain = g << 4; rate = 0; }
        else { rate = RATES[g & 31]; step = [-32, -(((v.gain - 1) >> 8) + 1), 32, v.gain < 0x600 ? 32 : 8][g >> 5 & 3]; }
      }
      if(rate && ++v.wait >= rate) {
        v.wait = 0; v.gain += step;
        if(v.mode === 0 && v.gain >= 0x7e0) v.mode = 1;
        else if(v.mode === 1 && v.gain < ((r[b | 6] >> 5) + 1) * 0x100) v.mode = 2;
        v.gain = v.gain < 0 ? 0 : v.gain > 0x7ff ? 0x7ff : v.gain;
      }
      r[b | 8] = v.gain >> 4;
    }
  }
  this.block = function(i, v) {
    const r = this.ram;
    if(v.flags & 1) {
      const e = (r[0x5d] << 8) + r[i << 4 | 4] * 4;
      v.at = apu.ram[(e + 2) & 0xffff] | (apu.ram[(e + 3) & 0xffff] << 8);
      if(v.flags === 1) { v.gain = 0; v.mode = 3; }
      r[0x7c] |= 1 << i;
    }
    v.flags = apu.ram[v.at] & 3; v.at = (v.at + 9) & 0xffff;
  }
  this.write = function(adr, value) {
    if(adr === 0x7c) { this.ram[adr] = 0; return; }
    this.ram[adr] = value;
    if(adr === 0x4c) for(let i = 0; i < 8; i++) if(value >> i & 1) {
      const v = voices[i], e = (this.ram[0x5d] << 8) + this.ram[i << 4 | 4] * 4;
      v.at = apu.ram[e & 0xffff] | (apu.ram[(e + 1) & 0xffff] << 8); v.flags = 0; v.place = 0xffff; v.gain = 0; v.wait = 0; v.mode = 0; this.ram[0x7c] &= ~(1 << i);
    }
  }
}

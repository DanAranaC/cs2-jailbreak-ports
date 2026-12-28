// STAR CATCH: the cartridge that comes with the console. Everything in it (program, letters, pictures) was made for this project, nothing is from a real game.
// Two players catch stars, the pads are shown below, the best score is saved. It uses what games use: NMI, line IRQ, DMA, HDMA, color math, sprites, both pads, the sound computer, saved memory.
// So it is also the test of the emulator (tests/cartridge.test.mjs).      node star_catch.mjs OUT.sfc
import fs from "node:fs"; import { pathToFileURL } from "node:url"; import { assemble } from "./asm.mjs";

// letters, 5 x 7 points, one number per line
export const FONT = {
  A: "0e11111f111111", B: "1e11111e11111e", C: "0e11101010110e", D: "1c12111111121c", E: "1f10101e10101f", F: "1f10101e101010", G: "0e11101713110f", H: "1111111f111111", I: "0e04040404040e", J: "0702020202120c", K: "11121418141211", L: "1010101010101f", M: "111b1515111111",
  N: "11191513111111", O: "0e11111111110e", P: "1e11111e101010", Q: "0e11111115120d", R: "1e11111e141211", S: "0f10100e01011e", T: "1f040404040404", U: "1111111111110e", V: "11111111110a04", W: "11111115151b11", X: "11110a040a1111", Y: "11110a04040404", Z: "1f01020408101f",
  0: "0e13151919110e", 1: "040c040404040e", 2: "0e11010608101f", 3: "1f02040201110e", 4: "02060a121f0202", 5: "1f101e0101110e", 6: "0608101e11110e", 7: "1f010204080808", 8: "0e11110e11110e", 9: "0e11110f01020c", "-": "0000001f000000", ":": "00040000000400", "!": "04040404040004", ".": "00000000000c0c"
};
const font = new Uint8Array(96 * 16);            // 2 bits per point: the letter is color 3, its shadow color 1
for(const [c, rows] of Object.entries(FONT)) { const at = (c.charCodeAt(0) - 32) * 16, dots = Array.from({ length: 8 }, (_, y) => y < 7 ? parseInt(rows.slice(y * 2, y * 2 + 2), 16) << 2 : 0);
  for(let y = 0; y < 8; y++) { const shadow = y ? dots[y - 1] >> 1 : 0; font[at + y * 2] = dots[y] | shadow; font[at + y * 2 + 1] = dots[y]; } }

/** a picture as text (one digit per point) -> tiles of 8 x 8 with 4 bits */
const tile4 = (dot, x0, y0) => { const t = new Uint8Array(32); for(let y = 0; y < 8; y++) for(let x = 0; x < 8; x++) { const c = dot(x0 + x, y0 + y); for(let b = 0; b < 4; b++) if(c >> b & 1) t[(b >> 1) * 16 + y * 2 + (b & 1)] |= 128 >> x; } return t; };
const ball = (x, y) => { const d = Math.hypot(x - 7.5, y - 7.5); if(d > 7.6) return 0; if(d > 6.4) return 1; const eye = y > 4 && y < 9 && (x === 5 || x === 10), mouth = (y === 11 && x > 5 && x < 10) || (y === 10 && (x === 5 || x === 10)); return eye || mouth ? 1 : Math.hypot(x - 5, y - 4) < 2 ? 4 : d > 5 && y > 8 ? 2 : 3; };
const star = (x, y) => { const px = x - 7.5, py = y - 8, a = Math.atan2(px, -py), d = Math.hypot(px, py), part = Math.abs(((a / (Math.PI * 2 / 5)) % 1 + 1.5) % 1 - 0.5) * 2, edge = 7.8 - part * 4.4; return d > edge ? 0 : d > edge - 1.2 ? 1 : py < 0 && px < 1 ? 4 : 3; };
const sprites = new Uint8Array(32 * 32);          // tiles 0, 1, 16, 17 = ball, 2, 3, 18, 19 = star
for(const [k, dot] of [ball, star].entries()) for(let i = 0; i < 4; i++) sprites.set(tile4(dot, (i & 1) * 8, (i >> 1) * 8), (k * 2 + (i & 1) + (i >> 1) * 16) * 32);
const back = new Uint8Array(32 * 4);              // the landscape: nothing, small star, grass, earth
back.set(tile4((x, y) => x === 3 && y === 4 ? 1 : 0, 0, 0), 32); back.set(tile4((x, y) => y < 4 ? 3 : 2, 0, 0), 64); back.set(tile4(() => 6, 0, 0), 96);          // plain on purpose: the TV shows 4 x 4 points of one color with one piece, and plain areas with one big piece
const word = (list) => list.flatMap(v => [v & 255, v >> 8]), rgb = (r, g, b) => r | g << 5 | b << 10;
const landscape = word(Array.from({ length: 1024 }, (_, i) => { const y = i >> 5, x = i & 31; return 0x400 | (y === 19 ? 2 : y > 19 ? 3 : (x * 7 + y * 13) % 41 === 0 ? 1 : 0); }));
const colors = new Array(256).fill(0); colors.splice(0, 4, 0, rgb(2, 2, 6), 0, rgb(31, 31, 31)); colors.splice(4, 4, 0, rgb(6, 2, 0), 0, rgb(31, 26, 4)); colors.splice(8, 4, 0, rgb(2, 2, 6), 0, rgb(15, 16, 20));
colors.splice(17, 6, rgb(28, 28, 31), rgb(5, 17, 6), rgb(10, 25, 8), rgb(12, 7, 3), rgb(18, 12, 6), rgb(10, 6, 3));
for(const [i, dark, light] of [[0, rgb(20, 4, 4), rgb(31, 10, 9)], [1, rgb(4, 8, 22), rgb(10, 18, 31)], [2, rgb(24, 16, 0), rgb(31, 27, 5)]]) colors.splice(129 + i * 16, 4, rgb(3, 2, 5), dark, light, rgb(31, 31, 31));
const texts = [];             // row, column, palette, text
const say = (y, x, p, t) => texts.push(...word([y * 64 + x * 2, t.length]), ...[...t].map(c => c.charCodeAt(0) - 32), p << 2 | 0x20);
say(2, 11, 1, "STAR CATCH"); say(4, 3, 0, "P1"); say(4, 12, 0, "P2"); say(4, 20, 0, "BEST"); say(25, 5, 2, "START: NEW GAME"); say(26, 5, 2, "SOUND CPU:");
const PADS = [["U", 0x0800], ["D", 0x0400], ["L", 0x0200], ["R", 0x0100], ["SE", 0x2000], ["ST", 0x1000], ["Y", 0x4000], ["X", 0x40], ["B", 0x8000], ["A", 0x80], ["L", 0x20], ["R", 0x10]], buttons = [];
for(const row of [21, 23]) { let x = 2; say(row, x, 0, row === 21 ? "P1" : "P2"); x += 3; for(const [name, bit] of PADS) { say(row, x, 2, name); buttons.push(...word([bit, row * 64 + x * 2, name.length])); x += name.length + 1; } }
texts.push(255, 255);
const gradient = Array.from({ length: 19 }, (_, i) => [8, 0x80 | Math.round(5 + i * 0.95), 0x40 | (i >> 1), 0x20 | (i > 9 ? i - 9 : 0)]);        // the sky: line count, blue, green, red
const table = k => [...gradient.flatMap(g => [g[0], g[k]]), 1, [0, 0x80, 0x40, 0x20][k], 0];

const DATA = { font, sprites, back, landscape, colors: word(colors), texts, buttons, blue: table(1), green: table(2), red: table(3), sound: [0xe4, 0xf5, 0xbc, 0xc4, 0xf5, 0x2f, 0xf9] };       // sound: mov a,f5 / inc a / mov f5,a / bra
const copy = (name, vram, size) => `ldx #${vram}\n stx $2116\n ldx #${name}\n ldy #${size}\n jsr upload\n`;
const digits = (from, row, col) => `lda ${from}\n ldx #${row * 64 + col * 2}\n jsr number\n`;
// 10 frame, 12 / 14 pads, 16 picture is ready, 18 / 1a pads before, 20 22 / 24 26 players, 28 2a star, 30 32 34 score, score, best, 36 dice, 38 sound works, 300 sprites, 800 text
const PROGRAM = `
start: sei
 clc
 xce
 rep #$38
 a16
 x16
 ldx #$1fff
 txs
 lda #0
 tcd
 sep #$20
 a8
 phk
 plb
 lda #$80
 sta $2100
 stz $4200
 stz $420c
 ldx #$33
clear: stz $2100,x
 dex
 bne clear
 lda #$80
 sta $2100
 ldx #$1ffd
zero: stz $00,x
 dex
 bpl zero
 stz $4300           ; memory is clean, now the pictures
 lda #$80
 sta $2115
 ${copy("font", 0x0000, 96 * 16)} ${copy("back", 0x2000, 128)} ${copy("landscape", 0x1000, 2048)} ${copy("sprites", 0x4000, 1024)}
 stz $2121
 lda #$22
 sta $4301
 stz $4300
 ldx #colors
 stx $4302
 stz $4304
 ldx #512
 stx $4305
 lda #$01
 sta $420b
 lda #$09           ; mode 1, the text in front
 sta $2105
 lda #$10
 sta $2107
 lda #$08
 sta $2109
 lda #$02
 sta $210b
 lda #$ff           ; the first line of a picture is line 1 of the map: one up, so that tiles fit the pieces of the TV
 sta $210e
 lda #$03
 sta $210e
 lda #$ff
 sta $2112
 lda #$03
 sta $2112
 stz $210c
 lda #$02
 sta $2101
 lda #$15
 sta $212c
 stz $2130
 lda #$20           ; the sky: color math on the background only
 sta $2131
 stz $4310
 stz $4320
 stz $4330
 lda #$32
 sta $4311
 sta $4321
 sta $4331
 ldx #blue
 stx $4312
 ldx #green
 stx $4322
 ldx #red
 stx $4332
 stz $4314
 stz $4324
 stz $4334
 jsr boot
 rep #$20
 a16
 lda l:$700000      ; the saved best score
 cmp #$4353
 bne fresh
 lda l:$700002
 sta $34
fresh: lda #60
 sta $20
 lda #180
 sta $24
 lda #100
 sta $22
 sta $26
 lda #120
 sta $28
 lda #70
 sta $2a
 lda #$1357
 sta $36
 ldy #texts         ; the texts into the copy of the screen
text: lda $0000,y
 cmp #$ffff
 beq textdone
 tax
 lda $0002,y
 sta $40
 clc
 tya
 adc #4
 tay
 sta $44
 clc
 adc $40
 sta $42
 stx $46
 tax
 lda $0000,x
 and #$ff
 xba
 sta $48
 ldx $46
letter: lda $0000,y
 and #$ff
 ora $48
 sta $0800,x
 inx
 inx
 iny
 tya
 cmp $42
 bne letter
 iny
 bra text
textdone: sep #$20
 a8
 lda #152
 sta $4209
 stz $420a
 jsr picture
 lda $4210
 lda #$a1           ; NMI, IRQ at line 152, read the pads
 sta $4200
 cli
 lda #$0e
 sta $420c
main: wai
 lda $16
 bne main
 jsr move
 jsr picture
 inc $16
 bra main

move: rep #$20
 a16
 lda $12
 and #$1000
 beq nostart
 stz $30
 stz $32
nostart: ldx #0
 jsr player
 ldx #4
 jsr player
 sep #$20
 a8
 rts

 a16
player: lda $12       ; x = 0 or 4
 cpx #0
 beq first
 lda $14
first: sta $40
 lda #1
 sta $42
 lda $40
 bpl slow
 inc $42
slow: lda $40
 and #$0100
 beq p1
 lda $20,x
 clc
 adc $42
 cmp #240
 bcs p1
 sta $20,x
p1: lda $40
 and #$0200
 beq p2
 lda $20,x
 sec
 sbc $42
 bmi p2
 sta $20,x
p2: lda $40
 and #$0400
 beq p3
 lda $22,x
 clc
 adc $42
 cmp #137
 bcs p3
 sta $22,x
p3: lda $40
 and #$0800
 beq p4
 lda $22,x
 sec
 sbc $42
 cmp #44
 bcc p4
 sta $22,x
p4: lda $20,x         ; does it touch the star?
 sec
 sbc $28
 clc
 adc #11
 cmp #23
 bcs away
 lda $22,x
 sec
 sbc $2a
 clc
 adc #11
 cmp #23
 bcs away
 phx
 txa
 lsr
 tax
 sep #$08
 lda $30,x
 clc
 adc #1
 rep #$08
 sta $30,x
 cmp $34
 bcc notbest
 sta $34
 sta l:$700002
 lda #$4353
 sta l:$700000
notbest: plx
 lda $36             ; the next star
 eor $10
 asl
 bcc dice
 eor #$1021
dice: ora #1
 sta $36
 and #$7f
 clc
 adc #56
 sta $28
 lda $36
 xba
 and #$3f
 clc
 adc #56
 sta $2a
away: rts

picture: rep #$20      ; sprites and texts for the next picture, in normal memory
 a16
 lda $20
 sta $40
 lda $22
 sta $41
 lda $40
 sta $0300
 lda #$3000
 sta $0302
 sep #$20
 a8
 lda $24
 sta $0304
 lda $26
 sta $0305
 stz $0306
 lda #$32
 sta $0307
 lda $28
 sta $0308
 lda $2a
 sta $0309
 lda #$02
 sta $030a
 lda #$34
 sta $030b
 ldx #12
 lda #$f0
hide: sta $0301,x
 inx
 inx
 inx
 inx
 cpx #512
 bne hide
 lda #$2a
 sta $0500
 rep #$20
 a16
 ${digits("$30", 4, 6)} ${digits("$32", 4, 15)} ${digits("$34", 4, 25)}
 ldy #buttons
 lda $12
 sta $4a
button: lda $4a
 and $0000,y
 beq up
 lda #$2400
 bra shade
up: lda #$2800
shade: sta $48
 lda $0002,y
 tax
 lda $0004,y
 sta $40
again: lda $0800,x
 and #$ff
 ora $48
 sta $0800,x
 inx
 inx
 dec $40
 bne again
 tya
 clc
 adc #6
 tay
 cpy #buttons+72
 bne same
 lda $14
 sta $4a
same: cpy #buttons+144
 bne button
 lda $38
 beq silent
 lda #$242f
 sta $0ea0
 lda #$242b
 sta $0ea2
silent: sep #$20
 a8
 rts

 a16
number: sta $40       ; three digits
 lda $41
 jsr digit
 lda $40
 lsr
 lsr
 lsr
 lsr
 jsr digit
 lda $40
digit: and #$0f
 ora #$2010
 sta $0800,x
 inx
 inx
 rts

 a8
upload: stx $4302      ; x = from, y = how much, 2116 is set
 sty $4305
 stz $4304
 lda #$01
 sta $4300
 lda #$18
 sta $4301
 lda #$01
 sta $420b
 rts

boot: ldx #$bbaa       ; the sound computer: say hello, send it a program, ask it to count
wait1: cpx $2140
 bne wait1
 ldx #$0200
 stx $2142
 lda #1
 sta $2141
 lda #$cc
 sta $2140
wait2: cmp $2140
 bne wait2
 ldx #0
send: lda sound,x
 sta $2141
 txa
 sta $2140
wait3: cmp $2140
 bne wait3
 inx
 cpx #7
 bne send
 stz $2141
 ldy #$0200
 sty $2142
 lda #$09
 sta $2140
wait4: cmp $2140
 bne wait4
 lda #$41
 sta $2141
 ldx #0
wait5: lda $2141
 cmp #$42
 beq works
 inx
 bne wait5
 rts
works: inc $38
 rts

nmi: rep #$30
 a16
 pha
 phx
 phy
 sep #$20
 a8
 lda $4210
 lda $16
 beq late           ; the next picture is not ready: show the old one again
 ldx #0
 stx $2102
 stz $4300
 lda #$04
 sta $4301
 ldx #$0300
 stx $4302
 stz $4304
 ldx #544
 stx $4305
 lda #$01
 sta $420b
 ldx #$0800
 stx $2116
 ldx #$0800
 ldy #$0800
 jsr upload
 stz $16
late: lda #$0f
 sta $2100
 rep #$20
 a16
 inc $10
 sep #$20
 a8
 lda $11              ; the sky moves slowly
 lda $10
 lsr
 lsr
 sta $210d
 stz $210d
pads: lda $4212
 and #1
 bne pads
 ldx $4218
 stx $12
 ldx $421a
 stx $14
 rep #$30
 a16
 ply
 plx
 pla
 rti

irq: rep #$20
 a16
 pha
 sep #$20
 a8
 lda $4211
 stz $210d            ; from here on the ground stands still: it is full of details, moving it changes 1100 pieces of the TV for every picture
 stz $210d
 rep #$20
 a16
 pla
none: rti
`;

export function build() {
  const names = Object.keys(DATA), { bytes, labels } = assemble(PROGRAM + names.map(n => "\n data " + n).join(""), DATA, 0x8000);
  const rom = new Uint8Array(0x8000).fill(0xff); if(bytes.length > 0x7fb0) throw Error("too big"); rom.set(bytes); const put = (at, v) => { rom[at] = v & 255; rom[at + 1] = v >> 8; };
  rom.set([..."STAR CATCH".padEnd(21)].map(c => c.charCodeAt(0)), 0x7fc0); rom.set([0x20, 2, 5, 1, 1, 0, 0], 0x7fd5);          // LoROM, saved memory with battery, 32 KB, 2 KB, America
  for(let at = 0x7fe4; at < 0x8000; at += 2) put(at, labels.none); put(0x7fea, labels.nmi); put(0x7fee, labels.irq); put(0x7ffc, labels.start);
  put(0x7fdc, 0xffff); put(0x7fde, 0); const sum = rom.reduce((a, b) => a + b, 0) & 0xffff; put(0x7fdc, sum ^ 0xffff); put(0x7fde, sum); return rom;
}
if(process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) { fs.writeFileSync(process.argv[2], build()); console.log("STAR CATCH: 32 KB written to", process.argv[2]); }

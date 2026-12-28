// SEED DRIFT in color: the cartridge that comes with the console, only for the Game Boy Color. Program, pictures and idea were made for this project, nothing is from a real game.
// A dandelion seed drifts over the hills: hold A (or up) to rise, collect the drops of light, keep away from the thistles in the air. The best score is saved.
// It uses what games use: scrolling at two speeds (LCD interrupt in the middle of the picture), window, sprites, sprite DMA, HALT, bank chip with battery. And what only the Color has: palettes, a sky that changes its color on the way down, both banks of picture memory, mirrored tiles, copies by the picture chip, double speed. So it is also the test of the emulator and of the TV.      node seed_drift.mjs OUT.gbc
import fs from "node:fs"; import { pathToFileURL } from "node:url"; import { assemble, cartridge } from "./asm.mjs"; import { FONT } from "../../snes_console/cartridge/star_catch.mjs";
const tile = dot => { const t = []; for(let y = 0; y < 8; y++) { let lo = 0, hi = 0; for(let x = 0; x < 8; x++) { const c = dot(x, y); lo |= (c & 1) << 7 - x; hi |= (c >> 1) << 7 - x; } t.push(lo, hi); } return t; }, db = b => { const o = []; for(let i = 0; i < b.length; i += 16) o.push(" db " + Array.from(b.slice(i, i + 16)).join(",")); return o.join("\n"); };
const big = dot => [[0, 0], [0, 8], [8, 0], [8, 8]].flatMap(([x0, y0]) => tile((x, y) => dot(x0 + x, y0 + y)));          // 16 x 16 as two sprites of 8 x 16
// letters at 32 to 95, as in every text
const letters = Array.from({ length: 64 }, (_, i) => { const g = FONT[String.fromCharCode(32 + i)]; return tile((x, y) => g && y < 7 && x > 0 && x < 6 && parseInt(g.slice(y * 2, y * 2 + 2), 16) >> 5 - x & 1 ? 3 : 0); }).flat();
// background: 0 sky, 1 cloud, 2 far hill, 3 and 4 its slopes, 5 meadow edge, 6 meadow, 7 flower, 8 9 cloud ends, 10 bar
const scene = [() => 0, (x, y) => y > 1 && y < 7 ? 1 : 0, () => 1, (x, y) => x + y > 7 ? 1 : 0, (x, y) => y >= x ? 1 : 0, (x, y) => y < 1 ? 3 : y < 4 ? 2 : (x + y) % 4 ? 2 : 3, (x, y) => (x * 3 + y * 5) % 16 ? 2 : 3, (x, y) => { const d = Math.hypot(x - 3.5, y - 2.5); return d < 1.2 ? 3 : d < 2.8 ? 0 : x === 3 ? 3 : 2; }, (x, y) => y > 1 && y < 7 && x > 7 - y ? 1 : 0, (x, y) => y > 1 && y < 7 && x < y + 1 ? 1 : 0, (x, y) => y === 0 ? 3 : 0].map(tile).flat();
const seed = (x, y) => { const d = Math.hypot(x - 7.5, y - 6), a = Math.atan2(y - 6, x - 7.5); if(y > 6 && Math.abs(x - 7.5) < .6 && y < 13) return 3; if(y >= 12 && Math.abs(x - 7.5) < 1.6 && y < 16) return 3; if(y > 7) return 0; if(d < 7 && d > 5.4) return Math.floor(a * 6) & 1 ? 3 : 1; return d < 5.4 && (Math.round(a * 4) - a * 4) ** 2 < .03 ? 2 : 0; };
const thistle = (x, y) => { const d = Math.hypot(x - 7.5, y - 7.5), a = Math.atan2(y - 7.5, x - 7.5); return d < 3 ? 2 : d < 4.3 ? 3 : d < 4.8 + 3 * Math.max(0, Math.cos(a * 8)) ? 3 : 0; }, drop = tile((x, y) => { const d = Math.hypot(x - 3.5, y - 4); return d < 1.3 ? 1 : d < 2.9 ? 2 : d < 3.7 ? 3 : 0; });
// the landscape goes once around, 32 tiles
const map = []; for(let y = 0; y < 32; y++) for(let x = 0; x < 32; x++) {
  const top = t => Math.round(9 + 2 * Math.sin(t * Math.PI / 8) - Math.sin(t * Math.PI / 4)), h = top(x), l = top(x - 1), r = top(x + 1); let v = 0;
  if(y >= 13) v = y === 13 ? 5 : (x * 7 + y * 3) % 11 === 0 ? 7 : 6; else if(y >= h) v = y === h && l > h ? 3 : y === h && r > h ? 4 : 2; else if(y === 2 || y === 5) { const c = (x + y * 3) % 13; v = c === 0 ? 8 : c < 4 ? 1 : c === 4 ? 9 : 0; }
  map.push(v);
}
// colors: palette of every tile, more flowers in the second bank (8), half of the meadow mirrored (32)
const rgb = (r, g, b) => { const v = r >> 3 | g >> 3 << 5 | b >> 3 << 10; return [v & 255, v >> 8]; }, SKY = Array.from({ length: 13 }, (_, i) => rgb(40 + i * 14, 110 + i * 9, 226 + i)), attrs = map.map((v, i) => { const x = i % 32, y = i >> 5; return v === 7 ? ((x + y) % 3 ? 3 : 8 + 5) : v === 5 || v === 6 ? 2 | (x * 5 + y * 3) % 7 % 2 * 32 : v >= 2 && v <= 4 ? 1 : 0; });
const flower2 = tile((x, y) => { const d = Math.max(Math.abs(x - 3.5), Math.abs(y - 3)); return d < 1 ? 1 : d < 2 || (Math.abs(x - 3.5) < 1 || Math.abs(y - 3) < 1) && d < 3 ? 0 : x === 3 && y > 5 ? 3 : 2; });
const ground = [[...SKY[0], ...rgb(250, 252, 255), ...rgb(190, 214, 244), ...rgb(20, 30, 70)], [...SKY[0], ...rgb(98, 146, 160), ...rgb(74, 118, 140), ...rgb(40, 70, 96)], [...rgb(250, 230, 90), ...rgb(150, 210, 90), ...rgb(92, 182, 72), ...rgb(48, 132, 60)], [...rgb(250, 120, 170), ...rgb(255, 240, 120), ...rgb(92, 182, 72), ...rgb(200, 40, 100)], [...rgb(250, 236, 200), 0, 0, 0, 0, ...rgb(96, 52, 40)], [...rgb(255, 255, 255), ...rgb(255, 180, 40), ...rgb(92, 182, 72), ...rgb(40, 110, 60)]].flat();
const figures = [[0, 0, ...rgb(255, 255, 255), ...rgb(220, 236, 255), ...rgb(120, 70, 50)], [0, 0, ...rgb(255, 160, 220), ...rgb(220, 60, 150), ...rgb(84, 20, 90)], [0, 0, ...rgb(255, 255, 220), ...rgb(255, 214, 60), ...rgb(226, 110, 20)], [0, 0, 0, 0, 0, 0, ...rgb(30, 24, 70)]].flat();
const text = t => [...t].map(c => c.charCodeAt(0)).concat(255);
const PROGRAM = `
 ds 64
 jp vblank          ; 40
 ds 5
 jp split           ; 48
 ds 5
 ds 176
 nop                ; 100
 jp start
 ds 76
start: di
 ld sp,$dffe
speed: ldh a,($4d)          ; twice as fast
 bit 7,a
 jr nz,off
 ld a,1
 ldh ($4d),a
 stop
off: ldh a,($44)
 cp 145
 jr nz,off
 xor a
 ldh ($40),a
 ld hl,$c000
 ld bc,$1f00
clear: xor a
 ld (hl+),a
 dec bc
 ld a,b
 or c
 jr nz,clear
 ld de,scene
 ld hl,$9000
 ld bc,${scene.length}
 call copy
 ld de,letters
 ld hl,$9200
 ld bc,${letters.length}
 call copy
 ld de,sprites
 ld hl,$8000
 ld bc,${64 * 2 + 32}
 call copy
 ld de,map
 ld hl,$9800
 ld bc,1024
 call copy
 ld hl,$9c00
 ld b,64
bar: ld a,32
 bit 5,l
 jr nz,bar2
 ld a,10
bar2: ld (hl+),a
 dec b
 jr nz,bar
 ld a,1             ; second bank: palettes and mirrors of the tiles, copied by the picture chip, and the other flower
 ldh ($4f),a
 ld a,$70
 ldh ($51),a
 xor a
 ldh ($52),a
 ld a,$98
 ldh ($53),a
 xor a
 ldh ($54),a
 ld a,63
 ldh ($55),a
 ld hl,$9c00
 ld b,64
bara: ld a,4
 ld (hl+),a
 dec b
 jr nz,bara
 ld de,flower2
 ld hl,$9070
 ld bc,16
 call copy
 xor a
 ldh ($4f),a
 ld a,$80
 ldh ($68),a
 ldh ($6a),a
 ld hl,ground
 ld c,$69
 ld b,GROUND
 call colors
 ld hl,figures
 ld c,$6b
 ld b,FIGURES
 call colors
 ld hl,dma
 ld bc,$0a80
dmac: ld a,(hl+)
 ld (c),a
 inc c
 dec b
 jr nz,dmac
 ld a,$0a           ; the saved best score: only when its mark is there
 ld ($0000),a
 ld a,($a000)
 cp $5d
 jr nz,nosave
 ld a,($a001)
 ldh ($a4),a
 ld a,($a002)
 ldh ($a5),a
nosave: xor a
 ld ($0000),a
 ld a,$e4
 ldh ($47),a
 ldh ($48),a
 ld a,$d0
 ldh ($49),a
 ld a,128
 ldh ($4a),a
 ld a,7
 ldh ($4b),a
 ld a,7
 ldh ($45),a
 ld a,$40
 ldh ($41),a
 xor a
 ldh ($0f),a
 ld a,3
 ldh ($ff),a
 call title
 ld a,$e7
 ldh ($40),a
 ei
main: halt
 nop
 ldh a,($91)
 and a
 jr z,main
 xor a
 ldh ($91),a
 call pads
 ldh a,($96)
 cp 1
 jr z,playing
 ldh a,($93)        ; title or end: start or A begins
 and $90
 jr z,shown
 call newgame
 jr shown
playing: call play
shown: call show
 jr main

vblank: push af
 push bc
 push hl
 call $ff80
 ldh a,($94)
 ldh ($43),a
 ld a,7
 ldh ($45),a
 ld hl,sky
 call skycolor
 ld a,1
 ldh ($91),a
 ldh a,($90)
 inc a
 ldh ($90),a
 ld hl,$9c21        ; the bar at the bottom, only now the picture memory is free
 ld a,83
 ld (hl+),a
 ld a,58
 ld (hl+),a
 ldh a,($a1)
 call digits
 ldh a,($a0)
 call digits
 inc l
 inc l
 ldh a,($a3)
 add a,48
 ld (hl+),a
 inc l
 inc l
 ld a,66
 ld (hl+),a
 ld a,58
 ld (hl+),a
 ldh a,($a5)
 call digits
 ldh a,($a4)
 call digits
 pop hl
 pop bc
 pop af
 reti
split: push af           ; every 8 lines another blue, after the last one the near ground with its own speed
 push hl
 push bc
 ldh a,($45)
 ld b,a
 cp 103
 jr z,near
 add a,8
 ldh ($45),a
near: ld a,b
 inc a
 rrca
 rrca
 ld hl,sky
 add a,l
 ld l,a
 jr nc,splitw
 inc h
splitw: ldh a,($41)
 and 3
 jr nz,splitw
 ld a,b
 cp 103
 jr nz,blue
 ldh a,($95)
 ldh ($43),a
 jr splitend
blue: call skycolor
splitend: pop bc
 pop hl
 pop af
 reti
skycolor: ld a,$80
 ldh ($68),a
 ld a,(hl+)
 ldh ($69),a
 ld a,(hl)
 ldh ($69),a
 ld a,$88
 ldh ($68),a
 ld a,(hl-)
 ld b,a
 ld a,(hl)
 ldh ($69),a
 ld a,b
 ldh ($69),a
 ret
colors: ld a,(hl+)
 ld (c),a
 dec b
 jr nz,colors
 ret
digits: ld b,a
 swap a
 and 15
 add a,48
 ld (hl+),a
 ld a,b
 and 15
 add a,48
 ld (hl+),a
 ret
dma: ld a,$c0
 ldh ($46),a
 ld a,40
dmaw: dec a
 jr nz,dmaw
 ret
 nop
copy: ld a,(de)
 ld (hl+),a
 inc de
 dec bc
 ld a,b
 or c
 jr nz,copy
 ret
pads: ld a,$20
 ldh ($00),a
 ldh a,($00)
 ldh a,($00)
 cpl
 and 15
 ld b,a
 ld a,$10
 ldh ($00),a
 ldh a,($00)
 ldh a,($00)
 ldh a,($00)
 cpl
 and 15
 swap a
 or b
 ld b,a
 ldh a,($92)
 xor b
 and b
 ldh ($93),a
 ld a,b
 ldh ($92),a
 ld a,$30
 ldh ($00),a
 ret
random: ldh a,($9f)
 ld c,a
 add a,a
 add a,a
 add a,c
 add a,17
 ldh ($9f),a
 ld c,a
 ldh a,($04)
 xor c
 ret

title: ld hl,words      ; words as sprites: they stand still while the ground moves
 jr saytext
finish: ld a,2
 ldh ($96),a
 ld hl,endwords
saytext: ld de,$c160
sayc: ld a,(hl+)
 ld (de),a
 inc e
 cp 255
 jr nz,sayc
 ret
newgame: ld a,1
 ldh ($96),a
 xor a
 ldh ($a0),a
 ldh ($a1),a
 ldh ($a2),a
 ldh ($98),a
 ldh ($99),a
 ldh ($9a),a
 ld a,3
 ldh ($a3),a
 ld a,56
 ldh ($97),a
 ld a,40
 ldh ($9b),a
 ld hl,$c110        ; five drops and three thistles: x, y
 ld b,8
 ld d,168
place: ld a,d
 ld (hl+),a
 add a,31
 ld d,a
 push bc
 call random
 pop bc
 and 63
 add a,20
 ld (hl+),a
 dec b
 jr nz,place
 ret

play: ldh a,($90)       ; near ground every picture, far hills every second one
 and 1
 ldh a,($94)
 jr nz,nofar
 inc a
 ldh ($94),a
nofar: ldh a,($95)
 inc a
 ldh ($95),a
 ldh a,($92)        ; speed of the seed in 1/256: up with A or the pad, down by itself
 and $14
 ld de,12
 jr z,falls
 ld de,$ffe4
falls: ldh a,($99)
 ld l,a
 ldh a,($9a)
 ld h,a
 add hl,de
 ld a,h
 cp 2
 jr c,speedok
 cp $fe
 jr nc,speedok
 bit 7,h
 ld hl,$01ff
 jr z,speedok
 ld hl,$fe00
speedok: ld a,l
 ldh ($99),a
 ld a,h
 ldh ($9a),a
 ldh a,($98)
 add a,l
 ldh ($98),a
 ldh a,($97)
 adc a,h
 cp 8
 jr nc,nottop
 ld a,8
 call halt1
nottop: cp 94
 jr c,notlow
 ld a,94
 call halt1
notlow: ldh ($97),a
 ldh a,($92)
 bit 0,a
 jr z,noright
 ldh a,($9b)
 cp 136
 jr nc,noright
 inc a
 ldh ($9b),a
noright: ldh a,($92)
 bit 1,a
 jr z,noleft
 ldh a,($9b)
 cp 4
 jr c,noleft
 dec a
 ldh ($9b),a
noleft: ldh a,($a2)
 and a
 jr z,safe0
 dec a
 ldh ($a2),a
safe0: ld hl,$c110
 ld b,8
things: ld a,(hl)
 dec a
 ld (hl),a
 cp 240             ; gone at the left: comes again from the right
 jr nz,here
 ld (hl),176
 inc l
 push bc
 call random
 pop bc
 and 63
 add a,20
 ld (hl+),a
 jr thing2
here: ld c,a             ; does the seed touch it?
 ldh a,($9b)
 sub c
 add a,11
 cp 22
 jr nc,miss
 inc l
 ld c,(hl)
 dec l
 ldh a,($97)
 sub c
 add a,11
 cp 22
 jr nc,miss
 ld a,b
 cp 4
 jr nc,catch
 ldh a,($a2)        ; a thistle: a short time without harm
 and a
 jr nz,miss
 ld a,90
 ldh ($a2),a
 ldh a,($a3)
 dec a
 ldh ($a3),a
 jr nz,miss
 push hl
 push bc
 call best
 call finish
 pop bc
 pop hl
 jr miss
catch: ld (hl),241
 ldh a,($a0)
 add a,5
 daa
 ldh ($a0),a
 ldh a,($a1)
 adc a,0
 daa
 ldh ($a1),a
miss: inc l
 inc l
thing2: dec b
 jr nz,things
 ret
halt1: push af
 xor a
 ldh ($99),a
 ldh ($9a),a
 pop af
 ret
best: ldh a,($a5)
 ld b,a
 ldh a,($a1)
 cp b
 ret c
 jr nz,better
 ldh a,($a4)
 ld b,a
 ldh a,($a0)
 cp b
 ret c
better: ld a,$0a
 ld ($0000),a
 ld a,$5d
 ld ($a000),a
 ldh a,($a0)
 ldh ($a4),a
 ld ($a001),a
 ldh a,($a1)
 ldh ($a5),a
 ld ($a002),a
 xor a
 ld ($0000),a
 ret

show: ld hl,$c000       ; the list of the sprites
 ldh a,($96)
 cp 1
 jr nz,texts
 ldh a,($a2)
 and 4
 jr nz,blink
 ldh a,($97)
 add a,16
 ld d,a
 ldh a,($9b)
 ld e,a
 ld c,0
 call pair
blink: ld de,$c110
 ld b,8
one: ld a,(de)
 inc e
 push de
 ld c,a
 ld a,(de)
 add a,16
 ld d,a
 ld e,c
 ld a,b
 cp 4
 jr nc,isdrop
 ld c,4
 call pair
 jr nextone
isdrop: ld a,d
 add a,4
 ld (hl+),a
 ld a,e
 add a,12
 ld (hl+),a
 ld a,8
 ld (hl+),a
 ld a,2
 ld (hl+),a
nextone: pop de
 inc e
 dec b
 jr nz,one
 jr rest
texts: ld bc,$c160       ; y, x, letters ..., 0 = next line, 255 = end
 xor a
 ldh ($9d),a
 ld a,2
 ldh ($9e),a
line: ld a,(bc)
 inc c
 cp 255
 jr z,rest
 ld d,a
 ld a,(bc)
 inc c
 ld e,a
letter: ld a,(bc)
 inc c
 and a
 jr z,line
 cp 255
 jr z,rest
 cp 32
 jr z,blank
 ld (hl),d
 inc l
 ld (hl),e
 inc l
 push de
 call lettertile
 pop de
 ld (hl+),a
 ld a,3
 ld (hl+),a
blank: ld a,e
 add a,8
 ld e,a
 jr letter
rest: ld a,l             ; the others are not on the screen
 cp 160
 ret nc
 xor a
 ld (hl+),a
 inc l
 inc l
 inc l
 jr rest
lettertile: sub 32       ; letters for sprites: from tile 32 on, two for each
 add a,a
 add a,32
 ret
pair: ld a,d
 ld (hl+),a
 ld a,e
 add a,8
 ld (hl+),a
 ld a,c
 ld (hl+),a
 rrca
 rrca
 and 3
 ld (hl+),a
 ld a,d
 ld (hl+),a
 ld a,e
 add a,16
 ld (hl+),a
 ld a,c
 inc a
 inc a
 ld (hl+),a
 rrca
 rrca
 and 3
 ld (hl+),a
 ret
words:
${db([40, 48, ...text("SEED DRIFT").slice(0, -1), 0, 88, 48, ...text("PRESS").slice(0, -1), 32, ...text("START")])}
endwords:
${db([40, 52, ...text("GAME OVER").slice(0, -1), 0, 88, 48, ...text("PRESS").slice(0, -1), 32, ...text("START")])}
sky:
${db(SKY.flat())}
ground:
${db(ground)}
figures:
${db(figures)}
flower2:
${db(flower2)}
scene:
${db(scene)}
letters:
${db(letters)}
sprites:
${db([...big(seed), ...big(thistle), ...drop, ...new Array(16).fill(0)])}
map:
${db(map)}
wide:
${db(Array.from({ length: 64 }, (_, i) => [...letters.slice(i * 16, i * 16 + 16), ...new Array(16).fill(0)]).flat())}
`;
export function build() {
  const src = PROGRAM.replace(" ld de,map\n", ` ld de,wide\n ld hl,$8200\n ld bc,1920\n call copy\n ld de,map\n`).replace("GROUND", ground.length).replace("FIGURES", figures.length), code = assemble(src, 0).bytes; if(code.length > 0x7000) throw Error("too long"); const all = new Uint8Array(0x8000); all.set(code); all.set(attrs, 0x7000);          // the picture chip copies only from round addresses
  return cartridge(all, "SEED DRIFT", 3, 2, 0xc0);
}
if(process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) { fs.writeFileSync(process.argv[2] ?? "seed_drift.gbc", build()); }

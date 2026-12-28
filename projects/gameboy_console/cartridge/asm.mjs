// A small assembler for the processor of the Game Boy.      assemble(text, start) -> { bytes, labels }
// One instruction per line, "name:" is a label, ";" a comment. Numbers: 12, $1f, name, name+3, <name, >name. Also: db 1,2,3   dw name   ds 10
const R8 = ["b", "c", "d", "e", "h", "l", "(hl)", "a"], R16 = ["bc", "de", "hl", "sp"], CC = ["nz", "z", "nc", "c"], OPS = new Map(), op = (t, ...b) => OPS.set(t, b);          // N = one byte, W = two, J = distance
op("nop", 0); op("rlca", 7); op("rrca", 15); op("rla", 23); op("rra", 31); op("daa", 39); op("cpl", 47); op("scf", 55); op("ccf", 63); op("halt", 0x76); op("stop", 16, 0); op("ld (W),sp", 8, "W"); op("jr J", 24, "J"); op("jp W", 0xc3, "W"); op("jp hl", 0xe9); op("call W", 0xcd, "W"); op("ret", 0xc9); op("reti", 0xd9); op("di", 0xf3); op("ei", 0xfb);
R16.forEach((r, i) => { op(`ld ${r},W`, 1 + i * 16, "W"); op(`inc ${r}`, 3 + i * 16); op(`add hl,${r}`, 9 + i * 16); op(`dec ${r}`, 11 + i * 16); const s = ["bc", "de", "hl", "af"][i]; op(`pop ${s}`, 0xc1 + i * 16); op(`push ${s}`, 0xc5 + i * 16); const m = ["(bc)", "(de)", "(hl+)", "(hl-)"][i]; op(`ld ${m},a`, 2 + i * 16); op(`ld a,${m}`, 10 + i * 16); });
CC.forEach((c, i) => { op(`jr ${c},J`, 0x20 + i * 8, "J"); op(`jp ${c},W`, 0xc2 + i * 8, "W"); op(`call ${c},W`, 0xc4 + i * 8, "W"); op(`ret ${c}`, 0xc0 + i * 8); });
R8.forEach((r, i) => { op(`inc ${r}`, 4 + i * 8); op(`dec ${r}`, 5 + i * 8); op(`ld ${r},N`, 6 + i * 8, "N"); R8.forEach((s, j) => { if(i !== 6 || j !== 6) op(`ld ${r},${s}`, 0x40 + i * 8 + j); }); ["add a,", "adc a,", "sub ", "sbc a,", "and ", "xor ", "or ", "cp "].forEach((n, k) => { op(n + r, 0x80 + k * 8 + i); if(!i) op(n + "N", 0xc6 + k * 8, "N"); }); ["rlc", "rrc", "rl", "rr", "sla", "sra", "swap", "srl"].forEach((n, k) => op(`${n} ${r}`, 0xcb, k * 8 + i)); for(let b = 0; b < 8; b++) ["bit", "res", "set"].forEach((n, k) => op(`${n} ${b},${r}`, 0xcb, 0x40 + k * 64 + b * 8 + i)); });
op("ldh (N),a", 0xe0, "N"); op("ldh a,(N)", 0xf0, "N"); op("ld (c),a", 0xe2); op("ld a,(c)", 0xf2); op("ld (W),a", 0xea, "W"); op("ld a,(W)", 0xfa, "W"); op("ld sp,hl", 0xf9);
export function assemble(text, start) {
  const labels = {}, parts = []; let at = start;
  for(let line of text.split("\n")) {
    line = line.replace(/;.*/, "").trim(); let m; while((m = line.match(/^(\w+):\s*/))) { if(m[1] in labels) throw Error("twice: " + m[1]); labels[m[1]] = at; line = line.slice(m[0].length); } if(!line) continue;
    if((m = line.match(/^(db|dw|ds)\s+(.*)/))) { const list = m[2].split(",").map(v => v.trim()), n = m[1] === "ds" ? +list[0] : list.length * (m[1] === "dw" ? 2 : 1); parts.push({ at, line, data: m[1], list, n }); at += n; continue; }
    const t = line.replace(/\s+/g, " ").replace(/ ?, ?/g, ","); let code = OPS.get(t), value; if(!code) for(const [name, c] of OPS) { const k = name.search(/[NWJ]/); if(k < 0) continue; const a = name.slice(0, k), b = name.slice(k + 1); if(t.startsWith(a) && t.endsWith(b) && t.length > a.length + b.length) { const v = t.slice(a.length, t.length - b.length); if(/^[<>]?[$\w]+([+-]\w+)?$/.test(v) && !R8.includes(v) && !R16.includes(v)) { code = c; value = v; break; } } }
    if(!code) throw Error("not known: " + line); const n = code.reduce((s, c) => s + (c === "W" ? 2 : 1), 0); parts.push({ at, line, code, value, n }); at += n;
  }
  const num = v => { const m = v.match(/^([<>]?)([$\w]+?)(?:([+-])(\w+))?$/), one = s => s[0] === "$" ? parseInt(s.slice(1), 16) : /^\d/.test(s) ? +s : s in labels ? labels[s] : (() => { throw Error("not known: " + s); })(); if(!m) throw Error("number? " + v); let x = one(m[2]); if(m[3]) x += (m[3] === "+" ? 1 : -1) * one(m[4]); return m[1] === "<" ? x & 255 : m[1] === ">" ? x >> 8 & 255 : x; }, out = [];
  for(const p of parts) {
    if(p.data === "ds") for(let i = 0; i < p.n; i++) out.push(0); else if(p.data) for(const v of p.list) { const x = num(v); out.push(x & 255); if(p.data === "dw") out.push(x >> 8 & 255); }
    else for(const c of p.code) if(typeof c === "number") out.push(c); else { const x = num(p.value); if(c === "W") out.push(x & 255, x >> 8 & 255); else if(c === "J") { const d = x - p.at - 2; if(d < -128 || d > 127) throw Error("too far: " + p.line); out.push(d & 255); } else { if(x > 255 && x >> 8 !== 255) throw Error("too big: " + p.line); out.push(x & 255); } }
  }
  return { bytes: Uint8Array.from(out), labels };
}
/** code from 0 on (with its interrupts), kind = byte of the cartridge type. No logo: this console does not ask for it, and it is not ours */
export function cartridge(code, title, kind = 0, ram = 0) { let size = 0x8000; while(size < code.length) size *= 2; const rom = new Uint8Array(size); rom.set(code); for(let i = 0x104; i < 0x150; i++) rom[i] = 0; [...title.slice(0, 15)].forEach((c, i) => { rom[0x134 + i] = c.charCodeAt(0); }); rom[0x147] = kind; rom[0x148] = Math.log2(size >> 15); rom[0x149] = ram; let s = 0; for(let i = 0x134; i < 0x14d; i++) s = s - rom[i] - 1 & 255; rom[0x14d] = s; return rom; }

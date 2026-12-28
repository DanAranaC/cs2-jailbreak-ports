// Keeps the game smooth on every PC, as in the SNES console: a server that starts on the PC of a player runs all missed ticks before the next picture. Work that is allowed "per tick" makes the next picture later, that makes more ticks, and so on down to 5 fps.
// So everything here is counted in real time. pause = the time of one picture of CS2, guessed from the gaps between two starts of this script (a script can not ask for the fps).
const SHARE = .4, MOST = 720, LEAST = 40;          // the emulator gets 40% of the real time. Pieces of the screen per tick: never more, never less
/** missed ticks follow each other quickly, then comes one longer gap in which CS2 paints. Few and long gaps = few pictures. Even gaps of about 16 ms = at least 60 fps */
function guessPause(gaps) {
  const sorted = [...gaps].sort((a, b) => a - b), usual = sorted[sorted.length >> 2] ?? 16; let sum = 0, squares = 0, pictures = 0; for(const g of gaps) { sum += g; squares += g * g; if(g > usual + 8) pictures++; }
  return usual > 13 && usual < 19 || !pictures ? squares / Math.max(1, sum) : sum / pictures;
}
const pace = { last: 0, credit: 0, gaps: [], sum: 0, pause: 16, rest: 16, budget: 240, full: false, busy: false, fps: () => Math.round(1000 / Math.max(pace.pause, 1)) };
/** at the start of every tick */
function runPace() {
  const t = Date.now(), gap = pace.last ? Math.min(1000, Math.max(0, t - pace.last)) : 0; pace.last = t; pace.credit = Math.min(20, pace.credit + gap * SHARE); pace.sum += gap; pace.gaps.push(gap); if(pace.sum < 500) return;
  pace.pause = guessPause(pace.gaps); pace.sum = pace.gaps.length = 0;
  if(!pace.busy) pace.rest = Math.min(60, pace.rest * .5 + pace.pause * .5);          // how fast this PC is while the screen stands still
  const slow = pace.pause > Math.max(24, pace.rest * 1.5); if(slow) pace.budget = Math.max(LEAST, Math.round(pace.budget * .6)); else if(pace.full) pace.budget = Math.min(MOST, Math.round(pace.budget * 1.15 + 5));
  pace.full = pace.busy = false;
}

// ------------------------------------------------------------ the speed test: !test in the chat, 40 seconds. What costs how much on this PC? The answer is in the console of CS2
const STEP = 5000, SETTLE = 1000, TEST = [["nothing", 0], ["the emulator, every third picture painted", 0], ["100 patterns per tick", 100], ["300 patterns per tick", 300], ["600 patterns per tick", 600], ["100 colors per tick", 100], ["sharp screen, 24 lines per tick", 24], ["sharp screen, 72 lines per tick", 72]];
const test = { on: false, step: 0, from: 0, gaps: [], ms: 0, n: 0, last: 0, at: 0, slot: -1, gb: undefined, lines: [], text: "" };
function startTest(slot) {
  if(test.on || !screen.valid) return; const rom = roms.find(r => !r.head.missing); Object.assign(test, { on: true, step: 0, slot, from: Date.now(), last: Date.now(), gaps: [], ms: 0, n: 0, lines: [], gb: rom && safely("test", () => new GameBoy(rom.bytes)) }); Console.Log(`gameboy: speed test, 40 seconds. Do not move, look at the screen. WebAssembly: ${typeof WebAssembly}`);          // "undefined" = CS2 runs scripts without a compiler
}
function runTest() {
  const t = Date.now(), age = t - test.from, [what, many] = TEST[test.step], gap = t - test.last; test.last = t; test.text = `SPEED TEST ${test.step + 1} OF ${TEST.length}`; if(age > SETTLE) test.gaps.push(gap);
  if(test.step === 1 && test.gb) { test.gb.runFrame(test.n % 3 === 0); if(test.gb.ready) { test.gb.ready = false; screen.picture.encode(test.gb.pic); } }
  else if(test.step < 5) for(let k = 0; k < many; k++) { const c = test.at = (test.at + 1) % CELLS; screen.cells[c].FireInput({ input: "Skin", value: (c * 7 + test.n * 5) % MAP.patterns.patterns }); }
  else if(test.step === 5) for(let k = 0; k < many; k++) { const c = test.at = (test.at + 1) % CELLS; screen.cells[c].SetColor({ r: (c * 5 + test.n) % 256, g: 200, b: test.n % 256 }); }
  else if(test.slot >= 0) { showSharp(test.slot); const h = hud(), text = "\u2588\u2580\u2584\u00a0".repeat(40); if(h) for(let k = 0; k < many; k++) { const c = test.at = (test.at + 1) % 216, id = `l${c / 72 | 0}_${c % 72}`; h.SetDialogVariableStringForPlayer(test.slot, id, id, text.slice(test.n % 4) + text.slice(0, test.n % 4)); } }
  test.ms += Date.now() - t; test.n++; if(age < STEP) return;
  const pause = guessPause(test.gaps); test.lines.push(`${what}: ${pause.toFixed(0)} ms per picture of CS2 (about ${Math.round(1000 / Math.max(1, pause))} fps), script ${(test.ms / Math.max(1, test.n)).toFixed(1)} ms per tick`); Console.Log("gameboy: " + test.lines[test.lines.length - 1]);
  Object.assign(test, { step: test.step + 1, from: Date.now(), last: Date.now(), gaps: [], ms: 0, n: 0 }); if(test.step < TEST.length) return;
  Object.assign(test, { on: false, gb: undefined, text: "" }); showSharp(-1); Console.Log("gameboy: speed test done"); findPieces(); screen.picture.encode(box.gb ? box.gb.pic : idle); pace.last = 0;
}

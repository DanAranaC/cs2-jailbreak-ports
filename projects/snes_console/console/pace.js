// Keeps the game smooth on every PC. A server that starts on the PC of a player runs all missed ticks before the next picture: work that is allowed "per tick" makes the next picture later, that makes more ticks, and so on down to 5 fps.
// So everything here is counted in real time. pause = the time of one picture of the game, guessed from the gaps between two starts of this script (a script can not ask for the fps).
const SHARE = .4, MOST = 900, LEAST = 60;          // the emulator gets 40% of the real time. Cells of the TV per tick: never more, never less
/** missed ticks follow each other quickly, then comes one longer gap in which the game paints. Few and long gaps = few pictures. Even gaps of about 16 ms = at least 60 fps */
function guessPause(gaps) {
  const sorted = [...gaps].sort((a, b) => a - b), usual = sorted[sorted.length >> 2] ?? 16; let sum = 0, squares = 0, pictures = 0; for(const g of gaps) { sum += g; squares += g * g; if(g > usual + 8) pictures++; }
  return usual > 13 && usual < 19 || !pictures ? squares / Math.max(1, sum) : sum / pictures;
}
const pace = { last: 0, credit: 0, gaps: [], sum: 0, pause: 16, rest: 16, budget: 300, full: false, busy: false, fps: () => Math.round(1000 / Math.max(pace.pause, 1)) };
/** at the start of every tick */
function runPace() {
  const t = Date.now(), gap = pace.last ? Math.min(1000, Math.max(0, t - pace.last)) : 0; pace.last = t; pace.credit = Math.min(20, pace.credit + gap * SHARE); pace.sum += gap; pace.gaps.push(gap); if(pace.sum < 500) return;
  pace.pause = guessPause(pace.gaps); pace.sum = pace.gaps.length = 0;
  if(!pace.busy) pace.rest = Math.min(60, pace.rest * .5 + pace.pause * .5);          // how fast this PC is while the TV stands still
  const slow = pace.pause > Math.max(28, pace.rest * 1.5); if(slow) pace.budget = Math.max(LEAST, Math.round(pace.budget * .6)); else if(pace.full) pace.budget = Math.min(MOST, Math.round(pace.budget * 1.15 + 5));
  pace.full = pace.busy = false;
}

// ------------------------------------------------------------ the speed test: !test in the chat, half a minute. What costs how much on this PC? The answer is in the console of CS2 and on the shop screen
const TEST = [["nothing", 0], ["only the emulator, every third picture painted", 0], ["100 colors per tick", 100], ["100 patterns per tick", 100], ["100 pieces on or off per tick", 100], ["500 colors per tick", 500]], STEP = 5000, SETTLE = 1000;
const test = { on: false, step: 0, from: 0, gaps: [], ms: 0, n: 0, last: 0, at: 0, snes: undefined, lines: [], text: "" };
function startTest() {
  if(test.on || !tv.valid) return; const rom = roms.find(r => !r.head.chip); Object.assign(test, { on: true, step: 0, from: Date.now(), last: Date.now(), gaps: [], ms: 0, n: 0, lines: [], snes: rom && safely("test", () => new Snes(rom.bytes)) }); Console.Log(`snes: speed test, half a minute. Do not move, watch the TV. WebAssembly: ${typeof WebAssembly}`);          // "undefined" = V8 runs without its compiler
}
function runTest() {
  const t = Date.now(), age = t - test.from, [what, many] = TEST[test.step], gap = t - test.last; test.last = t; test.text = `SPEED TEST ${test.step + 1} OF ${TEST.length}`; if(age > SETTLE) test.gaps.push(gap);
  if(test.step === 1 && test.snes) { const draw = test.n % 3 === 0; test.snes.runFrame(draw); if(draw) tv.picture.encode(test.snes.ppu); test.ms += Date.now() - t; test.n++; }
  for(let k = 0; k < many; k++) {
    const c = test.at = (test.at + 1) % CELLS, odd = test.n + k & 1;
    if(test.step === 3) tv.backs[c].FireInput({ input: "Skin", value: (c * 7 + test.n) % 256 }); else if(test.step === 4) tv.fronts[c]?.FireInput({ input: odd ? "Enable" : "Disable" }); else tv.backs[c].SetColor({ r: (c * 5 + test.n) % 256, g: test.n % 256, b: odd * 200 });
  }
  if(test.step !== 1) { test.ms += Date.now() - t; test.n++; } if(age < STEP) return;
  const pause = guessPause(test.gaps); test.lines.push(`${what}: ${pause.toFixed(0)} ms per picture of the game (about ${Math.round(1000 / Math.max(1, pause))} fps), script ${(test.ms / Math.max(1, test.n)).toFixed(1)} ms per tick`); Console.Log("snes: " + test.lines[test.lines.length - 1]);
  Object.assign(test, { step: test.step + 1, from: Date.now(), last: Date.now(), gaps: [], ms: 0, n: 0 }); if(test.step < TEST.length) return;
  Object.assign(test, { on: false, snes: undefined, text: "" }); Console.Log("snes: speed test done"); tv.picture.forget(); findPieces(); if(!box.snes) idleScreen(); pace.last = 0;
}

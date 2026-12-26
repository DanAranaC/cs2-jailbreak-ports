"""Own music and sounds for Timer deathrace, calculated, nothing copied. One file = one turn of a color, 8 turns = the whole song, so the switch is always the first beat of a bar.
    python music.py FOLDER          writes m{level}_{turn}.wav and the effects"""
import os, sys, wave
import numpy as np
R = 32000; BEAT = [3, 2.4, 1.9, 1.5, 1.3]        # the same numbers as BEAT in deathrace.js
CHORDS = [(45, 60, 64, 67, 72), (41, 57, 60, 64, 69), (48, 60, 64, 67, 76), (43, 59, 62, 67, 74), (50, 57, 62, 65, 69), (45, 60, 64, 69, 72), (41, 57, 60, 65, 72), (43, 59, 62, 65, 71)]       # bass and four notes (MIDI numbers)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def note(f, long, soft=6., bright=.25):
    """like a small wooden piano"""
    t = np.arange(int(R * long)) / R; env = np.exp(-soft * t) * np.minimum(1, t / .004) * np.minimum(1, (long - t) / .02); return env * (np.sin(2 * np.pi * f * t) + bright * np.exp(-9 * t) * np.sin(4 * np.pi * f * t) + .4 * bright * np.exp(-22 * t) * np.sin(8 * np.pi * f * t))
def shaker(rng, long=.05): n = int(R * long); x = rng.normal(size=n); x = x - np.convolve(x, np.ones(6) / 6, "same"); return x * np.exp(-np.arange(n) / R * 70)
def kick(): t = np.arange(int(R * .22)) / R; return np.sin(2 * np.pi * (48 * t + 3.2 * (1 - np.exp(-30 * t)))) * np.exp(-14 * t) * np.minimum(1, t / .003)
def song(T, turn, rng):
    out = np.zeros(int(R * (T + .5))); steps = 12 if T > 2.6 else 8; step = T / steps; bass, *tones = CHORDS[turn]
    def add(x, at, v): a = int(R * at); n = min(len(x), len(out) - a); out[a:a + n] += v * x[:n]
    order = [0, 2, 1, 3, 2, 1, 3, 2, 0, 2, 1, 3] if turn % 2 else [0, 1, 2, 3, 1, 2, 3, 1, 0, 1, 2, 3]
    for i in range(steps):
        if i % 4 != 3 or turn % 4 == 3: add(note(hz(tones[order[i]] + (12 if i == steps - 2 and turn % 2 else 0)), .7), i * step, .2 if i % 4 else .27)
        add(shaker(rng), i * step, .012 if i % 2 else .022)
    for i in range(0, steps, 4): add(kick(), i * step, .34); add(note(hz(bass), step * 3, 3., .5), i * step, .3)
    for n in tones[:3]: add(note(hz(n), T, 1.1, .1), 0, .07)          # the chord lies under it
    for k in range(3): add(note(hz(tones[k + 1] + 12), .3, 11), T - (3 - k) * step * .5, .1 + .04 * k)       # three quick notes up: it switches now
    return out
def save(folder, name, x, peak=.7):
    x = np.concatenate([x, np.zeros(200)]); x = np.clip(x / max(1e-6, abs(x).max()) * peak, -1, 1)
    with wave.open(os.path.join(folder, name + ".wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((x * 32767).astype("<i2").tobytes())
def make(folder):
    os.makedirs(folder, exist_ok=True); rng = np.random.default_rng(5); mix = lambda parts: (lambda n: sum(np.pad(np.concatenate([np.zeros(int(R * a)), v * x]), (0, n - int(R * a) - len(x))) for a, x, v in parts))(max(int(R * a) + len(x) for a, x, v in parts))
    for l, T in enumerate(BEAT):
        for i in range(8): save(folder, f"m{l}_{i}", song(T, i, rng), .55)
    t = np.arange(int(R * .5)) / R; noise = rng.normal(size=len(t)); air = np.convolve(noise, np.ones(24) / 24, "same")
    save(folder, "wood", note(620, .12, 45, .5), .5); save(folder, "wood2", note(820, .12, 45, .5), .5)
    save(folder, "check", mix([(0, note(hz(72), .5), 1), (.09, note(hz(76), .5), 1), (.18, note(hz(79), .7, 4), 1)]))
    save(folder, "box", mix([(.05 * i, note(hz(n), .5, 8), 1) for i, n in enumerate((76, 81, 84, 88, 93))]))
    save(folder, "launch", air * np.exp(-((t - .12) / .11) ** 2) * 3 + .35 * np.sin(2 * np.pi * (180 * t + 420 * t ** 2)) * np.exp(-7 * t)); save(folder, "hit", mix([(0, kick(), 1), (0, air[:4000] * np.exp(-t[:4000] * 40) * 2, 1)]))
    save(folder, "fall", np.sin(2 * np.pi * (520 * t - 380 * t ** 2)) * np.exp(-5 * t) * np.minimum(1, t / .01)); save(folder, "zap", np.sign(np.sin(2 * np.pi * (240 * t - 150 * t ** 2))) * np.exp(-11 * t) * .5 + noise * np.exp(-25 * t) * .2, .4)
if __name__ == "__main__": make(sys.argv[1])

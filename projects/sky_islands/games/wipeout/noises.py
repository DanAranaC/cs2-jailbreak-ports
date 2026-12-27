"""Own music and sounds for Wipeout, calculated, nothing copied.    python noises.py FOLDER"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "deathrace")); from music import R, hz, note, shaker, kick, save
def horn(f, long): t = np.arange(int(R * long)) / R; return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 7)) * np.minimum(1, t / .015) * np.minimum(1, (long - t) / .05) * (.75 + .25 * np.exp(-6 * t))
def clap(rng): n = int(R * .13); x = rng.normal(size=n); x = x - np.convolve(x, np.ones(14) / 14, "same"); return x * np.exp(-np.arange(n) / R * 34)
def song(beat, rng):
    """32 bars of 4 beats: a bouncing bass, claps, a bright tune that comes back"""
    total = 64 * beat * 1; out = np.zeros(int(R * total)); chords = [(48, 64, 67, 72), (45, 60, 64, 69), (41, 60, 65, 69), (43, 62, 67, 71)] * 4
    def add(x, at, v): a = int(R * at) % len(out); x = v * x; k = min(len(x), len(out) - a); out[a:a + k] += x[:k]; out[:len(x) - k] += x[k:]        # the end runs into the start: no gap in the loop
    tune = [[0, None, 2, 3, None, 2, 1, None], [3, None, 3, 2, 1, None, 2, None], [1, 2, 3, None, 3, None, 2, 1], [2, None, 1, None, 0, 1, 2, 3]]
    for bar, (bass, *tones) in enumerate(chords):
        t0 = bar * 4 * beat; notes = [*tones, tones[0] + 12]
        for b in range(4):
            add(kick(), t0 + b * beat, .42); add(note(hz(bass - (0 if b % 2 == 0 else -7)), beat * .8, 5, .6), t0 + b * beat, .34)
            for n in tones: add(note(hz(n), .22, 14, .4), t0 + (b + .5) * beat, .085)
            if b % 2: add(clap(rng), t0 + b * beat, .1)
            add(shaker(rng), t0 + b * beat, .02); add(shaker(rng), t0 + (b + .5) * beat, .035)
        for i, k in enumerate(tune[bar % 4]):
            if k is not None: add(note(hz(notes[k] + 12), .45, 7, .45), t0 + i * beat / 2, .17); (bar >= 8) and add(horn(hz(notes[k]), beat * .42), t0 + i * beat / 2, .035)
    return out
def make(folder):
    os.makedirs(folder, exist_ok=True); rng = np.random.default_rng(9); t = np.arange(int(R * .8)) / R; noise = rng.normal(size=len(t)); soft = lambda n: np.convolve(noise, np.ones(n) / n, "same") * np.sqrt(n)
    f = 150 + 260 * (1 - np.exp(-7 * t)) + 34 * np.sin(2 * np.pi * 13 * t) * np.exp(-3 * t); save(folder, "boing", np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-5 * t) * np.minimum(1, t / .004) + .25 * np.sin(4 * np.pi * np.cumsum(f) / R) * np.exp(-9 * t))
    save(folder, "punch", np.sin(2 * np.pi * (70 * t + 4 * (1 - np.exp(-28 * t)))) * np.exp(-13 * t) + .5 * soft(6) * np.exp(-45 * t)); save(folder, "whoosh", soft(18) * np.exp(-((t - .2) / .1) ** 2)); save(folder, "splash", soft(5) * np.exp(-6 * t) * np.minimum(1, t / .01) + .8 * soft(40) * np.exp(-((t - .13) / .13) ** 2))
    save(folder, "pop", np.sin(2 * np.pi * (300 * t + 900 * t ** 2)) * np.exp(-26 * t)); save(folder, "check", sum(np.pad(note(hz(n), .5, 7), (int(R * .08 * i), int(R * .08 * (3 - i)))) for i, n in enumerate((72, 76, 79, 84)))); save(folder, "horn", np.concatenate([sum(horn(hz(n), .22) for n in (60, 64, 67)), np.zeros(int(R * .06)), sum(horn(hz(n), .8) for n in (60, 64, 67, 72))]))
    save(folder, "shoot", np.sin(2 * np.pi * (110 * t + 6 * (1 - np.exp(-20 * t)))) * np.exp(-8 * t) + .3 * soft(12) * np.exp(-16 * t)); save(folder, "crack", soft(3) * np.exp(-30 * t) + .6 * np.sin(2 * np.pi * (520 * t - 500 * t ** 2)) * np.exp(-9 * t)); save(folder, "music", song(.6, rng), .6); save(folder, "music_fast", song(.48, rng), .6)
if __name__ == "__main__": make(sys.argv[1])

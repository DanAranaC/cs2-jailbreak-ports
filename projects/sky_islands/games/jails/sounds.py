"""The piano of the Whale, calculated, nothing copied: one tone, the 13 keys play it at 13 speeds.   python sounds.py FOLDER"""
import os, sys, wave
import numpy as np
R = 44100
def piano(f=369.994, s=2.6):
    """F sharp 4 = key 6. Strings are a little stiff (high partials too high), three strings beat against each other, high partials die first, a felt knock at the start"""
    t = np.arange(int(R * s)) / R; x = np.zeros(len(t)); rng = np.random.default_rng(4)
    for n in range(1, 15):
        fn = f * n * (1 + 4e-4 * n * n) ** .5
        if fn > 12000: break
        v = abs(np.sin(np.pi * n / 7.3)) / n ** 1.15 + .02 / n; d = 1.1 + .55 * n ** 1.05
        for cent in (-.9, 0, 1.1): x += v / 3 * np.sin(2 * np.pi * fn * 2 ** (cent / 1200) * t + rng.uniform(0, 6)) * (.72 * np.exp(-d * 1.9 * t) + .28 * np.exp(-d * .5 * t))
    knock = rng.normal(size=len(t)) * np.exp(-t * 190); knock = np.convolve(knock, np.ones(24) / 24, "same"); x += .5 * knock * abs(x).max(); x *= np.minimum(1, t / .0015) * np.minimum(1, (s - t) / .25); return x / abs(x).max() * .8
def make(folder):
    os.makedirs(folder, exist_ok=True)
    with wave.open(os.path.join(folder, "piano.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((piano() * 32767).astype("<i2").tobytes())
if __name__ == "__main__": make(sys.argv[1])

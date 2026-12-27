"""Own sounds for the chess game, calculated, nothing copied.   python sounds.py FOLDER"""
import os, sys, wave
import numpy as np
R = 32000; rng = np.random.default_rng(8)
T = lambda s: np.arange(int(R * s)) / R
def tone(f, s, soft, part=((1, 1),)): t = T(s); return sum(v * np.sin(2 * np.pi * f * k * t) * np.exp(-soft * k ** .5 * t) for k, v in part) * np.minimum(1, t / .002)
def hiss(s, low=0, high=16000):
    n = int(R * s); q = np.fft.rfft(rng.normal(size=n)); f = np.fft.rfftfreq(n, 1 / R); q *= (f > low) * (f < high); x = np.fft.irfft(q, n); return x / abs(x).max()
def swell(s, up): t = T(s) / s; return np.where(t < up, (t / up) ** 2, ((1 - t) / (1 - up)) ** 1.6)
def mix(*parts):
    n = max(int(R * a) + len(x) for a, _, x in parts); out = np.zeros(n)
    for a, v, x in parts: i = int(R * a); out[i:i + len(x)] += v * x
    return out
STONE = ((1, 1), (2.76, .6), (5.4, .35), (8.9, .2)); BELL = ((1, 1), (2, .5), (2.4, .4), (3, .3), (4.5, .25), (5.33, .2)); clack = lambda f, soft=55, noise=.5: mix((0, 1, tone(f, .3, soft, STONE)), (0, noise, hiss(.02, 900, 9000) * np.exp(-T(.02) * 260)), (0, .8, tone(f / 5, .25, 28)))
glass = lambda: mix(*[(a, v, tone(f, .25, 26, ((1, 1), (2.32, .5), (4.25, .3)))) for a, v, f in zip(rng.random(34) ** 2 * .75, rng.random(34) * .5 + .1, rng.uniform(1500, 6500, 34))], (0, .9, hiss(.18, 700, 12000) * np.exp(-T(.18) * 28)), (0, 1.1, tone(140, .3, 18)))
def chirp(a, b, s, k=1): t = T(s) / s; return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (t ** k)) / R)
SOUNDS = dict(
    lift=lambda: mix((0, .5, hiss(.09, 1500, 8000) * swell(.09, .4)), (.03, .5, tone(900, .1, 60, STONE))), place=lambda: clack(620), slam=lambda: mix((0, 1, clack(240, 24, .9)), (0, 1.5, tone(52, .7, 7)), (0, .5, hiss(.5, 40, 900) * np.exp(-T(.5) * 9))),
    fall=lambda: mix((0, 1, clack(330, 30)), (.13, .5, clack(410, 40)), (.22, .3, clack(450, 45)), (.29, .2, clack(480, 50))), shatter=glass, far=lambda: mix((0, .5, chirp(1800, 300, 1.1) * swell(1.1, .1) * .4), (1.0, .4, tone(2600, .5, 9, BELL))),
    knock=lambda: mix((0, 1, clack(480, 34, .9)), (.012, .7, clack(730, 40))), whoosh=lambda: hiss(.5, 250, 2600) * swell(.5, .6), slice=lambda: mix((0, .8, hiss(.28, 3000, 14000) * swell(.28, .25)), (.04, .6, tone(3100, 1.1, 5, ((1, 1), (1.51, .6), (2.13, .4))))), flick=lambda: mix((0, 1, hiss(.03, 1200, 9000) * np.exp(-T(.03) * 150)), (0, 1, tone(300, .12, 40))),
    scrape=lambda: hiss(.4, 300, 3200) * swell(.4, .7) * (1 + .5 * np.sin(2 * np.pi * 70 * T(.4))), magic=lambda: mix(*[(i * .07, .35, tone(440 * 2 ** (n / 12), .8, 5, BELL)) for i, n in enumerate((0, 3, 7, 12, 15, 19, 24, 27))], (0, .5, chirp(90, 340, 1.0) * swell(1.0, .8))), rise=lambda: mix(*[(i * .08, .35, tone(392 * 2 ** (n / 12), .9, 4, BELL)) for i, n in enumerate((0, 4, 7, 12, 16, 19, 24))], (0, .35, hiss(.8, 2000, 9000) * swell(.8, .9))),
    check=lambda: mix((0, 1, tone(311, .6, 6, BELL)), (.13, 1, tone(233, .9, 5, BELL)), (0, .8, tone(58, .6, 7))), intro=lambda: mix((0, .7, hiss(1.7, 200, 3000) * swell(1.7, .7)), *[(i * .16, .25, tone(262 * 2 ** (n / 12), 1.2, 3.5, BELL)) for i, n in enumerate((0, 7, 12, 16, 19, 24, 28))]), gong=lambda: mix((0, 1, tone(98, 4.2, 1.1, ((1, 1), (1.48, .7), (2.02, .6), (2.74, .45), (3.6, .3), (4.9, .2)))), (0, .3, hiss(.4, 300, 4000) * np.exp(-T(.4) * 9))),
    sit=lambda: mix((0, .7, tone(196, .9, 5, BELL)), (.1, .7, tone(294, .9, 5, BELL)), (.2, .7, tone(392, 1.1, 4, BELL))), tick=lambda: tone(1250, .06, 80, STONE), offer=lambda: mix((0, 1, tone(659, .5, 7, BELL)), (.14, 1, tone(880, .6, 6, BELL))), low=lambda: tone(980, .12, 30, ((1, 1), (2, .3))), drum=lambda: mix(*[(.09 * i + .42 * j, .8, clack(210 + 35 * i, 45, .3)) for j in range(3) for i in range(4)]))
def make(folder):
    os.makedirs(folder, exist_ok=True)
    for n, f in SOUNDS.items():
        x = f(); x = np.concatenate([x * np.minimum(1, (len(x) - np.arange(len(x))) / 300), np.zeros(200)]); x = x / abs(x).max() * .75
        with wave.open(os.path.join(folder, n + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())
if __name__ == "__main__": make(sys.argv[1])

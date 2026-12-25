"""After a lit build: wall light against the original, room by room, and against the calculation.   python projects/arcade/light_rooms.py"""
import sys; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
from baked_light import Baked
z = np.load("C:/Joao/arcade_import/fit.npz"); y = np.load("C:/Joao/arcade_import/solved.npz"); P, N, sun = z["P"], z["N"], z["sun"]; T = y["T"]; b = Baked("jail_arcade"); e = b.at(P, N); ok = np.isfinite(e) & (sun == 0) & (T > .03)
R = {"colors": (1100, 1300, -560, 1700, 2050, -200), "surf": (-2600, 2600, -5000, 1100, 7000, 200), "surf start": (-1200, 2800, -1400, 1000, 4600, 0), "jail": (-60, -1000, -660, 900, 2500, 0), "climb rooms": (2700, -3000, -520, 4700, 2800, 1200), "strafe climb": (2700, 1900, -520, 4700, 2800, 600), "hall": (1000, -500, -520, 2000, 1200, 300), "agario side": (1000, -6720, -560, 1600, -900, 300), "dropper": (1000, -1350, -9000, 1560, -780, -600), "decathlon": (1900, 600, -1100, 3000, 3700, 300), "pink": (1100, 2100, -520, 2700, 3800, 200), "whole map": (-9e9,) * 3 + (9e9,) * 3}
print("lightmap", b.im.shape, "| built against calculated 10 50 90 %", np.percentile(e[ok] / (y["new"][ok] * 1.08), [10, 50, 90]).round(2))
for k, q in R.items():
    m = ok & np.all((P > q[:3]) & (P < q[3:]), 1); r = e[m] / T[m]; print(f"{k:13s}{m.sum():6d}  original {np.median(T[m]):.2f}  build / original 5 10 25 50 75 90 95 %  {np.percentile(r, [5, 10, 25, 50, 75, 90, 95]).round(2)}  match {np.corrcoef(np.log(e[m] + .02), np.log(T[m] + .02))[0, 1]:.2f}")
np.save("C:/Joao/arcade_import/measured.npy", e)

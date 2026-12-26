"""The light of the original jb_arcade on the walls of a lit build, exact instead of with lamps.   python projects/arcade/paint_arcade.py FOLDER     changes FOLDER/game/.../jb_arcade_b6.vpk, the light of the build stays in ..._lamps.vpk"""
import os, shutil, sys; sys.path[:0] = ["tools", "projects/arcade"]
import numpy as np
import paint_light, fit_light as F, fit_arcade as A
from shadow_owner import SUN
V = f"C:/Joao/arcade_import/{sys.argv[1]}/game/csgo_addons/jail_arcade/maps/jb_arcade_b6.vpk"; K = V.replace(".vpk", "_lamps.vpk")
if __name__ == "__main__":
    if not os.path.exists(K): shutil.copy2(V, K)
    tr, own, _ = A.tracer(); sky = lambda P, N, S: (lambda w: (w >= 0) & (own[np.maximum(w, 0)] == -1))(F.cast(*tr[:3], P + 1.5 * N, np.tile(S, (len(P), 1)), 40000.)[1])
    im = paint_light.paint(A.BSP, "jail_arcade", K, V, np.array(SUN), sky); np.save("C:/Joao/arcade_import/painted.npy", im.astype(np.float32)); print("painted", V, os.path.getsize(V))

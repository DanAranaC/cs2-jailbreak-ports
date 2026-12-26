"""The radar (round map in the corner), drawn from the real walls and floors: the original has no picture.   python projects/undertale/make_radar.py [--draw]
Every space that a player can reach becomes a floor plan. Two pictures, like Nuke: the jail, and the deep part (surf) for players below LOW. Files as in projects/arcade/make_radar.py. No map build needed. --draw only makes the pictures in WORK."""
import os, pickle, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import rooms
MAP, WORK = "jb_undertale", r"C:\Joao\undertale_import"; CS = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON = r"\csgo_addons\jail_undertale"
S, LOW, SCALE, N = 16, -200, 10.6, 1024; BOX = ((-4224, -2720, -800), (4768, 8096, 1200)); X0, Y0 = 272 - N * SCALE / 2, 2688 + N * SCALE / 2      # left and top edge of the picture
NAMES = {0: [("CELLS", -2000, 1230), ("ARMORY", -3812, 1024), ("SIMON", -2800, 3900), ("COLORS", -578, 2300), ("BACKWARDS", -3073, 5300), ("PAINT", 884, 4420), ("4 SQUARE", 1050, 3500), ("SPLEEF", 864, 5528), ("DISCO", -2560, -1536), ("BASKET", -80, -1300), ("PIANO", 1790, -500), ("DECATHLON", 1650, 1210)], 1: [("SURF", 2360, 5900), ("SPLEEF", 864, 5528), ("DODGE", 2600, 3388), ("DROPPER", -3520, 2592)]}
# floors that are not part of the world: (x0, y0, x1, y1, height) for the first picture. The spleef floor, the platform of the dropper, the pit of the dodge course, the start of the surf
MORE = [(224, 4888, 1504, 6168, 236), (-3776, 2336, -3264, 2848, 240), (-96, 3152, 416, 3632, 100), (-832, 3120, -400, 4112, 60)]
def air():
    D = pickle.load(open(os.path.join(WORK, "map.pkl"), "rb")); KV = [dict(e) for e in D["ents"]]; near = lambda b: b[1][2] > BOX[0][2] and b[0][2] < BOX[1][2]; B = [x for x in D["brushes"] if x["ent"] == 0 and near(rooms.bounds([x]))]
    at = [[float(v) for v in k["origin"].split()] for k in KV if k["classname"] in ("info_player_terrorist", "info_player_counterterrorist", "info_teleport_destination") and "origin" in k]
    lo, _, _, a = rooms.air_cells(B, [(x, y, z + 40) for x, y, z in at if BOX[0][2] < z < BOX[1][2] - 80], BOX, S); return lo, a
def plan(lo, a, low):
    """height of the floor for every place, or nan. The highest floor counts, but nothing above 420: those are only tops of things"""
    f = a.copy(); f[:, :, 1:] &= ~a[:, :, :-1]; z = lo[2] + S * np.arange(a.shape[2]); f[:, :, (z >= LOW) if low else (z < LOW) | (z > 420)] = False
    h = np.where(f.any(2), z[a.shape[2] - 1 - f[:, :, ::-1].argmax(2)], np.nan); return h
def picture(lo, h, names, dim=None):
    big = 4; W = N * big; px = lambda x, y: ((x - X0) / SCALE, (Y0 - y) / SCALE); w, t = h.shape[0] * S / SCALE * big, h.shape[1] * S / SCALE * big; ox, oy = (v * big for v in px(lo[0], lo[1] + h.shape[1] * S))
    def layer(m, how): im = Image.fromarray(np.flipud(m.T).astype(np.float32)).resize((round(w), round(t)), how); out = Image.new("F", (W, W), 0); out.paste(im, (round(ox), round(oy))); return np.array(out)
    def paint(h, fill, line):
        has = layer(np.nan_to_num(h * 0 + 1, nan=0), Image.NEAREST) > .5; deep = layer(np.nan_to_num(h, nan=0), Image.NEAREST); im = np.zeros((W, W, 4), np.uint8); k = np.clip((deep - np.nanmin(h)) / max(1, np.nanmax(h) - np.nanmin(h)), 0, 1)[..., None]
        im[has] = np.concatenate([np.array(fill[0]) * (1 - k) + np.array(fill[1]) * k, np.full(k.shape, fill[2])], -1)[has].astype(np.uint8)
        grow = lambda m, n: np.array(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(n))) > 0; wall = grow(has, 11) & ~has; step = np.zeros_like(has)       # white outside line, thin line at a step of 48 or more
        for ax in (0, 1): d = np.abs(np.diff(deep, axis=ax)) >= 48; both = (has[1:] & has[:-1]) if ax == 0 else (has[:, 1:] & has[:, :-1]); q = np.zeros_like(has); q[(slice(0, -1), slice(None)) if ax == 0 else (slice(None), slice(0, -1))] = d & both; step |= q
        im[grow(step, 5) & has] = (*line, 150); im[wall] = (*line, 255); return Image.fromarray(im)
    out = paint(h, ((44, 30, 74), (112, 84, 168), 235), (255, 255, 255)) if dim is None else Image.alpha_composite(paint(dim, ((26, 22, 36), (40, 34, 54), 150), (96, 90, 110)), paint(h, ((24, 44, 92), (60, 110, 190), 240), (255, 255, 255)))
    out = out.resize((N, N), Image.LANCZOS); d = ImageDraw.Draw(out); font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 17)
    for text, x, y in names: d.text(px(x, y), text, font=font, fill=(255, 242, 58, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 255))
    return out
# the vents stay a secret: not on the picture
HIDDEN = [(-3872, -1152, -3776, 496), (-3872, -864, -3008, -752), (-3872, -1152, -3104, -1024), (-3104, -864, -3008, 48), (-3872, 1552, -3712, 2336)]
def patch(lo, h):
    for x0, y0, x1, y1 in HIDDEN: h[round((x0 - lo[0]) / S):round((x1 - lo[0]) / S), round((y0 - lo[1]) / S):round((y1 - lo[1]) / S)] = np.nan
    for x0, y0, x1, y1, z in MORE: h[round((x0 - lo[0]) / S):round((x1 - lo[0]) / S), round((y0 - lo[1]) / S):round((y1 - lo[1]) / S)] = z
    return h
VTEX = lambda n: f'''<!-- dmx encoding keyvalues2_noids 1 format vtex 1 -->
"CDmeVtex"
{{
	"m_inputTextureArray" "element_array"
	[
		"CDmeInputTexture"
		{{
			"m_name" "string" "radar"
			"m_fileName" "string" "panorama/images/overheadmaps/{n}.tga"
			"m_colorSpace" "string" "srgb"
			"m_typeString" "string" "2D"
			"m_imageProcessorArray" "element_array" [ ]
		}}
	]
	"m_outputTypeString" "string" "2D"
	"m_outputFormat" "string" "BGRA8888"
	"m_outputClearColor" "vector4" "0 0 0 0"
	"m_nOutputMinDimension" "int" "0"
	"m_nOutputMaxDimension" "int" "0"
	"m_textureOutputChannelArray" "element_array"
	[
		"CDmeTextureOutputChannel"
		{{
			"m_inputTextureArray" "string_array" [ "radar" ]
			"m_srcChannels" "string" "rgba"
			"m_dstChannels" "string" "rgba"
			"m_mipAlgorithm" "CDmeImageProcessor"
			{{
				"m_algorithm" "string" ""
				"m_stringArg" "string" ""
				"m_vFloat4Arg" "vector4" "0 0 0 0"
			}}
			"m_outputColorSpace" "string" "srgb"
		}}
	]
}}
'''
if __name__ == "__main__":
    keep = os.path.join(WORK, "radar_air.npz")      # finding the reachable space takes two minutes, so it is kept: delete the file after a change of BOX, S or the map
    if os.path.exists(keep): q = np.load(keep); lo, a = q["lo"], q["air"]
    else: lo, a = air(); np.savez_compressed(keep, lo=lo, air=a)
    up, low = patch(lo, plan(lo, a, False)), plan(lo, a, True); pics = {"radar": picture(lo, up, NAMES[0]), "lower_radar": picture(lo, low, NAMES[1], up)}
    for n, im in pics.items(): im.save(os.path.join(WORK, n + ".png"))
    if "--draw" in sys.argv: sys.exit()
    text = f'"{MAP}"\n{{\n\t"autogenerated_tga"\t"1"\n\t"pos_x"\t\t"{X0:.1f}"\n\t"pos_y"\t\t"{Y0:.1f}"\n\t"scale"\t\t"{SCALE}"\n\t"rotate"\t"0"\n\t"zoom"\t\t"1.0"\n\t"verticalsections"\n\t{{\n\t\t"default"\n\t\t{{\n\t\t\t"AltitudeMax"\t"20000"\n\t\t\t"AltitudeMin"\t"{LOW}"\n\t\t}}\n\t\t"lower"\n\t\t{{\n\t\t\t"AltitudeMax"\t"{LOW}"\n\t\t\t"AltitudeMin"\t"-20000"\n\t\t}}\n\t}}\n}}\n'
    for root in ("content", "game"): f = CS + "\\" + root + ADDON + rf"\resource\overviews\{MAP}.txt"; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", newline="\n").write(text)
    bad = 0; d = CS + r"\content" + ADDON + r"\panorama\images\overheadmaps"; os.makedirs(d, exist_ok=True)
    for n, im in pics.items():
        n = f"{MAP}_{n}"; im.save(os.path.join(d, n + ".tga")); v = os.path.join(d, n + "_tga.vtex"); open(v, "w", newline="\n").write(VTEX(n))
        r = subprocess.run([CS + r"\game\bin\win64\resourcecompiler.exe", "-nop4", "-f", "-i", v], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
        o = CS + r"\game" + ADDON + rf"\panorama\images\overheadmaps\{n}_tga.vtex_c"; good = os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(v) - 1; bad += not good; print("ok" if good else "NOT COMPILED " + r.stdout[-600:], n, os.path.getsize(o) if good else "")
    sys.exit(bad)

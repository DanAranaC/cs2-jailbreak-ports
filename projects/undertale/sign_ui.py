"""New signs in the style of the map: the grey plate with lilac edges of the original "Paint" sign, without its word, and pixel letters (Consolas Bold at 14, without smoothing: close to the letters of the map). Used by build_full.py.   python projects/undertale/sign_ui.py FOLDER draws a sheet"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from source1_assets import vmat
from PIL import Image, ImageDraw, ImageFont
SLATE, DARK, LIGHT, YELLOW = (95, 94, 120), (62, 61, 77), (222, 217, 250), (255, 255, 88)
FONT = r"C:\Windows\Fonts\consolab.ttf"
# name: (width in halves of the height, lines, size of a pixel, color)
PLATES = {"stopwith": (2, ["Stop with", "alive:"], 9, DARK), "paint_guards": (2, ["Draw and guess", "Guards: E, then R", "to start or stop", "Guess in the chat"], 6, LIGHT), "paint_help": (2, ["Hold E: draw", "Click E: camera", "Inspect: eraser", "R: menu"], 6, LIGHT),
    "blank": (1, [], 1, DARK), "less": (1, ["-"], 20, DARK), "more": (1, ["+"], 20, DARK), **{"dmg_" + n.lower(): (1, [n], 13, DARK) for n in ("0", "25", "50", "IK")}}
ON = {**{"dmg_" + n.lower(): ([n], 13) for n in ("0", "25", "50", "IK")}, **{f"stop_{n}": ([str(n) if n else "OFF"], 13) for n in range(11)}}      # yellow letters in front of a plate: the choice of now
def letters(size, lines, px):
    font = ImageFont.truetype(FONT, 14); m = Image.new("L", size, 0); up = max(font.getmetrics()[0] + font.getmetrics()[1], 1); y = (size[1] - len(lines) * up * px) // 2 + 16
    for i, t in enumerate(lines):
        w = round(font.getlength(t)); s = Image.new("L", (w, up), 0); d = ImageDraw.Draw(s); d.fontmode = "1"; d.text((0, 0), t, fill=255, font=font); s = s.resize((w * px, up * px), 0); assert s.width < size[0] - 110, (t, s.width, size); m.paste(s, ((size[0] - s.width) // 2, y + i * up * px))
    return m
def plate(base, trans, wide, lines, px, color):
    c = Image.open(base).convert("RGB"); a = Image.open(trans).convert("L"); assert c.size == (1024, 512); ImageDraw.Draw(c).rectangle((120, 130, 900, 420), fill=SLATE)      # the word goes away
    if wide == 1: c, a = ((lambda o: (o.paste(q.crop((0, 0, 256, 512)), (0, 0)), o.paste(q.crop((768, 0, 1024, 512)), (256, 0)), o)[2])(Image.new(q.mode, (512, 512))) for q in (c, a))
    if lines: c.paste(Image.new("RGB", c.size, color), (0, 0), letters(c.size, lines, px))
    return c, a
def write(out, src):
    d = os.path.join(out, "materials", "undertale_signs"); os.makedirs(d, exist_ok=True); f = "materials/undertale_signs/"
    def save(name, im):
        p = os.path.join(d, name)
        if not os.path.exists(p) or Image.open(p).convert(im.mode).tobytes() != im.tobytes(): im.save(p)
    def text(name, t):
        p = os.path.join(d, name)
        if not os.path.exists(p) or open(p).read() != t: open(p, "w", newline="\n").write(t)
    for n, (wide, lines, px, color) in PLATES.items():
        c, a = plate(os.path.join(src, "paint_color.png"), os.path.join(src, "paint_trans.png"), wide, lines, px, color); save(n + "_color.png", c); save(n + "_trans.png", a); text(n + ".vmat", vmat("csgo_lightmappedgeneric.vfx", f + n + "_color.png", f + n + "_trans.png", "test", "rock", False))
    for n, (lines, px) in ON.items(): save("on_" + n + "_color.png", Image.new("RGB", (512, 512), YELLOW)); save("on_" + n + "_trans.png", letters((512, 512), lines, px)); text("on_" + n + ".vmat", vmat("csgo_unlitgeneric.vfx", f + "on_" + n + "_color.png", f + "on_" + n + "_trans.png", "test", "rock", True))
if __name__ == "__main__":
    M = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_undertale\materials\jb_undertale"; o = Image.new("RGB", (1700, 1100), (110, 20, 15)); x = y = 10
    for n, (wide, *r) in PLATES.items():
        c, a = plate(M + r"\paint_color.png", M + r"\paint_trans.png", wide, *r); on = ON.get(n) or (ON["stop_3"] if n == "blank" else None)
        if on and n in ("dmg_25", "blank"): c.paste(Image.new("RGB", c.size, YELLOW), (0, 0), letters(c.size, *on))
        c = c.resize((c.width // 2, c.height // 2), 0); a = a.resize(c.size, 0)
        if x + c.width > 1690: x = 10; y += 270
        o.paste(c, (x, y), a); x += c.width + 14
    o.save(os.path.join(sys.argv[1], "signs.png"))

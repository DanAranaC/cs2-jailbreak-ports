"""The picture for the Workshop page, 1920 x 1080: the big handheld as it stands in the map, drawn from the numbers of build_gameboy_color_console.py, with the real picture of our own cartridge. Not a photo from CS2.
    python make_preview.py OUT.jpg [FONT.ttf]"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); D = tempfile.mkdtemp(); subprocess.run(["node", os.path.join(H, "tests", "screens.mjs"), D], check=True)
S = 40 / 9; im = Image.new("RGB", (1920, 1080), (104, 116, 134)); d = ImageDraw.Draw(im); X = lambda x: round(960 + x * S); Z = lambda z: round(1080 - (z - 28) * S)          # one point of the Game Boy = 5 pixels
def box(x0, z0, x1, z1, c, r=0): d.rounded_rectangle((X(x0), Z(z1), X(x1) - 1, Z(z0) - 1), r, c)
def font(size):
    try: return ImageFont.truetype(sys.argv[2] if len(sys.argv) > 2 else "DejaVuSans-Bold.ttf", size)
    except OSError: return ImageFont.load_default(size)
def text(t, x, z, size, c): d.text((X(x), Z(z)), t, c, font(size), "mm")
d.rectangle((0, Z(48), 1920, 1080), (48, 46, 60)); box(-108, 36, 108, 267, (112, 64, 176)); box(-99, 82, 99, 262, (34, 34, 40)); box(-90.5, 90.5, 90.5, 253.5, (6, 6, 8))
for x0, z0, x1, z1 in ((-74, 48, -46, 56), (-64, 38, -56, 66), (44, 39, 57, 52), (64, 49, 77, 62), (-17, 41, -3, 45), (3, 41, 17, 45)): box(x0, z0, x1, z1, (36, 34, 46))
text("TAB: SELECT", -28, 50, 20, (240, 236, 255)); text("F: START", 24, 50, 20, (240, 236, 255))
im.paste(Image.open(os.path.join(D, "color.ppm")).resize((800, 720), 0), (560, Z(253)))
for side, name, label in ((-1, "green", "OLD GAMES: GREEN"), (1, "grey", "OLD GAMES: GREY")):          # the other two ways to play
    x = 960 + side * 725; small = Image.open(os.path.join(D, name + ".ppm")).resize((400, 360), Image.LANCZOS); d.rectangle((x - 212, 268, x + 211, 651), (34, 34, 40)); im.paste(small, (x - 200, 280)); d.text((x, 690), label, (255, 230, 140), font(28), "mm")
im.save(sys.argv[1], quality=92); print(sys.argv[1], os.path.getsize(sys.argv[1]) // 1024, "KB")

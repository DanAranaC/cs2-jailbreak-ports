"""Sheet of the reference pictures of the twelve prisons (outside, inside), cut out of screenshots of Google Flow.
python jail_sheet.py FOLDER_WITH_SCREENSHOTS"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
src = sys.argv[1]
def shot(end):
    im = Image.open(glob.glob(os.path.join(src, "*" + end + ".jpg"))[0]).convert("RGB")
    return im, im.width / 915
A, B = 141, 524
P = [  # name, people, outside, inside: (screenshot, x, y)
 ("Eye", 1, ("tkpvzr", A, 76), ("o0nkdn", A, 27)), ("Lantern moth", 1, ("tkpvzr", B, 76), ("cwuwlg", B, 380)),
 ("Crown", 1, ("o0nkdn", B, 684), ("cwuwlg", B, 161)), ("Mask", 1, ("q95pr1", B, 550), ("cwuwlg", A, 161)),
 ("Two headed wolf", 2, ("o0nkdn", B, 465), ("cwuwlg", A, 380)), ("Spider", 2, ("o0nkdn", A, 903), ("o0nkdn", B, 27)),
 ("Serpent", 2, ("q95pr1", A, 550), ("tkpvzr", B, 295)), ("Ram", 2, ("o0nkdn", A, 246), ("tkpvzr", A, 295)),
 ("Dragon", 4, ("665z9w", B, 446), ("tkpvzr", A, 733)), ("Titan hand", 4, ("o0nkdn", A, 684), ("tkpvzr", B, 514)),
 ("Kraken", 4, ("o0nkdn", A, 465), ("tkpvzr", A, 514)), ("Whale", 4, ("kh7gv3", B, 818), ("tkpvzr", B, 733))]
W, H, T, G = 560, 314, 34, 10
out = Image.new("RGB", (4 * W + 7 * G, 6 * (H + T + G) + G), (18, 20, 26)); d = ImageDraw.Draw(out)
font = ImageFont.truetype("arial.ttf", 22)
for n, (name, k, *pics) in enumerate(P):
    x0, y0 = G + (n % 2) * (2 * W + 4 * G), G + (n // 2) * (H + T + G)
    d.text((x0 + 4, y0 + 4), f"{n + 1}. {name}, for {k}", font=font, fill=(240, 220, 160))
    for i, (f, x, y) in enumerate(pics):
        im, s = shot(f)
        c = im.crop([round(v * s) for v in (x + 3, y + 3, x + 370, y + 207)]).resize((W, H), Image.LANCZOS)
        out.paste(c, (x0 + i * (W + G), y0 + T))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jails_reference.jpg"), quality=88)
print(out.size)

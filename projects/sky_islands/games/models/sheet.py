"""One picture with all previews.   python sheet.py PREVIEW_FOLDER OUT.jpg [columns]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1:3]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6; J = json.load(open(d + "/models.json")); W, H = 300, 340; rows = -(-len(J) // cols); s = Image.new("RGB", (W * min(cols, len(J)), H * rows), (196, 204, 214)); w = ImageDraw.Draw(s); f = lambda n, z: ImageFont.truetype(n, z)
for i, (n, q) in enumerate(J.items()):
    x, y = i % cols * W, i // cols * H; s.paste(Image.open(f"{d}/{n}.png").convert("RGB").resize((W, W), Image.LANCZOS), (x, y)); w.text((x + W / 2, y + W + 10), n, (20, 26, 50), f("arialbd.ttf", 17), anchor="mm"); w.text((x + W / 2, y + W + 28), f"{' x '.join(str(round(b - a)) for a, b in zip(q['lo'], q['hi']))}   {q['tris']} tris   {q['hulls'] or 'no'} hull" + "s" * (q["hulls"] != 1), (70, 76, 100), f("arial.ttf", 12), anchor="mm"); w.rectangle((x, y, x + W - 1, y + H - 1), outline=(150, 158, 172))
s.save(out, quality=92); print(out, s.size)

"""one sheet of the pictures of draw.sh.   python drafts.py FOLDER OUT.jpg eye moth ..."""
import os, sys
from PIL import Image
n = sys.argv[3:]; o = Image.new("RGB", (1600, 500 * len(n)), (18, 20, 26))
for i, k in enumerate(n):
    for x, v in enumerate(("front", "inside")):
        p = f"{sys.argv[1]}/{k}_{v}.png"
        if os.path.exists(p): o.paste(Image.open(p).convert("RGB").resize((800, 500)), (800 * x, 500 * i))
o.save(sys.argv[2], quality=90)

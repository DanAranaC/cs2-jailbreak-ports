"""pictures side by side:  python sheet.py OUT.jpg A.png B.png ..."""
import sys; from PIL import Image
im = [Image.open(f).convert("RGB") for f in sys.argv[2:] if __import__("os").path.exists(f)]; w, h = im[0].size; s = Image.new("RGB", (w * 2, h * ((len(im) + 1) // 2))); [s.paste(q.resize((w, h)), (w * (i % 2), h * (i // 2))) for i, q in enumerate(im)]; s.save(sys.argv[1], quality=88)

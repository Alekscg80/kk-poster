"""Story-Bild 1080x1920 (JPEG). Aufruf in engine/: REEL_FONTS=fonts python3 story.py DATUM "Kicker" "Zeile 1|*Akzentzeile*|..." "Unterzeile|Unterzeile" "Fusszeile" """
import sys, os
os.environ.setdefault("REEL_FONTS", "fonts")
import numpy as np
from PIL import Image, ImageDraw
import reel_k as k
date, kicker, main, sub, foot = sys.argv[1:6]
bg = np.asarray(Image.fromarray(np.clip(k.bg_frame(40, 0.6), 0, 255).astype(np.uint8)).resize((k.W, k.H), Image.BICUBIC)).astype(np.float32)
a, rgb = k.static_overlay()
img = Image.fromarray(np.clip(bg * (1 - a) + rgb * a, 0, 255).astype(np.uint8)).convert("RGBA")
lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
def center(y, t, weight, size, col):
    acc = t.startswith("*") and t.endswith("*"); t = t.strip("*")
    f = k.fit(t, weight, size, 900); d.text(((k.W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=k.ACC if acc else col)
    return y + int(f.size * 1.3)
y = center(470, kicker, "Medium", 42, k.ACC)
y += 40
for line in main.split("|"): y = center(y, line, "Bold", 112, k.INK)
y += 70
for line in sub.split("|"): y = center(y, line, "Medium", 48, k.INK)
center(1500, foot, "Medium", 30, k.INK + (165,))
out = f"../jobs/stories/KK_Story_{date}.jpg"
Image.alpha_composite(img, lay).convert("RGB").save(out, quality=92)
print(out, os.path.getsize(out))

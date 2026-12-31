"""Sichtbarkeitspruefung: Instagram-Oberflaeche (grob nachgezeichnet) ueber ein Reel-Bild legen."""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
def overlay(src, out):
    im = Image.open(src).convert("RGBA"); W, H = im.size; ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle([0, 0, W, 250], fill=(0, 0, 0, 90))                     # Kopfbereich
    for y in (1030, 1200, 1370, 1520, 1650):                              # Buttons rechts
        d.ellipse([950, y - 34, 1018, y + 34], fill=(255, 255, 255, 150))
    d.rounded_rectangle([950, 1740, 1018, 1808], radius=14, fill=(255, 255, 255, 150))
    d.rectangle([0, 1560, W, H], fill=(0, 0, 0, 110))                    # Fuss: Profil, Caption, Audio
    d.ellipse([40, 1600, 104, 1664], fill=(255, 255, 255, 170)); d.rectangle([120, 1618, 380, 1646], fill=(255, 255, 255, 170))
    d.rectangle([40, 1700, 860, 1724], fill=(255, 255, 255, 140)); d.rectangle([40, 1744, 700, 1768], fill=(255, 255, 255, 140))
    d.rectangle([40, 1806, 520, 1830], fill=(255, 255, 255, 140))
    Image.alpha_composite(im, ov).convert("RGB").save(out)
jobs = [("Do31", 4.5), ("Fr01", 9.5), ("Sa02", 4.0), ("So03", 7.0)]
ims = []
for n, t in jobs:
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", f"out/{n}_v3.mp4", "-frames:v", "1", f"out/sub/ig_{n}.png"])
    overlay(f"out/sub/ig_{n}.png", f"out/sub/igo_{n}.png"); ims.append(Image.open(f"out/sub/igo_{n}.png").resize((450, 800)))
s = Image.new("RGB", (450 * 4, 800))
for i, im in enumerate(ims): s.paste(im, (450 * i, 0))
s.save("out/sub/Instagram_Sichtbarkeit.png")

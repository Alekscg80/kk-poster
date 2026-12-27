"""Listen-Reel (ganze Liste ab Bild 1, ruhig, 14 s, Stimme). Aufruf in engine/: REEL_FONTS=fonts python3 liste.py still|render voice.mp3 out.mp4"""
import os, sys, subprocess
os.environ.setdefault("REEL_FONTS", "fonts")
import numpy as np
from PIL import Image, ImageDraw
import reel_k as k

TITLE = ["Ab 1. Januar 2027", "*das ändert sich beim Geld*"]
ROWS = [
    ("Mindestlohn", "13,90 € → 14,60 €"),
    ("Minijob-Grenze", "603 € → 633 €"),
    ("Deutschlandticket", "63 € → 66,80 €"),
    ("Grenze Rentenbeitrag", "8.450 € → 8.850 €"),
    ("Klinik-Zuzahlung pro Tag", "10 € → 15 €"),
    ("Neu: Altersvorsorgedepot", "Grundzulage bis 540 € / Jahr"),
]
FOOT = ["Stand 27.12.2026 · Quellen in der Caption", "Ohne Gewähr · keine Beratung"]
DUR = 14

def frame():
    bg = np.asarray(Image.fromarray(np.clip(k.bg_frame(40, 0.6), 0, 255).astype(np.uint8)).resize((k.W, k.H), Image.BICUBIC)).astype(np.float32)
    a, rgb = k.static_overlay()
    img = Image.fromarray(np.clip(bg * (1 - a) + rgb * a, 0, 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = 340
    for t in TITLE:
        f = k.fit(t, "Bold", 82, 900); k.rich(d, t, f, y + 50); y += 100
    y += 30
    for label, val in ROWS:
        d.rounded_rectangle([k.X0, y, k.X1, y + 120], radius=22, fill=(255, 255, 255, 20))
        d.text((k.X0 + 34, y + 32), label, font=k.F("Medium", 32), fill=k.ACC, anchor="lm")
        fv = k.fit(val.replace("→", "   "), "Bold", 50, 830); x = k.X0 + 34
        for i, part in enumerate(val.split(" → ")):
            if i:
                x += 20; d.line([(x, y + 82), (x + 46, y + 82)], fill=k.ACC, width=6)
                d.line([(x + 30, y + 68), (x + 46, y + 82), (x + 30, y + 96)], fill=k.ACC, width=6, joint="curve"); x += 66
            d.text((x, y + 82), part, font=fv, fill=k.INK, anchor="lm"); x += d.textlength(part, font=fv)
        y += 130
    y += 20
    for t in FOOT:
        d.text((k.W / 2, y), t, font=k.F("Medium", 28), fill=k.INK + (170,), anchor="mm"); y += 40
    assert y < 1470, y
    return Image.alpha_composite(img, lay).convert("RGB")

if sys.argv[1] == "still":
    frame().save(sys.argv[2]); sys.exit()
voice, out = sys.argv[2], sys.argv[3]
frame().save("/tmp/liste.png")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "30", "-i", "/tmp/liste.png", "-i", voice,
    "-filter_complex", "[1:a]adelay=200:all=1,apad[a]", "-map", "0:v", "-map", "[a]", "-t", str(DUR),
    "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", out], check=True)

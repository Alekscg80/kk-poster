"""REEL-VORLAGE (Format S, parametrisierbar) - abgeleitet aus Baukasten/code/build_s.py + build_v3.py + build_all.py (Stand 20.11.2026).
Eigenstaendig: braucht nur Python 3, Pillow, numpy, ffmpeg, Poppins-Bold/Medium.ttf (SIL OFL) und eine Musikdatei.
Geometrie, Bewegung, Export sind IDENTISCH zum Longevity-Kanal. Nur Marke (BRAND) und Inhalt (SPECS) aendern sich.
Aufruf:  REEL_FONTS=<ordner> REEL_MUSIK=<ordner> OUTDIR=<ordner> [CRF=21] python3 reel_template.py stills|video [Name ...]
"""
import numpy as np, subprocess, sys, math, os
from PIL import Image, ImageDraw, ImageFont

# ============ 1. MARKE (nur HIER aendern) ============
BRAND = dict(
    bg=(0x14, 0x20, 0x3C),      # Hintergrund
    ink=(0xF3, 0xEC, 0xE0),     # Textfarbe
    acc=(0xF2, 0xB7, 0x39),     # Akzent (Hervorhebung, Haken, Rand, Fortschrittsstrich)
    glow2=(0x1E, 0x38, 0x66),   # zweiter, ruhiger Lichtfleck
    g1=0.30, g2=0.22, vign=0.40,
    pill_left="KÖPFCHEN", pill_right="KOHLE",   # Marken-Pille oben; pill_mode: "neq" (Zeichen ≠) | "dash" (Strich) | "none"
    pill_mode="dash",
)
W, H, FPS, DUR = 1080, 1920, 30, 12
N = FPS * DUR
X0, X1 = 90, 990
TOP, BOT = int(os.environ.get('REEL_TOP', 392)), int(os.environ.get('REEL_BOT', 1452))   # Inhaltszone; mit Untertitelfeld REEL_TOP=380 REEL_BOT=1215
FD = os.environ.get("REEL_FONTS", "fonts")
MD = os.environ.get("REEL_MUSIK", "musik")
CRF = os.environ.get("CRF", "17")
OUTDIR = os.environ.get("OUTDIR", ".")
F = lambda w, s: ImageFont.truetype(os.path.join(FD, f"Poppins-{w}.ttf"), s)

INK, ACC = BRAND["ink"], BRAND["acc"]
MUT = INK + (165,)
CARD = (255, 255, 255, 15)
LINE = ACC + (70,)
GRAIN = np.random.default_rng(11).normal(0, 2.2, (H, W, 1)).astype(np.float32)
_m = ImageDraw.Draw(Image.new("L", (1, 1)))
tl = lambda s, f: _m.textlength(s, font=f)

# ============ 2. HINTERGRUND (bewegt, Loop) ============
gw, gh = 108, 192
yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32); xx /= gw; yy /= gh

def bg_frame(i, ph0):
    ph = 2 * math.pi * i / N + ph0
    img = np.ones((gh, gw, 3), np.float32) * np.array(BRAND["bg"], np.float32)
    for (cx, cy, col, amp, rad) in [
        (0.5 + 0.30 * math.cos(ph), 0.30 + 0.16 * math.sin(ph), ACC, BRAND["g1"], 0.34),
        (0.5 - 0.30 * math.cos(ph + 1.0), 0.78 + 0.12 * math.sin(ph + 1.0), BRAND["glow2"], BRAND["g2"], 0.42)]:
        r = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 0.62) ** 2)
        g = (np.exp(-(r / rad) ** 2) * amp)[..., None]
        img = img * (1 - g) + np.array(col, np.float32) * g
    v = np.sqrt((xx - 0.5) ** 2 + ((yy - 0.5) * 0.7) ** 2)
    return img * (1 - BRAND["vign"] * np.clip((v - 0.3) / 0.5, 0, 1)[..., None])

def rgba_arr(img):
    a = np.asarray(img).astype(np.float32)
    return a[..., 3:4] / 255.0, a[..., :3]

def static_overlay():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ra = ACC + (40,)
    d.ellipse([1020 - 400, 120 - 400, 1020 + 400, 120 + 400], outline=ra, width=3)
    d.ellipse([1020 - 310, 120 - 310, 1020 + 310, 120 + 310], outline=ACC + (20,), width=2)
    d.ellipse([40 - 440, 1780 - 440, 40 + 440, 1780 + 440], outline=ra, width=3)
    d.ellipse([970 - 90, 1650 - 90, 970 + 90, 1650 + 90], fill=ACC + (20,))
    mode = BRAND["pill_mode"]
    if mode != "none":
        f = F("Medium", 28); y_pill = 250
        t1, t2 = BRAND["pill_left"], BRAND["pill_right"]
        tw1, tw2 = d.textlength(t1, font=f), d.textlength(t2, font=f)
        gl, gap = 44, 18
        pw = int(tw1 + gl + tw2 + gap * 2 + 64); px = (W - pw) // 2
        d.rounded_rectangle([px, y_pill, px + pw, y_pill + 56], radius=28, fill=(255, 255, 255, 20), outline=ACC + (150,), width=2)
        tx = px + 32; ty = y_pill + 10
        d.text((tx, ty), t1, font=f, fill=INK)
        gx = tx + tw1 + gap; cy = y_pill + 28
        if mode == "neq":
            d.line([(gx + 4, cy - 8), (gx + gl - 4, cy - 8)], fill=INK, width=4)
            d.line([(gx + 4, cy + 8), (gx + gl - 4, cy + 8)], fill=INK, width=4)
            d.line([(gx + gl - 12, cy - 18), (gx + 12, cy + 18)], fill=ACC, width=4)
        else:  # "dash"
            d.line([(gx + 4, cy), (gx + gl - 4, cy)], fill=ACC, width=4)
        d.text((gx + gl + gap, ty), t2, font=f, fill=INK)
    return rgba_arr(lay)

# ============ 3. BAUSTEINE (Layout) ============
def fit(txt, wt, size, maxw):
    f = F(wt, size); w = tl(txt.replace("*", ""), f)
    if w > maxw:
        size = int(size * maxw / w); f = F(wt, size)
    return f

def rich(d, txt, f, cy, cx=None, x=None, col=INK):
    parts = txt.split("*"); total = sum(tl(p, f) for p in parts)
    xx_ = x if x is not None else (W / 2 if cx is None else cx) - total / 2
    for i, p in enumerate(parts):
        if d is not None and p:
            d.text((xx_, cy), p, font=f, fill=(ACC if i % 2 else col), anchor="lm")
        xx_ += tl(p, f)

def mark(d, kind, x, cy):
    if d is None: return
    if kind == "ok":
        d.line([(x, cy + 1), (x + 12, cy + 14), (x + 36, cy - 15)], fill=ACC, width=7, joint="curve")
    elif kind == "no":
        d.line([(x + 4, cy - 14), (x + 32, cy + 14)], fill=INK, width=7)
        d.line([(x + 32, cy - 14), (x + 4, cy + 14)], fill=INK, width=7)
    elif kind == "plus":
        d.line([(x + 4, cy), (x + 32, cy)], fill=ACC, width=7)
        d.line([(x + 18, cy - 14), (x + 18, cy + 14)], fill=ACC, width=7)
    elif kind == "dot":
        d.ellipse([x + 10, cy - 8, x + 26, cy + 8], fill=ACC)

class Layout:
    def __init__(self, spec): self.spec = spec
    def run(self, y0, dc=None, dt=None):
        y = y0; units = []
        for el in self.spec:
            k = el[0]
            if k == "gap":
                y += el[1]
            elif k == "h":
                for txt, size in el[1]:
                    f = fit(txt, "Bold", size, 920)
                    rich(dt, txt, f, y + f.size * 0.62); y += int(f.size * 1.26)
            elif k == "sub":
                f = fit(el[1], "Medium", el[2], 900)
                rich(dt, el[1], f, y + f.size * 0.62); y += int(f.size * 1.4)
            elif k == "list":
                rh = el[3] if len(el) > 3 else 84
                for mk, txt in el[1]:
                    r = [X0, y, X1, y + rh - 12]
                    if dc is not None: dc.rounded_rectangle(r, radius=22, fill=CARD)
                    cy = y + (rh - 12) / 2
                    mark(dt, mk, X0 + 34, cy)
                    f = fit(txt, "Bold", el[2], X1 - X0 - 130)
                    rich(dt, txt, f, cy, x=X0 + 96)
                    units.append(r); y += rh
            elif k == "kv":
                for label, lines in el[1]:
                    hgt = 26 + 34 + len(lines) * 54 + 14
                    r = [X0, y, X1, y + hgt]
                    if dc is not None: dc.rounded_rectangle(r, radius=24, fill=CARD)
                    if dt is not None: dt.text((X0 + 34, y + 38), label, font=F("Medium", 25), fill=ACC, anchor="lm")
                    yy_ = y + 26 + 34
                    for ln in lines:
                        f = fit(ln, "Bold", 41, X1 - X0 - 68)
                        rich(dt, ln, f, yy_ + 24, x=X0 + 34); yy_ += 54
                    units.append(r); y += hgt + 14
            elif k == "cols":
                gapc = 26; cw = (X1 - X0 - gapc) // 2; rh = el[3] if len(el) > 3 else 70
                n = max(len(el[1][2]), len(el[2][2])); hgt = 74 + n * rh + 14
                for ci, (title, mk, items) in enumerate((el[1], el[2])):
                    cx0 = X0 + ci * (cw + gapc)
                    if dc is not None:
                        dc.rounded_rectangle([cx0, y, cx0 + cw, y + hgt], radius=26, fill=CARD, outline=LINE, width=2)
                    ft = fit(title, "Bold", 27, cw - 40)
                    if dt is not None:
                        dt.text((cx0 + cw / 2, y + 40), title, font=ft, fill=ACC if mk != "no" else INK, anchor="mm")
                        dt.line([(cx0 + 24, y + 70), (cx0 + cw - 24, y + 70)], fill=LINE, width=2)
                    fs = min(fit(t, "Bold", el[4] if len(el) > 4 else 36, cw - 92).size for t in items)
                    f = F("Bold", fs)
                    for i, t in enumerate(items):
                        ry = y + 74 + i * rh; cy = ry + rh / 2
                        mark(dt, mk, cx0 + 22, cy)
                        if dt is not None: dt.text((cx0 + 74, cy), t, font=f, fill=INK, anchor="lm")
                        units.append([cx0 + 8, ry + 4, cx0 + cw - 8, ry + rh - 4])
                y += hgt
            elif k == "cmp":
                lw = 262; vw = (X1 - X0 - lw) // 2; c1 = X0 + lw + vw / 2; c2 = X0 + lw + vw + vw / 2
                if dt is not None:
                    for c, t in ((c1, el[1][0]), (c2, el[1][1])):
                        dt.text((c, y + 30), t, font=fit(t, "Bold", 32, vw - 16), fill=ACC, anchor="mm")
                y += 68
                rh = el[3] if len(el) > 3 else 128
                for label, a, b in el[2]:
                    r = [X0, y, X1, y + rh - 14]
                    if dc is not None:
                        dc.rounded_rectangle(r, radius=24, fill=CARD)
                        dc.line([(X0 + lw + vw, y + 16), (X0 + lw + vw, y + rh - 30)], fill=LINE, width=2)
                    cy = y + (rh - 14) / 2
                    if dt is not None:
                        ll = label.split("\n")
                        for i, ln in enumerate(ll):
                            dt.text((X0 + 28, cy + (i - (len(ll) - 1) / 2) * 38), ln, font=F("Medium", 29), fill=MUT, anchor="lm")
                        for c, v in ((c1, a), (c2, b)):
                            vl = v.split("\n")
                            for i, ln in enumerate(vl):
                                dt.text((c, cy + (i - (len(vl) - 1) / 2) * 46), ln, font=fit(ln, "Bold", 38, vw - 20), fill=INK, anchor="mm")
                    units.append(r); y += rh
            elif k == "note":
                f = fit(el[1], "Bold", 40, 900)
                rich(dt, el[1], f, y + f.size * 0.62); y += int(f.size * 1.45)
            elif k == "src":
                for ln in el[1].split("\n"):
                    f = fit(ln, "Medium", 26, 820)
                    if dt is not None: dt.text((W / 2, y + 18), ln, font=f, fill=MUT, anchor="mm")
                    y += 36
            elif k == "send":
                f = fit(el[1], "Medium", 37, 900)
                if dt is not None:
                    w = tl(el[1], f); x = (W - w - 56) / 2; cy = y + 26
                    dt.polygon([(x, cy - 2), (x + 40, cy - 18), (x + 26, cy + 18), (x + 18, cy + 4)], fill=ACC)
                    dt.text((x + 56, cy), el[1], font=f, fill=ACC, anchor="lm")
                y += 56
        return y, units

def layers(spec):
    L = Layout(spec); total, _ = L.run(0); avail = BOT - TOP
    assert total <= avail, f"zu hoch: {total} > {avail}"
    y0 = int(TOP + (avail - total) / 2)
    cards = Image.new("RGBA", (W, H), (0, 0, 0, 0)); text = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _, units = L.run(y0, ImageDraw.Draw(cards), ImageDraw.Draw(text))
    hl = []
    for r in units:
        r = [int(v) for v in r]
        im = Image.new("RGBA", (r[2] - r[0], r[3] - r[1]), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=20, fill=ACC + (58,), outline=ACC + (235,), width=3)
        a = np.asarray(im).astype(np.float32)
        hl.append(dict(x1=r[0], y1=r[1], x2=r[2], y2=r[3], alpha=a[..., 3:4] / 255.0, rgb=a[..., :3]))
    return rgba_arr(cards), rgba_arr(text), hl, (y0, y0 + total)

def frame(i, ph0, oal, orgb, cards, text, hl):
    t = i / FPS
    small = bg_frame(i, ph0)
    fr = np.asarray(Image.fromarray(small.clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)
    fr = fr * (1 - oal) + orgb * oal
    fr = fr * (1 - cards[0]) + cards[1] * cards[0]
    p = t / DUR * len(hl)
    for j, u in enumerate(hl):
        x = p - j
        if 0 < x < 1:
            a = u["alpha"] * (math.sin(math.pi * x) ** 2)
            reg = fr[u["y1"]:u["y2"], u["x1"]:u["x2"]]
            fr[u["y1"]:u["y2"], u["x1"]:u["x2"]] = reg * (1 - a) + u["rgb"] * a
    fr = fr * (1 - text[0]) + text[1] * text[0]
    acc = np.array(ACC, np.float32); bx0, bx1, by = 150, 930, 340
    fr[by:by + 5, bx0:bx1] = fr[by:by + 5, bx0:bx1] * 0.85 + acc * 0.15
    fr[by:by + 5, bx0:bx0 + int((bx1 - bx0) * (i + 1) / N)] = acc
    fr += GRAIN
    return fr.clip(0, 255).astype(np.uint8)

def build(name, spec, music, mstart, ph0, out, stills=None):
    oal, orgb = static_overlay()
    cards, text, hl, (ya, yb) = layers(spec)
    print(name, "inhalt", ya, "->", yb, "zeilen", len(hl))
    if stills:
        for tt in stills:
            Image.fromarray(frame(int(tt * FPS), ph0, oal, orgb, cards, text, hl)).save(f"{out}_{tt}.png")
        return
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-ss", str(mstart), "-i", os.path.join(MD, music),
        "-filter_complex", f"[1:a]atrim=0:{DUR},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={DUR-0.8}:d=0.8,volume=0.9[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(N):
        proc.stdin.write(frame(i, ph0, oal, orgb, cards, text, hl).tobytes())
    proc.stdin.close(); proc.wait(); print("gebaut", out)

# ============ 4. INHALT (nur HIER neue Reels eintragen) ============
# music = Dateiname im Musikordner, ms = Startsekunde in der Musik, ph = Startphase Hintergrund (0-6.28, je Reel anders, damit nicht alle gleich aussehen)
SPECS = {
 "Beispiel_Liste": dict(music="music1.mp3", ms=20, ph=2.2, spec=[
   ("h", [("Behauptung, die jeder glaubt?", 66)]),
   ("gap", 6),
   ("h", [("Bei etwa *1 von 8*", 104)]),
   ("sub", "stimmt das im Alltag nicht.", 46),
   ("gap", 26),
   ("kv", [("SO HEISST DAS", ["Fachbegriff"]),
           ("HÄUFIGER BEI", ["Gruppe A,", "Gruppe B"]),
           ("FÄLLT AUF DURCH", ["Methode 1 oder", "Methode 2"])]),
   ("gap", 10),
   ("src", "Studie, Studientyp, Jahr · Stichprobe"),
   ("gap", 12),
   ("send", "Schick das jemandem, der das glaubt."),
 ]),
}

if __name__ == "__main__":
    mode = sys.argv[1]; names = sys.argv[2:] or list(SPECS)
    os.makedirs(OUTDIR, exist_ok=True)
    for n in names:
        s = SPECS[n]
        if mode == "stills":
            build(n, s["spec"], s["music"], s["ms"], s["ph"], os.path.join(OUTDIR, f"still_{n}"), stills=[0.0, 2.4])
        else:
            build(n, s["spec"], s["music"], s["ms"], s["ph"], os.path.join(OUTDIR, f"{n}.mp4"))

# ---- K&K-Erweiterung: Bau mit Sprechertonspur statt Musik ----
def build_voice(name, spec, voice_mp3, ph0, out, stills=None, tempo=1.0):
    oal, orgb = static_overlay()
    cards, text, hl, (ya, yb) = layers(spec)
    if stills:
        for tt in stills:
            Image.fromarray(frame(int(tt * FPS), ph0, oal, orgb, cards, text, hl)).save(f"{out}_{tt}.png")
        return
    af = f"[1:a]atempo={tempo:.4f},loudnorm=I=-16:TP=-1.5:LRA=11,apad,atrim=0:{DUR},asetpts=PTS-STARTPTS,afade=t=out:st={DUR-0.5}:d=0.5[a]"
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", voice_mp3, "-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(N):
        proc.stdin.write(frame(i, ph0, oal, orgb, cards, text, hl).tobytes())
    proc.stdin.close(); proc.wait()

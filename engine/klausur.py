"""KLAUSUR-Design (30.12.2026): Quiz-Reel als Klausurbogen auf dunklem Schreibtisch.
Karopapier, Schreibmaschinen-Schrift, Stift-Markierungen die live gezeichnet werden, Timer-Ring, Stempel.
Aufruf in engine/:  REEL_FONTS=fonts python3 klausur.py stills|video
Stimmen: voice/q/s1..s6.wav (je Szene eine Sprechspur), Zeitpunkte als Anteil der Sprechdauer.
Alle Zahlen kommen aus Berechnung (siehe unten), nicht aus Bildgeneratoren."""
import math, os, subprocess, sys, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FD = os.environ.get("REEL_FONTS", "fonts")
LM = "/usr/share/texmf/fonts/opentype/public/lm/"
@functools.lru_cache(None)
def PB(s): return ImageFont.truetype(f"{FD}/Poppins-Bold.ttf", s)
@functools.lru_cache(None)
def PM(s): return ImageFont.truetype(f"{FD}/Poppins-Medium.ttf", s)
@functools.lru_cache(None)
def MB(s): return ImageFont.truetype(LM + "lmmonolt10-bold.otf", s)
@functools.lru_cache(None)
def MR(s): return ImageFont.truetype(LM + "lmmono10-regular.otf", s)

CREAM = (251, 246, 236); ORG = (232, 106, 51); GRN = (47, 74, 60); YEL = (242, 183, 5)
TICK = (46, 140, 90); MUTE = (96, 116, 106); DESK = (30, 50, 41)
PW, PH = 920, 1440          # Papier
M = 70                      # Rand fuer Schatten
CW, CH = PW + 2 * M, PH + 2 * M
CX0, CY0 = 540, 900         # Papiermitte auf dem Bildschirm
SAFE_NOTE = "Beispielrechnung: 5 % p. a., Einzahlung monatlich, vor Steuern und Kosten"

clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(clamp(x))
eo = lambda x: 1 - (1 - clamp(x)) ** 3
de = lambda n: f"{n:,}".replace(",", ".")
_m = ImageDraw.Draw(Image.new("L", (1, 1)))
tw = lambda s, f: _m.textlength(s, font=f)

# ---------------- Rechnung (Quelle aller Zahlen) ----------------
r_m = 1.05 ** (1 / 12) - 1
def fv(years, rate=200):
    n = 12 * years
    return rate * ((1 + r_m) ** n - 1) / r_m * (1 + r_m)
V20, V30, V40, V10 = round(fv(20)), round(fv(30)), round(fv(40)), round(fv(10))
NEED25 = math.ceil(500000 / (((1 + r_m) ** (12 * 42) - 1) / r_m * (1 + r_m)))
assert (V10, V20, V30, V40, V30 - V20, NEED25) == (30998, 81492, 163740, 297713, 82248, 301), (V10, V20, V30, V40, NEED25)

# ---------------- Schreibtisch + Papier ----------------
def make_desk():
    rng = np.random.default_rng(5)
    d = np.ones((H, W, 3), np.float32) * np.array(DESK, np.float32)
    lo = cv2.resize(rng.normal(0, 1, (24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    d += lo[..., None] * 3.2
    d += rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    d *= (1 - 0.45 * np.clip(v - 0.25, 0, 1))[..., None]
    img = Image.fromarray(d.clip(0, 255).astype(np.uint8)); dr = ImageDraw.Draw(img, "RGBA")
    # Bleistift unten
    def rot(pts, ang, c):
        a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
        return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]
    c = (560, 1790); x0, x1, hh = 150, 880, 26
    body = rot([(x0, c[1] - hh), (x1 - 90, c[1] - hh), (x1 - 90, c[1] + hh), (x0, c[1] + hh)], -7, c)
    tip = rot([(x1 - 90, c[1] - hh), (x1 + 20, c[1]), (x1 - 90, c[1] + hh)], -7, c)
    lead = rot([(x1 - 22, c[1] - 7), (x1 + 20, c[1]), (x1 - 22, c[1] + 7)], -7, c)
    cap = rot([(x0 - 62, c[1] - hh), (x0, c[1] - hh), (x0, c[1] + hh), (x0 - 62, c[1] + hh)], -7, c)
    dr.polygon(body, fill=(242, 183, 5, 255)); dr.polygon(tip, fill=(236, 205, 160, 255)); dr.polygon(lead, fill=(40, 40, 40, 255))
    dr.polygon(cap, fill=(222, 120, 110, 255))
    ln = rot([(x0, c[1]), (x1 - 90, c[1])], -7, c); dr.line(ln, fill=(214, 150, 0, 255), width=3)
    return np.asarray(img).astype(np.float32)

def make_paper():
    rng = np.random.default_rng(9)
    p = np.ones((PH, PW, 3), np.float32) * np.array(CREAM, np.float32)
    p += cv2.resize(rng.normal(0, 1, (30, 20)).astype(np.float32), (PW, PH), interpolation=cv2.INTER_CUBIC)[..., None] * 1.6
    p += rng.normal(0, 1.6, (PH, PW, 1)).astype(np.float32)
    gc = np.array((150, 190, 172), np.float32)
    for x in range(20, PW, 40):
        p[:, x:x + 2] = p[:, x:x + 2] * 0.78 + gc * 0.22
    for y in range(20, PH, 40):
        p[y:y + 2, :] = p[y:y + 2, :] * 0.78 + gc * 0.22
    for x in (62, 69):   # Rand wie im Schulheft
        p[:, x:x + 2] = p[:, x:x + 2] * 0.45 + np.array(ORG, np.float32) * 0.55
    img = Image.fromarray(p.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    for yc in (500, 940):  # Lochung
        d.ellipse([14, yc - 17, 48, yc + 17], fill=(34, 56, 46))
    return img

def paper_alpha():
    m = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(m).rounded_rectangle([M, M, M + PW - 1, M + PH - 1], radius=14, fill=255)
    pm = np.asarray(m).astype(np.float32) / 255
    sh = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(sh).rounded_rectangle([M + 4, M + 18, M + PW - 5, M + PH + 8], radius=18, fill=150)
    sh = np.asarray(sh.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(16))).astype(np.float32) / 255
    return pm, pm + sh * (1 - pm)

DESKIMG = make_desk(); PAPER0 = make_paper(); PMASK, AFULL = paper_alpha()

# ---------------- Zeichen-Helfer (Seitenkoordinaten) ----------------
def path_pts(pts, frac):
    pts = np.asarray(pts, np.float32); seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)]); target = clamp(frac) * cum[-1]
    if target <= 0: return pts[:1]
    k = int(np.searchsorted(cum, target)); k = max(1, min(k, len(pts) - 1))
    t = (target - cum[k - 1]) / max(cum[k] - cum[k - 1], 1e-6)
    return np.vstack([pts[:k], pts[k - 1] + (pts[k] - pts[k - 1]) * t])

def stroke(layer, pts, frac, color, width, alpha=1.0):
    if frac <= 0: return
    p = path_pts(pts, frac)
    col = tuple(int(c * alpha) for c in color) + (int(255 * alpha),)
    q = np.round(p * 16).astype(np.int32)
    if len(q) >= 2:
        cv2.polylines(layer, [q.reshape(-1, 1, 2)], False, col, width, cv2.LINE_AA, shift=4)
    cv2.circle(layer, (int(round(p[0][0] * 16)), int(round(p[0][1] * 16))), int(width * 8), col, -1, cv2.LINE_AA, shift=4)
    cv2.circle(layer, (int(round(p[-1][0] * 16)), int(round(p[-1][1] * 16))), int(width * 8), col, -1, cv2.LINE_AA, shift=4)

def wob_line(x0, y0, x1, y1, amp=4.0, ph=0.0, n=40):
    t = np.linspace(0, 1, n); x = x0 + (x1 - x0) * t
    y = y0 + (y1 - y0) * t + amp * np.sin(t * 6.0 + ph) + amp * 0.5 * np.sin(t * 13.0 + ph * 2)
    return np.stack([x, y], 1)

def pen_circle(cx, cy, a, b, ph=0.0, n=120):
    th = np.linspace(-2.2, -2.2 + 2 * math.pi * 1.13, n)
    r = 1 + 0.035 * np.sin(2 * th + ph) + 0.02 * np.sin(3 * th + ph * 1.7)
    drift = np.linspace(0, 1, n) * 12
    return np.stack([cx + a * r * np.cos(th) + drift, cy + b * r * np.sin(th) - drift * 0.4], 1)

def tick_pts(x, y, s=1.0):
    return np.array([(x, y), (x + 26 * s, y + 34 * s), (x + 92 * s, y - 52 * s)], np.float32)

def pen_arrow(x0, y0, x1, y1):
    return wob_line(x0, y0, x1, y1, 3, 0.7, 20)

def over(page, layer):
    a = layer[..., 3:4].astype(np.float32) / 255.0
    page *= (1 - a); page += layer[..., :3].astype(np.float32)

def new_layers():
    return np.zeros((PH, PW, 4), np.uint8), Image.new("RGBA", (PW, PH), (0, 0, 0, 0))

def text_over(page, timg):
    a = np.asarray(timg).astype(np.float32)
    al = a[..., 3:4] / 255.0
    page *= (1 - al); page += a[..., :3] * al

def card_array(w, h, draw_fn):
    img = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(img), 20, 20)
    a = np.asarray(img).astype(np.float32); al = a[..., 3:4] / 255.0
    return np.concatenate([a[..., :3] * al, al], 2)

def put_card(page, card, cx, cy, scale, alpha):
    if alpha <= 0.01 or scale <= 0.01: return
    h, w = card.shape[:2]
    nw, nh = max(2, int(w * scale)), max(2, int(h * scale))
    c = cv2.resize(card, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR) * alpha
    x0, y0 = int(cx - nw / 2), int(cy - nh / 2)
    sx0, sy0 = max(0, -x0), max(0, -y0); x1, y1 = min(PW, x0 + nw), min(PH, y0 + nh)
    if x1 <= x0 + sx0 or y1 <= y0 + sy0: return
    cc = c[sy0:sy0 + (y1 - max(y0, 0)), sx0:sx0 + (x1 - max(x0, 0))]
    reg = page[max(y0, 0):y1, max(x0, 0):x1]
    reg *= (1 - cc[..., 3:4]); reg += cc[..., :3]

# ---------------- Bausteine pro Szene ----------------
def base_page(label, tag_right="NAME: DU"):
    img = PAPER0.copy(); d = ImageDraw.Draw(img)
    f = MB(30); t = "KÖPFCHEN & KOHLE"; w = tw(t, f) + 56
    d.rounded_rectangle([PW / 2 - w / 2, 62, PW / 2 + w / 2, 122], radius=30, fill=GRN)
    d.text((PW / 2, 92), t, font=f, fill=CREAM, anchor="mm")
    d.text((96, 150), label, font=MR(26), fill=MUTE, anchor="lm")
    d.text((PW - 56, 150), tag_right, font=MR(26), fill=MUTE, anchor="rm")
    d.line([(96, 176), (PW - 56, 176)], fill=MUTE, width=2)
    return np.asarray(img.convert("RGB")).astype(np.float32)

def typed(d, xy, s, font, fill, t0, t, cps=30, cursor=False):
    if t < t0: return 0
    n = int(clamp((t - t0) * cps, 0, len(s)))
    d.text(xy, s[:n], font=font, fill=fill, anchor="la")
    if cursor and (int(t * 2.2) % 2 == 0 or n < len(s)):
        x = xy[0] + tw(s[:n], font) + 4
        d.rectangle([x, xy[1] + 5, x + 13, xy[1] + font.size - 3], fill=fill)
    return n

def colored(d, x, y, segs, nchars, font):
    for text, col in segs:
        if nchars <= 0: break
        part = text[:nchars]; d.text((x, y), part, font=font, fill=col, anchor="la")
        x += tw(part, font); nchars -= len(text)

def option_card(letter, value, unit=None, w=760, h=128):
    def fn(d, x, y):
        d.rounded_rectangle([x + 3, y + 8, x + w + 3, y + h + 8], radius=26, fill=(0, 0, 0, 55))
        d.rounded_rectangle([x, y, x + w, y + h], radius=26, fill=(255, 253, 248, 255), outline=GRN + (255,), width=4)
        d.rounded_rectangle([x + 34, y + h / 2 - 28, x + 90, y + h / 2 + 28], radius=8, outline=GRN + (255,), width=5)
        d.text((x + 150, y + h / 2 + 2), letter, font=PB(70), fill=ORG, anchor="mm")
        d.text((x + 214, y + h / 2 + 2), value, font=PB(60), fill=GRN, anchor="lm")
        if unit:
            vw = tw(value, PB(60)); d.text((x + 214 + vw + 16, y + h / 2 + 12), unit, font=PM(34), fill=MUTE, anchor="lm")
    return card_array(w, h, fn)

def small_card(letter, value, w=236, h=190):
    def fn(d, x, y):
        d.rounded_rectangle([x + 3, y + 8, x + w + 3, y + h + 8], radius=26, fill=(0, 0, 0, 55))
        d.rounded_rectangle([x, y, x + w, y + h], radius=26, fill=(255, 253, 248, 255), outline=GRN + (255,), width=4)
        d.text((x + w / 2, y + 62), letter, font=PB(78), fill=ORG, anchor="mm")
        d.text((x + w / 2, y + 138), value, font=PB(58), fill=GRN, anchor="mm")
    return card_array(w, h, fn)

def pop(t, t0, dur=0.35):
    x = clamp((t - t0) / dur)
    return 0.7 + 0.3 * (1 - (1 - x) ** 3) + 0.06 * math.sin(x * math.pi), ease(x * 1.6)

def timer_ring(layer, tx, t, t0, t1):
    cx, cy, r = 800, 222, 50
    cv2.circle(layer, (cx, cy), r, GRN + (60,), 8, cv2.LINE_AA)
    ang = int(360 * (1 - clamp((t - t0) / (t1 - t0))))
    if ang > 1: cv2.ellipse(layer, (cx, cy), (r, r), 0, -90, -90 + ang, ORG + (255,), 9, cv2.LINE_AA)
    tx.text((cx, cy + 2), str(max(0, int(math.ceil(t1 - t)))), font=MB(44), fill=GRN, anchor="mm")

class Scene:
    def __init__(self, name, voice, tail, base, draw, angle):
        self.name, self.voice, self.tail, self.base, self.draw, self.angle = name, voice, tail, base, draw, angle
        self.dur_v = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice]))

def q_scene(n, assume, head, opts, fr_head, fr_opts, voice, angle, tail=0.9):
    base = base_page("KLAUSUR · GELD · 3 AUFGABEN")
    cards = [option_card(l, v, u) for (l, v, u) in opts]
    lines3 = len(head) == 3
    hf = PB(74 if lines3 else 80); lh = 90 if lines3 else 96
    def draw(page, lt, T):
        back, tl = new_layers(); front = np.zeros_like(back); tx = ImageDraw.Draw(tl)
        tx.text((96, 222), f"AUFGABE {n}/3", font=MB(46), fill=ORG, anchor="lm")
        timer_ring(front, tx, lt, T["v0"], T["end"])
        for k, line in enumerate(assume):
            typed(tx, (96, 296 + k * 40), line, MR(28), MUTE, 0.35 + k * 0.5, lt, cps=34)
        y = 296 + len(assume) * 40 + 56
        t0 = T["v0"] + fr_head[0] * T["vd"]; t1 = T["v0"] + fr_head[1] * T["vd"]
        total = sum(sum(len(s) for s, _ in segs) for segs in head)
        done = int(clamp((lt - t0) / max(t1 - t0, 0.3)) * total) if lt >= t0 else 0
        used = 0
        for k, segs in enumerate(head):
            ln = sum(len(s) for s, _ in segs); colored(tx, 96, y + k * lh, segs, done - used, hf); used += ln
        by = y + len(head) * lh + 40; sp = 146 if lines3 else 158
        for j, c in enumerate(cards):
            s_, a_ = pop(lt, T["v0"] + fr_opts[j] * T["vd"])
            put_card(page, c, 476, by + 64 + j * sp, s_, a_)
        tx.text((96, 1290), SAFE_NOTE, font=MR(21), fill=MUTE, anchor="lm")
        text_over(page, tl); over(page, front)
    return Scene(f"Q{n}", voice, tail, base, draw, angle)

def hook_scene(voice, angle, final=False, tail=0.35):
    base = base_page("KLAUSUR · GELD · 3 AUFGABEN")
    cs = [small_card("A", "100 €"), small_card("B", "200 €"), small_card("C", "300 €")]
    nf = PB(140); wnum = tw("500.000", nf); weur = tw(" €", nf); xl = (PW - (wnum + weur)) / 2
    l3 = tw("brauchst DU?", PB(82)); x3 = (PW - l3) / 2
    def draw(page, lt, T):
        back, tl = new_layers(); front = np.zeros_like(back); tx = ImageDraw.Draw(tl)
        L = lt + (50 if final else 0)
        tx.text((xl + wnum, 432), de(int(500000 * eo(L / 0.9))), font=nf, fill=ORG, anchor="rs")
        tx.text((xl + wnum, 432), " €", font=nf, fill=ORG, anchor="ls")
        stroke(back, wob_line(xl + 6, 466, xl + wnum + weur - 4, 460, 5, 0.3), ease((L - 0.55) / 0.55), YEL, 30, 0.95)
        for k, (s2, off) in enumerate((("mit 67.", 0.85), ("Welche Sparrate", 1.05))):
            a = ease((L - off) / 0.4)
            if a > 0.01: tx.text((PW / 2, 522 + k * 92 + (1 - a) * 22), s2, font=PB(82), fill=GRN + (int(255 * a),), anchor="mt")
        a = ease((L - 1.25) / 0.4)
        if a > 0.01:
            yy = 706 + (1 - a) * 22
            tx.text((x3, yy), "brauchst ", font=PB(82), fill=GRN + (int(255 * a),), anchor="lt")
            tx.text((x3 + tw("brauchst ", PB(82)), yy), "DU?", font=PB(82), fill=ORG + (int(255 * a),), anchor="lt")
        xd = x3 + tw("brauchst ", PB(82))
        stroke(front, wob_line(xd, 806, xd + tw("DU", PB(82)), 800, 4, 1.1, 20), ease((L - 1.8) / 0.35), ORG, 9)
        for j, c in enumerate(cs):
            s_, a_ = pop(L, 1.9 + j * 0.22); cxj = 214 + j * 262
            put_card(page, c, cxj, 930, s_, a_)
            a2 = ease((L - 2.4 - j * 0.2) / 0.3)
            if a2 > 0.01: tx.text((cxj, 1062), "im Monat", font=PM(30), fill=MUTE + (int(255 * a2),), anchor="mm")
        if final:
            typed(tx, (96, 1110), "> Wie viele richtig?", MB(40), ORG, 0.9, lt, cps=40)
            typed(tx, (96, 1158), "  Schreib 0, 1, 2 oder 3", MB(40), ORG, 1.6, lt, cps=34)
            typed(tx, (96, 1206), "  in die Kommentare.", MB(40), ORG, 2.6, lt, cps=30, cursor=True)
        else:
            typed(tx, (96, 1120), "> Schreib A, B oder C", MB(40), ORG, 3.0, lt, cps=30)
            typed(tx, (96, 1168), "  in die Kommentare.", MB(40), ORG, 3.7, lt, cps=30, cursor=True)
        tx.text((96, 1270), "Beispielrechnung · keine Anlageberatung", font=MR(21), fill=MUTE, anchor="lm")
        over(page, back) if False else None
        text_over(page, tl); over(page, front)
    # Hintergrundstriche (Marker) muessen UNTER dem Text liegen: eigener Durchlauf
    def draw_full(page, lt, T):
        L = lt + (50 if final else 0)
        back = np.zeros((PH, PW, 4), np.uint8)
        stroke(back, wob_line(xl + 6, 466, xl + wnum + weur - 4, 460, 5, 0.3), ease((L - 0.55) / 0.55), YEL, 30, 0.95)
        over(page, back); draw(page, lt, T)
    return Scene("Final" if final else "Hook", voice, tail, base, draw_full, angle)

def solve_scene(voice, angle, tail=0.45):
    base = base_page("KLAUSUR · GELD · AUSWERTUNG")
    rows = [("1", "C · 300 €", f"knapp: {NEED25} € nötig", 0.18, 0.27, 0.30),
            ("2", f"B · {de(V30)} €", "", 0.605, 0.655, None),
            ("3", f"B · {de(V30 - V20)} €", "so viel weniger am Ende", 0.765, 0.835, 0.84)]
    def draw(page, lt, T):
        v0, vd = T["v0"], T["vd"]
        back = np.zeros((PH, PW, 4), np.uint8)
        stroke(back, wob_line(96, 500, 560, 494, 5, 0.9), ease((lt - 0.5) / 0.5), YEL, 26, 0.95)
        over(page, back)
        back, tl = new_layers(); front = np.zeros_like(back); tx = ImageDraw.Draw(tl)
        tx.text((96, 222), "AUSWERTUNG", font=MB(46), fill=ORG, anchor="lm")
        typed(tx, (96, 296), "Korrektur mit dem Stift:", MR(28), MUTE, 0.3, lt, cps=34)
        tx.text((96, 372), "Auflösung", font=PB(96), fill=GRN, anchor="la")
        for k, (nm, ans, note, tc, tt, tn) in enumerate(rows):
            y = 620 + k * 170
            if lt > v0 + tc * vd - 0.45:
                a = ease((lt - (v0 + tc * vd - 0.45)) / 0.3)
                tx.rounded_rectangle([96, y - 62, 856, y + 62], radius=26, fill=(255, 253, 248, int(255 * a)), outline=GRN + (int(255 * a),), width=4)
                tx.text((146, y), nm, font=PB(66), fill=MUTE + (int(255 * a),), anchor="mm")
                tx.text((226, y), ans, font=PB(56), fill=GRN + (int(255 * a),), anchor="lm")
            ww = tw(ans, PB(56))
            stroke(front, pen_circle(226 + ww / 2, y + 2, ww / 2 + 34, 52, k * 1.3), ease((lt - (v0 + tc * vd)) / 0.55), ORG, 9)
            stroke(front, tick_pts(770, y + 4, 0.7), ease((lt - (v0 + tt * vd)) / 0.35), TICK, 11)
            if tn is not None: typed(tx, (226, y + 74), note, MB(30), ORG, v0 + tn * vd, lt, cps=30)
        tx.text((96, 1110), "DEINE PUNKTE:  _ / 3", font=MB(40), fill=GRN, anchor="lm")
        tx.text((96, 1290), SAFE_NOTE, font=MR(21), fill=MUTE, anchor="lm")
        text_over(page, tl); over(page, front)
        ts = v0 + 0.985 * vd
        if lt > ts:
            x = clamp((lt - ts) / 0.22); sc = 2.2 - 1.2 * eo(x)
            stamp = Image.new("RGBA", (620, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
            sd.rounded_rectangle([4, 4, 615, 145], radius=18, outline=ORG + (235,), width=10)
            sd.text((310, 76), "AUSGEWERTET", font=MB(70), fill=ORG + (235,), anchor="mm")
            arr = np.asarray(stamp).astype(np.float32); al = arr[..., 3:4] / 255
            card = np.concatenate([arr[..., :3] * al, al], 2); hh, ww2 = card.shape[:2]
            ow, oh = int(ww2 * 2.6), int(hh * 3.6)
            Mx = cv2.getRotationMatrix2D((ww2 / 2, hh / 2), 8, sc); Mx[0, 2] += ow / 2 - ww2 / 2; Mx[1, 2] += oh / 2 - hh / 2
            big = cv2.warpAffine(card, Mx, (ow, oh), flags=cv2.INTER_LINEAR)
            put_card(page, big, 560, 1205, 1.0, ease(x * 3))
    return Scene("Auswertung", voice, tail, base, draw, angle)

def build_scenes():
    v = lambda n: f"voice/q/s{n}.wav"; R = ORG
    return [hook_scene(v(1), -0.9),
            q_scene(1, ["Annahme: Start mit 25 Jahren,", "5 % p. a., Einzahlung monatlich"],
                    [[("Welche Sparrate", GRN)], [("bringt dich auf", GRN)], [("500.000 €", ORG), (" mit 67?", GRN)]],
                    [("A", "100 €", "im Monat"), ("B", "200 €", "im Monat"), ("C", "300 €", "im Monat")],
                    (0.46, 0.72), (0.77, 0.85, 0.92), v(2), 1.1),
            q_scene(2, ["Sparplan: 200 € im Monat,", "5 % p. a., Einzahlung monatlich"],
                    [[("Wie viel hast du", GRN)], [("nach ", GRN), ("30 Jahren", ORG), ("?", GRN)]],
                    [("A", f"{de(V20)} €", None), ("B", f"{de(V30)} €", None), ("C", f"{de(V40)} €", None)],
                    (0.30, 0.42), (0.44, 0.677, 0.87), v(3), -0.7),
            q_scene(3, ["Gleicher Sparplan, aber", "10 Jahre später starten"],
                    [[("Wie viel weniger", GRN)], [("hast du ", GRN), ("am Ende", ORG), ("?", GRN)]],
                    [("A", f"{de(V10)} €", None), ("B", f"{de(V30 - V20)} €", None), ("C", f"{de(V30)} €", None)],
                    (0.30, 0.38), (0.457, 0.633, 0.817), v(4), 1.0),
            solve_scene(v(5), -0.8), hook_scene(v(6), -0.9, final=True, tail=0.5)]

# ---------------- Zeitleiste und Rendern ----------------
def timeline(S):
    t = 0.0
    for i, s in enumerate(S):
        s.ts = t; s.lead = 0.2 if i == 0 else 0.5
        s.T = dict(v0=s.lead, vd=s.dur_v, end=s.lead + s.dur_v + s.tail); t += s.T["end"]
    return t

def render(S, t, total):
    fr = DESKIMG.copy()
    for i, s in enumerate(S):
        lt = t - s.ts
        if lt < 0 or lt > s.T["end"] + 0.5: continue
        ent = 1.0 if i == 0 else ease(lt / 0.45)
        ex = 0.0 if i == len(S) - 1 else ease((lt - s.T["end"]) / 0.45)
        dx = (1 - ent) * 1250 - ex * 1250; ang = s.angle + (1 - ent) * 7 - ex * 7
        page = s.base.copy(); s.draw(page, lt, s.T)
        cv = np.zeros((CH, CW, 4), np.float32)
        cv[M:M + PH, M:M + PW, :3] = page.clip(0, 255) * PMASK[M:M + PH, M:M + PW, None]
        cv[..., 3] = AFULL
        Mx = cv2.getRotationMatrix2D((CW / 2, CH / 2), ang, 1.0); Mx[0, 2] += CX0 + dx - CW / 2; Mx[1, 2] += CY0 - CH / 2
        w = cv2.warpAffine(cv, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        fr = fr * (1 - w[..., 3:4]) + w[..., :3]
    st = S[4].ts + S[4].T["v0"] + 0.985 * S[4].T["vd"]
    if 0 < t - st < 0.3:
        x = (t - st) / 0.3; sh = 9 * (1 - x) * math.sin(x * 38)
        fr = cv2.warpAffine(fr, np.float32([[1, 0, sh], [0, 1, sh * 0.6]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return fr.clip(0, 255).astype(np.uint8)

def build_audio(S, total, out):
    ins = []; fl = []
    for i, s in enumerate(S):
        ins += ["-i", s.voice]; ms = int((s.ts + s.lead) * 1000)
        fl.append(f"[{i}:a]adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(S)))
    fl.append(f"{mix}amix=inputs={len(S)}:normalize=0,apad,atrim=0:{total:.3f},afade=t=out:st={total - 0.15:.3f}:d=0.15[a]")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-ar", "48000", out])

if __name__ == "__main__":
    mode = sys.argv[1]; S = build_scenes(); total = timeline(S)
    print("Laenge", round(total, 2), [(s.name, round(s.ts, 2), round(s.dur_v, 2)) for s in S])
    os.makedirs("out", exist_ok=True)
    if mode == "stills":
        ts = [float(x) for x in sys.argv[2:]] or [0.3, 1.2, 2.5, 6.5, 8.0, 12.0]
        for t in ts: Image.fromarray(render(S, t, total)).save(f"out/k_{t:06.2f}.png")
    else:
        out = sys.argv[2] if len(sys.argv) > 2 else "out/quiz.mp4"
        build_audio(S, total, "out/quiz_audio.wav")
        n = int(round(total * FPS))
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", "out/quiz_audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "22"),
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.3f}", out], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(render(S, i / FPS, total).tobytes())
            if i % 150 == 0: print("frame", i, "/", n, flush=True)
        p.stdin.close(); p.wait(); print("fertig", out)

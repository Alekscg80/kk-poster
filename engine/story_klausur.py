"""Story im Klausur-Design. Aufruf: REEL_FONTS=fonts python3 story_klausur.py 2026-12-30"""
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw
import klausur as K

def story(date, kicker, title, num, lines, chips, foot, angle=-0.9):
    page = K.base_page("KLAUSUR · GELD · 3 AUFGABEN")
    back = np.zeros((K.PH, K.PW, 4), np.uint8); front = np.zeros_like(back)
    nf = K.PB(140); wn = K.tw(num, nf); xl = (K.PW - wn) / 2
    K.stroke(back, K.wob_line(xl + 6, 626, xl + wn - 4, 620, 5, 0.3), 1, K.YEL, 30, 0.95)
    K.over(page, back)
    tl = Image.new("RGBA", (K.PW, K.PH), (0, 0, 0, 0)); tx = ImageDraw.Draw(tl)
    tx.text((96, 222), kicker, font=K.MB(46), fill=K.ORG, anchor="lm")
    tx.text((K.PW / 2, 290), title, font=K.PB(96), fill=K.GRN, anchor="mt")
    tx.text((K.PW / 2, 592), num, font=nf, fill=K.ORG, anchor="ms")
    for k, s in enumerate(lines):
        tx.text((K.PW / 2, 690 + k * 88), s, font=K.PB(76), fill=K.GRN, anchor="mt")
    y = 690 + len(lines) * 88 + 60
    for k, c in enumerate(chips):
        tx.rounded_rectangle([96, y + k * 84, 824, y + k * 84 + 64], radius=18, fill=(255, 253, 248, 255), outline=K.GRN + (255,), width=3)
        tx.text((126, y + k * 84 + 33), c, font=K.MB(34), fill=K.GRN, anchor="lm")
    tx.text((96, y + len(chips) * 84 + 40), foot, font=K.MR(23), fill=K.MUTE, anchor="lm")
    K.text_over(page, tl)
    cv = np.zeros((K.CH, K.CW, 4), np.float32)
    cv[K.M:K.M + K.PH, K.M:K.M + K.PW, :3] = page.clip(0, 255) * K.PMASK[K.M:K.M + K.PH, K.M:K.M + K.PW, None]; cv[..., 3] = K.AFULL
    Mx = cv2.getRotationMatrix2D((K.CW / 2, K.CH / 2), angle, 1.0); Mx[0, 2] += K.CX0 - K.CW / 2; Mx[1, 2] += K.CY0 - K.CH / 2
    w = cv2.warpAffine(cv, Mx, (K.W, K.H), flags=cv2.INTER_LINEAR)
    fr = K.DESKIMG * (1 - w[..., 3:4]) + w[..., :3]
    out = f"../jobs/stories/KK_Story_{date}.jpg"
    Image.fromarray(fr.clip(0, 255).astype(np.uint8)).save(out, quality=92); print(out)

if __name__ == "__main__":
    d = sys.argv[1]
    story(d, "HEUTE · 18:00 UHR", "Neues Quiz", "500.000 €", ["mit 67.", "Welche Sparrate", "brauchst DU?"],
          ["3 Aufgaben · 1 Stift · dein Köpfchen", "Schaffst du 3 von 3?"], "Beispielrechnung · keine Anlageberatung")

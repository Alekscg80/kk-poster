"""Saubere Untertitel einbrennen. Aufruf in engine/: REEL_FONTS=fonts python3 subs.py <Video.mp4> <Name> <Ausgabe.mp4> [stills]
Text: subs_texts.TEXTS[Name]; Zeitpunkte: Pausen der Tonspur des Videos + Silbengewichte; Kennzahlen (Ziffern, €, %) in Gold."""
import os, re, subprocess, sys
from num2words import num2words
from PIL import Image, ImageDraw, ImageFont
import subs_texts as ST

W, H = 1080, 1920
FD = os.environ.get("REEL_FONTS", "fonts")
FS = 56; CREAM = (247, 242, 232); GOLD = (243, 176, 50)
CY = 1335          # Mitte des Feldes (Oberkante 1240, Unterkante 1430)
MAXW = 748
BRK = {"und", "in", "bei", "nach", "sogar", "ohne", "rund"}

def vgroups(s): return max(1, len(re.findall(r"[aeiouyäöü]+", s.lower())))
def weight(tok):
    t = tok.strip(".,:;?!")
    if t in ST.WEIGHTS: return ST.WEIGHTS[t] + .35
    if t == "€": return 2.35
    if t == "%": return 2.35
    if t in ("Mrd",): return 3.35
    if re.fullmatch(r"\d{1,3}(\.\d{3})*", t): return vgroups(num2words(int(t.replace(".", "")), lang="de")) + .35
    if re.fullmatch(r"\d+", t): return vgroups(num2words(int(t), lang="de")) + .35
    return vgroups(re.sub(r"[^A-Za-zÄÖÜäöüß]", "", t) or "a") + .35
def key(tok): return bool(re.search(r"\d|€|%|Mrd", tok))
def strength(tok):
    return 3 if tok[-1:] in ".?!" and tok != "Mrd." else 2 if tok[-1:] == ":" else 1 if tok[-1:] == "," else 0

def pauses(video):
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", video, "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]))
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    iv = list(zip(st, en + [dur] * (len(st) - len(en))))
    s0 = iv[0][1] if iv and iv[0][0] < 0.05 else 0.0
    e0 = iv[-1][0] if iv and iv[-1][1] >= dur - 0.05 else dur
    return s0, e0, [(a, b) for a, b in iv if a > s0 + 0.05 and b < e0 - 0.05], dur

def align(toks, s0, e0, ps):
    wt = [weight(t) for t in toks]; tot = sum(wt)
    bidx = [i for i, t in enumerate(toks[:-1]) if strength(t) > 0]
    cum = [0]; [cum.append(cum[-1] + w) for w in wt]
    bfrac = [cum[i + 1] / tot for i in bidx]
    gaps = sum(b - a for a, b in ps); sp = (e0 - s0) - gaps
    pf, acc = [], 0.0
    for a, b in ps:
        pf.append((a - s0 - acc) / sp); acc += b - a
    n, m = len(bfrac), len(pf); INF = 1e9
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] >= INF: continue
            if i < n and D[i][j] + 0.06 < D[i + 1][j]: D[i + 1][j] = D[i][j] + 0.06; B[i + 1][j] = (i, j, None)
            if j < m and D[i][j] + 0.04 < D[i][j + 1]: D[i][j + 1] = D[i][j] + 0.04; B[i][j + 1] = (i, j, None)
            if i < n and j < m:
                c = abs(bfrac[i] - pf[j]) + (0 if strength(toks[bidx[i]]) >= 2 else 0.01)
                if D[i][j] + c < D[i + 1][j + 1]: D[i + 1][j + 1] = D[i][j] + c; B[i + 1][j + 1] = (i, j, (i, j))
    pairs = []; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, mt = B[i][j]
        if mt: pairs.append(mt)
        i, j = pi, pj
    pairs.reverse()
    # Anker: Wort-Index nach dem Boundary -> Startzeit = Pausenende
    segs = []; prev_w = 0; prev_t = s0
    for bi, pj in pairs:
        w_end = bidx[bi] + 1; segs.append((prev_w, w_end, prev_t, ps[pj][0])); prev_w, prev_t = w_end, ps[pj][1]
    segs.append((prev_w, len(toks), prev_t, e0))
    times = [None] * len(toks)
    for a, b, t0, t1 in segs:
        ww = sum(wt[a:b]); c = 0.0
        for k in range(a, b):
            times[k] = (t0 + (t1 - t0) * c / ww, t0 + (t1 - t0) * (c + wt[k]) / ww); c += wt[k]
    return times, len(pairs), len(ps), n

def chunks(toks, times):
    out, cur = [], []
    def clen(c): return sum(len(toks[k]) for k in c) + len(c) - 1
    def rest(k):   # Laenge ab Chunk-Start bis zur naechsten Satz-/Komma-Grenze
        j = k
        while j < len(toks) - 1 and strength(toks[j]) == 0: j += 1
        return clen(cur + list(range(k + 1, j + 1)))
    for k, t in enumerate(toks):
        cur.append(k)
        nxt = toks[k + 1] if k + 1 < len(toks) else None
        end = strength(t) == 3 or (strength(t) >= 1 and clen(cur) >= 22) or clen(cur) >= 36
        if nxt and clen(cur) + 1 + len(nxt) > 42: end = True
        if nxt in BRK and clen(cur) >= 18 and rest(k) > 42: end = True
        if nxt and nxt.rstrip(",.:;?!") in ("\u20ac", "%", "Mrd"): end = False
        if end or nxt is None: out.append(cur); cur = []
    return out

def fontsz(n): return ImageFont.truetype(f"{FD}/Poppins-Bold.ttf", n)
def wrap(toks, ids, f, dr):
    full = " ".join(toks[k] for k in ids)
    if dr.textlength(full, font=f) <= MAXW: return [ids]
    best = None
    for cut in range(1, len(ids)):
        l1, l2 = ids[:cut], ids[cut:]
        w1 = dr.textlength(" ".join(toks[k] for k in l1), font=f); w2 = dr.textlength(" ".join(toks[k] for k in l2), font=f)
        if max(w1, w2) <= MAXW and (best is None or max(w1, w2) < best[0]): best = (max(w1, w2), l1, l2)
    return [best[1], best[2]] if best else None

BOXW, BOXH = 820, 190     # festes Feld, Rand 130 px links/rechts (rechts Platz fuer Instagram-Buttons)
def empty_box(path):
    img = Image.new("RGBA", (BOXW, BOXH), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, BOXW - 1, BOXH - 1], radius=40, fill=(6, 12, 28, 238), outline=GOLD + (170,), width=3)
    img.save(path); return img

def render_chunk(toks, ids, path):
    dr = ImageDraw.Draw(Image.new("L", (1, 1)))
    for fs in (58, 54, 50, 46, 42):
        f = fontsz(fs); lines = wrap(toks, ids, f, dr)
        if lines: break
    lh = int(fs * 1.3)
    img = Image.new("RGBA", (BOXW, BOXH), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y0 = (BOXH - lh * len(lines)) / 2 + (lh - fs) / 2 - fs * 0.06
    for r, l in enumerate(lines):
        txt = " ".join(toks[k] for k in l); x = (BOXW - dr.textlength(txt, font=f)) / 2; y = y0 + r * lh
        for k in l:
            d.text((x, y), toks[k], font=f, fill=GOLD if key(toks[k]) else CREAM)
            x += dr.textlength(toks[k] + " ", font=f)
    img.save(path); return BOXW, BOXH, fs

def build(video, name, out, stills=False):
    toks = ST.TEXTS[name].split()
    s0, e0, ps, dur = pauses(video)
    times, nm, npau, nb = align(toks, s0, e0, ps)
    print(f"Sprache {s0:.2f}-{e0:.2f}s, Pausen {npau}, Satzgrenzen {nb}, zugeordnet {nm}")
    ch = chunks(toks, times); os.makedirs("out/sub", exist_ok=True); items = []
    for i, ids in enumerate(ch):
        a = times[ids[0]][0] - 0.06; b = times[ids[-1]][1] + 0.22
        if i + 1 < len(ch): b = min(b, times[ch[i + 1][0]][0] - 0.04)
        p = f"out/sub/{name}_{i}.png"; bw, bh, fs_ = render_chunk(toks, ids, p)
        items.append((p, max(0, a), b, bw, bh, " ".join(toks[k] for k in ids)))
        print(f"{max(0,a):6.2f}-{b:6.2f}  {items[-1][5]}")
    emp = "out/sub/empty_box.png"; empty_box(emp)
    X = (W - BOXW) // 2; Y = CY - BOXH // 2
    inp = ["-i", video, "-i", emp]; fl = []
    fl.append(f"[0:v][1:v]overlay=x={X}:y={Y}[b0]"); last = "b0"          # Feld: immer sichtbar, erstes bis letztes Bild
    for i, (p, a, b, bw, bh, _) in enumerate(items):
        inp += ["-i", p]
        fl.append(f"[{last}][{i+2}:v]overlay=x={X}:y={Y}:enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); last = f"v{i}"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", ";".join(fl), "-map", f"[{last}]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out])
    return items

if __name__ == "__main__":
    items = build(sys.argv[1], sys.argv[2], sys.argv[3])
    if len(sys.argv) > 4:
        for i, (p, a, b, bw, bh, txt) in enumerate(items):
            subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", f"{(a+b)/2:.2f}", "-i", sys.argv[3], "-frames:v", "1", f"out/sub/still_{i}.png"])
